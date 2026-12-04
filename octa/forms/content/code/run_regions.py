"""The real development regions (Giarratano 1 to 30), their hand layouts through the fitted instrument, and the
same layouts with lines added and removed: curve, tracer and floor of every picture, one row each.

    run.sh run_regions.py core | extra | truths      -> out/regions.jsonl (finished rows are skipped)

core    real pictures; the layouts base, less25, less10, add10, add25, add50, add100 under the four instruments
extra   thin lumens shifted, added lines of another lumen or length, the dimmest stretches removed, other floors,
        a second seed, the layout with one lumen for every thin line
truths  the planted cases: layouts changed with OTHER random lines than the candidates', other seeds
Nothing of a test region is read (content.real_regions asserts 1 to 30).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as K  # noqa: E402

PATH = K.OUT / "regions.jsonl"
ALL = tuple(K.INSTRUMENT)
A, B = "D17 fitted", "I1 fitted"
CORE = [(kind, case, inst, "export", 0) for kind in ("hand_w",) for case in ("base", "less25", "less10", "add10", "add25", "add50", "add100") for inst in ALL]
EXTRA = (
    [("hand_w", case, A, "export", 0) for case in ("base+1um", "base-1um", "add50@4.5", "add100@4.5", "add50@3.5", "add100@3.5", "dup50", "dup100")]
    + [("hand_w", case, A, floor, 0) for case in ("base", "add25") for floor in ("flat", "none")]
    + [("hand_w", case, A, "blur", 0) for case in ("less25", "less10", "base", "add10", "add25", "add50", "add100")]
)
# planted truths: (name, kind, case, instrument, floor)
TRUTHS = {
    "P1 add25 under I1 fitted": ("hand_w", "add25", "I1 fitted", "export"),
    "P2 base, lumens +1 um, under D17 fitted": ("hand_w", "base+1um", "D17 fitted", "export"),
    "P3 less10 under D17 published B": ("hand_w", "less10", "D17 published B", "export"),
    "P4 add50 under I1 published B": ("hand_w", "add50", "I1 published B", "export"),
}


def load_rows() -> list[dict]:
    return [json.loads(line) for line in PATH.read_text().splitlines()] if PATH.exists() else []


def main() -> None:
    phase = sys.argv[1]
    regions = K.real_regions()
    done = {(r["key"], r["role"], r["kind"], r["case"], r["instrument"], r["floor"], r["rep"]) for r in load_rows()}
    start = time.time()
    with PATH.open("a") as handle:
        for i, reg in enumerate(regions):
            key, number = reg["key"], int(reg["key"])
            if phase == "extra" and reg["on_fovea"]:
                continue  # the extras are read on the regions beside the fovea only
            head = {"key": key, "part": reg["part"], "on_fovea": reg["on_fovea"]}

            def write(row: dict) -> None:
                handle.write(json.dumps({**head, **row}, default=float) + "\n")

            if phase == "core" and (key, "real", "", "real", "", "", 0) not in done:
                write({"role": "real", "kind": "", "case": "real", "instrument": "", "floor": "", "rep": 0, "line_mm": None, **K.measure(reg["img"], reg["um"], reg["hand"])})
            if phase == "truths":
                jobs = [("truth", kind, case, inst, floor, 0, name) for name, (kind, case, inst, floor) in TRUTHS.items()]
            else:
                jobs = [("render", kind, case, inst, floor, rep, None) for kind, case, inst, floor, rep in (CORE if phase == "core" else EXTRA)]
            jobs = [j for j in jobs if (key, j[0], j[1], j[2] if j[0] == "render" else j[6], j[3], j[4], j[5]) not in done]
            scenes: dict = {}
            for role, kind, case, inst, floor, rep, name in jobs:
                tag = (kind, case)
                if tag not in scenes:
                    scenes.clear()  # one scene at a time
                    layout = K.layout_case(K.layout_of(key, kind), case, number + (500 if role == "truth" else 0))
                    scenes[tag] = (K.scene_of(layout, key), K.line_mm_per_mm2(layout))
                scene, line_mm = scenes[tag]
                seed = {"render": 1000 + 1000 * rep, "truth": 5000}[role] + number
                img = K.shoot(scene, inst, seed, floor)
                write({"role": role, "kind": kind, "case": case if role == "render" else name, "instrument": inst, "floor": floor, "rep": rep, "seed": seed, "line_mm": line_mm,
                       "layout_case": case, **K.measure(img, K.UM, reg["hand"])})  # fmt: skip
            handle.flush()
            print(f"{phase} {i + 1}/{len(regions)} region {key}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
