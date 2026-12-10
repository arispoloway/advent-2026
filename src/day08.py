from math import floor, sqrt

# Initially tried the naive approach, which worked for part 1.
# For part 2 I initially just had a loop to calculate up the various lengths
# until I got to the target value. Then did some math to figure out where
# p would have been pulled from. I kinda realized partway through that
# you could use n * (n+1) / 2 somehow to approximate the length, and
# then eventually worked through the math to do it faster that way.


def char_at(seed, p):
    if p < len(seed):
        return seed[p]

    # Quadratic formula more or less to get n using the (n * (n - 1)) / 2 + length(seed)
    # From this we can get n, and the length of the previous base string, and use this
    # to compute where the character came from in the earlier string
    n = floor((1 / 2 + sqrt(1 / 4 - 2 * (len(seed) - p))))
    last_size = len(seed) + (n * (n - 1)) // 2
    return char_at(seed, 2 * (n - 1) - p + last_size)


def main(f: list[str], real: bool = False):
    seed = f[0].split(" ")[1]
    start = int(f[1].split(" ")[-1]) - 1
    length = int(f[2].split(" ")[-1])

    yield "".join(char_at(seed, idx) for idx in range(start, start + length))
    yield "".join(
        char_at(seed, idx)
        for idx in range(100000000000000 + start, 100000000000000 + start + length)
    )
