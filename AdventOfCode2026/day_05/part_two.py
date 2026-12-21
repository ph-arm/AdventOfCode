"""Advent of Code 2026 - Day 05 - Part Two"""

from shared import apply, parse, starting_values


def solve_part2(input_file):
    """Sum of every value below 10000 reachable with any number of operations."""
    ops = parse(input_file)
    res = starting_values(ops)
    cur = set()
    while True:
        for value in res:
            for op in ops:
                val = apply(value, op)
                if val < 10000:
                    cur.add(val)
        if cur.issubset(res):
            break
        res = cur | res
    return sum(res)


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
