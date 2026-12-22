"""Advent of Code 2026 - Day 04 - Part Two"""

from shared import minimum_instructions_opt


def solve_part2(input_file):
    """Shortest period of all the barcodes joined together."""
    with open(input_file) as f:
        barcode = "".join(f.read().splitlines())
    return minimum_instructions_opt(barcode)


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
