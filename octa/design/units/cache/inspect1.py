import numpy as np, pandas as pd
from grow import grown
for seed in (2001, 57):
    state, nodes = grown(seed)
    print(seed, list(state.keys()))
    t = state["trees"][1]
    print(type(t), [k for k in dir(t) if not k.startswith("__")] if not isinstance(t, dict) else list(t.keys()))
    print({k: (v if not hasattr(v, "shape") else v.shape) for k, v in state["anat"].items() if k not in ("rays",)})
    print(nodes.columns.tolist(), len(nodes), nodes.attrs.keys())
    print(nodes.attrs["anat"])
    print(nodes.head())
    print(state["mesh"].keys())
    print(state["params"]["faz_radius"], state["anat"]["faz"])
