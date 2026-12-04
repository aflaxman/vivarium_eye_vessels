"""Render the networks made of hand tracings (build_tracing_net.py) and measure every tile with the
colleague's measures of a region (run_measure.measure_whole), beside the real region under it.

    python run_tracing.py VARIANT ... [seeds=2]     -> out/tracing__angiovue_3mm.jsonl, work/renders/angiovue_3mm/<variant>/tracing_*.png

Variants: the instrument models of run_models.py that need no flow and no trains (A0, L, VL, V, W, WL, ...).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_models as R  # noqa: E402

cmx, rm = R.cmx, R.rm
DEVICE = "angiovue_3mm"


def main() -> None:
    args = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    seeds = range(1, int(opts.get("seeds", 1)) + 1)
    path = R.OUT / f"tracing__{DEVICE}.jsonl"
    done = set()
    if path.exists():
        done = {(r["variant"], r["net"], r["seed"]) for r in map(json.loads, path.read_text().splitlines())}
    um = R.pc.rd.UM[DEVICE]
    for k in range(4):
        net = f"tracing_{k}_3"
        todo = [(v, s) for v in args for s in seeds if (v, net, s) not in done]
        if not todo or not (R.NETS / f"{net}.json").exists():
            continue
        t0 = time.time()
        scene = cmx.Scene(net, DEVICE, R.NETS)
        n = len(scene.segments)
        xyz = scene.nodes[["x", "y", "depth"]].to_numpy(float)
        length = np.linalg.norm(xyz[scene.segments["a"].to_numpy()] - xyz[scene.segments["b"].to_numpy()], axis=1)
        scene.set_vessels({"vessel": np.full(n, -1), "vessel_length_mm": np.zeros(0), "arc0_mm": np.zeros(n), "length_mm": length, "forward": np.ones(n, bool)})
        tiles = scene.meta["tiles"]
        print(f"{net}: scene in {time.time() - t0:.0f} s", flush=True)
        with path.open("a") as handle:
            for variant, seed in todo:
                spec = R.VARIANTS[variant]
                assert not spec.get("trains") and not spec.get("law") and not spec.get("drawn"), "this variant needs flow, trains or a choice of segments"
                pics, _ = scene.acquire(seed, noise=spec.get("noise", True), looks=spec.get("looks", "spec"), overlap_b=spec.get("overlap_b"), family=spec.get("family", "lognormal"),
                                        speckle_cv=(R.CV4[DEVICE] if spec.get("cv4") else spec.get("cv")))
                folder = R.RENDERS / DEVICE / variant
                folder.mkdir(parents=True, exist_ok=True)
                Image.fromarray(pics["superficial"]).save(folder / f"{net}__s{seed}__superficial.png")
                for key, tile in tiles.items():
                    cut = pics["superficial"][tile["row0"] : tile["row0"] + 91, tile["col0"] : tile["col0"] + 91].astype(float)
                    handle.write(json.dumps({"variant": variant, "net": net, "seed": seed, "key": key, **rm.measure_whole(cut, um)}, default=float) + "\n")
                handle.flush()
                print(f"   {variant} seed {seed}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
