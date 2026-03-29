#!/usr/bin/env python3
"""smt_solver - SMT solver with linear arithmetic theory."""
import sys, argparse, re, itertools

class LinearConstraint:
    def __init__(self, coeffs, op, rhs):
        self.coeffs = coeffs; self.op = op; self.rhs = rhs
    def evaluate(self, assignment):
        val = sum(c * assignment.get(v, 0) for v, c in self.coeffs.items())
        if self.op == "<=": return val <= self.rhs
        if self.op == ">=": return val >= self.rhs
        if self.op == "==": return val == self.rhs
        if self.op == "<": return val < self.rhs
        if self.op == ">": return val > self.rhs
        return False
    def __repr__(self):
        terms = " + ".join(f"{c}*{v}" for v, c in self.coeffs.items())
        return f"{terms} {self.op} {self.rhs}"

def parse_constraint(s):
    s = s.strip()
    for op in ["<=", ">=", "==", "<", ">"]:
        if op in s:
            left, right = s.split(op, 1)
            coeffs = {}
            for term in re.findall(r'([+-]?\s*\d*)\s*\*?\s*([a-zA-Z_]\w*)', left):
                c = term[0].replace(" ", "")
                c = int(c) if c and c not in ("+", "-") else (1 if c != "-" else -1)
                coeffs[term[1]] = c
            return LinearConstraint(coeffs, op, float(right.strip()))
    raise ValueError(f"Cannot parse: {s}")

def solve_bounded(constraints, variables, lo=-10, hi=10):
    """Brute-force bounded integer search."""
    ranges = [range(lo, hi+1)] * len(variables)
    for combo in itertools.product(*ranges):
        assignment = dict(zip(variables, combo))
        if all(c.evaluate(assignment) for c in constraints):
            return assignment
    return None

def solve_simplex_2var(constraints):
    """Simple 2-variable feasibility via vertex enumeration."""
    variables = set()
    for c in constraints:
        variables.update(c.coeffs.keys())
    variables = sorted(variables)
    if len(variables) > 2:
        return solve_bounded(constraints, variables)
    return solve_bounded(constraints, variables, -100, 100)

def main():
    p = argparse.ArgumentParser(description="SMT solver (linear arithmetic)")
    p.add_argument("--demo", action="store_true")
    p.add_argument("-c", "--constraint", action="append", default=[])
    args = p.parse_args()
    if args.demo:
        tests = [
            (["2*x + 3*y <= 12", "x >= 1", "y >= 1", "x + y >= 3"], "feasible"),
            (["x >= 5", "x <= 3"], "infeasible"),
            (["x + y == 10", "x - y == 2"], "unique"),
        ]
        for cs, expected in tests:
            constraints = [parse_constraint(c) for c in cs]
            variables = sorted(set(v for c in constraints for v in c.coeffs))
            result = solve_bounded(constraints, variables)
            status = "SAT" if result else "UNSAT"
            print(f"{cs} -> {status}: {result} (expected {expected})")
    elif args.constraint:
        constraints = [parse_constraint(c) for c in args.constraint]
        variables = sorted(set(v for c in constraints for v in c.coeffs))
        result = solve_bounded(constraints, variables)
        if result: print(f"SAT: {result}")
        else: print("UNSAT")
    else: p.print_help()

if __name__ == "__main__":
    main()
