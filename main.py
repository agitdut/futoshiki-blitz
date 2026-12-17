"""Futoshiki batch solver.

Reads a batch of Futoshiki puzzles (T, then per puzzle "N K", the grid
with 0 for empty cells, then K inequality lines "r1 c1 r2 c2" meaning
grid[r1][c1] < grid[r2][c2]) and writes each solved grid, N lines of
N space-separated numbers, in input order.

Method: every cell keeps its possible values as a bitmask. A work
queue propagates each shrinkage: a cell reduced to one value removes
that value from its row and column, and each inequality trims the
smaller cell below the larger cell's largest remaining value and the
larger cell above the smaller cell's smallest remaining value, so
bounds travel through empty cells. When the queue drains, each row
and column is scanned for a value that fits in only one cell (a
hidden single), which is then fixed and propagated, to a fixed
point. Search branches on the undecided cell with the fewest
remaining values (ties: most inequalities), trying values largest
first, copying the masks per branch.
"""

import os
import sys

_LAYOUT = {}


def layout_for(n):
    """(peers, units) of an n x n grid, cached: each cell's row+column
    peers, and every row and column as a tuple of cells."""
    layout = _LAYOUT.get(n)
    if layout is None:
        peers = []
        for r in range(n):
            for c in range(n):
                cell_peers = [r * n + cc for cc in range(n) if cc != c]
                cell_peers += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(cell_peers))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        layout = (peers, units)
        _LAYOUT[n] = layout
    return layout


def solve(n, givens, inequalities):
    """Return the solved grid as a flat list of ints, row by row."""
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    # smaller[i]: cells that must be greater than i.
    # larger[i]: cells that must be smaller than i.
    smaller = [[] for _ in range(n * n)]
    larger = [[] for _ in range(n * n)]
    for a, b in inequalities:  # a < b
        smaller[a].append(b)
        larger[b].append(a)
    degree = [len(smaller[i]) + len(larger[i]) for i in range(n * n)]
    peers, units = layout_for(n)

    def propagate(dom, stack):
        while True:
            while stack:
                i = stack.pop()
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    not_d = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd & not_d
                            if nd == 0:
                                return False
                            dom[p] = nd
                            stack.append(p)
                if smaller[i]:
                    # Greater cells must exceed i's smallest value.
                    keep = full & ~((1 << ((d & -d).bit_length())) - 1)
                    for g in smaller[i]:
                        gd = dom[g]
                        nd = gd & keep
                        if nd != gd:
                            if nd == 0:
                                return False
                            dom[g] = nd
                            stack.append(g)
                if larger[i]:
                    # Smaller cells must stay below i's largest value.
                    keep = (1 << (d.bit_length() - 1)) - 1
                    for s in larger[i]:
                        sd = dom[s]
                        nd = sd & keep
                        if nd != sd:
                            if nd == 0:
                                return False
                            dom[s] = nd
                            stack.append(s)
            # Hidden singles: a value that fits in one cell of a row
            # or column must go there. once/twice masks find values
            # appearing in exactly one cell of the unit.
            changed = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                stack.append(i)
                                changed = True
                            break
            if not changed:
                return True

    def search(dom):
        best = -1
        best_count = n + 1
        best_degree = -1
        for i, d in enumerate(dom):
            count = d.bit_count()
            if count > 1 and (
                count < best_count
                or (count == best_count and degree[i] > best_degree)
            ):
                best = i
                best_count = count
                best_degree = degree[i]
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = 1 << (d.bit_length() - 1)  # largest value first
            d ^= bit
            branch = dom.copy()
            branch[best] = bit
            if propagate(branch, [best]):
                solved = search(branch)
                if solved is not None:
                    return solved
        return None

    if not propagate(dom, list(range(n * n))):
        return None
    solved = search(dom)
    if solved is None:
        return None
    return [d.bit_length() for d in solved]


def run(data):
    """Solve one batch given as bytes; return the output text."""
    nums = iter(map(int, data.split()))
    try:
        total = next(nums)
    except StopIteration:
        return ""
    out_lines = []
    for _ in range(total):
        n = next(nums)
        k = next(nums)
        givens = [next(nums) for _ in range(n * n)]
        inequalities = []
        for _ in range(k):
            r1 = next(nums)
            c1 = next(nums)
            r2 = next(nums)
            c2 = next(nums)
            inequalities.append((r1 * n + c1, r2 * n + c2))
        solved = solve(n, givens, inequalities)
        for r in range(n):
            out_lines.append(
                " ".join(str(solved[r * n + c]) for c in range(n))
            )
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(name for name in os.listdir(in_dir)
                       if name.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                result = run(fh.read())
            out_path = os.path.join(out_dir, name[:-3] + ".out")
            with open(out_path, "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
