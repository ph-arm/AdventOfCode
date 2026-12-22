"""Advent of Code 2026 - Day 01 - Part One"""

from collections import Counter


def solve_part1(input_file):
    """Product of the three most common IDs."""
    with open(input_file) as f:
        ids = f.read().strip().split("\n")
    (m1, _), (m2, _), (m3, _) = Counter(ids).most_common(3)
    return int(m1) * int(m2) * int(m3)


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
