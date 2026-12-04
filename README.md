# tiny-checkers engine

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zcfdyxai2027/makefun-tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zcfdyxai2027/makefun-tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A standard-library Python 3.13 checkers engine in under 4,096 bytes: a
32-square bitboard, alpha-beta (PVS) with a transposition table, late-move
reductions, a quiescence search and an endgame chase evaluation. Search is
bounded by node count, never a clock, so a trial replays byte for byte.

## Result (official `grade-local`)

- Elo: 1224 (0 wins / 22 draws / 2 losses) in 236.3 s
- Replay: matched byte for byte; `state.json` SHA-256 `6b67c4d1…708e`

## Reproduce

```sh
makefun grade-local --kit <kit> --bot . --worktree --driver process --instances 1
```

`main.py` is the whole engine; `LICENSE` is MIT.
