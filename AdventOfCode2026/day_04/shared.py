"""Advent of Code 2026 - Day 04 - Shared utilities"""


def minimum_instructions(barcode):
    """Shortest repeating period that fits the barcode ('?' matches anything)."""
    for period in range(1, len(barcode)):
        slots = [None] * period
        for i, color in enumerate(barcode):
            if color == "?":
                continue
            slot = i % period
            if slots[slot] is not None and slots[slot] != color:
                break  # this period has conflicting colours
            slots[slot] = color
        else:
            return period  # the loop finished without a conflict
    return len(barcode)  # no shorter period works


def minimum_instructions_opt(barcode):
    """Same as minimum_instructions, checking each slot with a set."""
    for period in range(1, len(barcode)):
        if all(len(set(barcode[slot::period]) - {"?"}) <= 1 for slot in range(period)):
            return period
    return len(barcode)
