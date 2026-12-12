from enum import IntEnum
from typing import Generator
from functools import cache
from dataclasses import dataclass
import heapq


# Was a bit stuck initially, but I figured there was some way to build up a structure
# that could be efficiently reused if the input is sufficiently nice. If the input were
# less nice, it would be possible that we have to check every single left entrance for
# possible shortest paths to exits. But inspecting the example inputs, only a relatively
# small set of the mundane rooms were viable options (viable meaning has a path from the
# left side to another side). And checking this recursively for the first few levels
# showed that this held up and there weren't really that many cases that need to be
# checked.
#
# I use a coordinate system of size dim ** level, where level=0 is mundane
#
# Broadly, the solution relies on 2 parts:
# - Being able to efficiently get the distance from a starting point in a given room +
#   level to any possible alternate exit of that room. Again this theoretically be
#   very expensive, but the input is nice enough that it can be computed recursively
#   without ballooning up.
# - Getting a list of all entrances with non-left exits from a given room/level. Again
#   turns out this can be efficiently computed without ballooning by using the above
#   function + recursing.
#
# Then the whole solution is getting the list of entrances with any non-left exits, and
# computing their min distance to an exit on the right side.


@dataclass
class Room:
    mundane: list[str]
    recursive: list[str]


@dataclass
class Exit:
    p: tuple[int, int]
    dist: int


class Problem:
    def __init__(self, f: list[str]):
        self.rooms: dict[str, Room] = {}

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
            self.rooms[name] = Room(mundane, recursive)

        # Store the base size since we use it a lot. Everything is same size and square
        self.dim = len(next(iter(self.rooms.values())).mundane[0])

    @cache
    def left_entrances_with_exits(self, room: str, level: int) -> list[tuple[int, int]]:
        if level == 0:
            entrance = (0, self.dim // 2)
            if (
                any(
                    exit
                    for exit in self.possible_exits(room, level, entrance)
                    if exit.p[0] > 0
                )
                != 0
            ):
                return [entrance]
            return []
        else:
            entrances = []
            for y in range(self.dim):
                child_room = self.rooms[room].recursive[y][0]
                child_y_dim = self.dim**level

                for child_entrance in self.left_entrances_with_exits(
                    child_room, level - 1
                ):
                    translated_entrance = (0, child_entrance[1] + child_y_dim * y)
                    if any(
                        True
                        for exit in self.possible_exits(
                            room, level, translated_entrance
                        )
                        if exit.p[0] > 0  # Only non-left exits
                    ):
                        entrances.append(translated_entrance)

            return entrances

    @cache
    def possible_exits(
        self, room: str, level: int, start: tuple[int, int]
    ) -> list[Exit]:
        exits = []

        # It's probably possible to reconcile the code for base case vs recursive,
        # but this makes enough sense to me
        if level == 0:
            r = self.rooms[room].mundane
            queue = [(0, start)]
            seen = set([start])

            while len(queue) > 0:
                steps, state = heapq.heappop(queue)

                if (
                    state[0] < 0
                    or state[1] < 0
                    or state[0] >= self.dim
                    or state[1] >= self.dim
                ):
                    if (
                        steps != 1
                    ):  # Don't count just walking out the entrance we came from
                        exits.append(Exit(state, steps))
                    continue

                for n in [
                    (state[0] + 1, state[1]),
                    (state[0] - 1, state[1]),
                    (state[0], state[1] + 1),
                    (state[0], state[1] - 1),
                ]:
                    if n in seen or (
                        0 <= n[0] < self.dim
                        and 0 <= n[1] < self.dim
                        and r[n[1]][n[0]] != "."
                    ):
                        continue
                    seen.add(n)
                    heapq.heappush(queue, (steps + 1, n))
        else:
            r = self.rooms[room].recursive

            x_dim = self.dim ** (level + 1)
            y_dim = self.dim ** (level + 1)
            child_x_dim = self.dim**level
            child_y_dim = self.dim**level

            queue = [(0, start)]
            seen = set([start])

            while len(queue) > 0:
                steps, state = heapq.heappop(queue)

                if (
                    state[0] < 0
                    or state[1] < 0
                    or state[0] >= x_dim
                    or state[1] >= y_dim
                ):
                    if steps != 1:
                        exits.append(Exit(state, steps))
                    continue

                child_room_x = state[0] // child_x_dim
                child_room_y = state[1] // child_y_dim
                child_room_coord = (state[0] % child_x_dim, state[1] % child_y_dim)

                child_room = r[child_room_y][child_room_x]

                for exit in self.possible_exits(
                    child_room, level - 1, child_room_coord
                ):
                    translated_p = (
                        exit.p[0] + child_room_x * child_x_dim,
                        exit.p[1] + child_room_y * child_y_dim,
                    )
                    # This seems funny, in theory I think we could have just found a shorter path here.
                    # But at worst this should only result in a longer shortest path, not 0 being found
                    # Possibly works because of the nice input, or some other property that I haven't
                    # fully thought about.
                    if translated_p in seen:
                        continue
                    seen.add(translated_p)
                    heapq.heappush(queue, (steps + exit.dist, translated_p))

        return exits

    def solve(self, level: int = 9) -> int:
        return min(
            exit.dist - 1  # Technically this counts the dist to get out of the grid
            for entrance in self.left_entrances_with_exits("T", level)
            for exit in self.possible_exits("T", level, entrance)
            # Works without this, probably because of nice input
            if exit.p[0] >= self.dim ** (level + 1)
        )


def main(f: list[str], real: bool = False):
    x = Problem(f)
    yield x.solve()
