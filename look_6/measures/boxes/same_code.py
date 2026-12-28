"""Do the sources that these scripts import (src_as_read) and those of the worktree now hold the
same code? Every module is parsed, its docstrings are taken out, and the two trees are compared."""
import ast
import sys
from pathlib import Path

HERE = Path(__file__).parent / "src_as_read"
THERE = Path("SCRATCH/wt/src")


def code(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) and isinstance(first.value.value, str):
                node.body = node.body[1:]
    return ast.dump(tree)


here = {p.relative_to(HERE) for p in HERE.rglob("*.py")}
there = {p.relative_to(THERE) for p in THERE.rglob("*.py")}
print("modules in the one alone:", sorted(map(str, here ^ there)) or "none")
text, other = [], []
for p in sorted(here & there):
    if (HERE / p).read_bytes() != (THERE / p).read_bytes():
        (text if code(HERE / p) == code(THERE / p) else other).append(str(p))
print("other bytes, the same code but for docstrings and comments:", text or "none")
print("other code:", other or "none")
