from collections import Counter

SEQ = 'roygbv'
IDXS = {i: val for val, i in enumerate(SEQ)}

with open("day02/input.txt") as f:
    instructions = f.read()

    idx = 0
    for inst in instructions:
        idx += 1
        while SEQ[idx % len(SEQ)] != inst:
            idx += 1
    print(idx)

    idx = 0
    for inst in sorted(instructions, key="rvbgyo".index):
        idx += 1
        while SEQ[idx % len(SEQ)] != inst:
            idx += 1
    print(idx)
