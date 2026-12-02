from collections import Counter


def main(f: list[str]):
    lines = [int(x.strip()) for x in f]

    c = Counter(lines)
    elems = list(c.most_common())
    product = 1
    for n, _ in elems[:3]:
        product *= n
    print(product)

    product = 1
    for n, _ in elems[-3:]:
        product *= n
    print(product)
