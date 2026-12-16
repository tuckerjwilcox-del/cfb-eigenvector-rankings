#settings, load ranking and games, count upsets
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import kendalltau

SEASON="2025"
FILES=["data/games-2025-regular.csv", "data/games-2025-post.csv"]
AP_FILE="data/ap-2025-final.csv"

direct=pd.read_csv(f"results/direct-{SEASON}.csv")
ls=pd.read_csv(f"results/least-squares-{SEASON}.csv")
direct_rank=dict(zip(direct["team"],direct["rank"]))
ls_rank=dict(zip(ls["team"],ls["rank"]))

def load_games(files):
    tables=[pd.read_csv(f,encoding="utf-8-sig") for f in files]
    games=pd.concat(tables)
    both_fbs=(games["HomeClassification"]=="fbs")&(games["AwayClassification"]=="fbs")
    finished=games["HomePoints"].notna()&games["AwayPoints"].notna()
    return games[both_fbs&finished]

def count_upsets(rank,games):
    upsets=0
    for _,g in games.iterrows():
        if g["HomePoints"]>g["AwayPoints"]:
            winner,loser=g["HomeTeam"],g["AwayTeam"]
        else:
            winner,loser=g["AwayTeam"],g["HomeTeam"]
        if rank[winner]>rank[loser]:  #bigger rank = lower rank
            upsets+=1
    return upsets

games=load_games(FILES)
print("upsets, direct:       ", count_upsets(direct_rank, games)
      , "of", len(games), "games")
print("upsets, least squares:", count_upsets(ls_rank, games)
      , "of", len(games), "games")

#convergence plot
err=pd.read_csv(f"results/power-errors-{SEASON}.csv")
fig,ax=plt.subplots(figsize=(7,4.5))
ax.semilogy(err["iteration"],err["error"],color="#296bd5",linewidth=2,
            label="power method error")
ax.semilogy(err["iteration"],err["predicted"],color="#888888",linewidth=2,
            linestyle="--",label=r"prediction $|\lambda_2/\lambda_1|^k$")
ax.set_xlabel("iteration $k$")
ax.set_ylabel(r"$\|\mathbf{r}_k - \mathbf{r}\|$")
ax.set_title(f"Power method convergence, {SEASON}")
ax.grid(True,which="major",color="#dddddd",linewidth=0.8)
ax.spines[["top","right"]].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(f"results/convergence-{SEASON}.pdf")
fig.savefig(f"results/convergence-{SEASON}.png",dpi=200)
print("saved",f"results/convergence-{SEASON}.pdf")

#load AP Poll and check names
ap=pd.read_csv(AP_FILE)
missing=[team for team in ap["team"] if team not in direct_rank]
print("AP teams not found in the game data",missing)
if missing:
    raise SystemExit("Fix those spellings in " + AP_FILE + ", then run again")

#Kendell's tau vs the AP top 25
ap_ranks=list(ap["rank"])
tau_direct,_=kendalltau(ap_ranks,[direct_rank[t] for t in ap["team"]])
tau_ls,_=kendalltau(ap_ranks,[ls_rank[t] for t in ap["team"]])
print("Kendall's tau vs AP, direct:       ", round(float(tau_direct), 3))
print("Kendall's tau vs AP, least squares:", round(float(tau_ls), 3))

#Keener's "too high"/"too low" check
rows=[]
for _, row in ap.iterrows():
    team=row["team"]
    best=min(direct_rank[team],ls_rank[team])
    worst=max(direct_rank[team],ls_rank[team])
    if row["rank"]<best:
        verdict="AP too high"
    elif row["rank"]>worst:
        verdict="AP too low"
    else:
        verdict="inside range"
    rows.append([row["rank"],team,direct_rank[team],ls_rank[team],verdict])

table=pd.DataFrame(rows,columns=["AP","team","direct","least-squares","verdict"])
table.to_csv(f"results/ap-comparison-{SEASON}.csv",index=False)
print(table.to_string(index=False))
print(table["verdict"].value_counts().to_string())

#table 1 rows for the report (latex)
def tex(name):
    return name.replace("&",r"\&") #needs \& in Texas A&M

lines=[]
for k in range(25):
    lines.append(f"{k + 1} & {tex(ap['team'][k])} & "
                 f"{tex(direct['team'][k])} & {tex(ls['team'][k])} \\\\")
with open(f"results/table1-{SEASON}.tex", "w") as f:
    f.write("\n".join(lines) + "\n")
print("saved", f"results/table1-{SEASON}.tex")

#AP rank vs direct method rank figure
x=list(ap["rank"])
y=[direct_rank[t] for t in ap["team"]]

fig,ax=plt.subplots(figsize=(6.5,5))
top=max(max(y),25)+2
ax.plot([1,top],[1,top],color="#888888",linewidth=1.5,linestyle="--",
        label="perfect agreement")
ax.scatter(x,y,s=40,color="#2a6fdb",zorder=3,label="AP top 25 team")
MOVE={"James Madison":(-6,2,"right"),"North Texas":(0,-15,"center")}
for team,xi,yi in zip(ap["team"], x, y):
    if abs(yi-xi)>=8:
        dx,dy,align=MOVE.get(team,(6,2,"left"))
        ax.annotate(team,(xi,yi),
                    textcoords="offset points",xytext=(dx,dy),
                    fontsize=9,ha=align)
ax.set_xlabel("AP poll rank")
ax.set_ylabel("direct-method (eigenvector) rank")
ax.set_xlim(0, 26)
ax.set_ylim(0, top)
ax.grid(True, color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(f"results/figure1-{SEASON}.pdf")
fig.savefig(f"results/figure1-{SEASON}.png", dpi=200)
print("saved", f"results/figure1-{SEASON}.pdf")

#full rankings for appendix c
lines=[]
for k in range(len(direct)):
    d=direct.iloc[k]
    s=ls.iloc[k]
    lines.append(f"{k + 1} & {tex(d['team'])} & {d['W']}-{d['L']} & "
                 f"{tex(s['team'])} & {s['W']}-{s['L']} \\\\")
with open(f"results/full-rankings-{SEASON}.tex", "w") as f:
    f.write("\n".join(lines) + "\n")
print("saved", f"results/full-rankings-{SEASON}.tex")