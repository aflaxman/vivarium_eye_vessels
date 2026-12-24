"""Files whose code (without docstrings and comments) differs: python code_only.py A B"""
import ast, sys
from pathlib import Path
def bare(p):
    t = ast.parse(p.read_text())
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str): n.body = n.body[1:] or [ast.Pass()]
    return ast.dump(t, include_attributes=False), {n.name: ast.unparse(n) for n in ast.walk(t) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
for f in sorted(Path(sys.argv[1]).glob("*.py")):
    g = Path(sys.argv[2]) / f.name; (a, x), (b, y) = bare(f), bare(g)
    if a != b: print(f.name, "differs in:", [n for n in sorted(set(x) | set(y)) if x.get(n) != y.get(n)])
