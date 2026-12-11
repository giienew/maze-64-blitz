"""64-Maze Blitz: fastest Python solver (v3 hybrid).

Reads a batch of mazes and writes the shortest 4-directional path length
from 'S' to 'E' per maze, or -1 if unreachable.

Grading mode: reads the single /input/<id>.in file and writes
/output/<id>.out. Fallback (public sample check): reads stdin, prints
answers to stdout.

Speed: two engines, picked per maze. The default is a bidirectional
layer-by-layer BFS over a flat grid padded with walls, so neighbour
lookups need no bounds checks. One int list holds everything: walls
are 1, open cells 0, and a visited cell stores its distance from its
own side, offset by 2 and signed by side (S-side positive, E-side
negative), so a single list lookup per neighbour tells wall, unvisited,
own side, or the other side — and the first meeting of the two
frontiers gives the shortest path. The layer distance is known without
a lookup (all cells of a layer share it).

Big sparse mazes (at least 8000 cells, under 40% walls, Manhattan
distance S-E at least 100) switch to a bidirectional bitset BFS: the
whole grid is one Python big int (1 bit per open cell, packed from the
grid bytes with a multiply-gather trick), so a whole frontier expands
in a handful of C-level big-int ops per layer. A shared "free" bitset
tracks unclaimed cells; the meeting test runs on the raw expansion
before the free mask, so meetings are never missed. If the bitset runs
over its layer cap it falls back to the list BFS. Stdlib only.
"""

import os
import sys

_TOWALL = bytes([1 if i == 35 else 0 for i in range(256)])  # ord('#') -> 1
_TOOPEN80 = bytes([0 if i == 35 else 128 for i in range(256)])  # '#' -> 0, else 0x80
_MAGIC = 0x0102040810204080  # gathers bit 8i+7 of a 64-bit word to bit i
CAP = 600  # bitset total layers across both sides; then fall back to list BFS


def bfs_list(dist, start, goal, width):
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
            if dv < 1:
                if dv:
                    return dn - dv - 2
                dist[v] = store
                append(v)
            v = u + 1
            dv = dist[v]
            if dv < 1:
                if dv:
                    return dn - dv - 2
                dist[v] = store
                append(v)
            v = u - width
            dv = dist[v]
            if dv < 1:
                if dv:
                    return dn - dv - 2
                dist[v] = store
                append(v)
            v = u + width
            dv = dist[v]
            if dv < 1:
                if dv:
                    return dn - dv - 2
                dist[v] = store
                append(v)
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


def pack_open(tgrid, w, r):
    """Pack the padded grid (translated: 0x80 open / 0x00 wall) into one
    int, bit y*w+x = open. Words of 8 cells are gathered with the
    multiply trick, 8 words at a time into one 64-bit chunk."""
    from array import array
    n = len(tgrid)
    pad = (-n) % 8
    if pad:
        tgrid = tgrid + b"\x00" * pad
    arr = array("Q", tgrid)
    magic = _MAGIC
    om = 0
    chunk = 0
    nwords = len(arr)
    for k in range(nwords):
        c = ((arr[k] * magic) >> 63) & 0xFF
        j = k & 7
        chunk |= c << (8 * j)
        if j == 7:
            om |= chunk << (64 * (k >> 3))
            chunk = 0
    if nwords & 7:
        om |= chunk << (64 * (nwords >> 3))
    return om


def bfs_bits(tgrid, start, goal, w, r):
    """Bidirectional bitset BFS, level-synchronized. Returns the shortest
    distance, -1 if unreachable, or None if the layer cap is hit (the
    caller then falls back to bfs_list)."""
    om = pack_open(tgrid, w, r)
    fs = 1 << start
    fe = 1 << goal
    vs = fs
    ve = fe
    free = om & ~vs & ~ve
    hist_s = [fs]
    hist_e = [fe]
    ds = 0
    de = 0
    while fs and fe:
        if ds + de > CAP:
            return None
        ds += 1
        cand = ((fs << 1) | (fs >> 1) | (fs << w) | (fs >> w))
        hit = cand & ve
        if hit:
            for k in range(de + 1):
                if hit & hist_e[k]:
                    return ds + k
        nf = cand & free
        free ^= nf
        if not nf:
            return -1
        vs |= nf
        hist_s.append(nf)
        fs = nf
        de += 1
        cand = ((fe << 1) | (fe >> 1) | (fe << w) | (fe >> w))
        hit = cand & vs
        if hit:
            for k in range(ds + 1):
                if hit & hist_s[k]:
                    return de + k
        nf = cand & free
        free ^= nf
        if not nf:
            return -1
        ve |= nf
        hist_e.append(nf)
        fe = nf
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
        s = grid.find(b"S")
        e = grid.find(b"E")
        # dispatch: big + sparse + long lower bound -> bitset BFS
        use_bits = False
        if r * c >= 8000:
            sx, sy = s % w, s // w
            ex, ey = e % w, e // w
            if abs(sx - ex) + abs(sy - ey) >= 100:
                if grid.count(b"#") < 0.40 * len(grid):
                    use_bits = True
        if use_bits:
            ans = bfs_bits(grid.translate(_TOOPEN80), s, e, w, r)
            if ans is None:
                ans = bfs_list(list(grid.translate(_TOWALL)), s, e, w)
        else:
            ans = bfs_list(list(grid.translate(_TOWALL)), s, e, w)
        out.append(str(ans))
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
