#!/usr/bin/env python3
"""SMT Solver — SAT + Theory of Linear Integer Arithmetic (simplified)."""

class LIASolver:
    """Theory solver for linear integer arithmetic: ax + by + ... ≤ c"""
    def __init__(self):
        self.bounds = {}  # var -> (lower, upper)
    
    def add_bound(self, var, lo=None, hi=None):
        cur_lo, cur_hi = self.bounds.get(var, (float('-inf'), float('inf')))
        if lo is not None: cur_lo = max(cur_lo, lo)
        if hi is not None: cur_hi = min(cur_hi, hi)
        self.bounds[var] = (cur_lo, cur_hi)
        return cur_lo <= cur_hi
    
    def check(self):
        for var, (lo, hi) in self.bounds.items():
            if lo > hi: return False, var
        return True, None
    
    def model(self):
        result = {}
        for var, (lo, hi) in self.bounds.items():
            if lo == float('-inf'): result[var] = int(hi) if hi != float('inf') else 0
            else: result[var] = int(lo) if lo == int(lo) else int(lo) + 1
        return result

class SMTSolver:
    def __init__(self):
        self.bool_clauses = []  # CNF for boolean structure
        self.theory_atoms = {}  # atom_id -> (var, op, value)
        self._next_atom = 1
    
    def declare_int(self, name): return name
    
    def less_eq(self, var, val):
        aid = self._next_atom; self._next_atom += 1
        self.theory_atoms[aid] = (var, '<=', val)
        return aid
    
    def greater_eq(self, var, val):
        aid = self._next_atom; self._next_atom += 1
        self.theory_atoms[aid] = (var, '>=', val)
        return aid
    
    def add_clause(self, lits):
        self.bool_clauses.append(lits)
    
    def solve(self):
        # Simple DPLL + theory check
        assignment = {}
        return self._dpll(assignment, list(range(1, self._next_atom)))
    
    def _dpll(self, assignment, unassigned):
        # Unit propagation
        for clause in self.bool_clauses:
            unset = [l for l in clause if abs(l) not in assignment]
            satisfied = any((assignment.get(abs(l), None) == (l > 0)) for l in clause)
            if satisfied: continue
            falsified = all(abs(l) in assignment and assignment[abs(l)] != (l > 0) for l in clause)
            if falsified: return None
            if len(unset) == 1:
                lit = unset[0]
                assignment[abs(lit)] = lit > 0
                unassigned = [v for v in unassigned if v != abs(lit)]
        
        # Theory check
        lia = LIASolver()
        for atom_id, val in assignment.items():
            if atom_id in self.theory_atoms:
                var, op, bound = self.theory_atoms[atom_id]
                if val:
                    ok = lia.add_bound(var, hi=bound if op == '<=' else None, lo=bound if op == '>=' else None)
                else:
                    ok = lia.add_bound(var, lo=bound+1 if op == '<=' else None, hi=bound-1 if op == '>=' else None)
                if not ok: return None
        
        if not unassigned:
            sat, _ = lia.check()
            return lia.model() if sat else None
        
        var = unassigned[0]; rest = unassigned[1:]
        for val in [True, False]:
            a = dict(assignment); a[var] = val
            result = self._dpll(a, rest)
            if result is not None: return result
        return None

if __name__ == "__main__":
    smt = SMTSolver()
    x = smt.declare_int("x")
    a1 = smt.greater_eq(x, 5)   # x >= 5
    a2 = smt.less_eq(x, 10)     # x <= 10
    smt.add_clause([a1])         # must have x >= 5
    smt.add_clause([a2])         # must have x <= 10
    result = smt.solve()
    print(f"x ∈ [5,10]: {result}")
    
    smt2 = SMTSolver()
    y = smt2.declare_int("y")
    b1 = smt2.greater_eq(y, 10)
    b2 = smt2.less_eq(y, 5)
    smt2.add_clause([b1]); smt2.add_clause([b2])
    print(f"y >= 10 ∧ y <= 5: {smt2.solve()}")
