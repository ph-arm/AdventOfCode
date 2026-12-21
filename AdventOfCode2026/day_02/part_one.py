"""Advent of Code 2026 - Day 02 - Part One"""

# red (r), orange (o), yellow (y), green (g), blue (b), violet (v)
COLORS = {"r": 1, "o": 2, "y": 3, "g": 4, "b": 5, "v": 6}


def solve_part1(input_file):
    """Steps around the colour wheel, always turning forward, to visit each colour in order."""
    with open(input_file) as f:
        sequence = f.read().strip()
    pos = "r"
    steps = 0
    for c in sequence:
        distance = COLORS[c] - COLORS[pos]
        steps += distance if distance > 0 else distance + 6
        pos = c
    return steps


def main():
    return solve_part1("input.txt")


if __name__ == "__main__":
    print(main())
