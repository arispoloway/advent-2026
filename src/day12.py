from enum import IntEnum
from typing import Generator
from functools import cache
import heapq


class Dir(IntEnum):
    LEFT = 0
    UP = 1
    RIGHT = 2
    DOWN = 3

    def __repr__(self):
        if self == Dir.UP:
            return "<UP>"
        if self == Dir.DOWN:
            return "<DOWN>"
        if self == Dir.LEFT:
            return "<LEFT>"
        if self == Dir.RIGHT:
            return "<RIGHT>"


class Problem:
    def __init__(self, f: list[str]):
        self.rooms: dict[str, tuple[list[str], list[str]]] = {}
        i = 0
        while i < len(f):
            name = f[i].split('"')[1]
            recursive = []
            mundane = []
            i += 2
            while f[i] != "":
                recursive.append(f[i])
                i += 1
            i += 1
            while i < len(f) and f[i] != "":
                mundane.append(f[i])
                i += 1
            i += 2
            self.rooms[name] = (recursive, mundane)

    @cache
    def left_entrances_with_exits(self, room: str, level: int) -> list[tuple[int, int]]:
        if level == 0:
            entrance = (0, len(self.rooms[room][1]) // 2)
            if (
                len(
                    [
                        x
                        for x in self.possible_exits(room, level, entrance)
                        if x[1] != Dir.LEFT
                    ]
                )
                != 0
            ):
                return [entrance]
            return []
        else:
            entrances = []
            for y in range(len(self.rooms[room][1])):
                child_room = self.rooms[room][0][y][0]

                child_y_dim = len(self.rooms[room][0][y]) ** level

                for child_entrance in self.left_entrances_with_exits(
                    child_room, level - 1
                ):
                    translated_entrance = (0, child_entrance[1] + child_y_dim * y)
                    if (
                        len(
                            [
                                x
                                for x in self.possible_exits(
                                    room, level, translated_entrance
                                )
                                if x[1] != Dir.LEFT
                            ]
                        )
                        != 0
                    ):
                        entrances.append(translated_entrance)

            return entrances

    @cache
    def possible_exits(
        self, room: str, level: int, start: tuple[int, int]
    ) -> list[tuple[tuple[int, int], Dir, int]]:
        exits = []
        if level == 0:
            r = self.rooms[room][1]
            queue = [(0, start)]
            seen = set([start])

            while len(queue) > 0:
                steps, state = heapq.heappop(queue)

                exit_dir: Dir | None = None
                if state[0] < 0:
                    exit_dir = Dir.LEFT
                if state[1] < 0:
                    exit_dir = Dir.UP
                if state[0] >= len(r[0]):
                    exit_dir = Dir.RIGHT
                if state[1] >= len(r):
                    exit_dir = Dir.DOWN
                if exit_dir is not None:
                    if steps != 1:
                        exits.append((state, exit_dir, steps))
                    continue

                for n in [
                    (state[0] + 1, state[1]),
                    (state[0] - 1, state[1]),
                    (state[0], state[1] + 1),
                    (state[0], state[1] - 1),
                ]:
                    if n in seen or (
                        0 <= n[0] < len(r[0])
                        and 0 <= n[1] < len(r)
                        and r[n[1]][n[0]] != "."
                    ):
                        continue
                    seen.add(n)
                    heapq.heappush(queue, (steps + 1, n))
        else:
            r = self.rooms[room][0]

            x_dim = len(r[0]) ** (level + 1)
            y_dim = len(r) ** (level + 1)
            child_x_dim = len(r[0]) ** level
            child_y_dim = len(r) ** level

            queue = [(0, start)]
            seen = set([start])

            while len(queue) > 0:
                steps, state = heapq.heappop(queue)

                exit_dir: Dir | None = None
                if state[0] < 0:
                    exit_dir = Dir.LEFT
                if state[1] < 0:
                    exit_dir = Dir.UP
                if state[0] >= x_dim:
                    exit_dir = Dir.RIGHT
                if state[1] >= y_dim:
                    exit_dir = Dir.DOWN
                if exit_dir is not None:
                    exits.append((state, exit_dir, steps))
                    continue

                child_room_x = state[0] // child_x_dim
                child_room_y = state[1] // child_y_dim
                child_room_coord = (state[0] % child_x_dim, state[1] % child_y_dim)

                child_room = r[child_room_y][child_room_x]

                for p, dir, child_steps in self.possible_exits(
                    child_room, level - 1, child_room_coord
                ):
                    translated_p = (
                        p[0] + child_room_x * child_x_dim,
                        p[1] + child_room_y * child_y_dim,
                    )
                    # This seems funny, in theory I think we could have just found a shorter path here.
                    # But at worst this should only result in a longer shortest path, not 0 being found
                    if translated_p in seen:
                        continue
                    seen.add(translated_p)
                    heapq.heappush(queue, (steps + child_steps, translated_p))

        return exits

    def solve(self, level: int = 9) -> int:
        return min(
            exit[2] - 1
            for entrance in self.left_entrances_with_exits("T", level)
            for exit in self.possible_exits("T", level, entrance)
        )


def main(f: list[str], real: bool = False):
    x = Problem(f)
    yield x.solve()
