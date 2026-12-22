"""Advent of Code 2026 - Day 11 - Part One"""

from shared import parse

START = 2026


def solve_part1(input_file):
    """Final value of acc, starting from START."""
    acc = START
    for add, sub_from, op, limit in parse(input_file):
        # the condition is checked on acc BEFORE this line changes it
        if op == "<" and not acc < limit:
            continue
        if op == ">" and not acc > limit:
            continue
        acc = acc + add if add is not None else sub_from - acc
    return acc


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
