from collections import defaultdict


class Grid:
    def __init__(self, f: list[str]):
        self.grid: dict[int, set[int]] = defaultdict(set)

        for line in f:
            pos1, connections = line.split("-")
            connections = [int(x) for x in connections.split(",")]
            for conn in connections:
                self.grid[int(pos1)].add(conn)
                self.grid[conn].add(int(pos1))

    def remove_node(self, n: int):
        edges = self.grid[n]
        for edge in edges:
            self.grid[edge].remove(n)
        del self.grid[n]

    def size(self):
        return len(self.grid)

    def build_2d_array(self) -> list[list[int]]:
        # Find a corner
        start = next(n for n in self.grid if len(self.grid[n]) == 2)
        seen = {start}

        array = [[start]]
        n = next(iter(self.grid[start]))

        # build the first row
        while len(self.grid[n]) != 2:
            seen.add(n)
            array[-1].append(n)
            n = next(
                x for x in self.grid[n] if x not in seen and len(self.grid[x]) <= 3
            )

        seen.add(n)
        array[-1].append(n)

        # Build the rest of the grid
        while len(seen) != len(self.grid):
            array.append([])
            for n in array[-2]:
                for x in self.grid[n]:
                    if x not in seen:
                        seen.add(x)
                        array[-1].append(x)

        return array


def move_points(delta, *points):
    for p in points:
        yield p[0] + delta[0], p[1] + delta[1]


def find_idx(arr, num):
    return next(
        (x, y) for x, row in enumerate(arr) for y, n in enumerate(row) if n == num
    )


def rotate_points_around(p1, *points):
    for p in points:
        dx, dy = p[0] - p1[0], p[1] - p1[1]
        yield p1[0] + dy, p1[1] + dx


def main(f: list[str]):
    grid = Grid(f)
    arr = grid.build_2d_array()

    while grid.size() != 1:
        nodes_to_remove = []
        for n in grid.grid:
            if len(grid.grid[n]) != 4:
                nodes_to_remove.append(n)

        for n in nodes_to_remove:
            grid.remove_node(n)
    yield next(iter(grid.grid.keys()))

    id_1_loc = (47, 30)
    # id_2_loc = (29, 59)
    # id_3_loc = (56,35)

    idx_1 = find_idx(arr, 1)
    idx_2 = find_idx(arr, 2)
    idx_3 = find_idx(arr, 3)
    idx_2026 = find_idx(arr, 2026)
    dx, dy = id_1_loc[0] - idx_1[0], id_1_loc[1] - idx_1[1]
    idx_1, idx_2, idx_3, idx_2026 = move_points((dx, dy), idx_1, idx_2, idx_3, idx_2026)
    idx_1, idx_2, idx_3, idx_2026 = rotate_points_around(
        idx_1, idx_1, idx_2, idx_3, idx_2026
    )

    # Technically this is not a general solution. It could require more rotating, flipping, etc.
    # The proper thing to do would be to inspect the ideal diff vs points 1 and 2, and have
    # a conditional way to move to the desired state
    # ...or, just be lazy and print until the numbers match
    # print(idx_1, idx_2, idx_3, idx_2026)
    yield f"{idx_2026[0]},{idx_2026[1]}"
