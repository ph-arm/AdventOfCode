"""Advent of Code 2026 - Day 09 - Part Two"""

import sys

from shared import OPEN, STEP, print_time

# Approach
# --------
# Every non-'#' tile must end up as a trace, and all traces must form ONE closed loop.
#
# 1. Deduction (same idea as part 1): for each damaged tile '.', list the shapes that
#    still fit its neighbours. If only one fits, place it. Repeat until nothing changes.
# 2. Search: when deduction gets stuck, pick the damaged tile with the fewest possible
#    shapes, try each one, and deduce again. If some tile ends up with no possible
#    shape, that guess was wrong: undo it (see "Undo log") and try the next shape.
# 3. Single-loop rule: the traces placed so far form separate paths (chains of connected
#    tiles). We remember which tiles belong to the same path with a union-find.
#    If a new shape connects two tiles that are already on the same path, it closes
#    that path into a loop. A loop is only allowed once it uses every tile, i.e. when
#    it is placed on the very last damaged tile. Anywhere earlier it would leave the
#    other tiles outside the loop, so that shape is rejected.
#    Without this rule the board has several valid fillings; with it, only one.


def solve_part2(input_file):
    """Repair every damaged trace so all traces form one single closed loop."""
    sys.setrecursionlimit(100000)
    with open(input_file) as f:
        lines = f.read().strip("\n").split("\n")
    mat = [list(line) for line in lines]
    H, W = len(mat), len(mat[0])

    # Union-find
    # ----------
    # Each tile (i, j) gets an id i*W + j. parent[id] points to another tile of the same
    # path; following parent links until a tile points to itself gives the "root", which
    # acts as the name of the path. Two tiles are on the same path if they have the same root.
    #
    # Undo log
    # --------
    # The search uses ONE board and ONE union-find instead of copying them for every
    # guess. Every change is recorded in `trail`; to cancel a wrong guess we pop the
    # entries back to where the guess started and reverse them. For that to work each
    # change must be easy to reverse, so find() doesn't compress paths; instead union()
    # hangs the smaller path under the larger one (`size`), which keeps lookups short.
    parent = list(range(H * W))
    size = [1] * (H * W)
    trail = []  # ('tile', i, j) = tile was '.', ('union', a, b) = root a was hung under b

    def find(parent, a):
        while parent[a] != a:
            a = parent[a]
        return a

    def union(a, b):
        """Merge the paths with roots a and b, smaller under larger, and log it."""
        if size[a] > size[b]:
            a, b = b, a
        parent[a] = b
        size[b] += size[a]
        trail.append(("union", a, b))

    def undo(mark):
        """Reverse every change made since len(trail) was `mark`."""
        while len(trail) > mark:
            kind, x, y = trail.pop()
            if kind == "tile":
                mat[x][y] = "."
            else:
                parent[x] = x
                size[y] -= size[x]

    def neighbours(i, j, piece):
        """The two tiles `piece` at (i, j) points to, with the side they must open back."""
        for d in OPEN[piece]:
            di, dj, back = STEP[d]
            yield i + di, j + dj, back

    def connects(g, ni, nj, back):
        """True if (ni, nj) is on the board, is a trace, and opens towards side `back`."""
        return (
            0 <= ni < H
            and 0 <= nj < W
            and g[ni][nj] in OPEN
            and back in OPEN[g[ni][nj]]
        )

    def place(g, parent, i, j, piece):
        """Put `piece` at (i, j) and merge its path with the traces it connects to.

        Returns False if the piece closes a loop: one of its neighbours was already on
        the same path as the piece (through its other neighbour), so linking them closes
        a cycle. The caller decides whether that is allowed (only on the last tile).
        All changes are logged in `trail` so they can be undone.
        """
        g[i][j] = piece
        trail.append(("tile", i, j))
        closed = False
        for ni, nj, back in neighbours(i, j, piece):
            if connects(g, ni, nj, back):
                a, b = find(parent, i * W + j), find(parent, ni * W + nj)
                if a == b:
                    # both ends already belong to the same path: this closes a loop
                    closed = True
                else:
                    union(a, b)
        return not closed

    def candidates(g, i, j):
        """Shapes that fit damaged tile (i, j), looking only at its 4 neighbours.

        The single-loop rule is not checked here: it only matters for a tile with two
        traces pointing into it, which has a single possible shape, so propagate places
        it straight away and place() rejects it if it closes a loop too early.
        """
        # Look at the 4 sides:
        #   opened  = a neighbour trace points at us, so we MUST connect on that side
        #   blocked = board edge, '#', or a trace that doesn't point at us: we MUST NOT
        #   neither = the neighbour is still damaged '.', so anything goes for now
        opened, blocked = set(), set()
        for d, (di, dj, back) in STEP.items():
            ni, nj = i + di, j + dj
            if not (0 <= ni < H and 0 <= nj < W):
                blocked.add(d)
                continue
            n = g[ni][nj]
            if n == ".":
                continue
            (opened if n in OPEN and back in OPEN[n] else blocked).add(d)
        # the shape must include every forced-open side and avoid every blocked side
        return [p for p, o in OPEN.items() if opened <= set(o) and not blocked & set(o)]

    def propagate(g, parent, todo, remaining):
        """Place every shape that is forced, starting from the tiles in `todo`.

        Worklist: a tile's candidates depend only on its 4 neighbours, so after placing a
        shape we only need to recheck those 4 tiles instead of rescanning the board.
        Returns the number of damaged tiles left, or None if the board became impossible.
        """
        while todo:
            i, j = todo.pop()
            if g[i][j] != ".":
                continue
            c = candidates(g, i, j)
            if not c:
                # no shape fits here: an earlier guess was wrong
                return None
            if len(c) == 1:
                # only one shape fits: place it; reject it if it closes a loop too early
                if not place(g, parent, i, j, c[0]) and remaining > 1:
                    return None
                remaining -= 1
                todo.extend(around(i, j))
        return remaining

    def around(i, j):
        """The 4 neighbours of (i, j) that are on the board."""
        for di, dj, _ in STEP.values():
            if 0 <= i + di < H and 0 <= j + dj < W:
                yield i + di, j + dj

    def is_single_loop(g):
        """Final check on a full board: every trace is connected and they form one loop."""
        cells = [(i, j) for i in range(H) for j in range(W) if g[i][j] != "#"]
        # every trace must connect on both of its sides (no dangling ends)
        for i, j in cells:
            for ni, nj, back in neighbours(i, j, g[i][j]):
                if not connects(g, ni, nj, back):
                    return False
        # walk the loop from one tile, never stepping back, until we return to the start;
        # it's a single loop only if that walk visited every trace
        start = cells[0]
        prev, cur, n = None, start, 0
        while True:
            n += 1
            nxt = [
                (a, b)
                for a, b, _ in neighbours(*cur, g[cur[0]][cur[1]])
                if (a, b) != prev
            ]
            prev, cur = cur, nxt[0]
            if cur == start:
                break
        return n == len(cells)

    solutions = []

    def search(g, parent, todo, remaining, damaged, max_solutions=2):
        """Backtracking search. Stops after `max_solutions` to check the answer is unique.

        `damaged` lists the tiles that were still '.' in the parent call, so choosing the
        next guess only looks at those instead of scanning the whole board.
        """
        if len(solutions) >= max_solutions:
            return
        remaining = propagate(g, parent, todo, remaining)
        if remaining is None:
            return
        if remaining == 0:
            if is_single_loop(g):
                # save a copy: the shared board will be undone after we return
                solutions.append([r[:] for r in g])
            return
        damaged = [(i, j) for i, j in damaged if g[i][j] == "."]
        # branch on the damaged tile with the fewest possible shapes: fewer guesses,
        # and wrong guesses fail faster. After propagate every damaged tile has at least
        # 2 shapes, so the first tile with exactly 2 is already the best: stop there.
        best = None
        for i, j in damaged:
            c = candidates(g, i, j)
            if best is None or len(c) < len(best[2]):
                best = (i, j, c)
                if len(c) == 2:
                    break
        i, j, c = best
        for p in c:
            # try the guess on the shared board, then undo everything it (and the
            # deductions that followed) changed before trying the next shape
            mark = len(trail)
            if place(g, parent, i, j, p) or remaining == 1:
                # only the neighbours of the guessed tile can have changed
                search(
                    g, parent, list(around(i, j)), remaining - 1, damaged, max_solutions
                )
            undo(mark)

    # Before searching, merge the traces that are already connected in the input,
    # so the union-find knows which existing tiles are on the same path.
    for i in range(H):
        for j in range(W):
            if mat[i][j] in OPEN:
                for ni, nj, back in neighbours(i, j, mat[i][j]):
                    if connects(mat, ni, nj, back):
                        a, b = find(parent, i * W + j), find(parent, ni * W + nj)
                        if a != b:
                            union(a, b)

    # first pass checks every damaged tile; after that only neighbours of changes
    damaged = [(i, j) for i in range(H) for j in range(W) if mat[i][j] == "."]
    search(mat, parent, list(damaged), len(damaged), damaged)
    return print_time(solutions[0])


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
