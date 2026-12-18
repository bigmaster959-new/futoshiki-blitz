# Futoshiki Blitz -- bitmask-domain solver with constraint propagation.
#
# Strategy (built for speed on batches of 4x4..8x8 puzzles):
#   * Each cell carries a domain as a small bit mask (bit v set <=> value v
#     is still possible).  Copying a whole puzzle state is copying <=64 ints.
#   * Propagation to a fixpoint before any branching:
#       - a solved cell removes its value from every row/column peer;
#       - an inequality a < b trims a to values below max(b) and b to
#         values above min(a), repeatedly, so bounds travel through chains
#         of still-empty cells instead of waiting for them to be filled;
#       - hidden singles: if a value fits in exactly one cell of a row or
#         column, that cell is forced to it.
#   * Branching picks the unsolved cell with the fewest candidates (MRV),
#     which keeps the search tree tiny on uniquely-solvable puzzles.
# Input/output follow the brief: read the single file in /input, write the
# solved grids to the matching file in /output.  When /input is absent
# (running by hand) stdin/stdout are used instead.

import os
import sys

# POPCOUNT[m] for every mask that can occur (values 1..8 -> bits 1..8).
POPCOUNT = [bin(m).count("1") for m in range(512)]
# LOWEST[m] / HIGHEST[m]: smallest / largest value present in mask m.
LOWEST = [0] * 512
HIGHEST = [0] * 512
for _m in range(512):
    for _v in range(1, 9):
        if _m >> _v & 1:
            if not LOWEST[_m]:
                LOWEST[_m] = _v
            HIGHEST[_m] = _v
# BELOW[v]: mask of values < v ; ABOVE[v]: mask of values > v.
BELOW = [(1 << v) - 2 for v in range(10)]
ABOVE = [0x1FE ^ ((1 << (v + 1)) - 2) for v in range(10)]


def solve_one(n, givens, less_pairs):
    """Return the solved grid as a flat list of n*n ints."""
    size = n * n
    full = (1 << (n + 1)) - 2
    domains = [full] * size
    for i, g in enumerate(givens):
        if g:
            domains[i] = 1 << g

    # Peer lists (same row or column) and inequality adjacency.
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + cc for cc in range(n) if cc != c]
            ps += [rr * n + c for rr in range(n) if rr != r]
            peers.append(ps)
    greater = [[] for _ in range(size)]  # greater[a]: cells b with a < b
    smaller = [[] for _ in range(size)]  # smaller[b]: cells a with a < b
    for a, b in less_pairs:
        greater[a].append(b)
        smaller[b].append(a)
    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]

    def propagate(dom):
        """Trim domains in place to a fixpoint; False if a domain empties."""
        # Work queue of cells whose domain just shrank.
        queue = list(range(size))
        in_queue = [True] * size
        head = 0
        while head < len(queue):
            i = queue[head]
            head += 1
            in_queue[i] = False
            di = dom[i]
            if di == 0:
                return False
            # Solved cell: its value leaves every peer.
            if di & (di - 1) == 0:
                bit = di
                for p in peers[i]:
                    if dom[p] & bit:
                        dom[p] &= ~bit
                        if dom[p] == 0:
                            return False
                        if not in_queue[p]:
                            in_queue[p] = True
                            queue.append(p)
            # Inequalities: i < b  =>  b keeps only values above min(i);
            #               a < i  =>  a keeps only values below max(i).
            lo = LOWEST[di]
            hi = HIGHEST[di]
            keep_above = ABOVE[lo]
            for b in greater[i]:
                nd = dom[b] & keep_above
                if nd != dom[b]:
                    if nd == 0:
                        return False
                    dom[b] = nd
                    if not in_queue[b]:
                        in_queue[b] = True
                        queue.append(b)
            keep_below = BELOW[hi]
            for a in smaller[i]:
                nd = dom[a] & keep_below
                if nd != dom[a]:
                    if nd == 0:
                        return False
                    dom[a] = nd
                    if not in_queue[a]:
                        in_queue[a] = True
                        queue.append(a)
        # Hidden singles in each row/column; repeat propagation if one fires.
        for unit in units:
            for v in range(1, n + 1):
                bit = 1 << v
                spot = -1
                count = 0
                for i in unit:
                    if dom[i] & bit:
                        count += 1
                        spot = i
                        if count > 1:
                            break
                if count == 0:
                    return False
                if count == 1 and dom[spot] != bit:
                    dom[spot] = bit
                    return propagate(dom)
        return True

    def search(dom):
        if not propagate(dom):
            return None
        # MRV: branch on the unsolved cell with fewest candidates.
        best = -1
        best_count = 99
        for i in range(size):
            c = POPCOUNT[dom[i]]
            if 1 < c < best_count:
                best_count = c
                best = i
                if c == 2:
                    break
        if best < 0:
            return dom  # every cell solved
        rest = dom[best]
        while rest:
            bit = rest & -rest
            rest ^= bit
            child = dom[:]
            child[best] = bit
            got = search(child)
            if got is not None:
                return got
        return None

    solved = search(domains)
    return [LOWEST[m] for m in solved]


def run(data):
    """Parse the whole batch (whitespace-separated ints) and solve it."""
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        pairs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            pairs.append((r1 * n + c1, r2 * n + c2))
        grid = solve_one(n, givens, pairs)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    # Graded runs: exactly one file in /input, answer to /output/<id>.out.
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join("/output", out_name), "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
