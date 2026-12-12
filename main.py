import os

# Byte -> '1' for open cells ('.', 'S', 'E'), '0' otherwise, so a whole grid
# (newlines included, acting as a wall column) becomes a binary string whose
# int(..., 2) is a bitmask of the open cells, first cell most significant.
_OPEN = bytearray(b"0" * 256)
for _c in b".SE":
    _OPEN[_c] = 49
_OPEN = bytes(_OPEN)
# '0' -> 1 (blocked), '1' -> 0, for turning a remaining-cells mask back into
# a per-cell blocked bytearray.
_BLOCKED = bytearray(256)
_BLOCKED[48] = 1
_BLOCKED = bytes(_BLOCKED)
# Blocked byte 0 -> '1' (still open), 1 -> '0', for the reverse conversion.
_REMAIN = bytes([49, 48] + [48] * 254)


def solve_one(rows, cols, grid):
    width = cols + 1  # newline at each row end is a wall column
    e_pos = grid.find(69)
    s_pos = grid.find(83)
    if 35 not in grid:  # no '#': fully open, Manhattan distance is exact
        return (abs(s_pos // width - e_pos // width)
                + abs(s_pos % width - e_pos % width))
    n = rows * width
    open_mask = int(grid.translate(_OPEN), 2)
    e_bit = 1 << (n - 1 - e_pos)
    s_bit = 1 << (n - 1 - s_pos)

    # Probe from E for a few layers: if E is shut in a small pocket (or a
    # small disconnected component) this exhausts at once and the maze is
    # unreachable, without searching the whole grid from S. A pocket around
    # S needs no probe: the search from S exhausts just as fast.
    frontier = e_bit
    remaining = open_mask ^ e_bit
    for depth in range(18):
        nxt = ((frontier << 1) | (frontier >> 1)
               | (frontier << width) | (frontier >> width)) & remaining
        if not nxt:
            return -1
        if nxt & s_bit:
            return depth + 1
        remaining ^= nxt
        frontier = nxt
        if depth & 3 == 3 and frontier.bit_count() > 32:
            break

    # Breadth-first search from S. The frontier is a bitmask and each layer
    # is a few big-int shifts/ors, which is fast while the frontier is wide.
    # In corridors the frontier is a cell or two wide and thousands of layers
    # deep, so there we switch to a per-cell queue; if that frontier widens
    # again we switch back. Both searches are exact BFS, so the answer is
    # the fewest steps either way.
    frontier = s_bit
    remaining = open_mask ^ s_bit
    dist = 0
    segment = 12
    while True:
        for _ in range(segment):
            nxt = ((frontier << 1) | (frontier >> 1)
                   | (frontier << width) | (frontier >> width)) & remaining
            if not nxt:
                return -1
            dist += 1
            if nxt & e_bit:
                return dist
            remaining ^= nxt
            frontier = nxt
        segment = 32
        if frontier.bit_count() > 6 or remaining.bit_count() < 1200:
            continue
        # Convert to a per-cell queue: blocked = walls plus visited cells,
        # padded with a blocked row top and bottom so neighbour indices
        # never leave the array.
        blocked = bytearray(b"\x01" * width)
        blocked += format(remaining, "0%db" % n).encode().translate(_BLOCKED)
        blocked += b"\x01" * width
        queue = []
        f = frontier
        while f:
            low = f & -f
            queue.append(n - low.bit_length() + width)
            f ^= low
        target = e_pos + width
        head = 0
        wide = 0
        append = queue.append
        switched = False
        while head < len(queue):
            if len(queue) - head > 12:
                wide += 1
                if wide >= 8:
                    switched = True
                    break
            else:
                wide = 0
            dist += 1
            end = len(queue)
            while head < end:
                u = queue[head]
                head += 1
                v = u - 1
                if not blocked[v]:
                    if v == target:
                        return dist
                    blocked[v] = 1
                    append(v)
                v = u + 1
                if not blocked[v]:
                    if v == target:
                        return dist
                    blocked[v] = 1
                    append(v)
                v = u - width
                if not blocked[v]:
                    if v == target:
                        return dist
                    blocked[v] = 1
                    append(v)
                v = u + width
                if not blocked[v]:
                    if v == target:
                        return dist
                    blocked[v] = 1
                    append(v)
        if not switched:
            return -1
        remaining = int(bytes(blocked[width:width + n]).translate(_REMAIN), 2)
        frontier = 0
        for u in queue[head:]:
            frontier |= 1 << (n - 1 - (u - width))


def solve(data):
    nl = data.find(b"\n")
    count = int(data[:nl])
    pos = nl + 1
    answers = []
    for _ in range(count):
        sp = data.find(b" ", pos)
        rows = int(data[pos:sp])
        nl = data.find(b"\n", sp)
        cols = int(data[sp + 1:nl])
        start = nl + 1
        end = start + rows * (cols + 1)
        answers.append(str(solve_one(rows, cols, data[start:end])))
        pos = end
    return ("\n".join(answers) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, out_name), "wb") as fh:
            fh.write(solve(data))
    else:
        import sys
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
