"""The tiles of the small blind panel: 8 real Triton superficial slabs and 24 simulated ones.

    run.sh code/make_panel.py RULE_A RULE_B        (the recommended rule and the second-best)

Real: 8 right eyes of 8 persons of OCTAGON (healthy, 3 mm, superficial), taken in the order of a hash
among the right eyes whose zone centre lies within 0.3 mm of the middle of the picture (a simulated field
can be moved that far inside the margin of its network); nothing else is looked at in choosing them.
Simulated: seeds 6401 to 6424, every tile an eye of its own; odd seeds built with the prototype "lobules",
even seeds with "fitted" (work/nets/panel); seeds 6401 to 6408 as specified (T0), 6409 to 6416 under
RULE_A, 6417 to 6424 under RULE_B, so every group has four eyes of each design. Rendered with the frozen
renderer (work/renderer), Triton 3 mm, judging mode, the renderer's own loss of capillaries with its
calibrated number, no motion, noise seed = the seed of the eye. The field of a simulated tile is moved off
the fovea by the offset that one of the eligible real right eyes has (by a hash of the seed), because a
real scan is not centred on the fovea and a simulated one would otherwise always be.

All tiles: PNG, 8-bit grey, 320 x 320, no text, no border, written by the same call. Names tile_001.png ...
tile_032.png in an order drawn from the operating system's randomness (kept in the key). tiles/manifest.json
lists the names and nothing else. key/key.json holds for every tile its group and where it comes from, and
per group the trivial statistics that could tell it (mean grey, 99th percentile, shares of black and white
pixels, file size).
"""
from __future__ import annotations

import json
import secrets
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "work" / "renderer"))
import calibrated  # noqa: E402
import octa_render as R  # noqa: E402

import eyes  # noqa: E402
import spokes  # noqa: E402
import twigs as T  # noqa: E402

sys.path.insert(0, str(spokes.JUDGE))
import realdata as rd  # noqa: E402

TILES, KEY, WORK = ROOT / "tiles", ROOT / "key", ROOT / "work" / "panel"
REACH_UM = 300.0


def eligible_real() -> list[dict]:
    """Right eyes of OCTAGON with the zone centre within REACH_UM of the middle, with that offset (um; x to
    the right, y down), from the measurement of work/real_spokes.json."""
    measured = json.loads((ROOT / "work" / "real_spokes.json").read_text())["triton_3mm"]
    out = []
    for item in rd.scans("triton_3mm"):
        if not item["key"].endswith("_R"):
            continue
        p = measured[item["key"]]["picture"]
        dx = (p["centre_col"] - (p["pixels"][1] - 1) / 2) * p["um"]
        dy = (p["centre_row"] - (p["pixels"][0] - 1) / 2) * p["um"]
        if np.hypot(dx, dy) <= REACH_UM:
            out.append({"key": item["key"], "path": str(item["slabs"]["superficial"]), "dx_um": float(dx), "dy_um": float(dy)})
    return out


def main() -> None:
    rule_a, rule_b = sys.argv[1], sys.argv[2]
    for folder in (TILES, KEY, WORK):
        folder.mkdir(parents=True, exist_ok=True)
    real = eligible_real()
    order = np.argsort(T.hash_of(20261203, 9001, np.arange(len(real))))
    chosen = [real[k] for k in order[:8]]
    dev = calibrated.device("triton_3mm")
    entries = []
    for item in chosen:
        img = rd.read_grey(Path(item["path"])).astype(np.uint8)
        entries.append({"group": "real", "source": "OCTAGON healthy, 3 mm, superficial, " + item["key"], "image": img, "zone_offset_um": [item["dx_um"], item["dy_um"]]})
    for seed in range(6401, 6425):
        design = "lobules" if seed % 2 == 1 else "fitted"
        group, rule = ("T0", "T0") if seed <= 6408 else ("rule A", rule_a) if seed <= 6416 else ("rule B", rule_b)
        donor = real[int(T.hash_of(20261203, 9002, seed) % np.uint64(len(real)))]
        stem = WORK / f"sim_{seed}"
        if stem.with_suffix(".png").exists() and stem.with_suffix(".json").exists() and json.loads(stem.with_suffix(".json").read_text())["rule"] == rule:
            img = np.asarray(Image.open(stem.with_suffix(".png")))
            record = json.loads(stem.with_suffix(".json").read_text())
        else:
            start = time.time()
            net = T.load(ROOT / "work" / "nets" / "panel" / f"{design}_{seed}_3mm")
            changed = T.apply(net, rule, eyes.node_table(seed))
            # the field is moved so that the fovea stands where the donor's zone centre stands in its picture
            # (the margin that the network has around the moved field is smaller by the move, and is said so)
            moved = max(abs(donor["dx_um"]), abs(donor["dy_um"])) / 1000.0
            changed.meta["field"] = dict(changed.meta["field"], centre=[-donor["dx_um"] / 1000.0, donor["dy_um"] / 1000.0], margin=float(changed.meta["field"].get("margin", 0.0)) - moved)
            rnet = R.Network(changed.nodes, changed.segments, changed.meta, changed.layers or None, f"panel_{seed}", coded=False)
            R.check_network(rnet)
            scene = R.build_scene(rnet, dev, label_layers=False)
            shot = R.render(scene, seed=seed, form="loss")
            img = np.asarray(shot.images["superficial"]).astype(np.uint8)
            Image.fromarray(img).save(stem.with_suffix(".png"))
            record = {"seed": seed, "design": design, "rule": rule, "field_centre_mm": changed.meta["field"]["centre"], "offset_of": donor["key"], "noise_seed": seed, "seconds": round(time.time() - start, 1)}
            stem.with_suffix(".json").write_text(json.dumps(record))
            print(seed, design, rule, record["seconds"], "s", flush=True)
            del scene, shot
        entries.append({"group": group, "source": f"seed {seed}, prototype {design}, rule {rule}", "image": img, **{k: record[k] for k in ("seed", "design", "rule", "field_centre_mm", "offset_of", "noise_seed")}})
    assert all(e["image"].shape == (320, 320) and e["image"].dtype == np.uint8 for e in entries)
    shuffle = list(range(len(entries)))
    secrets.SystemRandom().shuffle(shuffle)
    key = {"made": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "rule_A_recommended": rule_a, "rule_B_second": rule_b, "renderer": "work/renderer (frozen copy), triton_3mm, judging mode, form loss, loss number %.4g" % dev.loss_number, "tiles": {}, "groups": {}}
    names = []
    for position, k in enumerate(shuffle, start=1):
        e = entries[k]
        name = f"tile_{position:03d}.png"
        Image.fromarray(e["image"], mode="L").save(TILES / name, format="PNG", optimize=False, compress_level=6)
        names.append(name)
        e["file"] = name
        e["bytes"] = (TILES / name).stat().st_size
        key["tiles"][name] = {k2: v for k2, v in e.items() if k2 not in ("image", "file")}
    (TILES / "manifest.json").write_text(json.dumps({"tiles": names}, indent=1) + "\n")
    for group in ("real", "T0", "rule A", "rule B"):
        mine = [e for e in entries if e["group"] == group]
        stat = lambda f: [float(f(e["image"])) for e in mine]
        ms = lambda v: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)), "min": float(np.min(v)), "max": float(np.max(v))}
        key["groups"][group] = {
            "tiles": len(mine), "mean_grey": ms(stat(np.mean)), "grey_p99": ms(stat(lambda a: np.percentile(a, 99))), "grey_p50": ms(stat(np.median)),
            "share_black": ms(stat(lambda a: (a == 0).mean())), "share_white": ms(stat(lambda a: (a == 255).mean())), "sd_grey": ms(stat(np.std)),
            "file_bytes": ms([e["bytes"] for e in mine]), "shape": [320, 320], "bit_depth": 8, "mode": "L",
        }  # fmt: skip
    (KEY / "key.json").write_text(json.dumps(key, indent=1, default=float) + "\n")
    for group, g in key["groups"].items():
        print(f"{group:7s} n {g['tiles']} mean grey {g['mean_grey']['mean']:.1f} ± {g['mean_grey']['sd']:.1f}, median {g['grey_p50']['mean']:.1f}, p99 {g['grey_p99']['mean']:.0f}, black {g['share_black']['mean']:.3f}, white {g['share_white']['mean']:.4f}, bytes {g['file_bytes']['mean']:.0f} ± {g['file_bytes']['sd']:.0f}")


if __name__ == "__main__":
    main()
