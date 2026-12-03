from collections import Counter


def main(f: list[str]):
    grid = f

    count = 0
    for side_len in range(1, len(grid[0]) - 1):
        for x in range(0, len(grid[0]) - side_len):
            for y in range(0, len(grid) - side_len):
                if (
                    grid[y][x] == "#"
                    and grid[y + side_len][x] == "#"
                    and grid[y][x + side_len] == "#"
                    and grid[y + side_len][x + side_len] == "#"
                ):
                    count += 1
    yield count

    count = 0
    for side_x_len in range(1, len(grid[0])):
        for side_y_len in range(0, len(grid)):
            for x in range(side_y_len, len(grid[0]) - side_x_len):
                for y in range(0, len(grid) - side_x_len - side_y_len):
                    if (
                        grid[y][x] == "#"
                        and grid[y + side_y_len][x + side_x_len] == "#"
                        and grid[y + side_x_len][x - side_y_len] == "#"
                        and grid[y + side_y_len + side_x_len][
                            x + side_x_len - side_y_len
                        ]
                        == "#"
                    ):
                        count += 1
    yield count
