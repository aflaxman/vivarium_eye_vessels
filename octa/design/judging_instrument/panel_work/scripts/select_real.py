"""Choose the real eyes of the panel (python -I -B select_real.py). Reads real_scan.json and real_screen.json,
writes real_selection.json. Nothing is random beyond one seeded generator.

Rules, the same in spirit as for the renderings (a good scan of a right eye, as the simulated eyes are right eyes:
disc at positive x):
  OCTAGON (Topcon Triton, healthy, 3 mm): one eye from each of the six age groups, so six subjects. Within a group
    the subjects are tried in a seeded random order; the right eye is taken if its superficial and its deep picture
    pass the line screen (quality.STRONG_LINE); else the next subject; left eyes only if no right eye of the group passes.
  AROMA (Zeiss PLEX Elite, 3 mm): scans whose global quality is "Good", with no artifact grade at all (motion/blink,
    tilt, defocus, decentration, shadow, FAZ segmentation, refractive shift, projection all empty), right eyes, both
    pictures passing the same line screen; six different subject codes drawn with the same generator.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import quality  # noqa: E402

WORK = HERE.parent
SEED = 20261203


def main() -> None:
    scan = json.loads((WORK / "real_scan.json").read_text())
    screen = json.loads((WORK / "real_screen.json").read_text())
    rng = random.Random(SEED)
    out = {"seed": SEED, "strong_line_grey_levels": quality.STRONG_LINE, "octagon": [], "aroma": [], "notes": []}

    facts = {(e["age"], e["subject"], e["eye"], e["slab"]): e for e in scan["octagon"]}
    lines = {(e["age"], e["subject"], e["eye"], e["slab"]): e for e in screen["octagon"]}
    for age in sorted({e["age"] for e in scan["octagon"]}):
        subjects = sorted({e["subject"] for e in scan["octagon"] if e["age"] == age})
        rng.shuffle(subjects)
        chosen = None
        for eye in ("ojo derecho", "ojo izquierdo"):
            for subject in subjects:
                stats = {slab: lines[(age, subject, eye, slab)]["largest"] for slab in ("superficial", "deep")}
                if max(stats.values()) <= quality.STRONG_LINE:
                    chosen = (subject, eye, stats)
                    break
                out["notes"].append(f"OCTAGON {age}/{subject}/{eye}: not taken, line statistic {stats['superficial']:.0f} (superficial), {stats['deep']:.0f} (deep)")
            if chosen:
                break
        subject, eye, stats = chosen
        entry = {"dataset": "OCTAGON", "device": "Topcon DRI OCT Triton", "kind": "triton", "age_group": age, "subject": subject,
                 "eye": "right" if eye == "ojo derecho" else "left", "id": f"OCTAGON {age}/{subject}/{'right' if eye == 'ojo derecho' else 'left'}"}
        for slab in ("superficial", "deep"):
            f = facts[(age, subject, eye, slab)]
            entry[slab] = {"path": f["path"], "container": f["format"], "line_statistic": stats[slab], "mean": f["mean"]}
        out["octagon"].append(entry)

    by_key = {(a["part"], a["folder"]): a for a in scan["aroma"]}
    candidates = []
    for a in screen["aroma"]:
        clean = all(a["grades"].get(c) in (None, "", "0") for c in "BCDEFGHI")
        if a["quality"] == "Good" and clean and a["eye_in_name"] == "OD" and max(a["superficial"]["largest"], a["deep"]["largest"]) <= quality.STRONG_LINE:
            candidates.append(a)
    candidates.sort(key=lambda a: (a["part"], a["folder"]))
    out["aroma_candidates"] = len(candidates)
    order = list(range(len(candidates)))
    rng.shuffle(order)
    seen = set()
    for i in order:
        a = candidates[i]
        subject = a["folder"].split("_")[0]
        if subject in seen:
            continue
        seen.add(subject)
        number = len(out["aroma"]) + 1
        entry = {"dataset": "AROMA", "device": "Zeiss PLEX Elite 9000", "kind": "plex", "eye": "right", "id": f"AROMA 3 mm, quality Good, no artifact grade, right eye, pick {number}",
                 "part": a["part"], "folder": a["folder"], "signal_power": a["grades"].get("J")}
        for slab in ("superficial", "deep"):
            entry[slab] = {"path": a[slab]["path"], "container": "PNG", "line_statistic": a[slab]["largest"], "mean": a[slab]["mean"]}
        out["aroma"].append(entry)
        if len(out["aroma"]) == 6:
            break
    (WORK / "real_selection.json").write_text(json.dumps(out, indent=1))
    for e in out["octagon"]:
        print(e["id"], {s: (e[s]["container"], round(e[s]["line_statistic"], 1), round(e[s]["mean"], 1)) for s in ("superficial", "deep")})
    print("AROMA candidates:", len(candidates))
    for e in out["aroma"]:
        print(e["id"], "|", e["part"], "| signal power", e["signal_power"], {s: (round(e[s]["line_statistic"], 1), round(e[s]["mean"], 1)) for s in ("superficial", "deep")})
    for n in out["notes"]:
        print("note:", n)


if __name__ == "__main__":
    main()
