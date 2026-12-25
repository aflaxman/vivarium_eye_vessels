"""Names that a file imports or defines at its top and never uses: python unused.py FILES"""
import ast, sys
from pathlib import Path
for name in sys.argv[1:]:
    tree = ast.parse(Path(name).read_text(encoding="utf-8"))
    imported = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for one in node.names:
                imported[(one.asname or one.name).split(".")[0]] = node.lineno
    top = {n.name: n.lineno for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith(("test_", "Test"))}
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.value.id for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
    names = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    for k, line in sorted({**imported, **top}.items(), key=lambda x: x[1]):
        if k not in used and k not in names and k != "annotations":
            print(f"{name}:{line}: {k} is not used")
