#!/usr/bin/env python3
"""prop_logic - Propositional logic: parse, truth tables, CNF, tautology check."""
import sys, argparse, re, itertools

class Expr:
    pass
class Var(Expr):
    def __init__(self, name): self.name = name
    def eval(self, env): return env.get(self.name, False)
    def __repr__(self): return self.name
    def variables(self): return {self.name}
class Not(Expr):
    def __init__(self, e): self.e = e
    def eval(self, env): return not self.e.eval(env)
    def __repr__(self): return f"~{self.e}"
    def variables(self): return self.e.variables()
class And(Expr):
    def __init__(self, a, b): self.a = a; self.b = b
    def eval(self, env): return self.a.eval(env) and self.b.eval(env)
    def __repr__(self): return f"({self.a} & {self.b})"
    def variables(self): return self.a.variables() | self.b.variables()
class Or(Expr):
    def __init__(self, a, b): self.a = a; self.b = b
    def eval(self, env): return self.a.eval(env) or self.b.eval(env)
    def __repr__(self): return f"({self.a} | {self.b})"
    def variables(self): return self.a.variables() | self.b.variables()
class Implies(Expr):
    def __init__(self, a, b): self.a = a; self.b = b
    def eval(self, env): return (not self.a.eval(env)) or self.b.eval(env)
    def __repr__(self): return f"({self.a} -> {self.b})"
    def variables(self): return self.a.variables() | self.b.variables()

def tokenize(s):
    tokens = re.findall(r'[a-zA-Z_]\w*|~|&|\||->|\(|\)', s)
    return tokens

def parse(tokens, pos=0):
    expr, pos = parse_implies(tokens, pos)
    return expr, pos

def parse_implies(tokens, pos):
    left, pos = parse_or(tokens, pos)
    if pos < len(tokens) and tokens[pos] == "->":
        right, pos = parse_implies(tokens, pos + 1)
        return Implies(left, right), pos
    return left, pos

def parse_or(tokens, pos):
    left, pos = parse_and(tokens, pos)
    while pos < len(tokens) and tokens[pos] == "|":
        right, pos = parse_and(tokens, pos + 1)
        left = Or(left, right)
    return left, pos

def parse_and(tokens, pos):
    left, pos = parse_not(tokens, pos)
    while pos < len(tokens) and tokens[pos] == "&":
        right, pos = parse_not(tokens, pos + 1)
        left = And(left, right)
    return left, pos

def parse_not(tokens, pos):
    if pos < len(tokens) and tokens[pos] == "~":
        e, pos = parse_not(tokens, pos + 1)
        return Not(e), pos
    return parse_atom(tokens, pos)

def parse_atom(tokens, pos):
    if tokens[pos] == "(":
        e, pos = parse(tokens, pos + 1)
        return e, pos + 1  # skip )
    return Var(tokens[pos]), pos + 1

def truth_table(expr):
    variables = sorted(expr.variables())
    rows = []
    for vals in itertools.product([False, True], repeat=len(variables)):
        env = dict(zip(variables, vals))
        result = expr.eval(env)
        rows.append((env, result))
    return variables, rows

def is_tautology(expr):
    _, rows = truth_table(expr)
    return all(r for _, r in rows)

def is_satisfiable(expr):
    _, rows = truth_table(expr)
    return any(r for _, r in rows)

def main():
    p = argparse.ArgumentParser(description="Propositional logic toolkit")
    sub = p.add_subparsers(dest="cmd")
    tt = sub.add_parser("table", help="Truth table")
    tt.add_argument("formula")
    tc = sub.add_parser("tautology", help="Check tautology")
    tc.add_argument("formula")
    sc = sub.add_parser("sat", help="Check satisfiability")
    sc.add_argument("formula")
    sub.add_parser("demo")
    args = p.parse_args()
    if args.cmd == "demo":
        formulas = ["p -> (q -> p)", "p | ~p", "p & ~p", "(p -> q) & (q -> r) -> (p -> r)"]
        for f in formulas:
            expr, _ = parse(tokenize(f))
            taut = is_tautology(expr)
            sat = is_satisfiable(expr)
            print(f"{f:40s} tautology={taut} sat={sat}")
    elif args.cmd in ("table", "tautology", "sat"):
        expr, _ = parse(tokenize(args.formula))
        if args.cmd == "table":
            vars_, rows = truth_table(expr)
            header = " | ".join(vars_ + ["Result"])
            print(header); print("-" * len(header))
            for env, result in rows:
                vals = " | ".join(("T" if env[v] else "F") for v in vars_)
                print(f"{vals} | {'T' if result else 'F'}")
        elif args.cmd == "tautology":
            print("TAUTOLOGY" if is_tautology(expr) else "NOT TAUTOLOGY")
        elif args.cmd == "sat":
            print("SATISFIABLE" if is_satisfiable(expr) else "UNSATISFIABLE")
    else: p.print_help()

if __name__ == "__main__":
    main()
