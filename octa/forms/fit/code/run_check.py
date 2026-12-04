"""Render the pictures of a part of a set under named forms (out/check_forms__DEVICE.json) and measure them
with the whole of stats.measure (the statistics that were kept out of the cost among them).

    run.sh run_check.py SET KIND [part=check] [labels=fit:W-D17,...|all] [seeds=1] [truth_seeds=11] [n=N] [tag=TAG]
        -> check__SET__KIND[__TAG].jsonl in fitlib.out_dir(SET)   (ROSE-1: octa/restricted/forms/fit/)

Labels that begin with "truth:" are rendered with the truth seeds, the others with seeds 1 .. seeds.
Finished rows are skipped. Nothing but numbers is written.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L, stats  # noqa: E402


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    opts = dict(a.split("=") for a in sys.argv[3:])
    part = opts.get("part", "check")
    device = fl.DEVICE[name]
    whole = name != "giarratano"
    forms = json.loads((fl.OUT / f"check_forms__{device}.json").read_text())
    labels = list(forms) if opts.get("labels", "all") == "all" else opts["labels"].split(",")
    seeds = int(opts.get("seeds", 1))
    truth_seeds = [int(s) for s in opts.get("truth_seeds", "11").split(",")]
    items = fl.subset(L.items(name, part), int(opts["n"]) if "n" in opts else None)
    display = C.display_of(name)
    path = fl.out_dir(name) / (f"check__{name}__{kind}" + (f"__{opts['tag']}" if "tag" in opts else "") + ".jsonl")
    done = {(r["key"], r["label"], r["seed"]) for r in fl.load_rows(path)}
    rules = (F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device])
    start = time.time()
    with path.open("a") as handle:
        for i, item in enumerate(items):
            key, um = item["key"], item["um"]
            jobs = [(label, seed) for label in labels if label in forms for seed in (truth_seeds if label.startswith("truth:") else range(1, seeds + 1)) if (key, label, seed) not in done]
            if not jobs:
                continue
            layout = L.load_layout(L.layout_path(name, key, kind))
            for shift in sorted({float(forms[label]["theta"].get("dlum", 0.0)) for label, _ in jobs}):
                lay = layout if shift == 0.0 else L.shift_capillary(layout, shift)
                scene = F.layout_scene(lay, device, rules=rules, keep_cover=False, name=key)
                for label, seed in jobs:
                    entry = forms[label]
                    if float(entry["theta"].get("dlum", 0.0)) != shift:
                        continue
                    form, shown, _ = fl.form_of(device, entry["form"], entry["theta"], display, scene.device.smooth_px)
                    shot = F.acquire(scene, form, seed, shown, gain_v=fl.gain_of(form, scene.slab[1]))
                    row = {"set": name, "kind": kind, "key": key, "part": part, "label": label, "form": entry["form"], "seed": seed, "theta": entry["theta"], **stats.measure(shot["image"], um, device, whole)}
                    handle.write(json.dumps(row, default=float) + "\n")
                    for k in [k for k in scene.cache if k[0] == "seen" and k[2] not in (8.0, None)]:
                        scene.cache.pop(k)
                del scene
            handle.flush()
            print(f"{name} {kind} {part} {i + 1}/{len(items)}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
