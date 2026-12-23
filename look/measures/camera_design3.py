"""Many cameras on a few networks that are built once.

    python camera_design.py nets SETTINGS.json FOLDER EYE ...       build and keep the networks
    python camera_design.py runs DESIGN.json FOLDER NETS FIRST LAST WORKER WORKERS
"""
from __future__ import annotations

import json
import pickle
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(T))
sys.path.insert(0, str(T / "probe"))

import chain  # noqa: E402


def main() -> None:
    if sys.argv[1] == "nets":
        s, folder = json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])
        folder.mkdir(parents=True, exist_ok=True)
        for eye in sys.argv[4:]:
            made = chain.built(eye, s)
            (folder / f"{eye}.pkl").write_bytes(pickle.dumps(made, protocol=5))
            print(eye, len(made[1]), "pieces", flush=True)
        return
    from design_port5 import draw, settings_of
    from make_tiles import grey
    from numbers6 import numbers6 as numbers3

    design = json.loads(Path(sys.argv[2]).read_text())
    folder, nets = Path(sys.argv[3]), Path(sys.argv[4])
    first, last, worker, workers = (int(v) for v in sys.argv[5:9])
    folder.mkdir(parents=True, exist_ok=True)
    reference = grey(str(T.parent / "controls_19" / "terheyden.png"))
    kept: dict = {}
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}.json").exists():
            continue
        x = draw(design, k)
        eye = design["eyes"][int(np.random.default_rng([int(design["seed"]), k, 1]).integers(len(design["eyes"])))]
        if eye not in kept:
            kept[eye] = pickle.loads((nets / f"{eye}.pkl").read_bytes())
        began = time.time()
        try:
            s = settings_of(design["base"], x)
            raw = chain.as_print(chain.scanned(kept[eye], s, 1000 + k))
            Image.fromarray(raw).save(folder / f"{k}.png")
            found = {"eye": eye, "numbers": numbers3(raw, reference), "k": k, "x": x, "seconds": round(time.time() - began, 1)}
            (folder / f"{k}.json").write_text(json.dumps(found), encoding="utf-8")
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:], encoding="utf-8")


if __name__ == "__main__":
    main()
