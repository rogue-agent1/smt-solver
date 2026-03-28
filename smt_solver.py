#!/usr/bin/env python3
"""smt_solver - SMT solver for linear integer arithmetic."""
import argparse, re, sys
from itertools import product

def parse_constraint(s):
    """Parse 'x + 2*y <= 10' style constraints."""
    s = s.strip()
    for op in ["<=", ">=", "!=", "==", "<", ">", "="]:
        if op in s:
            left, right = s.split(op, 1)
            return left.strip(), op if op != "=" else "==", right.strip()
    return s, "==", "0"

def eval_expr(expr, assignment):
    expr = expr.strip()
    for var, val in sorted(assignment.items(), key=lambda x: -len(x[0])):
        expr = expr.replace(var, str(val))
    expr = re.sub(r"(\d+)\s*\*\s*(\d+)", lambda m: str(int(m.group(1))*int(m.group(2))), expr)
    try: return eval(expr)
    except: return None

def check(constraints, assignment):
    for left, op, right in constraints:
        lv = eval_expr(left, assignment)
        rv = eval_expr(right, assignment)
        if lv is None or rv is None: return False
        if op == "<=" and not (lv <= rv): return False
        if op == ">=" and not (lv >= rv): return False
        if op == "<" and not (lv < rv): return False
        if op == ">" and not (lv > rv): return False
        if op == "==" and not (lv == rv): return False
        if op == "!=" and not (lv != rv): return False
    return True

def solve(constraints, variables, domain=(-10, 10)):
    lo, hi = domain
    for vals in product(range(lo, hi+1), repeat=len(variables)):
        assignment = dict(zip(variables, vals))
        if check(constraints, assignment):
            return assignment
    return None

def main():
    p = argparse.ArgumentParser(description="SMT solver (linear integer arithmetic)")
    p.add_argument("constraints", nargs="*", help="Constraints like 'x + y <= 10'")
    p.add_argument("-v","--vars", help="Variables (comma-separated)")
    p.add_argument("-r","--range", default="-10,10")
    p.add_argument("--demo", action="store_true")
    a = p.parse_args()
    if a.demo:
        raw = ["x + y <= 10", "x >= 3", "y >= 4", "x + 2*y >= 12"]
        variables = ["x", "y"]
    else:
        raw = a.constraints
        variables = a.vars.split(",") if a.vars else sorted(set(re.findall(r"[a-z]+", " ".join(raw))))
    constraints = [parse_constraint(c) for c in raw]
    lo, hi = map(int, a.range.split(","))
    print(f"Variables: {variables}")
    print(f"Constraints: {raw}")
    result = solve(constraints, variables, (lo, hi))
    if result:
        print(f"\nSAT: {result}")
    else:
        print(f"\nUNSAT (in range [{lo},{hi}])")

if __name__ == "__main__": main()
