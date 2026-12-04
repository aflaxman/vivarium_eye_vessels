"""Tests of layouts.py and stats.py on planted answers.

    run.sh test_layouts.py      -> out/test_layouts.json

1. graph and stretches of a planted skeleton; a hand's mask with a thin and a wide stroke.
2. planted lumens: straight vessels of known lumen rendered through the instrument, the self-layout made of
   the rendering, the lumens it gives back (this sets layouts.SELF_WIDENING_UM and says how far to trust it).
3. the tracer on the rendering of a real hand layout: how much of a KNOWN layout a self-layout holds.
4. taking stretches away: the share taken, and that "dimmest" takes dim ones.
5. stats: the cut at equal length gives the length asked for; the statistics at that cut do not move when
   the picture is shown darker or brighter.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402
import stats  # noqa: E402

RESULT: dict = {"checks": []}


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULT["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
    print(("ok   " if ok else "FAIL ") + name + (": " + detail if detail else ""), flush=True)


def lines_of(layout: F.Layout) -> np.ndarray:
    """The centre lines of a layout as a set of pixels (the pixels that hold the ends and middles of its pieces)."""
    out = np.zeros((layout.pixels, layout.pixels), dtype=bool)
    for t in (0.0, 0.5, 1.0):
        r = np.clip(np.floor(layout.ay + t * (layout.by - layout.ay)).astype(int), 0, layout.pixels - 1)
        c = np.clip(np.floor(layout.ax + t * (layout.bx - layout.ax)).astype(int), 0, layout.pixels - 1)
        out[r, c] = True
    return out


def main() -> None:
    um = 3000.0 / 304
    # 1. a cross and a lone line
    skel = np.zeros((40, 40), dtype=bool)
    skel[20, 5:35] = True
    skel[5:35, 20] = True
    skel[3, 3:12] = True
    pos, pairs = L.graph_of(skel)
    stretch = L.stretch_of(pairs, len(pos))
    check("a cross and a lone line: pairs and stretches", len(pairs) == 29 + 29 + 8 and len(np.unique(stretch)) == 5, f"{len(pairs)} pairs, {len(np.unique(stretch))} stretches")
    mask = np.zeros((60, 60), dtype=bool)
    mask[10:12, 5:55] = True  # a stroke of 2 px
    mask[30:37, 5:55] = True  # a stroke of 7 px
    width = L.local_width_px(mask[25:42], L.skeletonize(mask[25:42]))
    check("width of a stroke as area over length", abs(float(np.median(width[width > 0])) - 7.0) < 0.15, f"{np.median(width[width > 0]):.2f} px for a stroke of 7")
    lay = L.hand_layout(mask, um)
    wide = lay.per_piece["wide"]
    want = 7 * um - L.HAND_WIDENING_UM
    middle = wide & (lay.ax > 15) & (lay.ax < 45)
    check("a hand's strokes: thin one a capillary, wide one its width less the widening", bool(np.all(lay.lumen_um[~wide] == L.CAPILLARY_UM)) and abs(float(np.median(lay.lumen_um[middle])) - want) < 0.5,
          f"wide lumen {np.median(lay.lumen_um[middle]):.1f} um (stroke 7 px = {7 * um:.1f} um less {L.HAND_WIDENING_UM}); {int((~wide).sum())} thin and {int(wide.sum())} wide pieces")  # fmt: skip
    # 2. planted lumens through the instrument
    table = {}
    for name in ("giarratano", "octagon"):
        device = C.EXPORT[name][0]
        dev_um = F.R.device(device).pitch_um
        lumens = [25.0, 35.0, 45.0, 60.0, 80.0]
        p = 200
        rows = np.array([22.0, 55.0, 92.0, 130.0, 172.0])
        thin_rows = np.arange(8.0, p, 9.0)
        thin_rows = thin_rows[np.min(np.abs(thin_rows[:, None] - rows[None]), axis=1) > 12]
        ax = np.r_[np.full(len(rows), -2.0), thin_rows * 0 - 2.0]
        lay = F.Layout(p, ax, np.r_[rows, thin_rows] + 0.3, ax * 0 + p + 2.0, np.r_[rows, thin_rows] + 0.3, np.r_[lumens, np.full(len(thin_rows), 6.5)], np.r_[np.maximum(50.0, np.array(lumens) / 2 + 5), np.full(len(thin_rows), 50.0)])
        scene = F.layout_scene(lay, device, rules=(F.Looks("d17"),))
        back = []
        for seed in (1, 2, 3):
            picture = F.acquire(scene, C.BASE[device], seed, C.display_of(name))["image"].astype(float)
            got = L.self_layout(picture, dev_um, device, capillary_um=0.0, widening_um=0.0)
            w = got.per_piece["wide"]
            mid_rows = 0.5 * (got.ay + got.by)
            inner = (got.ax > 30) & (got.ax < p - 30)
            back.append([float(np.median(got.lumen_um[w & inner & (np.abs(mid_rows - r) < 6)])) if (w & inner & (np.abs(mid_rows - r) < 6)).any() else float("nan") for r in rows])
        apparent = np.nanmean(np.array(back), axis=0)
        table[device] = {"lumen_um": lumens, "apparent_width_um": apparent.tolist(), "widening_um": (apparent - np.array(lumens)).tolist()}
        print(f"   {device}: lumen {lumens} -> width of the wide mask {np.round(apparent, 1).tolist()} -> widening {np.round(apparent - np.array(lumens), 1).tolist()}", flush=True)
    RESULT["planted_lumens"] = table
    widening = np.array([v for d in table.values() for v in d["widening_um"]], dtype=float)
    check("planted lumens of wide vessels come back within 4 um with layouts.SELF_WIDENING_UM", bool(np.nanmax(np.abs(widening - L.SELF_WIDENING_UM)) <= 4.0), f"widening {np.nanmin(widening):.1f} to {np.nanmax(widening):.1f} um, median {np.nanmedian(widening):.1f}; the constant is {L.SELF_WIDENING_UM}")
    # 3. the tracer on renderings of real hand layouts (the first four fit regions)
    agree = []
    removed = []
    for item in L.items("giarratano", "fit")[:4]:
        lay = L.load_layout(L.layout_path("giarratano", item["key"], "hand"))
        scene = F.layout_scene(lay, "angiovue_3mm", rules=(F.Looks("d17"),))
        picture = F.acquire(scene, C.BASE["angiovue_3mm"], 1, C.display_of("giarratano"))["image"].astype(float)
        traced = L.tr.trace(picture, item["um"])
        a = L.tr.agreement(traced, lines_of(lay), 1.0)
        agree.append((a["a_in_b"], a["b_in_a"]))
        # 4. stretches taken away
        thin_len = lambda la: float(np.hypot(la.bx - la.ax, la.by - la.ay)[~la.per_piece["wide"]].sum())  # noqa: E731
        for how in ("random", "dimmest"):
            less = L.remove_stretches(lay, 0.1, how)
            removed.append((how, 1.0 - thin_len(less) / thin_len(lay), float(np.mean(less.per_piece["brightness"])) - float(np.mean(lay.per_piece["brightness"]))))
    agree = np.array(agree)
    RESULT["tracer_on_rendered_hand_layouts"] = {"precision": agree[:, 0].tolist(), "recall": agree[:, 1].tolist()}
    check("the tracer on a rendered hand layout finds the layout's lines", bool(agree[:, 0].mean() > 0.85), f"at one pixel: of the tracer's pixels {agree[:, 0].mean():.3f} lie on the layout, of the layout's {agree[:, 1].mean():.3f} are found (four regions, base form)")
    shares = [r[1] for r in removed]
    check("a tenth of the thin length is taken away", all(0.09 <= s <= 0.16 for s in shares), "shares " + ", ".join(f"{s:.3f}" for s in shares))
    check("'dimmest' takes dim stretches", all(r[2] > 0 for r in removed if r[0] == "dimmest"), "mean brightness of the pieces rises by " + ", ".join(f"{r[2]:.3f} W" for r in removed if r[0] == "dimmest"))
    # 5. the cut at equal length
    rows = []
    for item in L.items("giarratano", "fit")[:4]:
        real = L.rd.read_grey(item["slabs"]["superficial"]).astype(float)
        a = stats.measure(real, item["um"], "angiovue_3mm", whole=False)
        b = stats.measure(np.round(0.8 * real), item["um"], "angiovue_3mm", whole=False)
        rows.append((a, b))
    off = max(abs(a["length_at_cut"] - stats.TARGET_MM) / stats.TARGET_MM for a, _ in rows)
    check("the line set at the cut c* has the length asked for", off < 0.05, f"largest miss {100 * off:.1f} % of 15 mm/mm2 (four real regions)")
    moved = {k: max(abs(a[k] - b[k]) / max(abs(a[k]), 1e-9) for a, b in rows) for k in ("cut_15", "ends_per_mm", "closed_share", "run_median_um", "bead_cv", "ridge_over_W", "floor_level")}
    RESULT["display_gain_0.8_moves"] = moved
    check("statistics at equal length do not move with the brightness of the display (a picture shown at 0.8)", moved["cut_15"] < 0.03 and moved["ends_per_mm"] < 0.12 and moved["bead_cv"] < 0.05, "; ".join(f"{k} {100 * v:.1f} %" for k, v in moved.items()))
    RESULT["failed"] = [c["name"] for c in RESULT["checks"] if not c["ok"]]
    (C.OUT / "test_layouts.json").write_text(json.dumps(RESULT, indent=1, default=float) + "\n")
    print(f"{len(RESULT['checks']) - len(RESULT['failed'])} of {len(RESULT['checks'])} checks hold")


if __name__ == "__main__":
    main()
