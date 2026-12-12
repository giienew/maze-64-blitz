# maze-64-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/giienew/maze-64-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/giienew/maze-64-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

The fastest Python maze solver: a hybrid of engines, picked per maze, returning the fewest 4-directional steps from 'S' to 'E' per maze, or -1 if unreachable. Most mazes go to a bidirectional bitset BFS where the whole wall-padded grid is one Python big int (1 bit per open cell), packed at C speed by translating the grid to ASCII '0'/'1', reversing it and parsing it as a binary number, so a full frontier expands in a handful of C-level big-int ops per layer; tiny frontiers after 48 layers (corridor-like mazes) or a layer cap abort it to the list engine. The list engine is a bidirectional layer-by-layer BFS over the flat padded grid expanding the smaller frontier first (with a depth penalty), so a pocketed 'E' dies without exploring the open side; one signed distance list holds walls (1), open cells (0), and each visited cell's distance from its own side (offset by 2, S-side positive, E-side negative), so a single lookup per neighbour decides wall / open / own side / other side, and deep corridor searches switch to expanding the S queue alone in one growing-list loop. Close-together endpoints in a big maze use a bytearray BFS that never builds the distance list. It reads a batch from /input/&lt;id&gt;.in and writes answers to /output/&lt;id&gt;.out in grading, and reads stdin / prints stdout for the public sample check. Stdlib only, no network.

## Run it

```sh
python3 main.py < sample.txt
```

## Benchmarks (v3 vs v4, same machine, in-process solve(), interleaved median)

Synthetic batches mimicking the hidden test kinds, plus the kit examples:

| test type | v3 | v4 |
| --- | --- | --- |
| p1-practice (40 mazes) | 17.2 ms | 8.6 ms |
| open 120x120 (12) | 21.8 ms | 12.6 ms |
| cave 90x90 (16) | 13.9 ms | 7.2 ms |
| rooms 80x80 (20) | 24.6 ms | 6.4 ms |
| perfect 100x100 (16) | 26.7 ms | 17.5 ms |
| braided 120x120 (10) | 17.7 ms | 17.5 ms |
| serpentine + spiral 100x100 (24) | 70.9 ms | 41.3 ms |
| random 30% 30–60 (64) | 15.9 ms | 6.0 ms |
| small mixed 2–40 (64) | 4.9 ms | 2.4 ms |
| **total (all batches)** | **303 ms** | **180 ms (−41%)** |

What changed in v4: the bitset pack went from a Python word loop (~680 µs at 120x120) to translate + reverse + `int(..., 2)` (~44 µs), so the bitset dispatch widened from big sparse mazes only to most mazes (at least 250 cells, Manhattan at least 18, under 42% walls) with a tiny-frontier abort at 48 layers and a 288-layer cap falling back to the list engine. The list engine now expands the smaller frontier first (depth-penalised) and switches deep corridor searches to a single growing-list queue; close endpoints in a big maze use a bytearray BFS. Rejected with numbers: bytearray marks for the main BFS (slower per cell than the int list despite cheaper construction), mod-4 mark encoding, cell-by-cell bidirectional queues, and per-layer `bit_count()` frontier choice in the bitset (the counts cost more than the layers they save).

Correctness: kit examples byte-identical, sample `8` / `-1`, 900 generated + fuzz mazes vs a reference BFS with 0 mismatches, deterministic double-run.

---

<sub>Entered on [make.fun](https://make.fun/?ref=e74xr96q&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
