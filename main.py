"""64-Maze Blitz: fastest Python solver.

Reads a batch of mazes and writes the shortest 4-directional path length
from 'S' to 'E' per maze, or -1 if unreachable.

Grading mode: reads the single /input/<id>.in file and writes
/output/<id>.out. Fallback (public sample check): reads stdin, prints
answers to stdout.

Speed: bidirectional layer-by-layer BFS over a flat grid padded with
walls, so neighbour lookups need no bounds checks. One int list holds
everything: walls are 1, open cells 0, and a visited cell stores its
distance from its own side, offset by 2 and signed by side (S-side
positive, E-side negative), so a single list lookup per neighbour
tells wall, unvisited, own side, or the other side — and the first
meeting of the two frontiers gives the shortest path. The layer
distance is known without a lookup (all cells of a layer share it).
Stdlib only.
"""

import os
import sys

_TOWALL = bytes([1 if i == 35 else 0 for i in range(256)])  # ord('#') -> 1


def bfs(dist, start, goal, width):
    """Shortest steps from start to goal on the padded flat grid, or -1.

    dist is a list of ints, built C-speed from the grid bytes: 1 = wall,
    0 = open. A visited cell stores its true distance + 2, positive for
    the S side, negative for the E side (so 0 stays open, 1 stays wall).
    """
    dist[start] = 2
    dist[goal] = -2
    front_s = [start]
    front_e = [goal]
    ds = 0
    de = 0
    while front_s and front_e:
        dn = ds + 1  # true distance of the new S cells
        store = dn + 2
        nxt = []
        append = nxt.append
        for u in front_s:
            v = u - 1
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv < 0:
                return dn - dv - 2
            v = u + 1
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv < 0:
                return dn - dv - 2
            v = u - width
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv < 0:
                return dn - dv - 2
            v = u + width
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv < 0:
                return dn - dv - 2
        front_s = nxt
        ds += 1
        if not front_s:
            break
        dn = de + 1  # true distance of the new E cells
        store = -dn - 2
        nxt = []
        append = nxt.append
        for u in front_e:
            v = u - 1
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv > 1:
                return dn + dv - 2
            v = u + 1
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv > 1:
                return dn + dv - 2
            v = u - width
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv > 1:
                return dn + dv - 2
            v = u + width
            dv = dist[v]
            if dv == 0:
                dist[v] = store
                append(v)
            elif dv > 1:
                return dn + dv - 2
        front_e = nxt
        de += 1
    return -1


def solve(data):
    """Parse one batch (bytes) and return the answers as a list of strings."""
    lines = data.split(b"\n")
    t = int(lines[0])
    pos = 1
    out = []
    for _ in range(t):
        r, c = lines[pos].split()
        r = int(r)
        c = int(c)
        pos += 1
        w = c + 2
        wall_row = b"#" * w
        parts = [wall_row]
        for _ in range(r):
            parts.append(b"#" + lines[pos] + b"#")
            pos += 1
        parts.append(wall_row)
        grid = b"".join(parts)
        out.append(str(bfs(list(grid.translate(_TOWALL)), grid.find(b"S"), grid.find(b"E"), w)))
    return out


def main():
    in_dir = "/input"
    in_file = None
    try:
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                in_file = os.path.join(in_dir, name)
                break
    except OSError:
        in_file = None
    if in_file is not None:
        with open(in_file, "rb") as f:
            data = f.read()
        answers = solve(data)
        stem = os.path.basename(in_file)[:-3]
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", stem + ".out"), "wb") as f:
            f.write(("\n".join(answers) + "\n").encode())
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write("\n".join(solve(data)) + "\n")


if __name__ == "__main__":
    main()
