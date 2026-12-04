"""Grow eyes of a variant with the copy of the engine and keep growth state and node table in the form the
bed generator's grow.py reads: work/eyes/VARIANT/eye<seed>.pkl.

    py.sh code/keep_eye.py VARIANT SEED [SEED ...]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import scan  # noqa: E402

name = sys.argv[1]
variant = json.loads((HERE / "variants" / f"{name}.json").read_text())
for seed in [int(a) for a in sys.argv[2:]]:
    state, nodes, seconds = scan.grow(seed, variant, HERE / "work" / "eyes" / name)
    print(name, seed, "kept:", len(nodes), "rows,", int(state["step"]), "steps,", round(seconds, 1), "s", flush=True)
