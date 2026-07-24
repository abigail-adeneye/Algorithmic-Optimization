# Algorithmic Optimization Suite

Implementations and empirical comparisons of exact and approximation algorithms across three classic NP-hard problems: **Maximum 0-1 Knapsack**, **MAX-3SAT**, and the **Traveling Salesman Problem**.

## Overview

For each problem, multiple algorithms are implemented — ranging from exact (but slower) solutions to fast approximations with provable guarantees — and benchmarked against each other on solution quality and runtime.

| Problem | Algorithms |
|---|---|
| Maximum 0-1 Knapsack | Exact DP, Minimum-Cost DP, Greedy 2-Approximation, FPTAS |
| MAX-3SAT | DPLL (exact), GSAT (local search), Randomized 7/8-Approximation, Randomized Rounding |
| TSP (metric) | MST-based 2-Approximation (Kruskal's algorithm) |

## Details

### Knapsack (`knapsack.py`)
- **Exact DP** — O(nW) dynamic program over item/weight-capacity table.
- **Minimum-Cost DP** — reformulates the problem to minimize cost for a target value, then finds the largest achievable value within budget; O(n²·v_max).
- **Greedy 2-Approximation** — sorts items by value-to-weight ratio, takes the better of the greedy-fill result and the single most valuable item.
- **FPTAS** — scales item values by an error-tolerance factor and reruns the min-cost DP on the scaled instance, trading a small amount of accuracy for speed.

### MAX-3SAT (`SAT.py`)
- **DPLL** — exact recursive backtracking with unit propagation.
- **GSAT** — local search: starts from a random assignment and greedily flips the variable that most increases satisfied clauses, with random restarts.
- **Randomized 7/8-Approximation** — assigns each variable True/False independently at random; satisfies each clause with probability 7/8 in expectation.
- **Randomized Rounding** — rounds fractional variable assignments (e.g. from an LP relaxation) to booleans probabilistically.

### TSP (`TSP.py`)
- **Custom disjoint-set** (union by rank + path compression) underlies **Kruskal's algorithm** for building a minimum spanning tree.
- The **2-approximation tour** is built by taking a preorder walk of that MST, giving a tour guaranteed to be within 2x optimal for metric TSP instances (triangle inequality holds).
- Validated against two TSPLIB benchmark instances with known optimal tours: `a280` (Euclidean distance) and `att532` (pseudo-Euclidean ATT distance).

## Experiments (`experiment.py`)

- **Knapsack:** 100 randomly generated instances (50 items each), all 4 algorithms run on each instance.
- **MAX-3SAT:** 100 randomly generated 3SAT instances (20 variables, 85 clauses — near the empirically hardest clause-to-variable ratio), all 4 algorithms run on each.
- **TSP:** the 2-approximation run 20 times per benchmark file, starting from a different node each time, with tour cost compared against the known optimal.
- For every algorithm, the harness reports mean, median, min, and max for both solution quality and runtime.

## Files

| File | Purpose |
|---|---|
| `knapsack.py` | Four Knapsack algorithms |
| `SAT.py` | Four MAX-3SAT algorithms |
| `TSP.py` | Disjoint-set, Kruskal's MST, 2-approximation TSP tour |
| `experiment.py` | Generates test instances, runs all algorithms, reports statistics |
| `a280.tsp`, `att532.tsp` | TSPLIB benchmark instances used for TSP validation |

## Running it

```bash
python experiment.py
```

Note: `experiment.py` currently loads the TSP benchmark files from a `CS 306/` subfolder path — update `run_tsp_experiment()`'s file paths to match wherever `a280.tsp` and `att532.tsp` are placed if running standalone.
