"""A probe, not a fit: is what every form misses alike (ridges and edges of wide vessels too sharp, while more
smoothing after the merge costs the beading) a matter of the beam? The beam acts BEFORE the speckle, the
smoothing after it. The fitted form LABEL is rendered on fit pictures with the beam of the specification
(8.6 um FWHM, D5) and with wider beams; nothing else is changed (the tool's constant is set for the run; the
colleague's file is not touched).

    run.sh beam_probe.py SET KIND LABEL [n=N] [seeds=1] [beams=8.6,12,16]
        -> beam_probe__SET__KIND.jsonl in fitlib.out_dir(SET), out/beam_probe__SET__KIND.md (means)
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402
from fitlib import C, F, L, stats  # noqa: E402

SHOWN = ("ridge_fwhm_um", "wide_edge_um", "ridge_beading_cv", "bead_cv", "bead_r1", "ridge_over_V", "ridge_over_W", "wide_grain_cv", "V_over_W", "closed_share", "ends_per_mm", "cut_15")
name, kind, label = sys.argv[1], sys.argv[2], sys.argv[3]
opts = dict(a.split("=") for a in sys.argv[4:])
device = fl.DEVICE[name]
whole = name != "giarratano"
beams = [float(b) for b in opts.get("beams", "8.6,12,16").split(",")]
more_smooth = float(opts["smooth"]) if "smooth" in opts else None  # one more column: the preset's beam with this much more smoothing (px), for the price of width in beading either way
seeds = int(opts.get("seeds", 1))
entry = json.loads((fl.OUT / f"check_forms__{device}.json").read_text())[label]
display = C.display_of(name)
items = fl.subset(L.items(name, "fit"), int(opts["n"]) if "n" in opts else None)
real = sf.real_rows(name)
rows = []
preset_beam = F.R.BEAM_FWHM_UM
start = time.time()
path = fl.out_dir(name) / f"beam_probe__{name}__{kind}.jsonl"
with path.open("w") as handle:
    for item in items:
        layout = L.load_layout(L.layout_path(name, item["key"], kind))
        for beam in beams:
            F.R.BEAM_FWHM_UM = beam
            scene = F.layout_scene(layout, device, rules=(F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device]), keep_cover=False)
            form, shown, _ = fl.form_of(device, entry["form"], entry["theta"], display, scene.device.smooth_px)
            for seed in range(1, seeds + 1):
                shot = F.acquire(scene, form, seed, shown, gain_v=fl.gain_of(form, scene.slab[1]))
                row = {"key": item["key"], "beam_um": beam, "seed": seed, **stats.measure(shot["image"], item["um"], device, whole)}
                rows.append(row)
                handle.write(json.dumps(row, default=float) + "\n")
                if more_smooth is not None and beam == preset_beam:
                    from dataclasses import replace

                    shot = F.acquire(scene, form, seed, replace(shown, smooth_px=shown.smooth_px + more_smooth), gain_v=fl.gain_of(form, scene.slab[1]))
                    row = {"key": item["key"], "beam_um": -more_smooth, "seed": seed, **stats.measure(shot["image"], item["um"], device, whole)}
                    rows.append(row)
                    handle.write(json.dumps(row, default=float) + "\n")
        F.R.BEAM_FWHM_UM = preset_beam
        print(f"{name} {item['key']}: {time.time() - start:.0f} s", flush=True)
keys = sorted({r["key"] for r in rows})
text = [f"# Beam probe: {name} {kind}, {len(keys)} fit pictures, form {label} ({entry['form']}); mean over the pictures; in brackets the miss against the real pictures in SDs between real pictures", "",
        "| statistic | real | " + " | ".join(f"beam {b:g} um" for b in beams) + (f" | beam {preset_beam:g} um, smoothing + {more_smooth:g} px |" if more_smooth is not None else " |"), "|---|---|" + "---|" * (len(beams) + (more_smooth is not None))]
if more_smooth is not None:
    beams = beams + [-more_smooth]
table = {}
for stat in SHOWN:
    have = [k for k in keys if real.get(k, {}).get(stat) is not None]
    if len(have) < 3:
        continue
    sd = sf.real_sd(name, stat)
    rr = float(np.mean([real[k][stat] for k in have]))
    cells = []
    table[stat] = {"real": rr}
    for beam in beams:
        vals = [np.mean([r[stat] for r in rows if r["key"] == k and r["beam_um"] == beam and r.get(stat) is not None] or [np.nan]) for k in have]
        m = float(np.nanmean(vals))
        table[stat][f"{beam:g}"] = m
        cells.append(f"{m:.4g} [{(m - rr) / sd:+.2f}]")
    text.append(f"| {stat} | {rr:.4g} | " + " | ".join(cells) + " |")
(fl.OUT / f"beam_probe__{name}__{kind}.md").write_text("\n".join(text) + "\n")
(fl.OUT / f"beam_probe__{name}__{kind}.json").write_text(json.dumps({"set": name, "kind": kind, "label": label, "form": entry, "pictures": len(keys), "table": table}, indent=1) + "\n")
print("\n".join(text))
