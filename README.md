# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/boboiday/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/boboiday/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python (standard library only), built for
speed. Per case it picks the cheapest exact method for the input shape:
SWAR-packed capacity DP or value DP over big integers (a whole DP row in one
integer, one transition per item), meet-in-the-middle with Pareto pruning for
small item counts with huge weights/values, an all-fit fast path, and a
small-capacity compression that keeps only the best values per weight. A
Pareto-frontier solver covers anything the cost model leaves out. Every
answer is exact.

## Run it

The program reads the sole file in `/input` (named `<id>.in`) and writes one
exact maximum total value per case to `/output/<id>.out`:

```sh
python3 main.py
```

Input format: first integer `T` (number of cases); per case `N W` followed by
`N` lines of `weight value`. Output: `T` lines, one answer per case.
