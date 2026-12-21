"""Advent of Code 2026 - Day 09 - Shared trace shapes and print time"""

# OPEN: the sides each trace connects to (U=up, D=down, L=left, R=right).
OPEN = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
# STEP: for each side, the (row, column) move to reach the neighbour, and the side of
# the neighbour that faces back at us. Example: going 'U' moves to row-1, and that
# neighbour must open 'D' for the two tiles to be connected.
STEP = {"U": (-1, 0, "D"), "D": (1, 0, "U"), "L": (0, -1, "R"), "R": (0, 1, "L")}
# base print time of each trace, in microseconds
P_T = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def print_time(mat):
    """Sum of base time * position factor (1 + row + 1000 * column) of every trace."""
    total = 0
    for i in range(len(mat)):
        for j in range(len(mat[i])):
            if mat[i][j] not in ".#":
                total += P_T[mat[i][j]] * (1 + i + 1000 * j)
    return total
