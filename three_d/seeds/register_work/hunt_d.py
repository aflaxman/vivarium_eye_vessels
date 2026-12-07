"""Hunt D: the tests (and sources) of the package in three trees, read as syntax trees: every whole number
that is given to a function that takes a seed, and every constant whose name says seed or eye."""
import ast
import json
import os
import sys
from collections import defaultdict

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
TREES = {
    "dev": "/home/user/vivarium_eye_vessels/",
    "merge_port": S + "wt/merge_port/",
    "truth_volume": S + "wt/truth_volume/",
}
EYE_CALLS = {"run", "init_state", "generate", "eye_anatomy", "of_seed", "Layers", "grow_eye", "seed_key", "scene_of",
             "build", "anatomy", "network_of", "field_of", "grow", "eye", "capillary_network", "build_field",
             "make_network", "wire", "beds", "check_field", "write_dataset", "truth_volume", "tube_field", "tubes"}
SCAN_CALLS = {"acquire", "draw", "check_scan", "plan", "strips", "strips_drawn", "texture", "reflectance", "zone_fields",
              "generator", "checked_seed", "speckle_normals", "project", "shot_of", "shots", "render"}
DRAW_CALLS = {"default_rng", "SeedSequence", "RandomState", "seed", "Random"}
ALL = EYE_CALLS | SCAN_CALLS | DRAW_CALLS


def value(node: ast.AST):
    """A whole number, a range or a tuple of whole numbers, as text; None for anything else."""
    try:
        got = ast.literal_eval(node)
    except Exception:
        got = None
    if isinstance(got, bool):
        return None
    if isinstance(got, int):
        return str(got) if got < 10**20 else f"~1e{len(str(got)) - 1}"
    if isinstance(got, (tuple, list)) and got and all(isinstance(g, int) and not isinstance(g, bool) for g in got):
        return "(" + ", ".join(str(g) if g < 10**20 else f"~1e{len(str(g)) - 1}" for g in got) + ")"
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "range":
        parts = [value(a) for a in node.args]
        if all(parts):
            return "range(" + ", ".join(parts) + ")"
    if isinstance(node, (ast.BinOp, ast.Starred, ast.Tuple, ast.List)):
        try:
            return ast.unparse(node)[:80] if any(isinstance(n, ast.Constant) and isinstance(n.value, int)
                                                 for n in ast.walk(node)) else None
        except Exception:
            return None
    return None


found: dict[tuple, list] = defaultdict(list)
for tree_name, root in TREES.items():
    for sub in ("tests", "src"):
        for folder, dirs, names in os.walk(root + sub):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
            for name in sorted(names):
                if not name.endswith(".py"):
                    continue
                path = os.path.join(folder, name)
                try:
                    tree = ast.parse(open(path, encoding="utf-8").read())
                except SyntaxError:
                    continue
                rel = path[len(root):]
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        func = node.func
                        fname = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
                        if fname in ALL:
                            kind = "eye?" if fname in EYE_CALLS else "scan?" if fname in SCAN_CALLS else "draw"
                            for i, arg in enumerate(node.args[:3]):
                                text = value(arg)
                                if text and (kind == "draw" or i <= 1):
                                    found[(rel, fname, kind, f"arg{i}", text)].append((tree_name, node.lineno))
                            for kw in node.keywords:
                                if kw.arg and ("seed" in kw.arg or "eye" in kw.arg):
                                    text = value(kw.value)
                                    if text:
                                        found[(rel, fname, kind, kw.arg, text)].append((tree_name, node.lineno))
                        elif fname == "parametrize" and node.args:
                            names_arg = node.args[0]
                            label = ast.unparse(names_arg)
                            if "seed" in label.lower() or "eye" in label.lower():
                                if len(node.args) > 1:
                                    try:
                                        text = ast.unparse(node.args[1])[:160]
                                    except Exception:
                                        text = "?"
                                    found[(rel, "parametrize", "param", label, text)].append((tree_name, node.lineno))
                        else:
                            for kw in node.keywords:
                                if kw.arg and (kw.arg in ("seed", "seeds", "eye", "eyes", "random_seed")):
                                    text = value(kw.value)
                                    if text:
                                        found[(rel, fname, "kw", kw.arg, text)].append((tree_name, node.lineno))
                    elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                        target = node.targets[0].id
                        if ("SEED" in target or "EYE" in target or "seed" in target or target in ("eye", "eyes")):
                            text = value(node.value)
                            if text:
                                found[(rel, "=", "const", target, text)].append((tree_name, node.lineno))
out = S + "three_d/seeds/register_work/hunt_d.json"
json.dump([[*k, v] for k, v in sorted(found.items())], open(out, "w"))
print(len(found), "distinct (file, call, argument, value)")
only = sys.argv[1] if len(sys.argv) > 1 else ""
for key, where in sorted(found.items()):
    rel, fname, kind, arg, text = key
    if only and only not in rel:
        continue
    trees = sorted({t for t, _ in where})
    first = where[0]
    print(f"{rel}:{first[1]} [{'/'.join(trees)}] {fname}({arg}={text}) {kind}")
