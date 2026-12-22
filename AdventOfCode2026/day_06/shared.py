"""Advent of Code 2026 - Day 06 - Shared parsing and grid reconstruction"""

import sys

STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def parse(input_file):
    """Undirected adjacency sets: light id -> ids of its neighbours."""
    with open(input_file) as f:
        lines = f.read().split()
    adj = {}
    for line in lines:
        light, neighbours = line.strip().split("-")
        for x in map(int, neighbours.split(",")):
            adj.setdefault(int(light), set()).add(x)
            adj.setdefault(x, set()).add(int(light))
    return adj


def build_grid(adj):
    """Place every light on an n x n grid so neighbours are adjacent (backtracking).

    Cells are filled row by row; a light fits when its number of links matches the
    cell (corner 2, edge 3, inside 4) and the only already-placed lights it links
    to are its left and top cells.
    """
    sys.setrecursionlimit(100000)
    # ids aren't contiguous, so size the grid from the number of lights
    n = round(len(adj) ** 0.5)
    assert n * n == len(adj)
    mat = [[0] * n for _ in range(n)]
    used = set()

    def expected_degree(r, c):
        return sum(0 <= r + dr < n and 0 <= c + dc < n for dr, dc in STEPS)

    def candidates(r, c):
        if r == 0 and c == 0:
            return [k for k in adj if len(adj[k]) == 2]  # top-left must be a corner
        cand = None
        if c > 0:
            cand = set(adj[mat[r][c - 1]])
        if r > 0:
            up = adj[mat[r - 1][c]]
            cand = set(up) if cand is None else cand & up
        return cand - used

    def fits(light, r, c):
        if len(adj[light]) != expected_degree(r, c):
            return False
        placed = {mat[r][c - 1]} if c > 0 else set()
        if r > 0:
            placed.add(mat[r - 1][c])
        return (adj[light] & used) == placed

    def solve(pos):
        if pos == n * n:
            return True
        r, c = divmod(pos, n)
        for light in candidates(r, c):
            if not fits(light, r, c):
                continue
            mat[r][c] = light
            used.add(light)
            if solve(pos + 1):
                return True
            used.discard(light)
            mat[r][c] = 0
        return False

    assert solve(0)
    return mat
