import os
import sys

# Map maze bytes to ASCII '0'/'1' so int(..., 2) builds a bitmask with
# one bit per input byte (bit i = byte i of the maze block, newlines
# included as 0 bits, which also blocks left/right wrap between rows).
TAB = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))


def cell_search(data, start, rows, cols, s_off, e_off):
    """One-directional BFS on a wall-padded bytearray grid.

    Used when the bitmask search bails out on a long, thin corridor
    (perfect/serpentine/spiral mazes), where per-cell work with a flat
    queue beats paying full-width bitmask operations per level.
    Visited cells are overwritten with '#', so one byte comparison
    rejects walls and visited cells alike.
    """
    width = cols + 2
    grid = bytearray(b"#" * (width * (rows + 2)))
    stride = cols + 1
    for r in range(rows):
        src = start + r * stride
        dst = (r + 1) * width + 1
        grid[dst:dst + cols] = data[src:src + cols]
    sp = (s_off // stride + 1) * width + (s_off % stride + 1)
    ep = (e_off // stride + 1) * width + (e_off % stride + 1)
    grid[sp] = 35
    queue = [sp]
    ap = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        dist += 1
        end = len(queue)
        while head < end:
            p = queue[head]
            head += 1
            q = p - 1
            if grid[q] != 35:
                if q == ep:
                    return dist
                grid[q] = 35
                ap(q)
            q = p + 1
            if grid[q] != 35:
                if q == ep:
                    return dist
                grid[q] = 35
                ap(q)
            q = p - width
            if grid[q] != 35:
                if q == ep:
                    return dist
                grid[q] = 35
                ap(q)
            q = p + width
            if grid[q] != 35:
                if q == ep:
                    return dist
                grid[q] = 35
                ap(q)
    return -1


def bitset_search(data, start, end, rows, cols, s_off, e_off, open_cells):
    """BFS where a whole frontier is one big-int bitmask.

    Expanding a level is four shifts and a few AND/ORs in C, which beats
    per-cell Python when the maze is mostly open. Returns None if the
    search turns out to be a long thin corridor (few cells reached per
    level), signalling the caller to fall back to the cell search.
    """
    cells = rows * cols
    stride = cols + 1
    # Start from whichever endpoint comes first in the input so the
    # frontier int grows gradually instead of starting at full size.
    if e_off < s_off:
        s_off, e_off = e_off, s_off
    open_mask = int(data[start:end].translate(TAB)[::-1], 2)
    fa = 1 << s_off
    fb = 1 << e_off
    rem = open_mask ^ fa ^ fb
    da = db = 0
    pa = pb = 1
    visited_b = fb
    # Probe phase: while one frontier is tiny (a pocketed endpoint or a
    # corridor mouth), expand the smaller side. A pocket exhausts here
    # in a few expansions instead of flooding the whole open area.
    probe = 0
    while fa and fb and probe < 48:
        small = pa if pa < pb else pb
        large = pb if pa < pb else pa
        if small > 4 and small * 4 > large:
            break
        if probe >= 16 and small > 2:
            break
        if probe >= 12 and large <= 4:
            break
        probe += 1
        if pa <= pb:
            da += 1
            cand = (fa << 1) | (fa >> 1) | (fa << stride) | (fa >> stride)
            if cand & fb:
                return da + db
            fa = cand & rem
            rem ^= fa
            pa = fa.bit_count()
        else:
            db += 1
            cand = (fb << 1) | (fb >> 1) | (fb << stride) | (fb >> stride)
            if cand & fa:
                return da + db
            fb = cand & rem
            rem ^= fb
            pb = fb.bit_count()
            visited_b |= fb
    if not fa or not fb:
        return -1
    # Continue one-directionally from A; B's probed cells become open
    # again so the path through them is found at its true length.
    rem |= visited_b
    target = 1 << e_off
    dist = da
    while fa:
        dist += 1
        fa = ((fa << 1) | (fa >> 1) | (fa << stride) | (fa >> stride)) & rem
        if fa & target:
            return dist
        rem ^= fa
        if dist == 48 or dist == 112 or dist == 224:
            # If too few new cells are reached per level, the remaining
            # levels will cost more in full-width bitmask operations
            # than a per-cell search of the whole maze. The bar rises
            # with distance: a young frontier is naturally small.
            reached = open_cells - rem.bit_count()
            if dist == 48:
                # Early bail only for mostly-wall mazes: a braided maze
                # can also start thin near a corner, then open up.
                limit = 3 * dist if open_cells * 100 <= cells * 52 else 0
            elif dist == 112:
                limit = 3 * dist
            else:
                limit = 9 * dist
            if reached < limit and open_cells - reached > 1500:
                return None
    return -1


def solve(data):
    nl = data.index(10)
    total = int(data[:nl])
    pos = nl + 1
    answers = []
    for _ in range(total):
        sp = data.index(32, pos)
        nl = data.index(10, sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        start = nl + 1
        end = start + rows * (cols + 1)
        s_off = data.index(83, start, end) - start
        e_off = data.index(69, start, end) - start
        open_cells = rows * cols - data.count(35, start, end)
        # The bitmask search handles most mazes; it bails out to the
        # per-cell search if the path proves long and thin.
        ans = bitset_search(
            data, start, end, rows, cols, s_off, e_off, open_cells
        )
        if ans is None:
            ans = cell_search(data, start, rows, cols, s_off, e_off)
        answers.append(str(ans))
        pos = end
    return "\n".join(answers) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        stem = name.rsplit(".", 1)[0] if "." in name else name
        out = solve(data)
        try:
            with open("/output/" + stem + ".out", "w") as fh:
                fh.write(out)
        except OSError:
            os.makedirs("/output", exist_ok=True)
            with open("/output/" + stem + ".out", "w") as fh:
                fh.write(out)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
