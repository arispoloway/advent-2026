from collections import Counter


def main(f: list[str]) -> tuple[str, str]:
    lines = [int(x.strip()) for x in f]

    c = Counter(lines)
    elems = list(c.most_common())
    product1 = 1
    for n, _ in elems[:3]:
        product1 *= n

    product2 = 1
    for n, _ in elems[-3:]:
        product2 *= n

    return str(product1), str(product2)
