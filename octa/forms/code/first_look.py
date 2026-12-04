"""A first look, no fit: the three candidate forms at their start values (forms.candidates) on real layouts,
beside the real pictures the layouts were drawn on.

    run.sh first_look.py giarratano hand [limit=N] [seeds=2]     -> out/first_look__giarratano__hand.jsonl, sheets/work/*.png
    run.sh first_look.py octagon self limit=8
    run.sh first_look.py table                                   -> out/first_look.md, out/first_look.json
    run.sh first_look.py sheet                                   -> sheets/first_look.png (Giarratano regions and OCTAGON only)

Fit parts only. One floor and display per export for all three forms (cases.display_of).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402
import stats  # noqa: E402

WORK = HERE.parent / "sheets" / "work"
SHOWN = ("giarratano", "octagon")  # sets whose pictures a sheet may show
ROWS = ("cut_15", "length_0.3", "length_0.4", "ridge_over_W", "ridge_p10_over_W", "ridge_over_V", "ridge_p10_over_V", "V_over_W", "bead_cv", "bead_r1", "ridge_beading_cv", "ridge_beading_r1", "ridge_fwhm_um", "wide_grain_cv", "wide_fwhm_um",
        "ends_per_mm", "run_median_um", "gap_median_um", "gaps_per_run", "gap_depth", "largest_piece", "closed_share", "floor_level", "floor_grain")  # fmt: skip


def render(name: str, kind: str, limit: int | None, seeds: int) -> None:
    device = C.EXPORT[name][0]
    display = C.display_of(name)
    whole = name != "giarratano"
    cands = F.candidates(device)
    path = C.OUT / f"first_look__{name}__{kind}.jsonl"
    done = {(r["key"], r["case"], r["seed"]) for r in map(json.loads, path.read_text().splitlines())} if path.exists() else set()
    WORK.mkdir(parents=True, exist_ok=True)
    start = time.time()
    with path.open("a") as handle:
        for item in L.items(name, "fit")[:limit]:
            key, um = item["key"], item["um"]
            if all((key, case, s) in done for case in cands for s in range(1, seeds + 1)):
                continue
            layout = L.load_layout(L.layout_path(name, key, kind))
            scene = F.layout_scene(layout, device, rules=tuple(form.looks for form in cands.values()), name=key)
            for n, (case, form) in enumerate(cands.items()):
                for seed in range(1, seeds + 1):
                    if (key, case, seed) in done:
                        continue
                    shot = F.acquire(scene, form, seed, display)
                    if seed == 1 and name in SHOWN:
                        Image.fromarray(shot["image"]).save(WORK / f"{name}__{kind}__{key}__c{n}.png")
                    row = {"set": name, "kind": kind, "key": key, "case": case, "seed": seed, "source": "candidate", "gain_v": shot["gain_v"], **stats.measure(shot["image"], um, device, whole)}
                    handle.write(json.dumps(row, default=float) + "\n")
                handle.flush()
            print(f"{name} {kind} {key}: {time.time() - start:.0f} s", flush=True)


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def per_key(rows: list[dict], name: str) -> dict:
    """key -> mean over the seeds of a statistic."""
    by: dict = {}
    for r in rows:
        v = r.get(name)
        if v is not None and np.isfinite(v):
            by.setdefault(r["key"], []).append(v)
    return {k: float(np.mean(v)) for k, v in by.items()}


def table() -> None:
    text, data = [], {}
    for name, kind in (("giarratano", "hand"), ("giarratano", "self"), ("octagon", "self"), ("rose1", "hand"), ("rose1", "self"), ("giarratano", "hand_w"), ("octagon", "self_w"), ("rose1", "self_w")):  # ROSE-1: numbers only
        rows = load(C.OUT / f"first_look__{name}__{kind}.jsonl")
        if not rows:
            continue
        real = {r["key"]: r for r in load(C.OUT / f"real__{name}.jsonl")}
        cases = list(dict.fromkeys(r["case"] for r in rows))
        keys = sorted({r["key"] for r in rows})
        text += ["", f"### {name}, {kind} layouts ({len(keys)} pictures of the fit part; device {C.EXPORT[name][0]})", "",
                 "Median over the pictures (SD between pictures); under each form also the mean of (rendered - real) over the pictures, in standard errors of that mean, in square brackets.", "",
                 "| statistic | real | " + " | ".join(cases) + " |", "|---|---|" + "---|" * len(cases)]  # fmt: skip
        for stat in ROWS:
            rv = {k: real[k][stat] for k in keys if k in real and real[k].get(stat) is not None and np.isfinite(real[k][stat])}
            if len(rv) < 3:
                continue
            digits = 1 if stat.endswith("_um") or stat.startswith("length") or stat == "ends_per_mm" else 3
            cells = [f"{np.median(list(rv.values())):.{digits}f} ({np.std(list(rv.values()), ddof=1):.{digits}f})"]
            data.setdefault(f"{name}/{kind}", {})[stat] = {"real": {"median": float(np.median(list(rv.values()))), "sd": float(np.std(list(rv.values()), ddof=1)), "n": len(rv)}}
            for case in cases:
                cv = per_key([r for r in rows if r["case"] == case], stat)
                both = [k for k in keys if k in cv and k in rv]
                if len(both) < 3:
                    cells.append("-")
                    continue
                diff = np.array([cv[k] - rv[k] for k in both])
                se = diff.std(ddof=1) / np.sqrt(len(diff))
                z = diff.mean() / se if se > 0 else float("nan")
                cells.append(f"{np.median([cv[k] for k in both]):.{digits}f} ({np.std([cv[k] for k in both], ddof=1):.{digits}f}) [{z:+.1f}]")
                data[f"{name}/{kind}"][stat][case] = {"median": float(np.median([cv[k] for k in both])), "sd": float(np.std([cv[k] for k in both], ddof=1)), "mean_difference": float(diff.mean()), "se": float(se), "z": float(z), "sd_of_difference": float(diff.std(ddof=1)), "n": len(both)}
            text.append(f"| {stat} | " + " | ".join(cells) + " |")
    (C.OUT / "first_look.md").write_text("\n".join(text) + "\n")
    (C.OUT / "first_look.json").write_text(json.dumps(data, indent=1) + "\n")
    print("\n".join(text))


def sheet(suffix: str = "") -> None:
    """suffix "_w": the layouts with lumens from ridge widths (kinds hand_w, self_w) -> sheets/first_look_w.png."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(F.candidates("angiovue_3mm"))
    regions = [i for i in L.items("giarratano", "fit") if (WORK / f"giarratano__hand{suffix}__{i['key']}__c0.png").exists()][:4]
    eyes = [i for i in L.items("octagon", "fit") if (WORK / f"octagon__self{suffix}__{i['key']}__c0.png").exists()][:2]
    rows = len(regions) + len(eyes)
    fig, axes = plt.subplots(rows, 5, figsize=(15, 3.05 * rows))
    for r, item in enumerate(regions + eyes):
        name = "giarratano" if r < len(regions) else "octagon"
        kind = ("hand" if name == "giarratano" else "self") + suffix
        real = L.rd.read_grey(item["slabs"]["superficial"])
        layout = L.load_layout(L.layout_path(name, item["key"], kind))
        crop = (slice(None), slice(None)) if name == "giarratano" else (slice(40, 200), slice(150, 310))
        ax = axes[r, 0]
        ax.imshow(real[crop], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(f"real: {'Giarratano region ' + item['key'] if name == 'giarratano' else 'OCTAGON ' + item['key'] + ' (part)'}", fontsize=9)
        ax = axes[r, 1]
        ax.set_facecolor("black")
        r0, c0 = (0, 0) if name == "giarratano" else (40, 150)
        size = layout.pixels if name == "giarratano" else 160
        wide = layout.per_piece["wide"]
        fat = ~wide & (layout.lumen_um > 9.0)
        for sel, colour, lw in ((~wide & ~fat, "white", 0.6), (fat, "#56b4e9", 1.1), (wide, "#ffb000", 1.6)):
            seg = np.stack([np.stack([layout.ax[sel] - c0, layout.ay[sel] - r0], axis=1), np.stack([layout.bx[sel] - c0, layout.by[sel] - r0], axis=1)], axis=1)
            from matplotlib.collections import LineCollection

            ax.add_collection(LineCollection(seg, colors=colour, linewidths=lw))
        ax.set_xlim(0, size)
        ax.set_ylim(size, 0)
        ax.set_aspect("equal")
        ax.set_title(f"layout ({'hand' if kind.startswith('hand') else 'tracer'}; orange: wide" + ("; blue: over 9 um)" if suffix else ")"), fontsize=9)
        for n, cand in enumerate(names):
            ax = axes[r, 2 + n]
            img = np.asarray(Image.open(WORK / f"{name}__{kind}__{item['key']}__c{n}.png"))
            ax.imshow(img[crop], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            ax.set_title(f"rendered: {cand}", fontsize=9)
        for ax in axes[r]:
            ax.set_xticks([])
            ax.set_yticks([])
    extra = " Thin stretches have lumens from the width of their own ridge in the real picture." if suffix else " Every thin line is a lumen of 6.5 um."
    fig.suptitle("A first look, no fit: real layouts through the instrument under the three candidate forms at their start values (seed 1).\nAngioVue: hand tracings of Giarratano's regions; Triton: the tracer's lines of OCTAGON pictures. One floor and display per export for all forms." + extra, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = HERE.parent / "sheets" / f"first_look{suffix}.png"
    fig.savefig(out, dpi=110)
    print(out)


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    elif sys.argv[1] == "sheet":
        sheet(sys.argv[2] if len(sys.argv) > 2 else "")
    else:
        opts = dict(a.split("=") for a in sys.argv[3:])
        render(sys.argv[1], sys.argv[2], int(opts.get("limit", 0)) or None, int(opts.get("seeds", 2)))
