# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun competition](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bigmaster959-new/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bigmaster959-new/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Solves batches of Futoshiki puzzles (4x4 to 8x8) as fast as possible in
pure Python 3.13 standard library.

Each cell carries its candidate values as a bit mask. Before any branching,
propagation runs to a fixpoint: solved cells clear their value from every
row/column peer, inequality bounds travel through chains of empty cells
(`a < b` trims `a` below `max(b)` and `b` above `min(a)`, repeatedly), and
hidden singles in each row and column are forced. Branching then picks the
cell with the fewest remaining candidates (MRV), so uniquely-solvable
puzzles collapse with almost no search.

Reads the batch from the single file in `/input` and writes the solved
grids to `/output/<id>.out` (stdin/stdout when run by hand).

Referral: https://make.fun/?ref=3y5654gr
