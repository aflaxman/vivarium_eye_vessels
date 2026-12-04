"""Render the layouts of a set under the planted cases (cases.py) and measure every rendering with stats.py.

    run.sh run_planted.py SET KIND [part=fit] [limit=N] [seeds=2] [only=case,case]
        -> out/planted__SET__KIND.jsonl     one row per layout, case and seed (finished rows are skipped)

SET giarratano (regions, measured whole) or octagon / aroma / rose1 (scans, measured in the ring); KIND hand or
self. The base case gets two seeds more than the others (the spread between acquisitions). A change of the
layout (cases.LAYOUTS) is rendered under the base form. Nothing but numbers is written (also for ROSE-1).
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402
import stats  # noqa: E402


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    opts = dict(a.split("=") for a in sys.argv[3:])
    part, limit, seeds = opts.get("part", "fit"), int(opts.get("limit", 0)) or None, int(opts.get("seeds", 2))
    only = set(opts["only"].split(",")) if "only" in opts else None
    device = C.EXPORT[name][0]
    display = C.display_of(name)
    whole = name != "giarratano"
    forms = C.forms_of(device)
    path = C.OUT / f"planted__{name}__{kind}.jsonl"
    done = {(r["key"], r["case"], r["seed"]) for r in map(json.loads, path.read_text().splitlines())} if path.exists() else set()
    start = time.time()
    with path.open("a") as handle:
        for item in L.items(name, part)[:limit]:
            key, um = item["key"], item["um"]
            layout = L.load_layout(L.layout_path(name, key, kind))
            jobs = [(case, form, None) for case, form in forms.items()] + [(case, forms["base"], change) for case, change in C.LAYOUTS.items()]
            jobs += [(case, forms["base"], None) for case in C.EXTRA]
            jobs = [j for j in jobs if only is None or j[0] in only]
            if not layout.per_piece["wide"].any():
                jobs = [j for j in jobs if not j[0].startswith("wide") and j[0] != "all_thin"]
            if kind != "hand" or name != "giarratano":  # kinds of layout that exist for Giarratano's hand tracings only
                jobs = [j for j in jobs if j[0] not in ("blobs_wide", "smooth3")]
            scene = None
            for case, form, change in jobs:
                todo = [s for s in range(1, seeds + (3 if case == "base" else 1)) if (key, case, s) not in done]
                if not todo:
                    continue
                if change is None:
                    if scene is None:
                        scene = F.layout_scene(layout, device, rules=C.RULES(device), name=key)
                    use = scene
                else:
                    use = F.layout_scene(change(layout), device, rules=(form.looks,), name=key)
                extra = C.EXTRA.get(case, {})
                shown = replace(display, smooth_px=use.device.smooth_px + extra["smooth_add"]) if "smooth_add" in extra else display
                for seed in todo:
                    shot = F.acquire(use, form, seed, shown, speckle=extra.get("speckle", True))
                    row = {"set": name, "kind": kind, "key": key, "case": case, "seed": seed, "source": "planted", "gain_v": shot["gain_v"], **stats.measure(shot["image"], um, device, whole)}
                    handle.write(json.dumps(row, default=float) + "\n")
                handle.flush()
            print(f"{name} {kind} {key}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
