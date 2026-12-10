from enum import IntEnum
from dataclasses import dataclass

ALL = {"|", "-", "L", "J", "F", "7", '#'}
ALL_POSSIBILITIES = ALL - {'#'}

UP_OPEN = {"|", "L", "J"}
UP_BLOCKED = ALL - UP_OPEN
LEFT_OPEN = {"-", "J", "7"}
LEFT_BLOCKED = ALL - LEFT_OPEN
RIGHT_OPEN = {"-", "F", "L"}
RIGHT_BLOCKED = ALL - RIGHT_OPEN
DOWN_OPEN = {"|", "F", "7"}
DOWN_BLOCKED = ALL - DOWN_OPEN

TILE_MAP = str.maketrans({
    "|": "│",  # north-south
    "-": "─",  # east-west
    "L": "└",  # north-east
    "J": "┘",  # north-west
    "F": "┌",  # south-east
    "7": "┐",  # south-west
    ".": "█",  # solid block (or use "·" / " " if # is empty ground)
    "#": "#",  # solid block (or use "·" / " " if # is empty ground)
})

class Dir(IntEnum):
    LEFT = 0
    UP = 1
    RIGHT = 2
    DOWN = 3

FROM : dict[Dir, dict[str, Dir]] = {
    Dir.UP: {
        '|': Dir.DOWN,
        'L': Dir.RIGHT,
        'J': Dir.LEFT,
    },
    Dir.LEFT: {
        '-': Dir.RIGHT,
        'J': Dir.UP,
        '7': Dir.DOWN,
    },
    Dir.RIGHT: {
        '-': Dir.LEFT,
        'F': Dir.DOWN,
        'L': Dir.UP,
    },
    Dir.DOWN: {
        '|': Dir.UP,
        'F': Dir.RIGHT,
        '7': Dir.LEFT,
    }
}
OPPOSITE: dict[Dir, Dir] = {
    Dir.UP: Dir.DOWN,
    Dir.DOWN: Dir.UP,
    Dir.LEFT: Dir.RIGHT,
    Dir.RIGHT: Dir.LEFT,
}

DIR_OFFSET: dict[Dir, tuple[int, int]] = {
    Dir.UP: (0, -1),
    Dir.DOWN: (0, 1),
    Dir.LEFT: (-1, 0),
    Dir.RIGHT: (1, 0)
}

COSTS : dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}


@dataclass
class Neighbors:
    left: str | None
    right: str | None
    up: str | None
    down: str | None


class Grid:
    def __init__(self, f: list[str]):
        self.grid = [[x for x in s] for s in f]


    def neighbors(self, x: int, y: int, choices: dict[tuple[int, int], str] = {}):
        left, right, up, down = None, None, None, None
        if x > 0:
            left = choices.get((x - 1, y), self.grid[y][x-1])
        if y > 0:
            up = choices.get((x, y - 1), self.grid[y-1][x])
        if x < (len(self.grid[0]) - 1):
            right = choices.get((x + 1, y), self.grid[y][x+1])
        if y < (len(self.grid) - 1):
            down = choices.get((x, y + 1), self.grid[y+1][x])

        return Neighbors(left, right, up, down)

    def neighbor_possibilities(self, x: int, y: int, choices: dict[tuple[int, int], str] = {}) -> set[str]:
        ns = self.neighbors(x, y, choices)
        possibilities = set(ALL_POSSIBILITIES)

        if ns.right in LEFT_OPEN:
            possibilities &= RIGHT_OPEN
        elif ns.right in LEFT_BLOCKED or ns.right is None:
            possibilities &= RIGHT_BLOCKED

        if ns.left in RIGHT_OPEN:
            possibilities &= LEFT_OPEN
        elif ns.left in RIGHT_BLOCKED or ns.left is None:
            possibilities &= LEFT_BLOCKED

        if ns.up in DOWN_OPEN:
            possibilities &= UP_OPEN
        elif ns.up in DOWN_BLOCKED or ns.up is None:
            possibilities &= UP_BLOCKED

        if ns.down in UP_OPEN:
            possibilities &= DOWN_OPEN
        elif ns.down in UP_BLOCKED or ns.down is None:
            possibilities &= DOWN_BLOCKED
        return possibilities

    def _reduce_steps(self) -> bool:
        changed = False
        for y, row in enumerate(self.grid):
            for x, val in enumerate(row):
                if val != '.':
                    continue

                possibilities = self.neighbor_possibilities(x, y)

                if len(possibilities) == 1:
                    changed = True
                    self.grid[y][x] = next(iter(possibilities))

        return changed

    def reduce(self):
        reduced = True
        while reduced:
            reduced = self._reduce_steps()

    def reaches(self, start_dir: Dir, f: tuple[int, int], t: tuple[int, int]) -> bool:
        fx, fy = f
        tx, ty = t
        if fx < 0 or fy < 0 or fy >= len(self.grid) or fx >= len(self.grid[0]):
            return False

        v = self.grid[fy][fx]
        if start_dir == Dir.LEFT and v not in LEFT_OPEN:
            return False
        if start_dir == Dir.RIGHT and v not in RIGHT_OPEN:
            return False
        if start_dir == Dir.UP and v not in UP_OPEN:
            return False
        if start_dir == Dir.DOWN and v not in DOWN_OPEN:
            return False

        while self.grid[fy][fx] in ALL_POSSIBILITIES:
            chosen_dir = FROM[start_dir][self.grid[fy][fx]]
            dx, dy = DIR_OFFSET[chosen_dir]
            fx, fy = fx + dx, fy + dy
            start_dir = OPPOSITE[chosen_dir]

        return fx == tx and fy == ty

    def test_reduce(self):

        changed = True
        while changed:
            changed = False

            possibles: dict[tuple[int, int], set[str]] = {(x, y): self.neighbor_possibilities(x, y) for y, row in enumerate(self.grid) for x, val in enumerate(row) if val == '.'}

            for (x, y) in possibles:
                if (x, y+1) in possibles:
                    if self.reaches(Dir.LEFT, (x+1, y), (x, y+1)):
                        possibles[(x, y)].discard("F")
                    if self.reaches(Dir.DOWN, (x, y-1), (x, y+1)):
                        possibles[(x, y)].discard("|")
                    if self.reaches(Dir.RIGHT, (x-1, y), (x, y+1)):
                        possibles[(x, y)].discard("7")

                    if self.reaches(Dir.LEFT, (x+1, y+1), (x, y)):
                        possibles[(x, y+1)].discard("L")
                    if self.reaches(Dir.UP, (x, y+2), (x, y)):
                        possibles[(x, y+1)].discard("|")
                    if self.reaches(Dir.RIGHT, (x-1, y+1), (x, y)):
                        possibles[(x, y+1)].discard("J")
            for (x, y) in possibles:
                if (x+1, y) in possibles:
                    if self.reaches(Dir.RIGHT, (x-1, y), (x+1, y)):
                        possibles[(x, y)].discard("-")
                    if self.reaches(Dir.DOWN, (x, y-1), (x+1, y)):
                        possibles[(x, y)].discard("L")
                    if self.reaches(Dir.UP, (x, y+1), (x+1, y)):
                        possibles[(x, y)].discard("F")

                    if self.reaches(Dir.LEFT, (x+2, y), (x, y)):
                        possibles[(x+1, y)].discard("-")
                    if self.reaches(Dir.DOWN, (x+1, y-1), (x, y)):
                        possibles[(x+1, y)].discard("J")
                    if self.reaches(Dir.UP, (x+1, y+1), (x, y)):
                        possibles[(x+1, y)].discard("7")

            for (x, y), p in possibles.items():
                if len(p) == 1:
                    changed = True
                    self.grid[y][x] = next(iter(p))




    def search_reduce(self):
        # DFS from (1, 0), FROM_LEFT until get to (0, 0), need to cover all dots

        block_count = sum(1 for row in self.grid for x in row if x == '#')
        desired_path_len = len(self.grid) * len(self.grid[0]) - block_count

        # known map from input dir and location -> output dir, location, path len
        known_paths: dict[tuple[Dir, tuple[int, int]], tuple[Dir, tuple[int, int], int]] = {}

        choices: dict[tuple[int, int], str] = {}

        if self.grid[0][1] == '-':
            starting_dir_options = ['-']
        elif self.grid[0][1] == '7':
            starting_dir_options = ['7']
        else:
            starting_dir_options = ['-', '7']

        path: list[tuple[Dir, tuple[int, int], list[str], int]] = [(Dir.LEFT, (1, 0), starting_dir_options, 1)]
        path_len = 1

        while path_len != desired_path_len:
            in_dir, (x, y), possible_pieces, delta_len = path[-1]

            if len(possible_pieces) == 0 or (x, y) == (0, 0):
                path_len -= delta_len
                path.pop()

                if path[-1][2] != ['X']: # Ignore the known paths here
                    del choices[path[-1][1]] # Remove the choice that was previously made
                path[-1][2].pop() # Remove this piece as a possibility
            else:
                chosen_piece = possible_pieces[-1]
                chosen_dir= FROM[in_dir][chosen_piece] # Direction it comes out of the chosen piece
                choices[(x, y)] = chosen_piece

                new_in_dir = OPPOSITE[chosen_dir]
                dx, dy = DIR_OFFSET[chosen_dir]
                new_x, new_y = x + dx, y + dy

                if self.grid[new_y][new_x] in ALL_POSSIBILITIES:
                    orig_x, orig_y, orig_in_dir = new_x, new_y, new_in_dir
                    orig_in_dir = new_in_dir
                    if (new_in_dir, (new_x, new_y)) in known_paths:
                        new_in_dir, (new_x, new_y), out_path_len = known_paths[(new_in_dir, (new_x, new_y))]

                        path_len += out_path_len
                        path.append((orig_in_dir, (orig_x, orig_y), ["X"], out_path_len))
                    else:
                        sub_path_len = 0
                        while self.grid[new_y][new_x] in ALL_POSSIBILITIES and (new_x, new_y) != (0, 0):
                            sub_path_len += 1
                            chosen_dir = FROM[new_in_dir][self.grid[new_y][new_x]]
                            dx, dy = DIR_OFFSET[chosen_dir]
                            new_x, new_y = new_x + dx, new_y + dy
                            new_in_dir = OPPOSITE[chosen_dir]

                        known_paths[(orig_in_dir, (orig_x, orig_y))] = (new_in_dir, (new_x, new_y), sub_path_len)
                        path_len += sub_path_len
                        path.append((orig_in_dir, (orig_x, orig_y), ["X"], sub_path_len))

                new_possible_directions = self.neighbor_possibilities(new_x, new_y, choices)
                path.append((new_in_dir, (new_x, new_y), list(new_possible_directions), 1))
                path_len += 1

        for (x, y), c in choices.items():
            self.grid[y][x] = c


    def cost(self) -> int:
        c = 0
        for y, row in enumerate(self.grid):
            for x, val in enumerate(row):
                if val in COSTS:
                    c += (1 + y + 1000 * x) * COSTS[val]
        return c


    def __repr__(self):
        return "\n".join("".join(x) for x in self.grid).translate(TILE_MAP)



def main(f: list[str], real: bool = False):
    g = Grid(f)
    g.reduce()

    #yield g
    yield g.cost()
    #g.search_reduce()
    g.test_reduce()
    #yield g
    #g.search_reduce()
    #yield g
    yield g.cost()
