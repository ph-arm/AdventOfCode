"""Advent of Code 2026 - Day 07 - Part One"""

import sys


def parse(input_file):
    """name -> its (last) instruction: ('at', x, y), ('between', a, b), ('from', dx, dy, b)."""
    with open(input_file) as f:
        lines = f.read().strip("\n").split("\n")
    links = {}
    for line in lines:
        words = line.split(" ")
        point = words[0].strip()
        if "is at" in line:
            x, y = words[-1].strip().split(",")
            links[point] = ("at", int(x), int(y))
        elif "is between" in line:
            links[point] = ("between", words[-1], words[-3])
        elif "from" in line:
            x, y = words[-3].split(",")
            links[point] = ("from", int(x), int(y), words[-1])
        else:
            raise ValueError(f"Unknown format: {line}")
    return links


def solve_part1(input_file):
    """Coordinates of SHOVEL, resolved recursively from the instructions."""
    sys.setrecursionlimit(100000)
    links = parse(input_file)

    def find(point):
        if point not in links:
            raise ValueError(f"Point not found: {point}")
        c = links[point]
        if c[0] == "at":
            return c[1], c[2]
        if c[0] == "from":
            x, y = find(c[3])
            return x + c[1], y + c[2]
        x1, y1 = find(c[1])
        x2, y2 = find(c[2])
        return (x1 + x2) // 2, (y1 + y2) // 2

    x, y = find("SHOVEL")
    return f"{x},{y}"


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
