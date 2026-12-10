from typing import Generator
import heapq

class Graph:
    def __init__(self, f: list[str]):
        self._g = f
        self._starts = [(x,y) for y, row in enumerate(self._g) for x, val in enumerate(row) if val == '@']
        self._ends = [(x,y) for y, row in enumerate(self._g) for x, val in enumerate(row) if val == 'S']

        self._bfs_nums: dict[tuple[int, int], int] = {}

        # Precompute shortest paths from each point to a finish
        queue = [(0, e) for e in self._ends]
        while len(queue) != 0:
            steps, state = queue.pop(0)
            for n in self.point_neighbors(state):
                if n not in self._bfs_nums:
                    self._bfs_nums[n] = steps + 1
                    queue.append((steps + 1, n))


    def point_neighbors(self, p: tuple[int, int]) -> Generator[tuple[int, int]]:
        x, y = p
        for (nx, ny) in [
            (x + 1, y),
            (x - 1, y),
            (x, y+1),
            (x, y-1)
        ]:
            if self._g[ny][nx] in ('.', 'S', '@'):
                yield nx, ny

    def state_neighbors(self, ps: list[tuple[int, int]]) -> Generator[list[tuple[int, int]]]:
        for (dx, dy) in [
            ( 1, 0),
            (- 1, 0),
            (0, +1),
            (0, -1)
        ]:
            new_points = []
            for p in ps:
                x, y = p
                if self._g[y + dy][x + dx] != '#':
                    new_points.append((x + dx, y + dy))
                else:
                    new_points.append((x, y))
            if new_points != ps:
                yield new_points


    def state_score_appx(self, ps: list[tuple[int, int]]) -> int:
        # Use the max shortest path of all the points as the heuristic
        return max(self._bfs_nums[p] for p in ps)

    def min_solve_steps(self, broadcast: bool = False) -> int:
        start_state = list(self._starts)
        queue = [(self.state_score_appx(start_state), 0, start_state)]

        seen = set([tuple(start_state)])

        if not broadcast:
            return sum(self._bfs_nums[x] for x in self._starts)

        while len(queue) > 0:
            _, steps, state = heapq.heappop(queue)
            if state == self._ends:
                return steps
            for n in self.state_neighbors(state):
                if tuple(n) not in seen:
                    seen.add(tuple(n))
                    heapq.heappush(queue, (steps + 1 + self.state_score_appx(n), steps + 1, n))

        return 1

def main(f: list[str], real: bool = False):
    gs: list[list[str]] = []
    g: list[str] = []

    for l in f:
        if l == '':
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
        product *= graph.min_solve_steps(True)
    yield product
