SEQ = "roygbv"


def main(f: list[str]):
    instructions = f[0]

    idx1 = 0
    for inst in instructions:
        idx1 += 1
        while SEQ[idx1 % len(SEQ)] != inst:
            idx1 += 1

    idx2 = 0
    for inst in sorted(instructions, key="rvbgyo".index):
        idx2 += 1
        while SEQ[idx2 % len(SEQ)] != inst:
            idx2 += 1

    return str(idx1), str(idx2)
