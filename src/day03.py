from collections import Counter


def main(f: list[str], real: bool = False):
    grid = f

    trees = {
        (x, y)
        for y in range(len(grid))
        for x in range(len(grid[0]))
        if grid[y][x] == "#"
    }

    part_1_count = 0
    part_2_count = 0

    for x, y in trees:
        if grid[y][x] != "#":
            continue

        # Could also iterate through trees here, ideally with some smart ordering to prevent
        # extra checks. But this isn't too slow...
        for side_x_len in range(1, len(grid[0]) - x):
            for side_y_len in range(0, min(len(grid) - y - side_x_len, x + 1)):
                if (
                    grid[y + side_y_len][x + side_x_len] == "#"
                    and grid[y + side_x_len][x - side_y_len] == "#"
                    and grid[y + side_y_len + side_x_len][x + side_x_len - side_y_len]
                    == "#"
                ):
                    part_2_count += 1
                    if side_y_len == 0:
                        part_1_count += 1
    yield part_1_count
    yield part_2_count
