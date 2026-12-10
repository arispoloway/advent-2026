from collections import Counter


def main(f: list[str], _):
    elems = list(Counter(map(int, f)).most_common())

    product = 1
    for n, _ in elems[:3]:
        product *= n
    yield product

    product = 1
    for n, _ in elems[-3:]:
        product *= n
    yield product
