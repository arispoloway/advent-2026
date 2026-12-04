from collections import Counter


def test_recurrence(l: int, barcode: str) -> bool:
    for i in range(l):
        known_val: str | None = None
        c_idx = i

        while c_idx < len(barcode):
            if barcode[c_idx] != "?":
                if known_val is None:
                    known_val = barcode[c_idx]
                elif known_val != barcode[c_idx]:
                    return False
            c_idx += l
    return True


def min_steps(barcode: str) -> int:
    for recurrence in range(1, len(barcode)):
        if test_recurrence(recurrence, barcode):
            return recurrence

    return len(barcode)


def main(f: list[str], real: bool = False):
    yield sum(map(min_steps, f))
    yield min_steps("".join(f))
