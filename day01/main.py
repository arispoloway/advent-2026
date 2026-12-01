from collections import Counter

with open("day01/input.txt") as f:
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
