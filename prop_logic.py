#!/usr/bin/env python3
"""prop_logic: Propositional logic with truth tables and simplification."""
import sys, itertools

class Expr:
    pass
class Var(Expr):
    def __init__(self, name): self.name = name
    def __repr__(self): return self.name
    def evaluate(self, env): return env[self.name]
    def variables(self): return {self.name}
class Not(Expr):
    def __init__(self, expr): self.expr = expr
    def __repr__(self): return f"!{self.expr}"
    def evaluate(self, env): return not self.expr.evaluate(env)
    def variables(self): return self.expr.variables()
class And(Expr):
    def __init__(self, left, right): self.left = left; self.right = right
    def __repr__(self): return f"({self.left} & {self.right})"
    def evaluate(self, env): return self.left.evaluate(env) and self.right.evaluate(env)
    def variables(self): return self.left.variables() | self.right.variables()
class Or(Expr):
    def __init__(self, left, right): self.left = left; self.right = right
    def __repr__(self): return f"({self.left} | {self.right})"
    def evaluate(self, env): return self.left.evaluate(env) or self.right.evaluate(env)
    def variables(self): return self.left.variables() | self.right.variables()
class Implies(Expr):
    def __init__(self, left, right): self.left = left; self.right = right
    def __repr__(self): return f"({self.left} -> {self.right})"
    def evaluate(self, env): return (not self.left.evaluate(env)) or self.right.evaluate(env)
    def variables(self): return self.left.variables() | self.right.variables()

def truth_table(expr):
    vars_ = sorted(expr.variables())
    table = []
    for vals in itertools.product([False, True], repeat=len(vars_)):
        env = dict(zip(vars_, vals))
        result = expr.evaluate(env)
        table.append((dict(env), result))
    return table

def is_tautology(expr):
    return all(result for _, result in truth_table(expr))

def is_satisfiable(expr):
    return any(result for _, result in truth_table(expr))

def is_contradiction(expr):
    return not is_satisfiable(expr)

def to_cnf(expr):
    # Simple: eliminate implies, push NOT inward, distribute OR over AND
    expr = _elim_implies(expr)
    expr = _push_not(expr)
    expr = _distribute(expr)
    return expr

def _elim_implies(e):
    if isinstance(e, Var): return e
    if isinstance(e, Not): return Not(_elim_implies(e.expr))
    if isinstance(e, And): return And(_elim_implies(e.left), _elim_implies(e.right))
    if isinstance(e, Or): return Or(_elim_implies(e.left), _elim_implies(e.right))
    if isinstance(e, Implies): return Or(Not(_elim_implies(e.left)), _elim_implies(e.right))
    return e

def _push_not(e):
    if isinstance(e, Var): return e
    if isinstance(e, Not):
        inner = e.expr
        if isinstance(inner, Not): return _push_not(inner.expr)
        if isinstance(inner, And): return Or(_push_not(Not(inner.left)), _push_not(Not(inner.right)))
        if isinstance(inner, Or): return And(_push_not(Not(inner.left)), _push_not(Not(inner.right)))
        return Not(_push_not(inner))
    if isinstance(e, And): return And(_push_not(e.left), _push_not(e.right))
    if isinstance(e, Or): return Or(_push_not(e.left), _push_not(e.right))
    return e

def _distribute(e):
    if isinstance(e, And): return And(_distribute(e.left), _distribute(e.right))
    if isinstance(e, Or):
        l, r = _distribute(e.left), _distribute(e.right)
        if isinstance(l, And): return And(_distribute(Or(l.left, r)), _distribute(Or(l.right, r)))
        if isinstance(r, And): return And(_distribute(Or(l, r.left)), _distribute(Or(l, r.right)))
        return Or(l, r)
    return e

def test():
    p, q = Var("p"), Var("q")
    # Tautology: p | !p
    assert is_tautology(Or(p, Not(p)))
    # Not tautology
    assert not is_tautology(And(p, q))
    # Satisfiable
    assert is_satisfiable(And(p, q))
    # Contradiction
    assert is_contradiction(And(p, Not(p)))
    # Implies
    impl = Implies(p, q)
    tt = truth_table(impl)
    assert len(tt) == 4
    # Only false when p=T, q=F
    for env, result in tt:
        if env["p"] and not env["q"]:
            assert not result
        else:
            assert result
    # De Morgan
    assert is_tautology(Implies(Not(And(p, q)), Or(Not(p), Not(q))))
    assert is_tautology(Implies(Or(Not(p), Not(q)), Not(And(p, q))))
    # CNF
    cnf = to_cnf(Implies(p, q))
    for env, result in truth_table(cnf):
        expected = (not env["p"]) or env["q"]
        assert result == expected
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: prop_logic.py test")
