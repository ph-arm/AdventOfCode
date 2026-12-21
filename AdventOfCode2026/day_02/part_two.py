"""Advent of Code 2026 - Day 02 - Part Two"""

from collections import Counter

# visiting order: red, violet, blue, green, yellow, orange
COLORS = {"r": 1, "v": 6, "b": 5, "g": 4, "y": 3, "o": 2}


def solve_part2(input_file):
    """Visit the colours grouped together: one full turn per extra occurrence."""
    with open(input_file) as f:
        sequence = f.read().strip()
    counts = Counter(sequence)
    pos = "r"
    steps = 0
    for letter in COLORS:
        if letter in counts:
            distance = COLORS[letter] - COLORS[pos]
            steps += distance if distance > 0 else distance + 6
            steps += 6 * (counts[letter] - 1)
            pos = letter
    return steps


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
