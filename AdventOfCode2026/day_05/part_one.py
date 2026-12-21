"""Advent of Code 2026 - Day 05 - Part One"""

from shared import apply, parse, starting_values


def solve_part1(input_file):
    """Sum of every value reachable in at most two rounds of operations."""
    ops = parse(input_file)
    res = starting_values(ops)
    for _ in range(2):
        cur = {apply(value, op) for value in res for op in ops}
        res = cur | res
    return sum(res)


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
