"""Verification, part 5: which share of the excess could be the instrument's?

From the colleague's records of the rendered eyes as specified (T0, Triton, eyes 6001 to 6008, lobules and
fitted; every crossing put on the drawn piece under it), with his own threshold code run again:

1. the table "where the tell lies" recomputed (crossings, share that stands out, share that is a spoke, by the
   lumen under the crossing);
2. counterfactuals of the INSTRUMENT, bounded by what the real pictures and the published comparisons allow
   (verify_answer.md says where the bounds come from): every crossing on a drawn vessel 0.07 V dimmer, or
   0.07 V brighter; 2.5 um wider; both;
3. counterfactuals of the TREES: no drawn vessel below 15 um, below 18 um, below 20 um crosses a circle
   (its crossings are taken out of the picture's list, so the bed statistics are those of what is left);
4. scan jitter: the same pictures with every row shifted along itself by a random part of a pixel (SD 0.21
   px: the excess jitter across rows that rater 1 measured on the real tiles; and twice that), measured again
   with his counter: do straight lines stop being straight?

    /opt/vev/bin/python -B verify/code/counterfactual.py  -> printed; verify/work/counterfactual.json
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent.parent
TWIGS = HERE.parent
sys.path.insert(0, str(TWIGS / "code"))
import spokes  # noqa: E402

CIRCLES = (0.6, 0.8, 1.0, 1.2)
UM = 3000.0 / 320
out: dict = {}


def load(design: str) -> list[dict]:
    rows = [json.loads(line) for line in (TWIGS / "work" / "renders" / f"{design}__triton_3mm.jsonl").read_text().splitlines()]
    return [r for r in rows if r["rule"] == "T0" and r["form"] == "loss"]


def count(crossings: list[dict], excess: float = 4.0) -> tuple[float, float]:
    """(vessels that stand out, spokes among all crossings) per circle, mean of the four circles."""
    cs = copy.deepcopy(crossings)
    spokes._against_the_bed(cs, UM, excess)
    stand = np.mean([sum(1 for c in cs if abs(c["radius_mm"] - r) < 1e-6 and c["stands_out"]) for r in CIRCLES])
    spoke = np.mean([sum(1 for c in cs if abs(c["radius_mm"] - r) < 1e-6 and spokes.is_spoke(c)) for r in CIRCLES])
    return float(stand), float(spoke)


def clean(c: dict) -> dict:
    d = dict(c)
    for k in ("length_over_chord", "angle_deg", "rms_um"):
        if d.get(k) is None:
            d[k] = float("nan")
    return d


REAL_STAND, REAL_SPOKES = 10.21, 2.45  # real Triton, the colleague's counter, run again by me (count_tables.log)
for design in ("lobules", "fitted"):
    pictures = load(design)
    print(f"=== {design}: {len(pictures)} pictures as specified (Triton)")
    # 1. where the tell lies
    L = (("drawn, 20 um and more", lambda c: c.get("on") in ("kept", "pathway") and c["lumen_um"] >= 20), ("drawn, 15 to 20 um", lambda c: c.get("on") in ("kept", "pathway") and 15 <= c["lumen_um"] < 20), ("drawn, below 15 um", lambda c: c.get("on") in ("kept", "pathway") and c["lumen_um"] < 15), ("bed", lambda c: c.get("on") == "bed"))
    table = {}
    for name, f in L:
        g = [clean(c) for p in pictures for c in p["crossings"] if c["radius_mm"] >= 0.6 and f(c)]
        n = len(g) / len(pictures) / 4.0
        table[name] = {"per_circle": n, "stand_out": float(np.mean([c["stands_out"] for c in g])), "spoke": float(np.mean([spokes.is_spoke(c) for c in g])), "stand_out_per_circle": n * float(np.mean([c["stands_out"] for c in g])), "spokes_per_circle": n * float(np.mean([spokes.is_spoke(c) for c in g]))}
        print(f"  {name:24s} {n:5.1f} crossings per circle; {table[name]['stand_out']:.2f} stand out ({table[name]['stand_out_per_circle']:.1f} per circle); {table[name]['spoke']:.2f} are spokes ({table[name]['spokes_per_circle']:.1f} per circle)")
    out[f"{design}|where"] = table
    # 2 and 3. counterfactuals
    base = [count([clean(c) for c in p["crossings"]]) for p in pictures]
    b_stand, b_spoke = np.mean([b[0] for b in base]), np.mean([b[1] for b in base])
    print(f"  as rendered: {b_stand:.2f} stand out, {b_spoke:.2f} spokes per circle (real {REAL_STAND}, {REAL_SPOKES}); excess {b_stand - REAL_STAND:+.2f}, {b_spoke - REAL_SPOKES:+.2f}")

    def variant(name: str, change) -> None:
        res = []
        for p in pictures:
            cs = [clean(c) for c in p["crossings"]]
            cs = [x for x in (change(c) for c in cs) if x is not None]
            res.append(count(cs))
        s, k = np.mean([r[0] for r in res]), np.mean([r[1] for r in res])
        out[f"{design}|{name}"] = {"stand_out": float(s), "spokes": float(k), "share_of_excess_stand_out": float((b_stand - s) / (b_stand - REAL_STAND)), "share_of_excess_spokes": float((b_spoke - k) / (b_spoke - REAL_SPOKES))}
        print(f"  {name:66s} {s:5.2f} stand out ({s - b_stand:+.2f}: {100 * (b_stand - s) / (b_stand - REAL_STAND):+4.0f} % of the excess); {k:5.2f} spokes ({k - b_spoke:+.2f}: {100 * (b_spoke - k) / (b_spoke - REAL_SPOKES):+4.0f} %)")

    on_drawn = lambda c: c.get("on") in ("kept", "pathway")  # noqa: E731
    variant("instrument: drawn vessels 0.07 V dimmer", lambda c: dict(c, brightness=c["brightness"] - 0.07) if on_drawn(c) else c)
    variant("instrument: drawn vessels 0.07 V brighter", lambda c: dict(c, brightness=c["brightness"] + 0.07) if on_drawn(c) else c)
    variant("instrument: drawn vessels of 18 um and more 2.5 um wider", lambda c: dict(c, width_um=c["width_um"] + 2.5) if on_drawn(c) and c["lumen_um"] >= 18 else c)
    variant("instrument: 0.07 V dimmer and 2.5 um wider", lambda c: dict(c, brightness=c["brightness"] - 0.07, width_um=c["width_um"] + (2.5 if c["lumen_um"] >= 18 else 0.0)) if on_drawn(c) else c)
    variant("instrument, far beyond its bounds: drawn below 20 um 0.2 V dimmer", lambda c: dict(c, brightness=c["brightness"] - 0.20) if on_drawn(c) and c["lumen_um"] < 20 else c)
    variant("trees: no drawn vessel below 15 um crosses", lambda c: None if on_drawn(c) and c["lumen_um"] < 15 else c)
    variant("trees: no drawn vessel below 18 um crosses", lambda c: None if on_drawn(c) and c["lumen_um"] < 18 else c)
    variant("trees: no drawn vessel below 20 um crosses", lambda c: None if on_drawn(c) and c["lumen_um"] < 20 else c)
    variant("trees: half of the drawn vessels below 20 um (every second)", lambda c: None if on_drawn(c) and c["lumen_um"] < 20 and int(round(c["row"] * 7 + c["col"] * 13)) % 2 == 0 else c)

# 4. scan jitter on the stored pictures
print("=== scan jitter: every row of the rendered picture shifted along itself (linear interpolation), then his counter again")
rng = np.random.default_rng(20261203)
jitter = {}
for sd in (0.0, 0.21, 0.42):
    stand, spoke, straight, rms = [], [], [], []
    for design in ("lobules", "fitted"):
        for eye in range(6001, 6009):
            path = TWIGS / "work" / "renders" / design / "triton_3mm" / f"eye{eye}__T0__loss.png"
            img = np.asarray(Image.open(path)).astype(float)
            if sd > 0:
                shift = rng.normal(0.0, sd, img.shape[0])
                cols = np.arange(img.shape[1])[None, :] + shift[:, None]
                rows = np.repeat(np.arange(img.shape[0])[:, None], img.shape[1], axis=1)
                img = ndi.map_coordinates(img, [rows, cols], order=1, mode="nearest")
            res = spokes.measure(img, UM)
            stand.append(np.mean([res["circles"][r]["stand_out"] for r in CIRCLES]))
            spoke.append(np.mean([res["circles"][r]["spokes_all_crossings"] for r in CIRCLES]))
            so = [c for c in res["crossings"] if c["radius_mm"] >= 0.6 and c["stands_out"] and np.isfinite(c["length_over_chord"])]
            straight.append(np.mean([c["length_over_chord"] <= 1.03 for c in so]))
            rms.append(np.median([c["rms_um"] for c in so]))
    jitter[f"{sd:.2f}"] = {"stand_out": float(np.mean(stand)), "spokes": float(np.mean(spoke)), "share_straight": float(np.mean(straight)), "rms_um": float(np.mean(rms))}
    print(f"  row jitter SD {sd:.2f} px: {np.mean(stand):.2f} stand out, {np.mean(spoke):.2f} spokes per circle; of the vessels that stand out {np.mean(straight):.2f} straight, {np.mean(rms):.2f} um rms from a line (16 pictures)")
out["jitter"] = jitter
(HERE / "work" / "counterfactual.json").write_text(json.dumps(out, indent=1) + "\n")
