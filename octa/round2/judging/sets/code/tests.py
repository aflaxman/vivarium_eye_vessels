"""Checks of what render_sets.py relies on, on one network that is on disk.

    /opt/vev/bin/python -I -B tests.py DESIGN SEED        -> work/logs/tests_DESIGN_SEED.json, exit code = failures

T1  The labels of the renderer do not depend on the noise seed (so one label per network and form).
T2  A scene that is handed the weights of "loss" beside a form of forms.WEIGHTS gives the picture of
    "loss" that the renderer's own scene gives, pixel for pixel, and the same labels.
T3  Every label of the sets lies on its picture: correlation of the label with the picture under shifts
    (the renderer's own registration), on the noise-free signal and on a noisy picture; within 0.2 px.
T4  The same seed gives the same picture again (the renderer's promise, checked through this code).
T5  In the form "all" every vessel is shown, so each rule is the pilot's applied to all vessels.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402
import forms as forms_of  # noqa: E402
import policies as P  # noqa: E402

R = P.R


def main() -> int:
    design, seed = sys.argv[1], int(sys.argv[2])
    out: dict = {"design": design, "seed": seed, "checks": []}
    failures = 0

    def check(name: str, ok: bool, detail: object) -> None:
        nonlocal failures
        failures += 0 if ok else 1
        out["checks"].append(dict(name=name, ok=bool(ok), detail=detail))
        c.say("ok  " if ok else "FAIL", name, detail)

    net = R.load_network(c.network_prefix(design, seed))
    scene = forms_of.scene_for(R, net, c.DEVICE, c.FORMS)
    mine = P.pieces_as_net(net, scene)
    s1, s2 = c.noise_seed(seed, 0), c.noise_seed(seed, 1)

    # T1
    for form in c.FORMS:
        a, b = R.labels(scene, R.render(scene, s1, form)), R.labels(scene, R.render(scene, s2, form))
        differing = [k for k in a if not np.array_equal(a[k], b[k])]
        check(f"T1 labels of the renderer the same for two noise seeds, form {form}", not differing and set(a) == set(b), dict(arrays=len(a), differing=differing))

    # T4
    again = R.render(scene, s1, "loss")
    first = R.render(scene, s2, "loss")
    first = R.render(scene, s1, "loss")
    check("T4 the same seed gives the same pictures", all(np.array_equal(again.images[k], first.images[k]) for k in again.images), {k: int((again.images[k] != first.images[k]).sum()) for k in again.images})

    # T3
    registration = {}
    worst = 0.0
    for form in c.FORMS:
        shot = R.render(scene, s1, form)
        rendered = R.labels(scene, shot)
        labels, info = P.make(net, scene, form, rendered, mine)
        for slab, spec in c.SLABS.items():
            for name in spec["labels"]:
                label = labels[slab][name]
                if not label.any():
                    registration[f"{form} {slab} {name}"] = "empty label"
                    continue
                on_clean = R.registration(label, rendered[f"noise_free_{spec['render']}"])
                on_picture = R.registration(label, shot.images[spec["render"]])
                registration[f"{form} {slab} {name}"] = dict(noise_free=[round(on_clean["dx"], 3), round(on_clean["dy"], 3)], picture=[round(on_picture["dx"], 3), round(on_picture["dy"], 3)],
                                                             peak=round(on_picture["peak"], 3))
                worst = max(worst, abs(on_clean["dx"]), abs(on_clean["dy"]), abs(on_picture["dx"]), abs(on_picture["dy"]))
        if form == "all":
            shown_all = P.shown(scene, "all")
            check("T5 in the form 'all' every vessel is shown", bool(shown_all.all()), dict(pieces=int(len(shown_all)), not_shown=int((~shown_all).sum())))
    check("T3 every label within 0.2 px of its picture (shift of the label in pixels: dx, dy)", worst <= 0.2, dict(worst_px=round(worst, 3), labels=registration))

    # T2
    forms_of.WEIGHTS["half"] = lambda network, dev: np.where(network.segments["kind"].to_numpy() == 3, 0.5, 1.0)
    other = forms_of.scene_for(R, net, c.DEVICE, ("loss", "half"))
    a, b = R.render(scene, s1, "loss"), R.render(other, s1, "loss")
    same_pictures = {k: int((a.images[k] != b.images[k]).sum()) for k in a.images}
    la, lb = R.labels(scene, a), R.labels(other, b)
    differing = [k for k in la if k not in lb or not np.array_equal(la[k], lb[k])]
    half = R.render(other, s1, "half")
    check("T2 'loss' beside a form of forms.WEIGHTS is the renderer's own 'loss' (pixels that differ per slab; labels that differ)", not any(same_pictures.values()) and not differing,
          dict(pixels=same_pictures, labels=differing, forms_of_the_scene=list(other.signals), median_grey_superficial=dict(loss=float(np.median(a.images["superficial"])), half=float(np.median(half.images["superficial"])))))
    del forms_of.WEIGHTS["half"]

    out["failures"] = failures
    c.write_json(c.LOGS / f"tests_{design}_{seed}.json", out)
    return failures


if __name__ == "__main__":
    sys.exit(main())
