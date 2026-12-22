"""Advent of Code 2026 - Day 10 - Part One"""

from collections import deque


def distances(grid, start):
    """BFS from `start`: number of moves to every reachable path/shelter tile."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        i, j = queue.popleft()
        for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ni, nj = i + di, j + dj
            if grid[ni][nj] != "#" and (ni, nj) not in dist:
                dist[(ni, nj)] = dist[(i, j)] + 1
                queue.append((ni, nj))
    return dist


def min_instructions(region):
    grid = region.split("\n")
    robots = [
        (i, j) for i, row in enumerate(grid) for j, c in enumerate(row) if c == "@"
    ]
    shelters = [
        (i, j) for i, row in enumerate(grid) for j, c in enumerate(row) if c == "S"
    ]

    # cost[r][s] = shortest path from robot r to shelter s
    inf = float("inf")
    cost = []
    for r in robots:
        d = distances(grid, r)
        cost.append([d.get(s, inf) for s in shelters])

    # Robots blocking each other doesn't change the total: when one robot's path runs
    # into another robot, the two can swap roles there and the move count is the same.
    # So the answer is the cheapest assignment of robots to distinct shelters.
    # best[mask] = min cost to send the first popcount(mask) robots to the shelters in mask
    best = {0: 0}
    for r in range(len(robots)):
        nxt = {}
        for mask, total in best.items():
            for s in range(len(shelters)):
                if not mask & (1 << s):
                    m = mask | (1 << s)
                    if total + cost[r][s] < nxt.get(m, inf):
                        nxt[m] = total + cost[r][s]
        best = nxt
    return min(best.values())


def solve_part1(input_file):
    """Product over all regions of the fewest instructions."""
    with open(input_file) as f:
        regions = f.read().strip("\n").split("\n\n")
    product = 1
    for region in regions:
        product *= min_instructions(region)
    return product


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
