"""
Advent of Code 2026 - Day 12 - Part One

Shortest path through a recursively expanded workshop.

The final map is far too big to build: 19^9 rooms of 19x19 tiles on each side.

Key facts
---------
- Every mundane room has exactly one door on each side, in the middle (index 9).
  So in the mundane map, a room is entered and left only through those 4 doors, and
  it can be described by a 4x4 table: the fewest steps between each pair of its doors.
- A room expanded k times is an n x n grid of rooms expanded k-1 times. Its middle
  doors are the middle doors of its middle sub-rooms on each side.

Recursive tables
----------------
table[0][R] = 4x4 door-to-door distances inside the mundane room R (BFS on its tiles)
table[k][R] = 4x4 distances between the middle doors of room R expanded k times:
              Dijkstra on R's template grid, where every cell is a block described by
              table[k-1][its name], and facing doors of neighbouring cells are 1 step
              apart.

A big block also has doors along its sides that are not in the middle, so describing
it by its 4 middle doors only is a simplification. It matches a full BFS on the example
after 0, 1 and 2 expansions and gives the expected 19472200 after 8, and it matches a
full BFS on this input with 0 expansions.

Answer
------
The workshop is room T's template with every cell expanded 8 times. Dijkstra on that
grid from every left door in the leftmost column to any right door in the rightmost
column.
"""

import heapq
import re

INF = float("inf")
EXPANSIONS = 8

TOP, BOTTOM, LEFT, RIGHT = range(4)
# stepping out through a door: (row change, column change, door we arrive at)
CROSS = {
    TOP: (-1, 0, BOTTOM),
    BOTTOM: (1, 0, TOP),
    LEFT: (0, -1, RIGHT),
    RIGHT: (0, 1, LEFT),
}


def parse(input_file):
    """name -> (recursive template, mundane diagram)."""
    with open(input_file) as f:
        txt = f.read()
    rooms = {}
    for name, rec, mun in re.findall(
        r'Room "(.)":\n\n(.*?)\n\n(.*?)(?:\n\n|\n?$)', txt, re.S
    ):
        rooms[name] = (rec.split("\n"), mun.split("\n"))
    return rooms


def middle_doors(n):
    """(row, col) of the top, bottom, left, right middle doors of an n x n square."""
    c = n // 2
    return [(0, c), (n - 1, c), (c, 0), (c, n - 1)]


def mundane_table(diagram):
    """4x4 fewest steps between the doors of a mundane room (BFS on its tiles)."""
    n = len(diagram)
    doors = middle_doors(n)
    table = []
    for start in doors:
        dist = {start: 0}
        queue = [start]
        for i, j in queue:
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if (
                    0 <= a < n
                    and 0 <= b < n
                    and diagram[a][b] == "."
                    and (a, b) not in dist
                ):
                    dist[(a, b)] = dist[(i, j)] + 1
                    queue.append((a, b))
        table.append([dist.get(d, INF) for d in doors])
    return table


def dijkstra(template, tables, sources):
    """Fewest steps to every (row, col, door) of a grid of blocks.

    template  grid of room names, each cell a block described by tables[name]
    sources   {(row, col, door): starting distance}
    """
    n = len(template)
    dist = dict(sources)
    heap = [(d, node) for node, d in sources.items()]
    heapq.heapify(heap)
    while heap:
        d, (i, j, door) = heapq.heappop(heap)
        if d > dist[(i, j, door)]:
            continue
        steps = []
        # walk inside the block to one of its other doors
        table = tables[template[i][j]]
        for other in range(4):
            if other != door and table[door][other] < INF:
                steps.append(((i, j, other), d + table[door][other]))
        # step through this door into the facing door of the neighbouring block
        di, dj, facing = CROSS[door]
        if 0 <= i + di < n and 0 <= j + dj < n:
            steps.append(((i + di, j + dj, facing), d + 1))
        for node, nd in steps:
            if nd < dist.get(node, INF):
                dist[node] = nd
                heapq.heappush(heap, (nd, node))
    return dist


def solve_part1(input_file):
    rooms = parse(input_file)
    # table for every room at expansion level 0, then build level k from level k-1
    tables = {name: mundane_table(mun) for name, (rec, mun) in rooms.items()}
    for _ in range(EXPANSIONS):
        new = {}
        for name, (rec, mun) in rooms.items():
            n = len(rec)
            c = n // 2
            # the block's middle doors are the middle doors of its middle edge cells
            doors = [(0, c, TOP), (n - 1, c, BOTTOM), (c, 0, LEFT), (c, n - 1, RIGHT)]
            new[name] = []
            for start in doors:
                dist = dijkstra(rec, tables, {start: 0})
                new[name].append([dist.get(d, INF) for d in doors])
        tables = new

    # the workshop: room T's template, every cell expanded EXPANSIONS times
    template = rooms["T"][0]
    n = len(template)
    dist = dijkstra(template, tables, {(i, 0, LEFT): 0 for i in range(n)})
    return min(dist.get((i, n - 1, RIGHT), INF) for i in range(n))


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
