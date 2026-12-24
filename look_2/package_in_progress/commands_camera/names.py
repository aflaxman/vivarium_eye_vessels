"""Names that a source imports and does not use, or uses and does not have: names.py FILE [...]"""
import ast
import builtins
import sys
from pathlib import Path

for name in sys.argv[1:]:
    tree = ast.parse(Path(name).read_text())
    imported, used, defined = {}, set(), set(dir(builtins)) | {"__file__", "__doc__", "__name__"}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                imported[(alias.asname or alias.name).split(".")[0]] = node.lineno
        elif isinstance(node, ast.Name):
            (used if isinstance(node.ctx, ast.Load) else defined).add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            defined.add(node.name)
        elif isinstance(node, ast.arg):
            defined.add(node.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            defined.add(node.name)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            # annotations that are text
            pass
    text = Path(name).read_text()
    for one, line in imported.items():
        if one not in used and one != "annotations":
            print(f"{name}:{line}: {one} is imported and not used")
    for one in sorted(used - defined - set(imported)):
        print(f"{name}: {one} is used and not defined")
    # private functions and constants of the module that nothing in it uses
    top = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    top |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    top |= {n.target.id for n in tree.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)}
    for one in sorted(top):
        if one.startswith("_") and one not in used:
            print(f"{name}: {one} is defined and not used here")
