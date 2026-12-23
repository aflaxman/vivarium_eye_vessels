"""One picture of one setting on one eye: built, scanned, sent the way of a print, put into numbers.

    python one_run.py SETTINGS.json EYE DIM LOW HIGH CAMERA WORK OUT.json [PICTURE.png]
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
C = N / "capillary_look"
T = C / "tiles"
SRC = str(N / "wt" / "look_sum" / "src")
sys.path.insert(0, str(T))
PY = ["/opt/vev/bin/python", "-I", "-B"]


def run(*args: str) -> None:
    done = subprocess.run([*PY, *args], capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if done.returncode:
        raise SystemExit(f"{args[0]} ended with {done.returncode}: {done.stderr[-600:]}")


def picture_of(settings: str, eye: str, dim: str, low: str, high: str, camera: str, work: Path) -> np.ndarray:
    work.mkdir(parents=True, exist_ok=True)
    net = str(work / "net")
    run(str(C / "sheet1" / "comb_v26.py"), SRC, str(T / "mine" / "bases" / f"e{eye}_keep9"), net, settings)
    run(str(C / "layers_question" / "dim_below_2.py"), SRC, net, net + "_d", dim, low, high)
    run(str(C / "sheet1" / "run_rows_flicker.py"), SRC, str(C / "thin_vessel_kit" / "records" / "scan_row.json"),
        str(work / "scan"), str(T / "cams" / f"{camera}.json"), "all", "scans=1", f"net={net}_d", "slabs=superficial",
        "pictures=first")
    with Image.open(work / "scan" / "stands__superficial__s0.png") as image:
        way = image.convert("L").resize((1024, 1024), Image.BICUBIC).resize((300, 300), Image.LANCZOS)
        return np.asarray(way)


def numbers_of(raw: np.ndarray, reference: np.ndarray, barred=None, um: float = 10.0) -> dict[str, list]:
    import assoc
    import belt
    from greys2 import at_the_tissue
    from scipy import ndimage

    out = {k: np.asarray(v).ravel().tolist() for k, v in assoc.numbers(raw, reference, barred).items()}
    picture = at_the_tissue(raw, reference).astype(float)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    inside = np.zeros_like(zone)
    inside[4:-4, 4:-4] = True
    for name, low, high in (("belt", 2, 16), ("belt out", 16, 30), ("beside", 35, 75)):
        m = belt.measures(picture, (d >= low) & (d < high) & inside, um, d)
        out[name] = [m.get(k, float("nan")) for k in BELT]
    out["zone"] = [float(np.sqrt(zone.sum() / np.pi) * um / 500.0)]
    return out


BELT = ("grey", "dark <12%", "cut 15", "ends/mm 15", "run um 15", "cut 20", "closed 20", "ends/mm 20", "run um 20",
        "along the rim", "parallel")


def main() -> None:
    settings, eye, dim, low, high, camera, work, out = sys.argv[1:9]
    from make_tiles import grey

    raw = picture_of(settings, eye, dim, low, high, camera, Path(work))
    if len(sys.argv) > 9:
        Image.fromarray(raw).save(sys.argv[9])
    shutil.rmtree(work)
    found = numbers_of(raw, grey(str(C / "controls_19" / "terheyden.png")))
    Path(out).write_text(json.dumps({"eye": eye, "numbers": found}), encoding="utf-8")


if __name__ == "__main__":
    main()
