from typing import Generator
import heapq

# Did both parts initially with A*, but my initial implementation
# was slow becuase I let any robot move from each state rather
# than just exploring in order. Ultimately after I figured out
# max(BFS) as the heuristic for part 2, I simplified my part
# 1 as well.


class Graph:
    def __init__(self, f: list[str]):
        self.graph = f
        self.starts = [
            (x, y)
            for y, row in enumerate(self.graph)
            for x, val in enumerate(row)
            if val == "@"
        ]
        self.ends = [
            (x, y)
            for y, row in enumerate(self.graph)
            for x, val in enumerate(row)
            if val == "S"
        ]

        self.bfs_distances: dict[tuple[int, int], int] = {}

        # Precompute shortest paths from each point to a finish
        queue = [(0, e) for e in self.ends]
        while len(queue) != 0:
            steps, state = queue.pop(0)
            for n in self.point_neighbors(state):
                if n not in self.bfs_distances:
                    self.bfs_distances[n] = steps + 1
                    queue.append((steps + 1, n))

    def point_neighbors(self, p: tuple[int, int]) -> Generator[tuple[int, int]]:
        x, y = p
        for nx, ny in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
            if self.graph[ny][nx] in (".", "S", "@"):
                yield nx, ny

    def min_solve_steps(self) -> int:
        return sum(self.bfs_distances[x] for x in self.starts)

    def broadcast_state_neighbors(
        self, ps: list[tuple[int, int]]
    ) -> Generator[list[tuple[int, int]]]:
        for dx, dy in [(1, 0), (-1, 0), (0, +1), (0, -1)]:
            new_points = []
            for p in ps:
                x, y = p
                if self.graph[y + dy][x + dx] != "#":
                    new_points.append((x + dx, y + dy))
                else:
                    new_points.append((x, y))
            if new_points != ps:
                yield new_points

    def broadcast_heuristic(self, ps: list[tuple[int, int]]) -> int:
        # Use the max shortest path of all the points as the heuristic
        return max(self.bfs_distances[p] for p in ps)

    def min_broadcast_solve_steps(self) -> int:
        start_state = list(self.starts)
        queue = [(self.broadcast_heuristic(start_state), 0, start_state)]
        seen = set([tuple(start_state)])

        while len(queue) > 0:
            _, steps, state = heapq.heappop(queue)
            if state == self.ends:
                return steps
            for n in self.broadcast_state_neighbors(state):
                if tuple(n) not in seen:
                    seen.add(tuple(n))
                    heapq.heappush(
                        queue, (steps + 1 + self.broadcast_heuristic(n), steps + 1, n)
                    )

        return 1


def main(f: list[str], real: bool = False):
    gs: list[list[str]] = []
    g: list[str] = []

    for l in f:
        if l == "":
            gs.append(g)
            g = []
        else:
            g.append(l)
    gs.append(g)
    graphs = [Graph(g) for g in gs]

    product = 1
    for graph in graphs:
        product *= graph.min_solve_steps()
    yield product

    product = 1
    for graph in graphs:
        product *= graph.min_broadcast_solve_steps()
    yield product
