"""Advent of Code 2026 - Day 06 - Part Two"""

from shared import build_grid, parse

ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
TARGET = 2026


def solve_part2(input_file):
    """Real-world position of light TARGET, given the positions of three anchors."""
    mat = build_grid(parse(input_file))
    n = len(mat)
    pos = {mat[r][c]: (r, c) for r in range(n) for c in range(n)}

    # Place the grid in the plane as z = origin + w * (r + i*s*c):
    # w (complex) encodes rotation + spacing, s = +-1 encodes the flip.
    def place(s):
        q = {k: complex(pos[k][0], s * pos[k][1]) for k in ANCHORS}
        z = {k: complex(*ANCHORS[k]) for k in ANCHORS}
        w = (z[2] - z[1]) / (q[2] - q[1])
        origin = z[1] - w * q[1]
        if abs(origin + w * q[3] - z[3]) > 1e-9:
            return None
        return lambda r, c: origin + w * complex(r, s * c)

    for s in (1, -1):
        f = place(s)
        if f:
            p = f(*pos[TARGET])
            return f"{p.real:g},{p.imag:g}"
    return None


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
