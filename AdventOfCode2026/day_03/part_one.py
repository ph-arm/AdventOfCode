"""Advent of Code 2026 - Day 03 - Part One"""

import numpy as np


def solve_part1(input_file):
    """Count axis-aligned squares whose four corners are all trees."""
    with open(input_file) as f:
        lines = f.read().split()
    grid = np.array([[ch == "#" for ch in line] for line in lines], dtype=np.int64)
    rows, cols = grid.shape

    # H[r, c] = 1 when (r, c) and (r, c + d) are both trees: a horizontal edge of
    # length d. A square of side d is two such edges d rows apart.
    total = 0
    for d in range(1, min(rows, cols)):
        h = grid[:, :-d] & grid[:, d:]
        total += np.count_nonzero(h[:-d, :] & h[d:, :])
    return int(total)


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
