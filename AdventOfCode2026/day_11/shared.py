"""Advent of Code 2026 - Day 11 - Shared instruction parsing"""

import re

# every line is one of:
#   acc = acc + N           [if acc < M | if acc > M]
#   acc = N - acc           [if acc < M | if acc > M]
PATTERN = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def parse(input_file):
    """(add, sub_from, op, limit) per line; unused fields are None."""
    with open(input_file) as f:
        lines = f.read().strip("\n").split("\n")
    instructions = []
    for line in lines:
        add, sub_from, op, limit = PATTERN.match(line).groups()
        instructions.append(
            (
                int(add) if add is not None else None,
                int(sub_from) if sub_from is not None else None,
                op,
                int(limit) if limit is not None else None,
            )
        )
    return instructions
