SEQ = "roygbv"


def main(f: list[str], _):
    instructions = f[0]

    idx = 0
    for inst in instructions:
        idx += 1
        while SEQ[idx % len(SEQ)] != inst:
            idx += 1
    yield idx

    idx = 0
    for inst in sorted(instructions, key="rvbgyo".index):
        idx += 1
        while SEQ[idx % len(SEQ)] != inst:
            idx += 1
    yield idx
