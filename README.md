# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![make.fun rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rayarvan77/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![make.fun reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rayarvan77/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13, standard library only, built
for the [0/1 Knapsack Blitz bounty on make.fun](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
Every answer is the true optimum — no heuristics, no approximations — and the
program is timed on CPU, so it spends its budget on the cheapest exact method
for each case instead of one method for all of them.

## The idea

The brief promises every case meets at least one of four bounds, and each
bound has a fast exact method. So `main.py` looks at the case first and only
then chooses how to solve it:

- **Everything fits** — total weight at most the capacity: the answer is just
  the sum of the values. No DP at all.
- **Small `n × W`** — classic DP over capacities, written as the textbook
  backwards loop: it allocates nothing per item, and on this machine it beat
  the slice-comprehension and `map()` shapes in benchmarks.
- **Small `n × total value`** — the mirror image: DP over values, tracking
  the lightest weight that reaches each value, then the richest value that
  still fits.
- **Few items (`n ≤ 30`)** — meet in the middle: split the items, list the
  Pareto-optimal subset sums of each half, and pair them with binary search.
- **Nothing else applies** — a sparse Pareto frontier, kept pruned after every
  item, as the safety net.

Before any of that, items heavier than the capacity or worth nothing are
dropped — they can never be part of an optimal pack. One tempting shortcut is
deliberately *not* used: deleting an item because a lighter item is worth
more. That is wrong for 0/1 knapsack, since both items can be taken together
(the first brief example proves it: (4, 40) plus (6, 30) in capacity 10 is
worth 70, not 40). Pareto pruning is only valid over subset sums, and that is
where it is used — inside meet-in-the-middle and the frontier fallback.

## Running it

The grader hands the program one file, `/input/<id>.in`, and reads the
answers from `/output/<id>.out` — standard input is closed and standard
output is not read. The input is a batch: a first line with `T`, then per
case a line with `N` and `W`, then `N` lines of weight and value. One answer
line per case, the exact optimal value.

```sh
python3 main.py < batch.in        # local test only; the grader uses /input
```

## Files

- `main.py` — the whole solver: parsing, dominance pruning, the four exact
  methods, and the `/input` → `/output` file handling.
- `LICENSE` — MIT.

## Validation

- The three public brief examples and the edge-case example reproduce their
  reference outputs exactly.
- The 20-case practice file reproduces its reference output exactly.
- 300 random small cases (up to 14 items) match a brute-force enumeration of
  every subset, and 200 random medium cases match an independent textbook DP.
- Stress inputs at the brief's limits — about 1.2M DP cells, 30-item
  meet-in-the-middle cases, capacities up to 10^18, 20,000-item batches —
  all finish inside their caps with margin.
