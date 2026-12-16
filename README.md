# Eigenvectors vs. the AP Poll

Ranks every FBS college football team in the 2025 season with two eigenvector methods from Keener (1993), then compares the results to the final 2025 AP Poll. Also runs the 2026 season through November 28.

Final project for APPM 3310 (Matrix Methods), CU Boulder, Fall 2026. [Full report (PDF)](report.pdf)

## The idea

Most pairs of FBS teams never play each other, and schedule strength varies a lot by conference, so a win-loss record alone is a poor ranking. Keener's idea: a team's strength should be proportional to the strength of the teams it performed well against. Beating a strong team then counts for more than beating a weak one. That circular definition turns the ranking into an eigenvector problem.

## Methods

**Direct method.** For teams $i$ and $j$, let $S_{ij}$ be the points team $i$ scored against team $j$. Each game gives team $i$ credit

$$a_{ij} = h\left(\frac{S_{ij}+1}{S_{ij}+S_{ji}+2}\right), \qquad h(x) = \tfrac12 + \tfrac12\,\text{sgn}\left(x-\tfrac12\right)\sqrt{|2x-1|}$$

so winning matters a lot but running up the score barely does (a 21–20 win earns 0.576 of the game's credit, a 70–0 win earns 0.993). Dividing each row by games played $n_i$ gives the matrix $A$ with $A_{ij} = a_{ij}/n_i$, and the ranking vector $\mathbf{r}$ solves

$$A\mathbf{r} = \lambda \mathbf{r}.$$

The **Perron–Frobenius theorem** guarantees a unique positive ranking when $A$ is irreducible, which here means every team connects to every other team through some chain of games. The code checks this with a connected-components test. We compute $\mathbf{r}$ with our own power method.

**Least-squares method.** Treat each team's share of the points as an estimate of its chance of winning, then pick the ranking that best fits all games at once. This gives the eigenvector for the smallest eigenvalue of a symmetric matrix $B$. We compute it with the inverse power method and one LU factorization.

**A correction to Keener.** Keener's paper prints the diagonal of $B$ as the squared points *scored by* team $i$. Differentiating shows it should be the points scored *against* team $i$. With the printed version, the loser of a one-game, two-team season would be ranked first. See Appendix B of the report.

**Assumptions.** FBS-vs-FBS games only, no home-field advantage, no ties, rematches counted separately, one fixed strength per team for the whole season.

## Data

Game results from [CollegeFootballData.com](https://collegefootballdata.com/exporter): 808 FBS-vs-FBS games among 136 teams in 2025 (bowls and playoff included), and 764 games among 138 teams in 2026 through November 28.

## Verification

- Both methods match NumPy's built-in eigenvalue solvers to within about $10^{-11}$.
- The power method's error shrank by 0.8082 per step, matching the predicted rate $|\lambda_2/\lambda_1| = 0.8082$ to four decimal places (117 iterations for 2025).
- Each game hands out exactly one unit of credit: the code checks that the total credit equals the number of games (808.0).

![Power method convergence](results/convergence-2025.png)

## Results (2025)

| | Direct method | Least-squares method |
|---|---|---|
| Kendall's $\tau$ vs. AP Top 25 | 0.707 | 0.573 |
| Upsets (out of 808 games) | 161 | 201 |
| AP Top 25 teams also in method's top 25 | 19 | 18 |

Kendall's $\tau$ is a rank correlation, where 1 means the same order and 0 means no relationship. An upset is a game won by the lower-ranked team.

- **The top agrees.** Both methods and the AP Poll rank Indiana (15–0) first.
- **The disagreements follow a pattern.** The AP ranks Group of Five teams with strong records against weak schedules (Tulane, James Madison, Navy, North Texas) much higher than the direct method does.
- **The least-squares method rewards close losses.** It ranks 6–6 Penn State 8th, since five of its six losses were by six points or less, and drops 11–2 BYU to 46th after two blowout losses to Texas Tech.
- **Keener's 1989 finding still holds.** The AP ranks 10 of its Top 25 teams "too high" (better than both methods) and 1 "too low." Keener found 9 and 4 for the 1989 polls.

| Team | AP | Direct | Least squares |
|---|---|---|---|
| Indiana | 1 | 1 | 1 |
| Miami | 2 | 2 | 4 |
| Ole Miss | 3 | 7 | 9 |
| Oregon | 4 | 8 | 3 |
| Ohio State | 5 | 5 | 2 |
| Georgia | 6 | 4 | 7 |
| Texas Tech | 7 | 3 | 10 |
| Texas A&M | 8 | 12 | 12 |
| Alabama | 9 | 14 | 18 |
| Notre Dame | 10 | 6 | 5 |
| BYU | 11 | 9 | 46 |
| Texas | 12 | 20 | 17 |
| Oklahoma | 13 | 15 | 16 |
| Utah | 14 | 10 | 20 |
| Vanderbilt | 15 | 17 | 15 |
| Virginia | 16 | 19 | 26 |
| Iowa | 17 | 21 | 6 |
| Tulane | 18 | 42 | 76 |
| James Madison | 19 | 39 | 14 |
| USC | 20 | 23 | 11 |
| Michigan | 21 | 40 | 21 |
| Houston | 22 | 31 | 53 |
| Navy | 23 | 51 | 71 |
| North Texas | 24 | 38 | 67 |
| TCU | 25 | 16 | 40 |

![AP rank vs. direct-method rank](results/figure1-2025.png)

**2026 season** (through November 28): direct method $\tau = 0.573$ with 161 upsets in 764 games; least squares $\tau = 0.533$ with 183 upsets.

## How to run

Requires Python with numpy, scipy, pandas, and matplotlib.

```
pip install numpy scipy pandas matplotlib
python rankings.py
python compare.py
```

`rankings.py` builds $A$ and $B$, checks irreducibility, computes both rankings, and checks them against NumPy. `compare.py` counts upsets, computes Kendall's $\tau$, runs the too-high/too-low test, and makes the figures. Both run in about two seconds. To run 2026 instead, change `SEASON` and `FILES` at the top of each script.

## Files

- `rankings.py` — builds the matrices and computes both rankings
- `compare.py` — compares the rankings with the AP Poll and makes the figures
- `data/` — CFBD game exports and the final AP Top 25
- `results/` — ranking tables, comparison tables, and figures
- `report.pdf` — full write-up, including the math, a worked four-team example, and full 1–136 rankings

## Authors

- **Westin Robbins** — data sourcing and cleaning, references, abstract, introduction, and data sections
- **Tucker Wilcox** — mathematical formulation, Python code, both rankings, and the math and implementation sections
- **Ty Hesse** — comparison methods, analysis of the rankings, discussion, and conclusion

## Reference

Keener, J. P. (1993). The Perron–Frobenius Theorem and the Ranking of Football Teams. *SIAM Review*, 35(1), 80–93.
