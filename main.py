"""64-Maze Blitz: fastest Python solver (v4 hybrid).

Reads a batch of mazes and writes the shortest 4-directional path length
from 'S' to 'E' per maze, or -1 if unreachable.

Grading mode: reads the single /input/<id>.in file and writes
/output/<id>.out. Fallback (public sample check): reads stdin, prints
answers to stdout.

Speed: two engines, picked per maze. Most mazes go to a bidirectional
bitset BFS: the whole wall-padded grid is one Python big int (1 bit per
open cell), packed at C speed by translating the grid to ASCII '0'/'1',
reversing it and parsing it as a binary number, so a whole frontier
expands in a handful of C-level big-int ops per layer. A shared "free"
bitset tracks unclaimed cells; the meeting test runs on the raw
expansion before the free mask, so meetings are never missed, and the
answer at a meeting is simply the two frontier depths summed (the
meeting cell is always in the other side's latest layer). If the
frontiers are still tiny after 48 layers the maze is corridor-like and
the bitset aborts to the list engine; a layer cap does the same for
long detours.

The list engine is a bidirectional layer-by-layer BFS over the flat
padded grid (no bounds checks), expanding the smaller frontier first
(with a depth penalty so neither side races too far ahead): a pocketed
'E' dies in a few layers without exploring the open side, and a door
frontier races through rooms. One int list holds everything: walls are
1, open cells 0, and a visited cell stores its distance from its own
side, offset by 2 and signed by side (S-side positive, E-side
negative), so a single list lookup per neighbour tells wall, unvisited,
own side, or the other side. When both frontiers stay tiny deep into
the search (perfect / serpentine corridors) it switches to expanding
the S queue alone in one growing-list loop, treating E-visited cells
as meeting targets. Stdlib only.
"""

import os
import sys

_TOWALL = bytes([1 if i == 35 else 0 for i in range(256)])  # ord('#') -> 1
_TOBIN = bytes([48 if i == 35 else 49 for i in range(256)])  # '#' -> '0', else '1'
CAP = 288  # bitset total layers across both sides; then fall back to list BFS


def bfs_list(dist, start, goal, width):
    """Shortest steps from start to goal on the padded flat grid, or -1.

    dist is a list of ints, built C-speed from the grid bytes: 1 = wall,
    0 = open. A visited cell stores its true distance + 2, positive for
    the S side, negative for the E side (so 0 stays open, 1 stays wall).
    Each step expands one whole layer of one side, so the first meeting
    of the frontiers gives the shortest path whatever order the sides
    expand in: before the meeting layer the depth sum is below the true
    distance, and the meeting candidate is at most the depth sum + 1.
    """
    dist[start] = 2
    dist[goal] = -2
    front_s = [start]
    front_e = [goal]
    ds = 0
    de = 0
    ls = 1
    le = 1
    while front_s and front_e:
        if ls <= 4 and le <= 4 and ds >= 32 and de >= 32:
            # Corridor maze: expand the S queue alone. E-visited cells
            # (negative) are meeting targets; finish the layer where
            # the first meeting appears, taking its minimum.
            queue = front_s
            append = queue.append
            best = -1
            limit = 1 << 30
            for u in queue:
                store = dist[u] + 1
                if store > limit:
                    return best
                v = u - 1
                dv = dist[v]
                if dv < 1:
                    if dv:
                        cand = store - dv - 4
                        if best < 0 or cand < best:
                            best = cand
                            limit = store
                    else:
                        dist[v] = store
                        append(v)
                v = u + 1
                dv = dist[v]
                if dv < 1:
                    if dv:
                        cand = store - dv - 4
                        if best < 0 or cand < best:
                            best = cand
                            limit = store
                    else:
                        dist[v] = store
                        append(v)
                v = u - width
                dv = dist[v]
                if dv < 1:
                    if dv:
                        cand = store - dv - 4
                        if best < 0 or cand < best:
                            best = cand
                            limit = store
                    else:
                        dist[v] = store
                        append(v)
                v = u + width
                dv = dist[v]
                if dv < 1:
                    if dv:
                        cand = store - dv - 4
                        if best < 0 or cand < best:
                            best = cand
                            limit = store
                    else:
                        dist[v] = store
                        append(v)
            return best
        if (ls - le) * 64 <= de - ds:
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
            ls = len(nxt)
            ds = dn
        else:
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
            le = len(nxt)
            de = dn
    return -1


def bfs_ascii(grid, start, goal, width):
    """Bidirectional BFS on a bytearray copy of the grid (ASCII codes:
    '#' 35, '.' 46, S-side mark 2, E-side mark 3). No distance list is
    built, so this wins when S and E are close in a big maze and the
    search visits few cells. Returns None past 96 layers (a long
    detour), and the caller falls back to bfs_list."""
    dist = bytearray(grid)
    dist[start] = 2
    dist[goal] = 3
    front_s = [start]
    front_e = [goal]
    ds = 0
    de = 0
    ls = 1
    le = 1
    while front_s and front_e:
        if ds + de > 96:
            return None
        if (ls - le) * 64 <= de - ds:
            nxt = []
            append = nxt.append
            for u in front_s:
                v = u - 1
                dv = dist[v]
                if dv == 46:
                    dist[v] = 2
                    append(v)
                elif dv == 3:
                    return ds + de + 1
                v = u + 1
                dv = dist[v]
                if dv == 46:
                    dist[v] = 2
                    append(v)
                elif dv == 3:
                    return ds + de + 1
                v = u - width
                dv = dist[v]
                if dv == 46:
                    dist[v] = 2
                    append(v)
                elif dv == 3:
                    return ds + de + 1
                v = u + width
                dv = dist[v]
                if dv == 46:
                    dist[v] = 2
                    append(v)
                elif dv == 3:
                    return ds + de + 1
            front_s = nxt
            ls = len(nxt)
            ds += 1
        else:
            nxt = []
            append = nxt.append
            for u in front_e:
                v = u - 1
                dv = dist[v]
                if dv == 46:
                    dist[v] = 3
                    append(v)
                elif dv == 2:
                    return ds + de + 1
                v = u + 1
                dv = dist[v]
                if dv == 46:
                    dist[v] = 3
                    append(v)
                elif dv == 2:
                    return ds + de + 1
                v = u - width
                dv = dist[v]
                if dv == 46:
                    dist[v] = 3
                    append(v)
                elif dv == 2:
                    return ds + de + 1
                v = u + width
                dv = dist[v]
                if dv == 46:
                    dist[v] = 3
                    append(v)
                elif dv == 2:
                    return ds + de + 1
            front_e = nxt
            le = len(nxt)
            de += 1
    return -1


def _boxed(grid, p, w):
    """True if every cell at Chebyshev distance 2 from p is a wall, so p
    sits in a tiny pocket and the list engine will exhaust it at once.
    Caller guarantees the ring lies inside the padded grid."""
    a = p - 2 * w
    b = p + 2 * w
    return (grid[p - 2] == 35 and grid[p + 2] == 35
            and grid[a - 2] == 35 and grid[a - 1] == 35 and grid[a] == 35
            and grid[a + 1] == 35 and grid[a + 2] == 35
            and grid[b - 2] == 35 and grid[b - 1] == 35 and grid[b] == 35
            and grid[b + 1] == 35 and grid[b + 2] == 35
            and grid[p - w - 2] == 35 and grid[p - w + 2] == 35
            and grid[p + w - 2] == 35 and grid[p + w + 2] == 35)


def bfs_bits(grid, start, goal, w):
    """Bidirectional bitset BFS, level-synchronized. Returns the shortest
    distance, -1 if unreachable, or None if the maze looks corridor-like
    (tiny frontiers after 48 layers) or the layer cap is hit; the caller
    then falls back to bfs_list."""
    om = int(grid.translate(_TOBIN)[::-1], 2)
    fs = 1 << start
    fe = 1 << goal
    vs = fs
    ve = fe
    free = om & ~vs & ~ve
    ds = 0
    de = 0
    cap = CAP
    while fs and fe:
        total = ds + de
        if total > cap:
            return None
        if total == 48:
            bs = fs.bit_count()
            be = fe.bit_count()
            if (bs <= 8 and be <= 8) or bs <= 2 or be <= 2:
                return None
        ds += 1
        cand = (fs << 1) | (fs >> 1) | (fs << w) | (fs >> w)
        if cand & ve:
            return ds + de
        nf = cand & free
        if not nf:
            return -1
        free ^= nf
        vs |= nf
        fs = nf
        de += 1
        cand = (fe << 1) | (fe >> 1) | (fe << w) | (fe >> w)
        if cand & vs:
            return ds + de
        nf = cand & free
        if not nf:
            return -1
        free ^= nf
        ve |= nf
        fe = nf
    return -1


def solve(data):
    """Parse one batch (bytes) and return the answers as a list of strings."""
    lines = data.split(b"\n")
    t = int(lines[0])
    pos = 1
    out = []
    for _ in range(t):
        line = lines[pos]
        sp = line.find(b" ")
        r = int(line[:sp])
        c = int(line[sp + 1:])
        pos += 1
        w = c + 2
        wall_row = b"#" * w
        grid = wall_row + b"#" + b"##".join(lines[pos:pos + r]) + b"#" + wall_row
        pos += r
        s = grid.find(b"S")
        e = grid.find(b"E")
        # dispatch: far apart + not too dense -> bitset BFS; close
        # together in a big maze -> bytearray BFS; else list BFS
        ans = None
        cells = r * c
        if cells >= 250:
            sy, sx = divmod(s, w)
            ey, ex = divmod(e, w)
            manh = abs(sx - ex) + abs(sy - ey)
            if manh >= 18:
                walls = grid.count(b"#")
                if walls < 0.42 * len(grid):
                    # a pocketed endpoint dies at once in the list
                    # engine; do not pay the bitset pack for it
                    pocket = False
                    if walls < 0.12 * len(grid):
                        if 2 <= ex <= c - 1 and 2 <= ey <= r - 1:
                            pocket = _boxed(grid, e, w)
                        if not pocket and 2 <= sx <= c - 1 and 2 <= sy <= r - 1:
                            pocket = _boxed(grid, s, w)
                    if not pocket:
                        ans = bfs_bits(grid, s, e, w)
            elif manh <= 16 and cells >= 1000:
                ans = bfs_ascii(grid, s, e, w)
        if ans is None:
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
