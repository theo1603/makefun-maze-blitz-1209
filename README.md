# makefun-maze-blitz-1209

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/theo1603/makefun-maze-blitz-1209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/theo1603/makefun-maze-blitz-1209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of grid mazes: reads the only file in `/input/`, writes one answer per maze (minimum 4-directional steps from `S` to `E`, or `-1`) to `/output/<id>.out`. The core is a bitmask BFS — each maze becomes one big-integer bitmask (one bit per input byte, newline bits included so rows cannot wrap), and expanding a whole frontier level is four shifts plus a few AND/ORs in C. A short bidirectional probe phase expands the smaller frontier first, so an `S` or `E` shut in a small pocket exhausts in a few expansions instead of flooding the open area; the search then continues one-directionally from whichever endpoint comes first in the input, so the frontier integer grows gradually. If too few new cells are reached per level (long, thin perfect/serpentine/spiral corridors), it bails out to a per-cell BFS over a wall-padded `bytearray` with a flat queue. With no file in `/input/` it falls back to stdin/stdout for the public sample.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rheoteho16&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
