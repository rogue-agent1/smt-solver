#!/usr/bin/env python3
"""Simple SMT solver (SAT + linear arithmetic theory) — zero-dep."""

class LinearExpr:
    def __init__(self, coeffs=None, const=0):
        self.coeffs=coeffs or {}; self.const=const
    def __add__(self, other):
        if isinstance(other,(int,float)): return LinearExpr(dict(self.coeffs),self.const+other)
        c=dict(self.coeffs)
        for v,coeff in other.coeffs.items(): c[v]=c.get(v,0)+coeff
        return LinearExpr(c,self.const+other.const)
    def __sub__(self, other):
        if isinstance(other,(int,float)): return LinearExpr(dict(self.coeffs),self.const-other)
        c=dict(self.coeffs)
        for v,coeff in other.coeffs.items(): c[v]=c.get(v,0)-coeff
        return LinearExpr(c,self.const-other.const)
    def __mul__(self, scalar):
        return LinearExpr({v:c*scalar for v,c in self.coeffs.items()},self.const*scalar)

def Var(name): return LinearExpr({name:1})

class Constraint:
    def __init__(self, expr, op, bound):
        self.expr=expr; self.op=op; self.bound=bound
    def check(self, assignment):
        val=sum(c*assignment.get(v,0) for v,c in self.expr.coeffs.items())+self.expr.const
        if self.op=="<=": return val<=self.bound
        if self.op==">=": return val>=self.bound
        if self.op=="==": return abs(val-self.bound)<1e-9
        return False

def solve_smt(variables, constraints, domain=range(-10,11)):
    def backtrack(idx, assignment):
        if idx==len(variables):
            return all(c.check(assignment) for c in constraints)
        var=variables[idx]
        for val in domain:
            assignment[var]=val
            if all(c.check(assignment) for c in constraints if all(v in assignment for v in c.expr.coeffs)):
                if backtrack(idx+1,assignment): return True
        del assignment[var]; return False
    assignment={}
    if backtrack(0,assignment): return assignment
    return None

if __name__=="__main__":
    x,y,z=Var("x"),Var("y"),Var("z")
    constraints=[Constraint(x+y,"<=",10),Constraint(x-y,">=",2),Constraint(y+z,"==",7),Constraint(x,">=",0),Constraint(z,">=",0)]
    result=solve_smt(["x","y","z"],constraints)
    if result:
        print(f"Solution: {result}")
        for c in constraints:
            val=sum(co*result[v] for v,co in c.expr.coeffs.items())+c.expr.const
            print(f"  {val:.0f} {c.op} {c.bound}: {c.check(result)}")
    else: print("No solution")
