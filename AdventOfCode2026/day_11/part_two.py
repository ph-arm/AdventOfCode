"""Advent of Code 2026 - Day 11 - Part Two

How many starting values of acc end at TARGET?

Trying values one by one is impossible, and so is listing them: many lines are
"folds" like  acc = 3555 - acc if acc < 1778,  which reflect every value below
1777.5 onto the matching value above it. Two different values then become equal,
so the number of starting values leading to TARGET nearly doubles at every fold
(about 1.5e14 in the end).

Instead we follow RANGES of acc values forwards and only COUNT how many starting
values are in each range:
  ranges[(lo, hi)] = number of starting values whose acc is now somewhere in lo..hi
    (each of those starting values lands on a different value of the range)
- at the start every integer is possible: one range (-inf, inf), count 1
- a line without a condition moves every range: lo..hi -> lo+N..hi+N, or N-hi..N-lo
- a line with a condition cuts each range at the threshold; the part where the
  condition holds is moved, the other part stays
- a fold sends both halves onto the SAME range, so their counts are simply added:
  the number of ranges stays small (at most 135 here) even though the counts explode
At the end, every range containing TARGET holds exactly its count of starting
values that land on TARGET.
"""

from collections import defaultdict
from math import inf

from shared import parse

TARGET = 2026


def apply(lo, hi, add, sub_from):
    """Range lo..hi after acc = acc + add, or after acc = sub_from - acc."""
    if add is not None:
        return lo + add, hi + add
    # N - acc reverses the order: the smallest acc becomes the largest
    return sub_from - hi, sub_from - lo


def solve_part2(input_file):
    ranges = {(-inf, inf): 1}
    for add, sub_from, op, m in parse(input_file):
        new = defaultdict(int)
        for (lo, hi), count in ranges.items():
            if op is None:
                new[apply(lo, hi, add, sub_from)] += count
                continue
            # values are integers: acc < m means acc <= m - 1, acc > m means acc >= m + 1
            if op == "<":
                true, false = (lo, min(hi, m - 1)), (max(lo, m), hi)
            else:
                true, false = (max(lo, m + 1), hi), (lo, min(hi, m))
            if true[0] <= true[1]:
                new[apply(*true, add, sub_from)] += count  # condition holds: line runs
            if false[0] <= false[1]:
                new[false] += count  # condition false: unchanged
        ranges = new
    return sum(count for (lo, hi), count in ranges.items() if lo <= TARGET <= hi)


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    print(main())
