"""The proof of the build, and tests of what forms.py adds.

    run.sh test_forms.py quick     a small network (hand tracings of nine regions as a network): seconds to a minute
    run.sh test_forms.py full      a whole network of a design (lobules, eye 6001) on AngioVue and Triton as well
    -> out/test_forms.json

1. With D4 and D17 (log-normal looks, one look and one more per 5 um, the device's CV, constant and limit)
   `forms.acquire` must give the form "all" of version 1 of the renderer (ref/octa_render_v1.py, md5
   11dfbbeb), picture and linear array, element for element.
2. With I1 and I2 (the looks by height, the mean of P Weibull variates) and the numbers of the device's
   form "vl" it must give the form "vl" of version 2 (ref/octa_render_v2.py, md5 07f75f0f).
3. What is new: the light's rule of looks reduces to I1 and to D17 at the numbers that make it them; the
   unit V under a correlation along depth is the raw-volume experiment's (1.96, 1.72, 1.56); a wide vessel
   under "follow" reads the column's expected value; planted gains of a lone capillary over a wide vessel.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forms as F  # noqa: E402

R2 = F.R
R1 = F.load_module(HERE / "ref" / "octa_render_v1.py", "octa_render_v1")
OCTA = F.OCTA
WORK = HERE.parent / "out" / "work"
RESULT: dict = {"cases": [], "checks": []}


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULT["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
    print(("ok   " if ok else "FAIL ") + name + (": " + detail if detail else ""), flush=True)


def small_network() -> str:
    """The hand tracings of nine regions (continuity/model/work/nets/tracing_0_3) with kind 3, so that the
    renderer reads them: a real layout of one depth as a network in the exchange format."""
    source = OCTA / "continuity" / "model" / "work" / "nets" / "tracing_0_3"
    target = WORK / "nets" / "tracing_0_3"
    target.parent.mkdir(parents=True, exist_ok=True)
    if not Path(f"{target}.json").exists():
        seg = pd.read_parquet(f"{source}_segments.parquet")
        seg["kind"] = np.int8(3)
        seg.to_parquet(f"{target}_segments.parquet")
        pd.read_parquet(f"{source}_nodes.parquet").to_parquet(f"{target}_nodes.parquet")
        Path(f"{target}.json").write_text(Path(f"{source}.json").read_text())
        Path(f"{target}_layers.npz").write_bytes(Path(f"{source}_layers.npz").read_bytes())
    return str(target)


def compare(prefix: str, device: str, seeds=(1, 2)) -> None:
    start = time.time()
    dev = R2.device(device)
    mine = F.network_scene(R2.load_network(prefix), dev)
    t_mine = time.time() - start
    start = time.time()
    old = R1.build_scene(R1.load_network(prefix), device, label_layers=False)
    new = R2.build_scene(R2.load_network(prefix), device, label_layers=False)
    t_ref = time.time() - start
    vd = R2.form_device(dev, "vl")
    form_all = F.Form("lognormal", 1, dev.speckle_cv, F.Looks("d17"), dev.looks_max, dev.overlap_b)
    form_vl = F.Form("weibull", vd.speckle_pairs, vd.speckle_cv, F.Looks("i1"), vd.looks_max, vd.overlap_b)
    for seed in seeds:
        for label, ref, form, display, switches in (
            ("all (version 1)", R1.render(old, seed, "all"), form_all, F.Display.of(dev), {}),
            ("all (version 2)", R2.render(new, seed, "all"), form_all, F.Display.of(dev), {}),
            ("vl (version 2)", R2.render(new, seed, "vl"), form_vl, F.Display.of(vd), {}),
            ("all without speckle (version 1)", R1.render(old, seed, "all", speckle=False), form_all, F.Display.of(dev), {"speckle": False}),
            ("vl without floor (version 2)", R2.render(new, seed, "vl", floor=False), form_vl, F.Display.of(vd), {"floor": False}),
        ):
            shot = F.acquire(mine, form, seed, display, **switches)
            a, b = ref.images["superficial"], shot["image"]
            la, lb = np.asarray(ref.linear["superficial"]), shot["linear"]
            row = {"network": Path(prefix).name, "device": device, "seed": seed, "form": label, "pixels": int(a.size), "pixels_that_differ": int((a != b).sum()),
                   "largest_grey_difference": int(np.abs(a.astype(int) - b.astype(int)).max()), "largest_linear_difference_v": float(np.abs(la - lb).max()),
                   "plateau_gain_reference": float(ref.record["plateau_gain"]), "plateau_gain_mine": float(shot["gain_v"]), "mean_grey": float(a.mean())}  # fmt: skip
            RESULT["cases"].append(row)
            check(f"{Path(prefix).name} {device} seed {seed}: {label}", row["pixels_that_differ"] == 0 and row["largest_linear_difference_v"] == 0.0,
                  f"{row['pixels_that_differ']} of {row['pixels']} pixels differ, largest linear difference {row['largest_linear_difference_v']:.2e} V, mean grey {row['mean_grey']:.1f}")
    print(f"   scenes: mine {t_mine:.0f} s, the two references {t_ref:.0f} s", flush=True)
    return mine


def straight(pixels: int, lumens: list, depth: float = 50.0, spacing: int = 12) -> F.Layout:
    """Parallel straight vessels along the rows, one per lumen, `spacing` pixels apart."""
    rows = np.array([spacing * (i + 1) for i in range(len(lumens))], dtype=float)
    return F.Layout(pixels, np.full(len(lumens), -2.0), rows + 0.37, np.full(len(lumens), pixels + 2.0), rows + 0.37, np.array(lumens, dtype=float), depth)


def new_parts(scene_net) -> None:
    dev = "angiovue_3mm"
    # (a) the light's rule at the numbers of I1 and of D17
    lay = straight(64, [5.0, 6.5, 8.0, 14.0, 40.0], spacing=10)
    scene = F.layout_scene(lay, dev, rules=(F.Looks("d17"), F.Looks("i1"), F.Looks("light", 0.0, 5.0, 0.0), F.Looks("light", 0.0, 5.0, 1.0)))
    for rule, twin in ((F.Looks("i1"), F.Looks("light", 0.0, 5.0, 0.0)), (F.Looks("d17"), F.Looks("light", 0.0, 5.0, 1.0))):
        d = max(float(np.abs(a - b).max()) for a, b in zip(F.looks_of(scene, rule), F.looks_of(scene, twin)))
        f1 = F.Form("weibull", 1, 0.6, rule, 8.0, 0.32)
        f2 = F.Form("weibull", 1, 0.6, twin, 8.0, 0.32)
        differ = int((F.acquire(scene, f1, 3)["image"] != F.acquire(scene, f2, 3)["image"]).sum())
        check(f"light rule with the numbers of {rule.kind} is {rule.kind}", d <= 0.011 and differ <= 2, f"largest difference of looks {d:.4f}, {differ} pixels of the picture differ")
    # (b) looks of a lumen: the painted looks summed over its cells, at the fine pixels of the row its axis lies in
    lumens = [5.0, 6.5, 8.0, 14.0, 40.0]
    device = F.region_device(dev, 64)
    n = 64 * F.FINE + 2 * F.MARGIN
    rules = [F.Looks("d17"), F.Looks("i1"), F.Looks("light", 10.7, 6.9, 0.4)]
    _, stacks, _ = F.paint(scene.geometry, device.fine_um, n, scene.z0_um, scene.cells, rules)
    for rule, stack in zip(rules, stacks):
        found, want = [], []
        for i, lumen in enumerate(lumens):
            axis = F.FINE * (10 * (i + 1) + 0.37) + F.MARGIN  # fine row coordinate of the axis
            row = int(np.floor(axis))
            off = (row + 0.5 - axis) * device.fine_um
            height = 2.0 * np.sqrt(max((lumen / 2) ** 2 - off * off, 0.0))
            found.append(float(stack[:, row, n // 2].sum()) / 100.0)
            want.append(float(rule.count(height)))
        worst = max(abs(a - b) for a, b in zip(found, want))
        check(f"looks of a lumen summed over its cells, {rule.kind}", worst <= 0.03, "found " + ", ".join(f"{a:.2f}" for a in found) + "; rule " + ", ".join(f"{b:.2f}" for b in want))
    # (c) the unit V under a correlation along depth: the raw-volume experiment's numbers
    base = F.Form("weibull", 1, 0.60, F.Looks("i1"), 8.0, 0.32)
    got = [F.unit_v(F.Form("weibull", 1, 0.60, F.Looks("i1"), 8.0, 0.32, d)) for d in (0.0, 11.0, 18.0)]
    check("unit V, Weibull 0.60, 8 looks, 0 / 11 / 18 um along depth", all(abs(a - b) < 0.012 for a, b in zip(got, (1.96, 1.72, 1.56))), ", ".join(f"{g:.3f}" for g in got) + " (amendment: 1.96, 1.72, 1.56)")
    RESULT["unit_v"] = {"weibull_0.60_8_looks_depth_0_11_18": got, "lognormal_0.45_8": F.unit_v(F.Form()), "weibull_0.60_6_looks": F.unit_v(F.Form("weibull", 1, 0.6, F.Looks("i1"), 6.0))}
    # (d) a wide vessel and lone capillaries, 48 seeds: plateau over V, capillary over plateau, by form
    lay = straight(96, [6.5, 6.5, 6.5, 40.0, 60.0], spacing=14)
    scene = F.layout_scene(lay, dev, rules=(F.Looks("d17"), F.Looks("i1"), F.candidates(dev)["light (follow)"].looks))
    flat = F.Display(white=2.0, levels=256, noise=None, smooth_px=0.0)
    table = {}
    for name, form in {"D4 + D17": F.Form("lognormal", 1, 0.45), "I2 + D17": F.Form("weibull", 1, 0.60), "I2 + I1": base, "I2 + I1, 11 um": F.Form("weibull", 1, 0.60, F.Looks("i1"), 8.0, 0.32, 11.0),
                       "I2 + I1, 18 um": F.Form("weibull", 1, 0.60, F.Looks("i1"), 8.0, 0.32, 18.0), "I2 + D17, 18 um": F.Form("weibull", 1, 0.60, F.Looks("d17"), 8.0, 0.32, 18.0),
                       "light, follow": F.candidates(dev)["light (follow)"], "light, follow, tail 0.61": __import__("dataclasses").replace(F.candidates(dev)["light (follow)"], tail_weight=0.61)}.items():  # fmt: skip
        lin = np.mean([F.acquire(scene, form, seed, flat)["linear"] for seed in range(1, 25)], axis=0)
        clean = F.acquire(scene, form, 1, flat, speckle=False)["flow"]
        cap = float(np.mean([lin[14 * (i + 1), 8:-8].mean() for i in range(3)]))
        cap_clean = float(np.mean([clean[14 * (i + 1), 8:-8].mean() for i in range(3)]))
        w40, w60 = float(lin[56, 8:-8].mean()), float(lin[70, 8:-8].mean())
        table[name] = {"unit_v": F.unit_v(form, max(0.0, scene.slab[1] - 70.0)), "capillary_6.5um_over_V": cap, "capillary_noise_free_signal": cap_clean, "vessel_40um_over_V": w40, "vessel_60um_over_V": w60, "capillary_over_40um": cap / w40}
        print(f"   {name:26s} V {table[name]['unit_v']:.3f}  capillary {cap:.3f} V (noise-free signal {cap_clean:.3f})  40 um {w40:.3f} V  60 um {w60:.3f} V  capillary / 40 um {cap / w40:.3f}", flush=True)
    RESULT["lone_vessels"] = table
    check("a vessel of 40 and of 60 um read one V under a limit of 8 looks (D4 + D17)", abs(table["D4 + D17"]["vessel_40um_over_V"] - 1) < 0.03 and abs(table["D4 + D17"]["vessel_60um_over_V"] - 1) < 0.03)
    check("... and under a correlation of 18 um along depth (I2 + I1)", abs(table["I2 + I1, 18 um"]["vessel_60um_over_V"] - 1) < 0.04, f"{table['I2 + I1, 18 um']['vessel_60um_over_V']:.3f}")
    r17, r1 = table["I2 + D17"]["capillary_over_40um"], table["I2 + I1"]["capillary_over_40um"]
    check("capillary over plateau, Weibull 0.60: D17's looks above I1's (amendment: 0.71 to 0.79 and 0.58 to 0.62 as gains)", r17 > r1 + 0.05, f"{r17:.3f} and {r1:.3f} with the overlap law in (a 6.5 um lumen under B 0.32)")
    law = R2.look_law(0.60, 1)
    gains = {"2.3 looks over 8": law.gain(2.3) / law.gain(8.0), "1.3 looks over 8": law.gain(1.3) / law.gain(8.0)}
    RESULT["gain_ratios_weibull_0.60"] = gains
    check("the gains alone", 0.70 < gains["2.3 looks over 8"] < 0.80 and 0.56 < gains["1.3 looks over 8"] < 0.63, ", ".join(f"{k}: {v:.3f}" for k, v in gains.items()))
    check("follow: a vessel of 40 um reads the unit V of the form", abs(table["light, follow"]["vessel_40um_over_V"] - 1) < 0.05, f"{table['light, follow']['vessel_40um_over_V']:.3f}; 60 um: {table['light, follow']['vessel_60um_over_V']:.3f}")
    # (e) black point and seeds
    shot = F.acquire(scene, base, 5, F.Display(white=1.2, black=0.1, noise=None))
    again = F.acquire(scene, base, 5, F.Display(white=1.2, black=0.1, noise=None))
    lin = shot["linear"]
    want = np.round(255.0 * np.clip((lin.astype(float) - 0.1) / 1.1, 0, 1)).astype(np.uint8)
    check("black point of the display", int(np.abs(want.astype(int) - shot["image"].astype(int)).max()) <= 1)
    check("the same scene, form and seed give the same picture", bool((shot["image"] == again["image"]).all()))
    # (f) a rule of looks added to a scene later is the rule painted at the start
    late = F.layout_scene(lay, dev, rules=(F.Looks("d17"),))
    d = max(float(np.abs(a - b).max()) for a, b in zip(F.looks_of(late, F.Looks("i1")), F.looks_of(scene, F.Looks("i1"))))
    check("a rule of looks painted later is the same array", d == 0.0)


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "quick"
    start = time.time()
    small = small_network()
    scene = None
    for device in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        scene = compare(small, device)
    if mode == "full":
        big = str(OCTA / "round2" / "lobules" / "networks" / "6001_fovea3mm")
        compare(big, "angiovue_3mm", seeds=(1,))
        compare(big, "triton_3mm", seeds=(1,))
    new_parts(scene)
    RESULT["mode"] = mode
    RESULT["seconds"] = round(time.time() - start, 1)
    RESULT["failed"] = [c["name"] for c in RESULT["checks"] if not c["ok"]]
    (HERE.parent / "out" / f"test_forms_{mode}.json").write_text(json.dumps(RESULT, indent=1) + "\n")
    print(f"{len(RESULT['checks']) - len(RESULT['failed'])} of {len(RESULT['checks'])} checks hold; {RESULT['seconds']} s")


if __name__ == "__main__":
    main()
