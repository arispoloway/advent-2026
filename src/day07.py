import math

# My original solution just use numpy with something like linsolve, but then I went
# back to school and learned about gaussian elimination again and rolled my own thing
# that resembles it (ish)


class Eq:
    def __init__(self, lhs: dict[str, int], rhs: complex):
        self.lhs: dict[str, int] = lhs
        self.rhs: complex = rhs

    def scale(self, scale_amount: int) -> "Eq":
        return Eq(
            {v: val * scale_amount for v, val in self.lhs.items()},
            self.rhs * scale_amount,
        )

    def scale_mut(self, scale_amount: int):
        self.lhs = {v: val * scale_amount for v, val in self.lhs.items()}
        self.rhs *= scale_amount

    def sum_mut(self, eq: "Eq"):
        vars = set()
        vars.update(eq.lhs.keys())
        vars.update(self.lhs.keys())

        lhs = {}
        for var in vars:
            s = self.lhs.get(var, 0) + eq.lhs.get(var, 0)
            if s != 0:
                lhs[var] = s

        self.lhs = lhs
        self.rhs += eq.rhs


def find_value(eqns: list[Eq], var: str) -> complex | None:
    for eq in eqns:
        if var in eq.lhs and len(eq.lhs) == 1:
            return eq.rhs / eq.lhs[var]


def format_complex(c: complex) -> str:
    return f"{round(c.real)},{round(c.imag)}"


def main(f: list[str], real: bool = False):
    eqns: list[Eq] = []

    for line in f:
        if " is at " in line:
            target, coords = line.split(" is at ")
            x, y = map(int, coords.split(","))
            eqns.append(Eq({target: 1}, complex(x, y)))
        elif " from " in line:
            target, offset_clause = line.split(" is ")
            coords, ref = offset_clause.split(" from ")
            x, y = map(int, coords.split(","))
            eqns.append(Eq({target: 1, ref: -1}, complex(x, y)))
        elif " is between " in line:
            target, between_clause = line.split(" is between ")
            p1, p2 = between_clause.split(" and ")
            eqns.append(Eq({p1: 1, p2: 1, target: -2}, complex()))
        else:
            raise RuntimeError("boom")

    # Implement my own form of gaussian elimination
    chosen_eqs: set[Eq] = set()
    for var in set(k for eq in eqns for k in eq.lhs.keys()):
        chosen_eq: Eq | None = next(
            (eq for eq in eqns if var in eq.lhs and eq not in chosen_eqs), None
        )
        if chosen_eq is None:
            continue
        chosen_eqs.add(chosen_eq)

        for eq in eqns:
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

    shovel = find_value(eqns, "SHOVEL")
    if shovel:
        yield format_complex(shovel)
    x = find_value(eqns, "X")
    if x:
        yield format_complex(x)
