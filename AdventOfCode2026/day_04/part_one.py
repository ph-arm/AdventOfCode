"""Advent of Code 2026 - Day 04 - Part One"""

from shared import minimum_instructions


def solve_part1(input_file):
    """Sum of the shortest periods of every barcode."""
    with open(input_file) as f:
        lines = f.read().split()
    return sum(minimum_instructions(line) for line in lines)


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
