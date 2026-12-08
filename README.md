[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/pumagin/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/pumagin/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — Fastest Solver

Exact 0/1 knapsack solver in pure Python 3.13, standard library only.
`main.py` reads the batch from the single file in `/input` and writes one
answer per case to `/output/<same id>.out` (stdin/stdout fallback when
`/input` does not exist).

## Approach

Every case is guaranteed to meet at least one of four bounds, so the
solver picks the cheapest exact method per case:

1. **All items fit** — if the usable items' total weight is at most `W`,
   the answer is their total value (a single pass, no DP).
2. **DP over capacities** — when `n × W ≤ 2,000,000`, a 1-D DP over
   capacity, updated with slice assignment plus `map(max, ...)` list
   comprehensions instead of per-cell Python loops.
3. **DP over values** — when `n × total value ≤ 2,000,000`, a 1-D DP of
   minimum weight per value, same comprehension style, with the answer
   found by a C-speed scan from the top.
4. **Meet in the middle** — when `n ≤ 30`, split the items in half,
   enumerate both subset-sum lists, keep the Pareto frontier of one half,
   and combine with `bisect`. A sparse Pareto-frontier DP is kept as a
   safety net for any case the four bounds somehow do not cover.

Items heavier than `W` and value-0 items are dropped up front (neither
can ever raise the optimum). Input is parsed in one pass with
`map(int, data.split())`, and only the minimal imports are loaded, so
startup stays lean — important because the interpreter start counts
against each case's time cap.

Referral code: `z9221bm1`
