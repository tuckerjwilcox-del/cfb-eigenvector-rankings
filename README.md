# College Football Rankings with Eigenvectors

Ranks college football teams with the eigenvector method from Keener (1993) and compares the results to the AP Poll.

Final project for APPM 3310 (Matrix Methods), CU Boulder, Fall 2026.

## The idea

A win over a strong team should count for more than a win over a weak team. So a team's rating should depend on its results against each opponent, weighted by how good those opponents are. Those opponents' ratings depend on *their* opponents, and so on. Writing that circular definition down gives an eigenvector problem.

## Method

With $n$ teams, build an $n \times n$ matrix $A$ where $a_{ij} \ge 0$ measures how well team $i$ did against team $j$ ($a_{ij} = 0$ if they never played).

**[FILL IN: how your group defined $a_{ij}$, e.g. wins only, or points scored]**

Let $\mathbf{r}$ be the vector of team ratings. Each team's rating should be proportional to its results weighted by its opponents' ratings:

$$A\mathbf{r} = \lambda \mathbf{r}$$

So $\mathbf{r}$ is an eigenvector of $A$. The **Perron–Frobenius theorem** says that if $A$ is nonnegative and irreducible (every team connects to every other team through some chain of games), then $A$ has a largest eigenvalue whose eigenvector can be chosen with all positive entries, and that eigenvector is unique up to scaling. Sorting teams by its entries gives the ranking.

## Data

**[FILL IN: season, where the game results came from, number of teams and games]**

## Results

**[FILL IN: top teams from your method next to the AP Poll, plus a sentence or two on where they agree and disagree]**

| Rank | Eigenvector method | AP Poll |
|------|--------------------|---------|
| 1    |                    |         |
| 2    |                    |         |
| 3    |                    |         |

## How to run

Requires Python with numpy, pandas, and matplotlib.

```
pip install numpy pandas matplotlib
python rankings.py
```

## Files

- `rankings.py` — builds the matrix and computes the rankings
- `data/` — game results
- `results/` — rankings and plots

## Authors

Tucker Wilcox, **[FILL IN: partner]**, **[FILL IN: partner]**

## Reference

Keener, J. P. (1993). The Perron–Frobenius Theorem and the Ranking of Football Teams. *SIAM Review*, 35(1), 80–93.
