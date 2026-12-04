"""The test the coordinator asked for at 18:16 UTC (NOTE_FROM_THE_COORDINATOR_1816.md, and 1905): a form "v"
with the looks of the specification (one look and one more per 5 um of a lumen's height: version 1's count)
and the law of I2 (the mean of P Weibull variates), at the PUBLISHED overlap constant, beside `vl`.

    python -I -B test_v_form.py DEVICE [eyes=6001,6002,6003,6004]   -> out/measured_v__DEVICE.jsonl (a row per configuration, network and slab; resumable)
    python -I -B test_v_form.py table                               -> out/v_form.md (and printed)

"v" is NOT a form of the delivered module. It is made here without changing the module file: the function
that gives the looks an A-scan sees (`_seen_looks`) is replaced, for this process only, by one that returns
the looks of the specification with the limit of looks of the form's device, so that the projection, the
speckle and the expected signal of `vl` run on them. Configurations: AngioVue CV 0.55 and 0.60 (one variate),
Triton CV 0.30 and 0.35 (three variates), each with a limit of 8 and of 6 looks; overlap constant 0.32 and 0.50.
Floor, deep slab and display: the numbers fitted for `vl` (they were not fitted for "v"; the white is in units
of the plateau, which follows the CV and the limit). Networks: round 1 "units", eyes 6001 to 6004 (no number
was fitted on them), as delivered and as the probe with drawn_cut_um 15 and no nerve fibre bed. One
acquisition (seed 1). Measures: those of measure_update.py (the continuity colleague's and the judge's), and
the closed share at the cut that leaves 15 mm/mm2 computed at that cut.
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

sys.path.append(str(RENDER))
import instrument_stats as st  # noqa: E402

sys.path.append(str(OCTA / "continuity" / "real" / "code"))
import cont_measures as cm  # noqa: E402
import run_measure as rm  # noqa: E402
import tables as ct  # noqa: E402

NETS = {f"units_{eye}": OCTA / "continuity" / "model" / "work" / "nets" / f"units_{eye}_3" for eye in (6001, 6002, 6003, 6004)}
CONFIGS = {"angiovue_3mm": {"pairs": 1, "cvs": (0.55, 0.60)}, "triton_3mm": {"pairs": 3, "cvs": (0.30, 0.35)}}
LIMITS = (8.0, 6.0)
SLABS = {"as delivered": {}, "probe": dict(drawn_cut_um=15, nerve_fibre_bed=False)}
SEED = 1
REAL_FILES = {"angiovue_3mm": "measured__real__rose1.jsonl", "triton_3mm": "measured__real__triton_3mm.jsonl"}
ROWS = [
    ("grain of wide vessels, CV", "judge_wide_grain_cv", 3),
    ("beading of capillary ridges, CV", "judge_ridge_beading_cv", 3),
    ("capillary ridges over V", "judge_ridge_brightness_rel", 3),
    ("width of capillary ridges (um)", "judge_ridge_fwhm_um", 1),
    ("cut that leaves 15 mm/mm2 of line (W)", ("at_length", 15.0, "cut"), 3),
    ("at that cut: closed share, computed at the cut", "direct_closed", 3),
    ("at that cut: free ends per mm", ("at_length", 15.0, "by_cut_ends_per_mm"), 1),
    ("tracer: free ends per mm", "tr_ends_per_mm", 1),
    ("beading along the lines", "bead_cv", 3),
    ("floor level in the ring (W)", "floor_level", 3),
    ("median grey over V (a network decides it)", "judge_grey_p50_rel", 3),
]


def seen_spec(scene: R.Scene, rule: str = "spec") -> list:
    """The looks of the specification that an A-scan sees (as `R._seen_looks(scene, "spec")`), with the limit
    of looks of the device of the form (the module takes the limit of the scene's device, which is 8)."""
    limit = R.form_device(scene.device, "vl").looks_max
    key = ("seen_v", float(limit))
    if key not in scene.cache:
        out = []
        for share, look in zip(scene.lumen_share, scene.looks):
            blood = share.astype(np.float64) * look
            above = np.cumsum(blood, axis=0) - blood
            part = np.clip((limit - above) / np.maximum(blood, 1e-9), 0.0, 1.0)
            part = np.where(blood > 0, part, (above < limit).astype(float))
            out.append((look * part).astype(np.float32))
        scene.cache[key] = out
    return scene.cache[key]


def measure(shot: R.Shot, um: float, device: str) -> dict:
    pictures = {slab: np.asarray(shot.images[slab]) for slab in ("superficial", "deep")}
    results, _ = rm.measure_scan(pictures, um, device)
    try:
        judged = st.scan_statistics({slab: img.astype(np.float32) for slab, img in shot.images.items()}, um, device)
    except Exception as error:
        judged = {slab: {"failed": repr(error)} for slab in shot.images}
    out = {}
    for slab in ("superficial", "deep"):
        row = {**results[slab], **{f"judge_{k}": v for k, v in judged.get(slab, {}).items()}}
        cut = row.get("cut_for_15mm")
        if cut is not None and np.isfinite(cut):
            img = pictures[slab].astype(float)
            row["direct_closed"] = float(cm.closed_cells(img >= cut * cm.white(img), um)["share"])
        out[slab] = row
    return out


def run(device: str, eyes: list) -> None:
    config = CONFIGS[device]
    base = R.DEVICES[device]
    numbers = {k: v for k, v in base.vl.items() if k != "overlap_b"}  # the published overlap constant of the device
    um = base.pitch_um
    path = HERE / "out" / f"measured_v__{device}.jsonl"
    done = {(r["variant"], r["net"], r["content"]) for r in map(json.loads, path.read_text().splitlines())} if path.exists() else set()
    R._seen_looks = seen_spec  # for this process only: "v"
    start = time.time()
    for eye in eyes:
        net_name = f"units_{eye}"
        net = None
        for content, switches in SLABS.items():
            todo = [(cv, limit) for cv in config["cvs"] for limit in LIMITS if (f"v_cv{cv:g}_l{limit:g}", net_name, content) not in done]
            if not todo:
                continue
            net = net or R.load_network(NETS[net_name])
            scene = R.build_scene(net, replace(base, vl=dict(numbers, speckle_cv=config["cvs"][0], speckle_pairs=config["pairs"])), label_layers=False, **switches)
            assert scene.signals_vl is None
            for cv, limit in todo:
                one = replace(scene, device=replace(scene.device, vl=dict(scene.device.vl, speckle_cv=cv, looks_max=limit)), cache={})
                shot = R.render(one, SEED, "vl")
                inst = shot.record["instrument"]
                assert inst["overlap_b"] == base.overlap_b and inst["speckle_cv"] == cv and inst["looks_max"] == limit
                rows = measure(shot, um, device)
                variant = f"v_cv{cv:g}_l{limit:g}"
                with path.open("a") as handle:
                    for slab, row in rows.items():
                        handle.write(json.dumps({"variant": variant, "net": net_name, "content": content, "device": device, "slab": slab, "seed": SEED, "cv": cv, "looks_max": limit, "pairs": config["pairs"], "overlap_b": base.overlap_b,
                                                 "plateau_gain": shot.record["plateau_gain"], **row}, default=float) + "\n")  # fmt: skip
                s = rows["superficial"]
                print(f"{device} {net_name} {content} {variant}: grain {s.get('judge_wide_grain_cv') or float('nan'):.3f}, beading of ridges {s.get('judge_ridge_beading_cv') or float('nan'):.3f}, ridges over V {s.get('judge_ridge_brightness_rel') or float('nan'):.3f}, "
                      f"width {s.get('judge_ridge_fwhm_um') or float('nan'):.1f}, cut for 15 mm {s.get('cut_for_15mm') or float('nan'):.3f}, closed at the cut {s.get('direct_closed', float('nan')):.3f} | {time.time() - start:.0f} s", flush=True)  # fmt: skip
                del shot, one
            del scene
    print(f"{device}: done, {time.time() - start:.0f} s", flush=True)


def table() -> None:
    judge_real = json.loads((RENDER / "out" / "real_reference.json").read_text())
    direct = json.loads((HERE / "out" / "direct_closed.json").read_text())
    text = ["# The form \"v\" (the specification's looks, the law of I2, the published overlap constant) beside `all` and `vl`", "",
            "Round 1 \"units\", median of the eyes 6001 to 6004, one acquisition; superficial slab. Real: median (SD between pictures) of the development set.",
            "\"v\" is not a form of the delivered module (update/test_v_form.py); its floor and display are those fitted for `vl`.", ""]  # fmt: skip
    for device, config in CONFIGS.items():
        path = HERE / "out" / f"measured_v__{device}.jsonl"
        if not path.exists():
            continue
        v_rows = [json.loads(line) for line in path.read_text().splitlines()]
        main = [json.loads(line) for line in (HERE / "out" / f"measured__{device}.jsonl").read_text().splitlines()]
        real_rows = [r for r in ct.load(REAL_FILES[device]) if r.get("tile") is None and r["slab"] == "superficial"]
        fitted = R.DEVICES[device].vl
        for content, old_variants in (("as delivered", ("all", "vl")), ("probe", (None, "vl_fd15"))):
            columns = []
            if old_variants[0]:
                columns.append(("version 1: all", [r for r in main if r["variant"] == old_variants[0] and r["slab"] == "superficial" and r["net"] in NETS]))
            columns.append((f"vl (CV {fitted['speckle_cv']:g}, constant {fitted.get('overlap_b', R.DEVICES[device].overlap_b):g}, 8 looks)", [r for r in main if r["variant"] == old_variants[1] and r["slab"] == "superficial" and r["net"] in NETS]))
            for cv in config["cvs"]:
                for limit in LIMITS:
                    columns.append((f"v: CV {cv:g}, {limit:g} looks", [r for r in v_rows if r["variant"] == f"v_cv{cv:g}_l{limit:g}" and r["content"] == content and r["slab"] == "superficial"]))
            label = "network as delivered" if content == "as delivered" else "PROBE: drawn vessels under 15 um and the bed of the nerve fibre layer left out (no model of a network)"
            text += [f"**{device}, {label}.** Overlap constant of \"v\": {R.DEVICES[device].overlap_b:g} (published); variates behind a look: {config['pairs']}.", "",
                     "| quantity | real (SD) | " + " | ".join(f"{title} (n {len(rows)})" for title, rows in columns) + " |", "|---|---|" + "---|" * len(columns)]  # fmt: skip
            for name, key, digits in ROWS:
                if isinstance(key, str) and key.startswith("judge_"):
                    t = judge_real[device]["slabs"]["superficial"].get(key[6:])
                    real = f"{t['median']:.{digits}f} ({t['robust_sd']:.{digits}f})" if t and t.get("n") else "-"
                elif key == "direct_closed":
                    d = direct["real"].get(device, {}).get("superficial")
                    real = f"{d['median']:.{digits}f} ({d['sd']:.{digits}f})" if d else "-"
                else:
                    s = ct.stats([ct.value(r, key) for r in real_rows])
                    real = f"{s['median']:.{digits}f} ({s['sd']:.{digits}f})" if s["n"] else "-"
                cells = []
                for title, rows in columns:
                    if key == "direct_closed":
                        values = [r.get("direct_closed", direct["rendered"].get(device, {}).get(f"{r['variant']}|{r['net']}|superficial", {}).get("direct")) for r in rows]
                    else:
                        values = [ct.value(r, key) for r in rows]
                    s = ct.stats(values)
                    cells.append("-" if s["n"] == 0 else f"{s['median']:.{digits}f}")
                text.append(f"| {name} | {real} | " + " | ".join(cells) + " |")
            text.append("")
    (HERE / "out" / "v_form.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if "=" not in a]
    options = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    if args[0] == "table":
        table()
    else:
        run(args[0], [int(e) for e in options.get("eyes", "6001,6002,6003,6004").split(",")])
