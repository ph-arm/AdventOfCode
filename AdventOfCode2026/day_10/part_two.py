"""
Advent of Code 2026 - Day 10 - Part Two

All robots receive the SAME instruction.

The rules
=========
- One instruction (U, D, L or R) moves EVERY robot one step in that direction.
- A robot facing a crystal '#' does not move; the others still do.
- Robots keep moving after reaching their shelter, so a robot can arrive and leave.
- Goal: the fewest instructions until every robot stands on its shelter AT THE SAME TIME.

In the input every robot is walled into its own area with exactly one shelter, so two
robots never meet. The only thing that matters is where every robot is.

Step 1: the state is "where every robot is"
===========================================
A state is the tuple of all robot positions, e.g. (tile 12, tile 40, tile 77).
One instruction turns a state into a new state. So the question is just
"what is the shortest path from the start state to a state where all robots are on
their shelter?"

A plain BFS over states answers that, and it works for small regions. But with 12
robots in 17-tile areas there are up to 17^12 (about 600 000 000 000 000) states. It
never finishes. We need to avoid visiting most of them.

Step 2: A* search
=================
A* is a BFS that looks ahead. For every state it needs a LOWER BOUND, a number that
is guaranteed to be <= the real number of instructions still needed from that state.
It always continues with the state with the smallest

    instructions used so far + lower bound

so it heads for the goal instead of spreading out in all directions. If the lower
bound never overestimates, the first time A* reaches the goal it is the shortest way.
The better (higher) the lower bound, the fewer states A* has to look at.

Step 3: a good lower bound, using pairs of robots
=================================================
Simple idea: "the robot furthest from its shelter". That is a valid lower bound, but
weak: it ignores that the robots must be on their shelters at the same time. A robot
that arrives early has to keep moving and come back, which costs extra.

Better idea: look at two robots at a time. Put only robots A and B on the board and
compute exactly how many instructions they need to stand on their shelters together.
Call it pair(A, B). The full group must satisfy A and B together too, plus all the
others, so it can never be faster:

    real answer >= pair(A, B)       for every pair A, B
    lower bound  = max of pair(A, B) over all pairs

With 12 robots that is 66 pairs. Each pair only has 17 x 17 = 289 combinations of
positions, so we can precompute pair(A, B) for ALL their position combinations once,
and then every lookup during the search is instant. That is the pair table.

Step 4: building a pair table with a backward BFS
=================================================
We want pair(A at a, B at b) for every (a, b). Instead of a BFS from every (a, b),
we do one BFS backwards from the goal:

- level 0: (shelter of A, shelter of B), the goal itself
- level 1: every (x, y) that reaches a level-0 position with ONE instruction
- level 2: every (x, y) that reaches a level-1 position with one instruction, ...

"(x, y) reaches (a, b) with instruction d" means: moving d from x lands on a AND
moving d from y lands on b. It must be the same d for both robots, because they
always get the same instruction. To go backwards we precompute, for every tile and
direction, which tiles lead to it (the `back` table).

Speed-up: we stop the backward BFS as soon as it reaches the pair's START position,
at some level D. Positions not reached yet are on level D or higher, so for them
D is still a correct lower bound. For the 2-robot region (1151 tiles each) this
saves a quarter of the work.

Step 5: putting it together
===========================
For each region: read the map, build one pair table per pair of robots, then run A*
with lower bound = max over pairs. Multiply the answers of all regions.
"""

import heapq
from collections import deque
from itertools import combinations

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right


# ---------------------------------------------------------------------------
# Reading the map
# ---------------------------------------------------------------------------


class Board:
    """One region, with every non-crystal tile numbered 0, 1, 2, ...

    robots      tile number of each robot
    shelter[k]  True if tile k is a shelter
    move[k][d]  tile reached from tile k with direction d (k itself if blocked)
    back[d][k]  tiles that reach tile k with direction d, i.e. moves run backwards
                (k itself is in there when k is blocked in direction d)
    """

    def __init__(self, region):
        grid = region.split("\n")
        tiles = [
            (i, j) for i, row in enumerate(grid) for j, c in enumerate(row) if c != "#"
        ]
        number = {t: k for k, t in enumerate(tiles)}

        self.robots = tuple(number[t] for t in tiles if grid[t[0]][t[1]] == "@")
        self.shelter = [grid[i][j] == "S" for i, j in tiles]
        self.move = []
        self.back = [[[] for _ in tiles] for _ in DIRECTIONS]
        for k, (i, j) in enumerate(tiles):
            row = []
            for d, (di, dj) in enumerate(DIRECTIONS):
                # regions are fully walled with '#', so we never step off the grid
                m = k if grid[i + di][j + dj] == "#" else number[(i + di, j + dj)]
                row.append(m)
                self.back[d][m].append(k)
            self.move.append(row)

    def area(self, start):
        """All tiles a robot can reach from `start`: its walled area."""
        seen = {start}
        queue = deque([start])
        while queue:
            for m in self.move[queue.popleft()]:
                if m not in seen:
                    seen.add(m)
                    queue.append(m)
        return seen


# ---------------------------------------------------------------------------
# Pair tables (steps 3 and 4)
# ---------------------------------------------------------------------------


class RobotArea:
    """One robot's own area, with its tiles renumbered 0..size-1.

    The renumbering lets a pair position (a, b) be stored as the single number
    a * size_of_b + b in a flat list, which is much faster than a dict of tuples.
    """

    def __init__(self, board, robot_tile):
        tiles = sorted(board.area(robot_tile))
        self.local = {k: n for n, k in enumerate(tiles)}  # board tile -> local number
        self.size = len(tiles)
        self.start = self.local[robot_tile]
        self.shelter = self.local[next(k for k in tiles if board.shelter[k])]
        # back[d][n]: local tiles that reach local tile n with direction d
        self.back = [
            [[self.local[x] for x in board.back[d][k]] for k in tiles] for d in range(4)
        ]


class PairTable:
    """Fewest instructions for robots A and B to stand on their shelters together,
    for every combination of positions (step 4: backward BFS from the goal)."""

    def __init__(self, area_a, area_b):
        self.a, self.b = area_a, area_b
        nb = area_b.size
        self.dist = [-1] * (area_a.size * nb)  # -1 = not reached by the BFS
        start = area_a.start * nb + area_b.start

        level = [area_a.shelter * nb + area_b.shelter]  # level 0: the goal
        self.dist[level[0]] = 0
        depth = 0
        while level and self.dist[start] < 0:
            depth += 1
            nxt = []
            for k in level:
                # a pair position is stored as one number k = a * nb + b (like a cell
                # number in a grid with nb columns); divmod gives back A's tile a = k // nb
                # and B's tile b = k % nb
                a, b = divmod(k, nb)
                for d in range(4):
                    # (x, y) reaches (a, b) when x reaches a and y reaches b
                    # with the SAME direction d
                    for x in area_a.back[d][a]:
                        for y in area_b.back[d][b]:
                            if self.dist[x * nb + y] < 0:
                                self.dist[x * nb + y] = depth
                                nxt.append(x * nb + y)
            level = nxt

        self.reachable = self.dist[start] >= 0
        # Positions not reached yet need at least `limit` instructions (we stopped at
        # that level). If the BFS ran out of positions instead, they can never make it.
        self.limit = self.dist[start]
        self.complete = not level

    def lookup(self, tile_a, tile_b):
        """Exact or lower-bound distance for A on tile_a and B on tile_b.
        None means this pair can never get home from there."""
        h = self.dist[self.a.local[tile_a] * self.b.size + self.b.local[tile_b]]
        if h >= 0:
            return h
        return None if self.complete else self.limit


def lower_bound(tables, state):
    """Step 3: the largest pair distance. No solution from `state` can be shorter.
    None means some pair can never get home: the state is a dead end."""
    best = 0
    for (r1, r2), table in tables.items():
        h = table.lookup(state[r1], state[r2])
        if h is None:
            return None
        best = max(best, h)
    return best


# ---------------------------------------------------------------------------
# A* search (step 2)
# ---------------------------------------------------------------------------


def a_star(board, tables):
    """Shortest instruction count from the start state to "everyone on a shelter"."""

    def bound(state):
        if not tables:
            # a single robot has no pairs: 0 on the shelter, otherwise at least 1
            return 0 if board.shelter[state[0]] else 1
        return lower_bound(tables, state)

    start = board.robots
    # heap entries: (instructions so far + lower bound, instructions so far, state)
    heap = [(bound(start), 0, start)]
    best_moves = {start: 0}  # fewest instructions found so far to reach each state
    while heap:
        _, moves, state = heapq.heappop(heap)
        if all(board.shelter[p] for p in state):
            # the lower bound never overestimates, so nothing left in the heap can
            # still be shorter: this is the minimum
            return moves
        if moves > best_moves[state]:
            continue  # stale entry: this state was reached faster in the meantime
        for d in range(4):
            # one instruction: every robot steps in direction d (or stays if blocked)
            new = tuple(board.move[p][d] for p in state)
            if moves + 1 >= best_moves.get(new, float("inf")):
                continue  # already reached with as few instructions
            h = bound(new)
            if h is None:
                continue  # some pair can never get home from here
            best_moves[new] = moves + 1
            heapq.heappush(heap, (moves + 1 + h, moves + 1, new))
    return None  # the robots can never all be on their shelters together


# ---------------------------------------------------------------------------
# Putting it together (step 5)
# ---------------------------------------------------------------------------


def min_instructions(region):
    board = Board(region)
    areas = [RobotArea(board, r) for r in board.robots]
    tables = {}
    for r1, r2 in combinations(range(len(areas)), 2):
        table = PairTable(areas[r1], areas[r2])
        if not table.reachable:
            return None  # these two can never be on their shelters together
        tables[(r1, r2)] = table
    return a_star(board, tables)


def solve_part2(input_file):
    """Product over all regions of the fewest shared instructions."""
    with open(input_file) as f:
        regions = f.read().strip("\n").split("\n\n")
    product = 1
    for region in regions:
        product *= min_instructions(region)
    return product


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
