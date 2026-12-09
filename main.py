"""64-Maze Blitz: fastest Python solver.

Reads a batch of mazes and writes the shortest 4-directional path length
from 'S' to 'E' per maze, or -1 if unreachable.

Grading mode: reads the single /input/<id>.in file and writes
/output/<id>.out. Fallback (public sample check): reads stdin, prints
answers to stdout.

Speed: bidirectional layer-by-layer BFS over a flat grid padded with
walls, so neighbour lookups need no bounds checks. One bytearray marks
walls (3, via a C-speed bytes translation), the S side (1) and the E
side (2); one int list holds exact distances from the side that found
each cell, so the first meeting of the two frontiers gives the shortest
path. Stdlib only.
"""

import os
import sys

_WALL3 = bytes([0]) * 35 + b"\x03" + bytes([0]) * 220  # ord('#') -> 3


def bfs(grid, start, goal, width):
    """Shortest steps from start to goal on the padded flat grid, or -1."""
    side = bytearray(grid.translate(_WALL3))  # 0 open, 1 S-side, 2 E-side, 3 wall
    dist = [0] * len(grid)
    side[start] = 1
    side[goal] = 2
    front_s = [start]
    front_e = [goal]
    while front_s and front_e:
        nxt = []
        append = nxt.append
        for u in front_s:
            du = dist[u] + 1
            v = u - 1
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = du
                append(v)
            elif sv == 2:
                return du + dist[v]
            v = u + 1
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = du
                append(v)
            elif sv == 2:
                return du + dist[v]
            v = u - width
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = du
                append(v)
            elif sv == 2:
                return du + dist[v]
            v = u + width
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = du
                append(v)
            elif sv == 2:
                return du + dist[v]
        front_s = nxt
        if not front_s:
            break
        nxt = []
        append = nxt.append
        for u in front_e:
            du = dist[u] + 1
            v = u - 1
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = du
                append(v)
            elif sv == 1:
                return du + dist[v]
            v = u + 1
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = du
                append(v)
            elif sv == 1:
                return du + dist[v]
            v = u - width
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = du
                append(v)
            elif sv == 1:
                return du + dist[v]
            v = u + width
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = du
                append(v)
            elif sv == 1:
                return du + dist[v]
        front_e = nxt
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
        start = grid.find(b"S")
        goal = grid.find(b"E")
        out.append(str(bfs(grid, start, goal, w)))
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
