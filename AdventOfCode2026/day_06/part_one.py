"""Advent of Code 2026 - Day 06 - Part One"""

from shared import build_grid, parse


def solve_part1(input_file):
    """The light in the centre of the rebuilt grid."""
    mat = build_grid(parse(input_file))
    n = len(mat)
    return mat[n // 2][n // 2]


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
