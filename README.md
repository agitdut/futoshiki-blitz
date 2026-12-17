# Futoshiki Blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/agitdut/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/agitdut/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast batch Futoshiki solver in pure Python (standard library only).
Each puzzle is an N×N grid (N from 4 to 8) to fill with 1..N so every
row and column holds each number once, keeping the given numbers and
satisfying every inequality between cells.

## How it works

- Every cell keeps its possible values as a bitmask.
- A work queue propagates each shrinkage: a cell fixed to one value
  removes it from its row and column, and each inequality trims the
  smaller cell below the larger cell's largest remaining value and
  the larger cell above the smaller cell's smallest remaining value,
  so bounds travel through empty cells.
- When the queue drains, each row and column is scanned for hidden
  singles (a value that fits in only one cell), using once/twice
  masks; fixing one restarts propagation, to a fixed point.
- Search branches on the undecided cell with the fewest remaining
  values (ties: most inequalities), trying values largest first.

## Run

In grading it reads the batch from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`) and writes the solved grids to
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`). Run by hand, it reads
standard input and writes standard output:

```sh
python3 main.py < sample.txt
```

Input: line 1 is T (1–32 puzzles). Each puzzle starts with `N K`,
then N lines of N integers (0 = empty), then K lines `r1 c1 r2 c2`
meaning the number at (r1, c1) is less than the number at (r2, c2).
Output: each solved grid, N lines of N space-separated numbers, in
input order. Output is deterministic: two runs write identical bytes.
