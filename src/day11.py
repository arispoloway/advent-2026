from dataclasses import dataclass
from functools import cache


def merge_ranges(ranges: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
    new_ranges = [ranges[0]]
    i = 1
    while i < len(ranges):
        (l, h, count) = ranges[i]
        (last_l, last_h, last_count) = new_ranges[-1]
        if l <= last_h:  # This is not doing a proper merge, need to fix
            new_ranges.pop()
            if l != last_l:
                new_ranges.append((last_l, l - 1, last_count))

            new_ranges.append((l, min(last_h, h), last_count + count))
            if h > last_h:
                new_ranges.append((min(last_h, h) + 1, h, count))
            elif h < last_h:
                new_ranges.append((min(last_h, h) + 1, last_h, last_count))

        else:
            new_ranges.append(ranges[i])

        i += 1

    return new_ranges


def apply_op(
    multiplier: int, offset: int, cond: tuple[str, int] | None, r: tuple[int, int, int]
) -> list[tuple[int, int, int]]:
    l, h, count = r

    if not cond or (cond[0] == "<" and h < cond[1]) or (cond[0] == ">" and l > cond[1]):
        l, h = l * multiplier + offset, h * multiplier + offset

        if l > h:
            l, h = h, l
        return [(l, h, count)]

    elif (cond[0] == ">" and h <= cond[1]) or (cond[0] == "<" and l >= cond[1]):
        return [r]
    else:
        if cond[0] == "<":
            return apply_op(
                multiplier, offset, cond, (l, cond[1] - 1, count)
            ) + apply_op(multiplier, offset, cond, (cond[1], h, count))
        elif cond[0] == ">":
            return apply_op(multiplier, offset, cond, (l, cond[1], count)) + apply_op(
                multiplier, offset, cond, (cond[1] + 1, h, count)
            )

    raise ValueError("boom")


def next_ranges(
    inst: str, ranges: list[tuple[int, int, int]]
) -> list[tuple[int, int, int]]:
    _, inst = inst.split(" = ")
    parts = inst.split(" if ")

    multiplier = 1
    if parts[0][:3] == "acc":
        if "+" in parts[0][3:]:
            offset = int(parts[0][5:])
        else:
            offset = int(parts[0][3:])
    else:
        offset = int(parts[0].split(" ")[0])
        multiplier = -1

    cond: tuple[str, int] | None = None
    if len(parts) == 2:
        cond = (parts[1][4], int(parts[1][5:]))

    new_ranges = [
        new_range for r in ranges for new_range in apply_op(multiplier, offset, cond, r)
    ]
    new_ranges = list(sorted(new_ranges))
    new_ranges = merge_ranges(new_ranges)

    return new_ranges


def main(f: list[str], real: bool = False):
    # Dumb eval approach. My initial implementation was literally to add `else acc`
    # to all lines and run it in a python repl
    acc = 2026
    for inst in f:
        acc = eval(
            (inst + " else acc" if " if " in inst else inst).split("=")[1],
            locals={"acc": acc},
        )
    yield acc

    ranges = [(-9999999999999999999999, 99999999999999999999999, 1)]

    for inst in f:
        ranges = next_ranges(inst, ranges)

    for l, h, count in ranges:
        if l <= 2026 <= h:
            yield count
            break
