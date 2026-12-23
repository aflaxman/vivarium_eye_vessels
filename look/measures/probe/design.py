"""Runs of a random design about a centre: settings drawn, one eye each, numbers kept.

    python design.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS

DESIGN.json: {"base": SETTINGS.json, "camera": .., "low": .., "high": .., "eyes": [..], "seed": ..,
"spread": 1.0, "vary": {name: [how, centre, sd, least, most]}} with how "lin" or "log".
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def settings_of(base: dict, x: dict[str, float]) -> tuple[dict, float]:
    """The settings of the generator and the share of the deeper beds."""
    s = dict(base)
    for name, value in x.items():
        if name == "dim":
            continue
        if name == "deg_low":
            s["self_deg"] = [value, s["self_deg"][1]]
        elif name == "deg_high":
            s["self_deg"] = [s["self_deg"][0], value]
        elif name == "dash_low":
            s["dash_signal"] = [value, 1.0]
        elif name == "sleeve":
            s["sleeve_artery"], s["sleeve_vein"] = value, 0.75 * value
        elif name == "arrive_wide":
            s["arrive_um"] = [8.4 * value, 12.0 * value]
        elif name == "clear":
            s["self_clear"] = [value, 1.6 * value]
        else:
            s[name] = value
    if s["self_deg"][1] < s["self_deg"][0] + 4.0:
        s["self_deg"] = [s["self_deg"][0], s["self_deg"][0] + 4.0]
    return s, float(x.get("dim", 0.5))


def draw(design: dict, k: int) -> dict[str, float]:
    rng = np.random.default_rng([int(design["seed"]), k])
    out = {}
    for name, (how, centre, sd, least, most) in design["vary"].items():
        z = float(np.clip(rng.standard_normal(), -2.2, 2.2)) * design.get("spread", 1.0)
        v = centre + sd * z if how == "lin" else centre * float(np.exp(sd * z))
        out[name] = float(np.clip(v, least, most))
    return out


def main() -> None:
    design = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    folder = Path(sys.argv[2])
    first, last, worker, workers = (int(v) for v in sys.argv[3:7])
    folder.mkdir(parents=True, exist_ok=True)
    base = json.loads(Path(design["base"]).read_text(encoding="utf-8"))
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}.json").exists():
            continue
        x = draw(design, k)
        eye = design["eyes"][int(np.random.default_rng([int(design["seed"]), k, 1]).integers(len(design["eyes"])))]
        s, dim = settings_of(base, x)
        s["seed"] = 1000 + k
        given = folder / f"{k}.settings.json"
        given.write_text(json.dumps(s), encoding="utf-8")
        began = time.time()
        done = subprocess.run(
            ["nice", "-n", "8", "/opt/vev/bin/python", "-B", str(HERE / "one_run.py"), str(given), str(eye), f"{dim:.4f}", str(design["low"]),
             str(design["high"]), design["camera"], str(HERE / f"work_{folder.name}_{k}"), str(folder / f"{k}.tmp"), str(folder / f"{k}.png")],
            capture_output=True, text=True,
        )
        given.unlink()
        if done.returncode:
            (folder / f"{k}.failed.txt").write_text(done.stdout[-500:] + done.stderr[-900:], encoding="utf-8")
            subprocess.run(["rm", "-rf", str(HERE / f"work_{folder.name}_{k}")])
            continue
        found = json.loads((folder / f"{k}.tmp").read_text(encoding="utf-8"))
        (folder / f"{k}.tmp").unlink()
        found.update(k=k, x=x, seconds=round(time.time() - began, 1))
        (folder / f"{k}.json").write_text(json.dumps(found), encoding="utf-8")


if __name__ == "__main__":
    main()
