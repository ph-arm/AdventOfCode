"""Advent of Code 2026 - Day 03 - Part Two"""

import numpy as np


def solve_part2(input_file):
    """Count tilted squares (any rotation on the grid) whose corners are all trees."""
    with open(input_file) as f:
        lines = f.read().split()
    grid = np.array([[ch == "#" for ch in line] for line in lines], dtype=np.int64)
    rows, cols = grid.shape

    total = 0
    for a in range(min(rows, cols) - 1):
        for b in range(1, min(rows, cols) - a):
            size = a + b
            h, w = rows - size, cols - size
            # corners relative to the bounding box: top, right, bottom, left
            corners = (
                grid[:h, a : a + w]
                & grid[a : a + h, size : size + w]
                & grid[size : size + h, b : b + w]
                & grid[b : b + h, :w]
            )
            total += np.count_nonzero(corners)
    return int(total)


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
