# Set Cover Blitz — exact minimum subsets, least CPU

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/sosafeng/makefun-set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/sosafeng/makefun-set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)


![Python](https://img.shields.io/badge/python-3-stdlib-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Exact](https://img.shields.io/badge/optimal-exact-brightgreen)

Entry for the make.fun bounty "Set Cover Blitz: Minimum Subsets in Least CPU"
(free entry, $2.01 pool, ends 2026-12-28 16:00 UTC).

## Interface
`main.py` (Python stdlib only, no network) reads from stdin: `T` (≤64), then
per case `U M` (U≤40, M≤64) followed by M lines `k e0 ...`. It writes the
exact minimum number of subsets covering `{0..U-1}`, or `-1` if impossible,
one integer per line.

## Method
Essential-set reduction (unique-coverage elements force their set; renumber
and repeat), dominated-set removal, greedy upper bounds seeded from the
largest sets with redundant-set pruning and a lower-bound early exit, then
bitmask branch-and-bound: MRV branching on the uncovered element with
fewest covering sets, gain-dominated branch pruning, memoisation, and lower
bounds from max gain and element packing (elements no single set covers
two of).

## Run / test
```bash
printf '2\n5 4\n3 0 1 2\n2 2 3\n2 3 4\n3 0 2 4\n4 3\n2 0 1\n2 1 2\n1 0\n' | python3 main.py  # 2, -1
python3 tests/test_main.py
```
