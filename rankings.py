import numpy as np
import pandas as pd
from scipy.sparse.csgraph import connected_components
from scipy.linalg import lu_factor, lu_solve

SEASON="2025"
FILES=["data/games-2025-regular.csv", "data/games-2025-post.csv"]

#loading games
def load_games(files):
    tables=[pd.read_csv(f, encoding="utf-8-sig") for f in files]
    games=pd.concat(tables)
    both_fbs=(games["HomeClassification"]=="fbs")&(games["AwayClassification"]=="fbs")
    finished=games["HomePoints"].notna()&games["AwayPoints"].notna()
    games=games[both_fbs&finished]
    return games[["Week","HomeTeam","AwayTeam","HomePoints","AwayPoints"]]

games=load_games(FILES)
print("FBS-vs-FBS games",len(games))

#give every team a row number
teams=sorted(set(games["HomeTeam"])|set(games["AwayTeam"]))
index={}
for i,team in enumerate(teams):
    index[team]=i
N=len(teams)
print("teams:",N)

#points matrix S, games played n, W-L records
S=np.zeros((N,N)) #S[i,j]=total points team i scored against team j
n=np.zeros(N) #n[i]=games team i played
wins=np.zeros(N,dtype=int)
losses=np.zeros(N,dtype=int)

for _,g in games.iterrows():
    i=index[g["HomeTeam"]]
    j=index[g["AwayTeam"]]
    S[i,j]+=g["HomePoints"]
    S[j,i]+=g["AwayPoints"]
    n[i]+=1
    n[j]+=1
    if g["HomePoints"]>g["AwayPoints"]:
        wins[i]+=1
        losses[j]+=1
    else:
        wins[j]+=1
        losses[i]+=1

print("games per team: min",n.min(),"max",n.max())

#Keener's matrix A
def h(x):
    return 0.5+0.5*np.sign(x-0.5)*np.sqrt(abs(2*x-1))

A=np.zeros((N,N))
for _,g in games.iterrows():
    i=index[g["HomeTeam"]]
    j=index[g["AwayTeam"]]
    Sij=g["HomePoints"]
    Sji=g["AwayPoints"]
    A[i,j]+=h((Sij+1)/(Sij+Sji+2))
    A[j,i]+=h((Sji+1)/(Sij+Sji+2))

for i in range(N):
    A[i,:]=A[i,:]/n[i]

total=0
for i in range(N):
    total+=A[i,:].sum()*n[i]
print("points handed out (should equal games):",round(total,6))  

#is A irreducable?
pieces,labels=connected_components(A>0,connection="strong")
print("connected pieces (must be one):",pieces)

#power method (direct method)
def power_method(A,tol=1e-12,max_iter=1000):
    r=np.ones(A.shape[0])
    r=r/np.linalg.norm(r)
    history=[r]
    for k in range(max_iter):
        r_new=A@r
        r_new=r_new/np.linalg.norm(r_new)
        history.append(r_new)
        if np.linalg.norm(r_new-r)<tol:
            break
        r=r_new
    return r_new,history

r_direct,history=power_method(A)
print("power method iterations:",len(history)-1)

#check against NumPy's eigenvalue solver
vals,vecs=np.linalg.eig(A)
order=np.argsort(-np.abs(vals))
lam1=vals[order[0]].real
lam2=vals[order[1]]
v=vecs[:,order[0]].real
v=v/np.linalg.norm(v)
if v.sum()<0:
    v=-v
print("lambda1:",lam1,"|lambda2/lambda1|:",abs(lam2)/lam1)
print("power method vs eig difference:",np.linalg.norm(r_direct-v))

errors=[np.linalg.norm(r-v) for r in history]
ratio=abs(lam2)/lam1
pd.DataFrame({
    "iteration":range(len(errors)),
    "error":errors,
    "predicted":[errors[0]*ratio**k for k in range(len(errors))],
}).to_csv(f"results/power-errors-{SEASON}.csv",index=False)

#least-squares method
B=-S*S.T #b_ij=-S_ij*S_ji
for i in range(N):
    B[i,i]=np.sum(S[:,i]**2)

need=np.zeros(N) #how much each row falls short of diagonal dominance
for i in range(N):
    off_diag=np.sum(np.abs(B[i,:]))-abs(B[i,i])
    need[i]=off_diag-B[i,i]
lam0=max(need.max(),0)+1
print("lambda0:",lam0)
lu=lu_factor(B+lam0*np.eye(N)) #factor once
r=np.ones(N)/np.sqrt(N)
for k in range(100000):
    r_new=lu_solve(lu,r)
    r_new=r_new/np.linalg.norm(r_new)
    if np.linalg.norm(r_new-r)<1e-12:
        break
    r=r_new
r_ls=r_new
print("inverse power iterations:",k+1)
w,V=np.linalg.eigh(B) #check 
check=V[:,0]*np.sign(V[:,0].sum())
print("least-squares vs eigh difference:",np.linalg.norm(r_ls-check))

#ranking tables
def ranking_table(r):
    table=pd.DataFrame({"team":teams,"rating":r,"W":wins,"L":losses})
    table=table.sort_values("rating",ascending=False)
    table["rank"]=range(1,N+1)
    return table[["rank","team","W","L","rating"]]

direct=ranking_table(r_direct)
ls=ranking_table(r_ls)
direct.to_csv(f"results/direct-{SEASON}.csv",index=False)
ls.to_csv(f"results/least-squares-{SEASON}.csv",index=False)
print("\nDirect Method top 10:")
print(direct.head(10).to_string(index=False))
print("\nLeast Squares top 10:")
print(ls.head(10).to_string(index=False))

