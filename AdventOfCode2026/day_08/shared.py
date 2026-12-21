"""Advent of Code 2026 - Day 08 - Shared input parsing"""


def parse(input_file):
    """(seed, password start (1-based), password length) from the input."""
    with open(input_file) as f:
        lines = f.read().split("\n")
    seed = lines[0].split(" ")[-1]
    p_start = int(lines[1].split(" ")[-1])
    p_len = int(lines[2].split(" ")[-1])
    return seed, p_start, p_len
