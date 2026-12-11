# maze-64-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/giienew/maze-64-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/giienew/maze-64-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

The fastest Python maze solver: a hybrid of two engines, picked per maze. The default is a bidirectional layer-by-layer BFS over a flat wall-padded grid that returns the fewest 4-directional steps from 'S' to 'E' per maze, or -1 if unreachable. One signed distance list holds walls (1), open cells (0), and each visited cell's distance from its own side (offset by 2, S-side positive, E-side negative), so a single lookup per neighbour decides wall / open / own side / other side. Big sparse mazes (at least 8000 cells, under 40% walls, Manhattan distance S-E at least 100) switch to a bidirectional bitset BFS where the whole grid is one Python big int and a full frontier expands in a handful of C-level big-int ops per layer, with a fallback to the list BFS past its layer cap. It reads a batch from /input/&lt;id&gt;.in and writes answers to /output/&lt;id&gt;.out in grading, and reads stdin / prints stdout for the public sample check. Stdlib only, no network.

## Run it

```sh
python3 main.py < sample.txt
```

## Benchmarks (v2 vs v3, same machine, in-process solve(), best of 3)

| test type | v2 | v3 |
| --- | --- | --- |
| ex1-brief (2 mazes) | 0.015 ms | 0.015 ms |
| ex2-edges (15) | 0.247 ms | 0.231 ms |
| p1-practice (40) | 18.1 ms | 17.3 ms |
| open 120x120 (8) | 30.5 ms | 13.8 ms |
| random 30% 120x120 (16) | 41.8 ms | 28.0 ms |
| random 30% 60x60 (16) | 9.8 ms | 9.4 ms |
| random 50% 120x120 (16) | 8.0 ms | 9.3 ms |
| serpentine 120x120 (4) | 14.7 ms | 13.5 ms |
| unreachable 120x120 (8) | 28.7 ms | 16.3 ms |
| small 2–10 (32) | 0.35 ms | 0.34 ms |
| **total** | **~147 ms** | **~109 ms (−26%)** |

Rejected with numbers: whole-grid big-int bitset BFS at 8 bits/cell (347 ms total — big-int ops on 115 kbit ints cost ~29 µs/layer); packed 1-bit bitset used for every maze (139 ms — the ~850 µs pack cost loses on short-path and small mazes, e.g. random 50% at 1844 µs/maze vs 467 µs/maze for list BFS). The hybrid dispatch keeps the bitset only where it wins.

Correctness: kit examples byte-identical, sample `8` / `-1`, 827 generated + fuzz mazes vs a reference BFS with 0 mismatches, deterministic double-run.

---

<sub>Entered on [make.fun](https://make.fun/?ref=e74xr96q&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
