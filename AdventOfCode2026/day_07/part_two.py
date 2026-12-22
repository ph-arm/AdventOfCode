"""Advent of Code 2026 - Day 07 - Part Two"""

from collections import defaultdict
from fractions import Fraction


def parse(input_file):
    """name -> list of ALL its instructions (a name can be defined several times)."""
    with open(input_file) as f:
        lines = f.read().split("\n")
    links = defaultdict(list)
    for line in lines:
        if not line.strip():
            continue
        words = line.split(" ")
        point = words[0].strip()
        if "is at" in line:
            x, y = words[-1].strip().split(",")
            links[point].append(("at", int(x), int(y)))
        elif "is between" in line:
            links[point].append(("between", words[-1], words[-3]))
        elif "from" in line:
            x, y = words[-3].split(",")
            links[point].append(("from", int(x), int(y), words[-1]))
        else:
            raise ValueError(f"Unknown format: {line}")
    return links


def equation(p, c, axis):
    """One instruction as a linear equation on one axis: sum(coef * var) + const = 0.

    at:      P = c
    from:    P - B = d
    between: 2P - A - B = 0
    The key 1 holds the constant term.
    """
    if c[0] == "at":
        e = {p: Fraction(1), 1: -Fraction(c[1 + axis])}
    elif c[0] == "from":
        e = {p: Fraction(1), c[3]: Fraction(-1), 1: -Fraction(c[1 + axis])}
    else:
        e = {p: Fraction(2), c[1]: Fraction(-1), c[2]: Fraction(-1)}
    return {k: v for k, v in e.items() if v}


def eliminate(e, var, row):
    """Substitute var (defined by row) into equation e."""
    f = e.pop(var)
    for k, v in row.items():
        e[k] = e.get(k, 0) - f * v
        if e[k] == 0:
            del e[k]


def solve_axis(instructions, axis):
    """Exact Gaussian elimination; returns the names whose value is fully determined."""
    pivots = {}  # var -> row, meaning var + sum(row[k] * k) = 0
    for p, c in instructions:
        e = equation(p, c, axis)
        for var in [k for k in e if k in pivots]:
            eliminate(e, var, pivots[var])
        free = [k for k in e if k != 1]
        if not free:
            continue  # redundant (or contradicting) instruction
        var = free[0]
        f = e.pop(var)
        row = {k: v / f for k, v in e.items()}
        for other in pivots.values():
            if var in other:
                eliminate(other, var, row)
        pivots[var] = row
    return {var: -row.get(1, 0) for var, row in pivots.items() if set(row) <= {1}}


def as_number(v):
    return int(v) if v.denominator == 1 else float(v)


def solve_positions(input_file):
    """Every point whose position follows from the instructions: name -> (x, y).

    Each instruction is a linear equation per axis, so solving them all together
    also uses instructions backwards (B = P - d, B = 2P - A), which places many
    more points than resolving recursively from the target.
    """
    links = parse(input_file)
    instructions = [(p, c) for p, defs in links.items() for c in defs]
    xs, ys = solve_axis(instructions, 0), solve_axis(instructions, 1)
    return {
        name: (as_number(xs[name]), as_number(ys[name]))
        for name in xs.keys() & ys.keys()
    }


def solve_part2(input_file):
    """Coordinates of the point named X."""
    x, y = solve_positions(input_file)["X"]
    return f"{x},{y}"


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
