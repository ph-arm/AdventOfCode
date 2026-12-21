"""Advent of Code 2026 - Day 09 - Part One"""

from shared import print_time


def deduce(mat):
    """Fill every damaged trace '.' whose shape is certain, until nothing changes.

    A side is blocked by the board edge, '#', or a trace that doesn't connect to
    this tile; a side is open when a neighbouring trace points into this tile. A
    shape is certain when exactly 2 sides are blocked, or 2 sides are open.
    """
    changed = True
    while changed:
        changed = False
        for i in range(len(mat)):
            for j in range(len(mat[i])):
                if mat[i][j] != ".":
                    continue
                up_blocked = i == 0 or mat[i - 1][j] in ["#", "-", "J", "L"]
                down_blocked = i == len(mat) - 1 or mat[i + 1][j] in [
                    "#",
                    "7",
                    "F",
                    "-",
                ]
                left_blocked = j == 0 or mat[i][j - 1] in ["#", "7", "J", "|"]
                right_blocked = j == len(mat[i]) - 1 or mat[i][j + 1] in [
                    "#",
                    "L",
                    "F",
                    "|",
                ]
                # a neighbour trace pointing at this tile forces that side open
                left_open = j > 0 and mat[i][j - 1] in ["-", "L", "F"]
                right_open = j < len(mat[i]) - 1 and mat[i][j + 1] in ["-", "7", "J"]
                up_open = i > 0 and mat[i - 1][j] in ["|", "7", "F"]
                down_open = i < len(mat) - 1 and mat[i + 1][j] in ["|", "L", "J"]
                if sum([up_open, down_open, left_open, right_open]) == 2:
                    # two traces already connect here: the other two sides are closed
                    up_blocked, down_blocked = not up_open, not down_open
                    left_blocked, right_blocked = not left_open, not right_open
                if sum([up_blocked, down_blocked, left_blocked, right_blocked]) != 2:
                    continue
                changed = True
                if left_blocked and right_blocked:
                    mat[i][j] = "|"
                if up_blocked and down_blocked:
                    mat[i][j] = "-"
                if left_blocked and down_blocked:
                    mat[i][j] = "L"
                if right_blocked and down_blocked:
                    mat[i][j] = "J"
                if left_blocked and up_blocked:
                    mat[i][j] = "F"
                if right_blocked and up_blocked:
                    mat[i][j] = "7"
    return mat


def solve_part1(input_file):
    """Print time of all the traces that can be deduced."""
    with open(input_file) as f:
        mat = [list(line) for line in f.read().split("\n")]
    return print_time(deduce(mat))


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
