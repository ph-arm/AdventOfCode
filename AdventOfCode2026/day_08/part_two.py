"""Advent of Code 2026 - Day 08 - Part Two"""

from time import perf_counter

from shared import parse

# the password now starts 10^14 characters further
OFFSET = 100000000000000

# step c appends block c = reverse(sequence[c-1:2*c-1]), c chars starting at
# cc = len(seed) + c*(c-1)/2, so position cc+o is a copy of sequence[2*c-2-o]


def naive(seed, p_start, p_len):
    """Build only the part of the sequence the password's block copies from."""
    # block k is sequence[k-1:2k-1] reversed, so we need the first ~2*p_target chars
    p_target = (p_start * 2) ** 0.5
    c = 1
    cc = len(seed)
    sequence = seed
    while cc < 2 * int(p_target) + 2:
        sequence += sequence[c - 1 : 2 * c - 1][::-1]
        cc += c
        c += 1

    # jump close to p_start with cc = len(seed) + c*(c-1)/2 (lands at most 2 blocks
    # short), then the same loop finishes the last steps
    jump = int((2 * max(p_start - len(seed), 0)) ** 0.5)
    if jump > c:
        c = jump
        cc = len(seed) + c * (c - 1) // 2
    while cc < p_start:
        cc += c
        c += 1

    # cc is now the start of block c, so p_start-1 (0-based) lies in block k = c-1
    k = c - 1
    o = p_start - 1 - (cc - k)
    return sequence[k - 1 : 2 * k - 1][::-1][o : o + p_len]


def optimized(seed, p_start, p_len):
    """Never build the sequence: follow each character's copies back to the seed.

    Step k appends block k = reverse(sequence[k-1:2k-1]), which is exactly k chars.
    Blocks 1..k-1 hold 1+2+...+(k-1) = k(k-1)/2 chars, so block k starts at
        block_start = seed_len + k(k-1)/2
    """
    seed_len = len(seed)

    def find_block(index):
        # Which block holds index? Solve seed_len + k(k-1)/2 <= index for the largest k:
        #   k^2 - k - 2(index-seed_len) <= 0  ->  k <= (1 + sqrt(1 + 8(index-seed_len))) / 2
        block = int((1 + (1 + 8 * (index - seed_len)) ** 0.5) / 2)
        block_start = seed_len + block * (block - 1) // 2
        return block, block_start

    def char_at(index):
        while index >= seed_len:
            block, block_start = find_block(index)
            offset = index - block_start
            # The block is sequence[block-1:2*block-1] reversed, so offset reads from
            # the far end: (block-1) + (block-1-offset) = 2*block-2-offset.
            # That source index is about sqrt(2*index), so a few jumps reach the seed.
            index = 2 * block - 2 - offset
        return seed[index]

    # p_start is 1-based, Python indexes are 0-based
    first = p_start - 1
    return "".join(char_at(index) for index in range(first, first + p_len))


def solve_part2(input_file):
    seed, p_start, p_len = parse(input_file)
    return optimized(seed, p_start + OFFSET, p_len)


def main():
    return solve_part2("input.txt")


if __name__ == "__main__":
    seed, p_start, p_len = parse("input.txt")
    timings = {}
    for solve in (optimized, naive):
        t0 = perf_counter()
        result = solve(seed, p_start + OFFSET, p_len)
        timings[solve.__name__] = perf_counter() - t0
        print(
            f"{solve.__name__:>9}: {result}  ({timings[solve.__name__] * 1000:.3f} ms)"
        )
    print(f"optimized is {timings['naive'] / timings['optimized']:.0f}x faster")
