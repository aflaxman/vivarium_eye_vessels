"""The check's own statistics (mystats.measure) on the real pictures of a part and on renderings of their
layouts, made with the colleagues' tool at the colleagues' numbers (fit/out/check_forms__DEVICE.json).

    python run_mine.py SET KIND [part=check] [labels=a,b,...] [seeds=3] [variants=base,lumen-1,...] [n=N] [tag=TAG]
        -> out/mine__SET__KIND[__TAG].jsonl   (numbers only; ROSE-1 is not read by this script)

The colleagues' code is used to read the layouts and to render (forms.acquire through fitlib.form_of and
fitlib.gain_of, exactly as fit/code/run_check.py renders); the statistics are mine and import nothing of theirs.
variants are changes of the layout (the assumptions, varied): lumen-1, lumen+1 (every thin lumen 1 um smaller /
larger), depth30, depth70 (the axis of every line at 30 / 70 um), less_random, less_dimmest (a tenth of the
thin stretches removed).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMS = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(FORMS / "fit" / "code"))
import mystats  # noqa: E402

import fitlib as fl  # noqa: E402  (the colleagues' tool: rendering only)
from fitlib import C, F, L  # noqa: E402

VARIANTS = {
    "base": lambda lay: lay,
    "lumen-1": lambda lay: L.shift_capillary(lay, -1.0),
    "lumen+1": lambda lay: L.shift_capillary(lay, 1.0),
    "depth30": lambda lay: L.change_depth(lay, 30.0),
    "depth70": lambda lay: L.change_depth(lay, 70.0),
    "less_random": lambda lay: L.remove_stretches(lay, 0.1, "random"),
    "less_dimmest": lambda lay: L.remove_stretches(lay, 0.1, "dimmest"),
}


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    assert name in ("giarratano", "octagon", "rose1"), "Giarratano development regions, OCTAGON, or the ROSE-1 TRAINING folder (rows of numbers under octa/restricted/forms/verify/ only)"
    opts = dict(a.split("=") for a in sys.argv[3:])
    part = opts.get("part", "check")
    device = fl.DEVICE[name]
    whole = name != "giarratano"
    forms = json.loads((fl.OUT / f"check_forms__{device}.json").read_text())
    extra = HERE.parent / "out" / f"extra_forms__{device}.json"  # the check's own labels (the proposal as section 8.2 writes it)
    if extra.exists():
        forms.update(json.loads(extra.read_text()))
    theirs = opts.get("theirs", "0") == "1"  # also the colleagues' cost statistics (fitlib.cost_measure), keys "their_"
    seeds = int(opts.get("seeds", 3))
    wanted = [(e.split("@")[0], int(e.split("@")[1]) if "@" in e else seeds) for e in opts["labels"].split(",")]  # label@k: k seeds
    variants = opts.get("variants", "base").split(",")
    items = fl.subset(L.items(name, part), int(opts["n"]) if "n" in opts else None)
    display = C.display_of(name)
    out_dir = HERE.parent / "out" if name != "rose1" else FORMS.parent / "restricted" / "forms" / "verify"  # ROSE-1: restricted, numbers only
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / (f"mine__{name}__{kind}" + (f"__{opts['tag']}" if "tag" in opts else "") + ".jsonl")
    done = {(r["key"], r["variant"], r["label"], r["seed"]) for r in fl.load_rows(path)}
    rules = (F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device])
    start = time.time()
    with path.open("a") as handle:
        for i, item in enumerate(items):
            key, um = item["key"], item["um"]
            if name == "giarratano":
                assert 1 <= int(key) <= 30
            if name == "rose1":
                assert key.startswith("train_") and "test" not in str(item["slabs"]["superficial"])
            if (key, "real", "real", 0) not in done:
                picture = L.rd.read_grey(item["slabs"]["superficial"])
                handle.write(json.dumps({"set": name, "kind": kind, "key": key, "part": part, "variant": "real", "label": "real", "seed": 0, **mystats.measure(picture, um, whole)}, default=float) + "\n")
            layout = L.load_layout(L.layout_path(name, key, kind))
            for variant in variants:
                jobs = [(label, seed) for label, count in wanted for seed in range(1, count + 1) if (key, variant, label, seed) not in done]
                if not jobs:
                    continue
                scene = F.layout_scene(VARIANTS[variant](layout), device, rules=rules, keep_cover=False, name=key)
                for label, seed in jobs:
                    entry = forms[label]
                    form, shown, shift = fl.form_of(device, entry["form"], entry["theta"], display, scene.device.smooth_px)
                    assert shift == 0.0
                    shot = F.acquire(scene, form, seed, shown, gain_v=fl.gain_of(form, scene.slab[1]))
                    row = {"set": name, "kind": kind, "key": key, "part": part, "variant": variant, "label": label, "form": entry["form"], "seed": seed, **mystats.measure(shot["image"], um, whole)}
                    if theirs:
                        row.update({f"their_{k}": v for k, v in fl.cost_measure(shot["image"], um, device, whole).items()})
                    handle.write(json.dumps(row, default=float) + "\n")
                    for k in [k for k in scene.cache if k[0] == "seen" and k[2] not in (8.0, None)]:
                        scene.cache.pop(k)
                del scene
                handle.flush()
            print(f"{name} {kind} {part} {i + 1}/{len(items)}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
