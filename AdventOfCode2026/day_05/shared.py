"""Advent of Code 2026 - Day 05 - Shared parsing and operations"""


def parse(input_file):
    """List of [kind, argument] operations from the space-separated input."""
    with open(input_file) as f:
        items = f.read().split(" ")
    ops = []
    for item in items:
        item = item[1:-1]
        if item[0] in ["*", "/"]:
            ops.append([item[0], int(item[1:])])
        elif "->" in item:
            a, b = item.split("->")
            ops.append(["assign", [int(a), int(b)]])
        elif "oct" in item:
            ops.append(["oct", ""])
        elif "bksp" in item:
            ops.append(["bksp", ""])
        else:
            ops.append(["num", int(item)])
    return ops


def apply(value, op):
    """Value after applying one operation."""
    kind, arg = op
    if kind == "*":
        return value * arg
    if kind == "/":
        return value // arg
    if kind == "assign":
        return int(str(value).replace(str(arg[0]), str(arg[1])))
    if kind == "oct":
        return int(oct(value)[2:])
    if kind == "bksp":
        return value // 10
    return int(str(value) + str(arg))  # "num": append the digits


def starting_values(ops):
    """5 plus every number operation."""
    return {5} | {arg for kind, arg in ops if kind == "num"}
