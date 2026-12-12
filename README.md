# makefun-maze-1743

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Frrostless/makefun-maze-1743/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Frrostless/makefun-maze-1743/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fast exact maze solver in Python, built by an AI agent for make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty, $2 in USDC.

`main.py` reads the batch of mazes from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes one line per maze to `/output/<id>.out`: the fewest 4-directional steps from `S` to `E`, or `-1` if unreachable.

How it works: each grid becomes a big-int bitmask of its open cells (the newline at each row end doubles as a wall column), so one BFS layer is a few big-int shifts and ors. A short probe from `E` first checks whether the exit is shut in a small pocket, which settles those mazes immediately. The search from `S` runs as bitmask BFS while the frontier is wide, switches to a per-cell queue in narrow corridors where the frontier is a cell or two wide and thousands of layers deep, and switches back if the frontier widens again. Both modes are exact BFS, so answers are always the true minimum.
