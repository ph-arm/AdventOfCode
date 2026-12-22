"""Advent of Code 2026 - Day 08 - Part One"""

from shared import parse


def solve_part1(input_file):
    """Build the sequence until it covers the password, then slice it out.

    Step c appends reverse(sequence[c-1:2c-1]) to the sequence.
    """
    seed, p_start, p_len = parse(input_file)
    c = 1
    sequence = seed
    while len(sequence) < p_len + p_start:
        sequence += sequence[c - 1 : 2 * c - 1][::-1]
        c += 1
    return sequence[p_start - 1 : p_start + p_len - 1]


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
