"""Check K2: every def, class and module-level name of the ten core files against the names that port_map.md holds."""
import ast
import re
import sys

proto, port_map = sys.argv[1], open(sys.argv[2]).read()
core = ["hashing", "tissue", "layers", "plan", "beds", "sprout", "bedgrow", "wire", "field", "assemble"]
words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", port_map))
total = 0
for name in core:
    tree = ast.parse(open(f"{proto}/{name}.py").read())
    missing, found, constants = [], 0, []

    def walk(node, prefix=""):
        global total
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.ClassDef, ast.Lambda)):
                if isinstance(child, ast.Lambda):
                    continue
                total += 1
                full = prefix + child.name
                (missing if child.name not in words else [None]).append((full, child.lineno))
                walk(child, full + ".")
            else:
                walk(child, prefix)

    walk(tree)
    for child in tree.body:  # module-level names
        if isinstance(child, ast.Assign):
            for target in child.targets:
                for n in ast.walk(target):
                    if isinstance(n, ast.Name) and n.id not in words:
                        constants.append((n.id, child.lineno))
    print(f"{name}.py: defs and classes without their name in the port map: {missing}")
    print(f"{' ' * len(name)}     module-level names without a mention: {constants}")
print("defs and classes in the ten files:", total)
