"""What the code of each prototype is made of: size, functions, type hints, line lengths,
numbers written into the code, what it imports and what it reads of the engine.

    python static.py            writes static.json beside the designs
"""

from __future__ import annotations

import ast
import io
import json
import re
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
MODEL = {
    "mesh": ["build.py", "mesh.py", "layers.py", "trees.py", "hashing.py"],
    "units": ["field.py", "beds.py", "assemble.py", "layers.py", "plan.py", "tissue.py", "eyes.py"],
    "growth": ["beds.py", "layers.py", "hemo.py", "tissue.py"],
}
HELPERS = {"mesh": ["grow.py"], "units": ["grow.py", "make_networks.py"], "growth": ["grow_eye.py", "make_network.py"]}
PLAIN = {0, 1, 2, -1, 0.0, 1.0, 2.0, 0.5, -1.0, 3, 4, 10, 100, 1000, 1e3, 1e-3, 1e6, 1e-6, 1e-9, 1e-12, 2000.0, 1000.0, 360, 180, 90}


def code_lines(text: str) -> int:
    """Lines that hold code: not blank, not a comment, not part of a docstring."""
    doc_lines: set[int] = set()
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
                doc_lines.update(range(body[0].lineno, body[0].end_lineno + 1))
    comment_only: set[int] = set()
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.COMMENT and token.line.strip().startswith("#"):
            comment_only.add(token.start[0])
    count = 0
    for number, line in enumerate(text.splitlines(), 1):
        if line.strip() and number not in doc_lines and number not in comment_only:
            count += 1
    return count


def parameter_dicts(tree: ast.Module) -> dict[str, dict[str, int]]:
    """Module-level dictionaries and constants: names and how many numbers each holds."""
    out: dict[str, dict[str, int]] = {}

    def numbers(node: ast.AST) -> int:
        return sum(isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool) for n in ast.walk(node))

    for node in tree.body:
        target, value = None, None
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target, value = node.targets[0].id, node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            target, value = node.target.id, node.value
        if target is None or not target.isupper():
            continue
        entries: dict[str, int] = {}
        if isinstance(value, ast.Dict):
            for k, v in zip(value.keys, value.values):
                if isinstance(k, ast.Constant):
                    entries[str(k.value)] = numbers(v)
        elif isinstance(value, ast.Call) and getattr(value.func, "id", "") == "dict":
            for kw in value.keywords:
                entries[str(kw.arg)] = numbers(v := kw.value)
        else:
            count = numbers(value)
            if count:
                entries["(value)"] = count
        if entries:
            out[target] = entries
    return out


def analyse(path: Path) -> dict:
    text = path.read_text()
    tree = ast.parse(text)
    lines = text.splitlines()
    functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    lambdas = sum(isinstance(n, ast.Lambda) for n in ast.walk(tree))

    def hinted(fn: ast.FunctionDef) -> bool:
        args = fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
        args = [a for a in args if a.arg not in ("self", "cls")]
        extra = [a for a in (fn.args.vararg, fn.args.kwarg) if a is not None]
        return fn.returns is not None and all(a.annotation is not None for a in args + extra)

    longest = sorted(((fn.end_lineno - fn.lineno + 1, fn.name) for fn in functions), reverse=True)[:5]
    nested = 0
    for fn in functions:
        nested += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(fn)) - 1
    # numbers written into the code, outside the module-level parameter dictionaries and constants
    top_level_constant_nodes: set[int] = set()
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            for n in ast.walk(node):
                top_level_constant_nodes.add(id(n))
    magic, magic_values = 0, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool) and id(node) not in top_level_constant_nodes:
            if node.value in PLAIN or (isinstance(node.value, int) and abs(node.value) <= 12):
                continue
            magic += 1
            magic_values[repr(node.value)] = magic_values.get(repr(node.value), 0) + 1
    floats_in_code = sum(
        isinstance(n, ast.Constant) and isinstance(n.value, float) and id(n) not in top_level_constant_nodes and n.value not in PLAIN for n in ast.walk(tree)
    )
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    private = sorted(set(re.findall(r"\b(?:plexus|geometry|network)\._[a-zA-Z_]+", text)))
    state_keys = sorted(set(re.findall(r"state\[\"([a-z_]+)\"\](?:\[\"?([A-Za-z_]+)\"?\])?", text)))
    anat_keys = sorted(set(re.findall(r"anat\[\"([a-z_]+)\"\](?:\[\"([a-z_]+)\"\])?", text)))
    tree_attrs = sorted(set(re.findall(r"\btree\.([a-z_]+)|trees\"\]\[[A-Z]+\]\.([a-z_]+)", text)))
    return dict(
        lines=len(lines),
        code_lines=code_lines(text),
        longer_than_94=sum(len(line) > 94 for line in lines),
        longest_line=max(len(line) for line in lines),
        functions=len(functions),
        functions_fully_hinted=sum(hinted(fn) for fn in functions),
        nested_functions=nested,
        lambdas=lambdas,
        longest_functions=[dict(lines=n, name=name) for n, name in longest],
        numbers_in_code_outside_parameters=magic,
        floats_in_code_outside_parameters=floats_in_code,
        most_common_numbers_in_code=sorted(magic_values.items(), key=lambda kv: -kv[1])[:12],
        parameter_dictionaries=parameter_dicts(tree),
        imports=sorted(imports),
        engine_private_names=private,
        state_entries=[list(k) for k in state_keys],
        anat_entries=[list(k) for k in anat_keys],
        tree_attributes=sorted({a or b for a, b in tree_attrs}),
    )


def main() -> None:
    out: dict = {}
    for design, files in MODEL.items():
        proto = HERE / design / "proto"
        per_file = {name: analyse(proto / name) for name in files}
        helpers = {name: analyse(proto / name) for name in HELPERS[design]}
        others = sorted(p.name for p in proto.glob("*.py") if p.name not in files and p.name not in HELPERS[design])
        other_lines = sum(len((proto / name).read_text().splitlines()) for name in others)
        total = {
            key: sum(f[key] for f in per_file.values())
            for key in ("lines", "code_lines", "longer_than_94", "functions", "functions_fully_hinted", "nested_functions", "lambdas", "numbers_in_code_outside_parameters", "floats_in_code_outside_parameters")
        }
        named = {name: sum(len(d) for d in f["parameter_dictionaries"].values()) for name, f in per_file.items()}
        values = {name: sum(sum(d.values()) for d in f["parameter_dictionaries"].values()) for name, f in per_file.items()}
        total["named_parameters_and_constants"] = sum(named.values())
        total["numbers_in_parameters_and_constants"] = sum(values.values())
        total["imports"] = sorted(set().union(*(f["imports"] for f in per_file.values())))
        total["engine_private_names"] = sorted(set().union(*(f["engine_private_names"] for f in per_file.values())))
        out[design] = dict(model=per_file, total=total, helpers=helpers, measurement_and_pictures=dict(files=others, lines=other_lines))
    (HERE / "static.json").write_text(json.dumps(out, indent=1) + "\n")
    for design, d in out.items():
        print(design, json.dumps(d["total"]))
        for name, f in d["model"].items():
            print("   ", name, f["lines"], f["code_lines"], "fn", f["functions"], "hinted", f["functions_fully_hinted"], "long", f["longer_than_94"], "magic", f["numbers_in_code_outside_parameters"],
                  "private", f["engine_private_names"], "state", f["state_entries"], "anat", f["anat_entries"])
            print("        longest:", f["longest_functions"][:3])
        print("    other files:", d["measurement_and_pictures"])


if __name__ == "__main__":
    main()
