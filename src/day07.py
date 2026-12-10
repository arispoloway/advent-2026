from typing import Generic, Protocol, Self, TypeVar
import math

# My original solution just use numpy with something like linsolve, but then I went
# back to school and learned about gaussian elimination again and rolled my own thing
# that resembles it (ish)


class LinearArith(Protocol):
    def __add__(self, other: Self) -> Self: ...
    def __mul__(self, other: int) -> Self: ...
    def __truediv__(self, other: int) -> Self: ...


T = TypeVar("T", bound=LinearArith)


class Eq[T]:
    def __init__(self, lhs: dict[str, int], rhs: T):
        self.lhs: dict[str, int] = lhs
        self.rhs: T = rhs

    def scale(self, scale_amount: int) -> "Eq":
        return Eq[T](
            {v: val * scale_amount for v, val in self.lhs.items()},
            self.rhs * scale_amount,
        )

    def scale_mut(self, scale_amount: int):
        for key, val in self.lhs.items():
            self.lhs[key] = val * scale_amount
        self.rhs *= scale_amount

    def sum_mut(self, eq: "Eq"):
        for var, amount in eq.lhs.items():
            s = self.lhs.get(var, 0) + amount
            if s == 0:
                del self.lhs[var]
            else:
                self.lhs[var] = s
        self.rhs += eq.rhs


class EqSystem(Generic[T]):
    def __init__(self):
        self._eqs: list[Eq[T]] = []
        self._reduced = False

    def add_eq(self, lhs: dict[str, int], rhs: T):
        self._eqs.append(Eq[T](lhs, rhs))

    def reduce(self):
        # Implement my own form of gaussian elimination
        chosen_eqs: set[Eq[T]] = set()
        for var in set(k for eq in self._eqs for k in eq.lhs.keys()):
            chosen_eq: Eq[T] | None = next(
                (eq for eq in self._eqs if var in eq.lhs and eq not in chosen_eqs), None
            )
            if chosen_eq is None:
                continue
            chosen_eqs.add(chosen_eq)

            for eq in self._eqs:
                # For each other equation containing this var
                if var in eq.lhs and eq != chosen_eq:
                    # Figure out the values that we can scale the equations by to get them to cancel out
                    # Rather than forcing everything to a scale of 1 and dealing with division, we use LCM
                    # and blow everything up
                    chosen_eq_val = chosen_eq.lhs[var]
                    eq_val = eq.lhs[var]
                    lcm = math.lcm(chosen_eq_val, eq_val)
                    chosen_eq_scale = -lcm // chosen_eq_val
                    eq_scale = lcm // eq_val

                    # Mutate the non-pivot equations by the correct scale factors
                    eq.scale_mut(eq_scale)
                    eq.sum_mut(chosen_eq.scale(chosen_eq_scale))
        self._reduced = True

    def find_value(self, var: str) -> T | None:
        if not self._reduced:
            self.reduce()

        for eq in self._eqs:
            if var in eq.lhs and len(eq.lhs) == 1:
                return eq.rhs / eq.lhs[var]


def format_complex(c: complex) -> str:
    return f"{round(c.real)},{round(c.imag)}"


def main(f: list[str], real: bool = False):
    system: EqSystem[complex] = EqSystem()

    for line in f:
        if " is at " in line:
            target, coords = line.split(" is at ")
            x, y = map(int, coords.split(","))
            system.add_eq({target: 1}, complex(x, y))
        elif " from " in line:
            target, offset_clause = line.split(" is ")
            coords, ref = offset_clause.split(" from ")
            x, y = map(int, coords.split(","))
            system.add_eq({target: 1, ref: -1}, complex(x, y))
        elif " is between " in line:
            target, between_clause = line.split(" is between ")
            p1, p2 = between_clause.split(" and ")
            system.add_eq({p1: 1, p2: 1, target: -2}, complex())
        else:
            raise RuntimeError("boom")

    shovel = system.find_value("SHOVEL")
    if shovel:
        yield format_complex(shovel)
    x = system.find_value("X")
    if x:
        yield format_complex(x)
