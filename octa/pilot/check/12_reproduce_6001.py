"""After the change to label_rules.draw_lines: does the colleague's code, run again on the eye whose
networks were kept (seed 6001), give the files that are stored in the sets?

    pilot/code/py.sh 12_reproduce_6001.py physics NETWORK        (the thin-volume instrument needs the package)
    /opt/vev/bin/python -I -B 12_reproduce_6001.py export NETWORK  (the picture-plane prototype asks for -I -B)

The colleague's render script is loaded as a module and its own functions are called for the four
acquisitions of eye 6001, exactly as its render_eye does, but nothing is written to the sets: every
picture and label is compared with the stored file. Shows two things at once: the stored pictures and
the untouched labels (all, thick, large) are what the code gives from the kept network (they were not
changed by anything since), and labels/thin (superficial and deep) as the changed draw_lines draws
them are the files that 11_fix_thin_lines.py wrote. Writes out/reproduce_6001_<instrument>_<network>.json.
"""

from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

CHECK = Path(__file__).resolve().parent
CODE = CHECK.parent / "code"
SETS = CHECK.parent / "sets"
SEED = 6001


def load(script: str, name: str):
    sys.path.insert(0, str(CODE))
    spec = importlib.util.spec_from_file_location(name, CODE / script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def stored(set_name: str, kind: str, sample: str) -> np.ndarray:
    path = SETS / set_name / (f"images/{sample}.png" if kind == "image" else f"labels/{kind}/{sample}.png")
    array = np.asarray(Image.open(path).convert("L"))
    return array if kind == "image" else array > 127


def compare(instrument: str, network: str, sample: str, pictures: dict, labels: dict) -> dict:
    row = {}
    for slab in ("svc", "dvc"):
        name = f"{network}_{instrument}_{slab}"
        row[f"{slab} picture"] = bool(np.array_equal(pictures[slab], stored(name, "image", sample)))
        for kind, made in labels[slab].items():
            have = stored(name, kind, sample)
            row[f"{slab} {kind}"] = bool(np.array_equal(made, have))
            if not row[f"{slab} {kind}"]:
                row[f"{slab} {kind} differing pixels"] = int((made != have).sum())
    return row


def physics(network: str) -> list[dict]:
    rp = load("03_render_physics.py", "render_physics")
    nodes, segments, meta, bounds = rp.load_network(network, SEED)
    layers = rp.DesignLayers(bounds)
    mine = rp.lr.read_net(nodes, segments, bounds, rp.c.CENTRE)
    memo = rp.LumenMemo()
    memo.clear(nodes, segments)
    rows = []
    for a in range(rp.c.ACQUISITIONS):
        sample, aseed = rp.c.sample_id(SEED, a), rp.c.acquisition_seed(SEED, a)
        preset, strengths = rp.pt.sampled(aseed)
        table = rp.response_table(preset)
        out = rp.render_once(nodes, segments, layers, preset, strengths, aseed)
        memo.slim()
        labels, _ = rp.make_labels(out, layers, preset, table, mine)
        pictures = {"svc": out["slabs"]["superficial"]["picture"], "dvc": out["slabs"]["deep_complex"]["picture"]}
        rows.append(dict(sample=sample, **compare("physics", network, sample, pictures, labels)))
        print(rows[-1], f"peak {rp.c.peak_mb():.0f} MB", flush=True)
        del out
    return rows


def export(network: str) -> list[dict]:
    re = load("04_render_export.py", "render_export")
    nodes, segments, meta, bounds = re.load_network(network, SEED)
    mine = re.lr.read_net(nodes, segments, bounds, re.c.CENTRE)
    scene = re.make_scene(nodes, segments, meta, bounds)
    rows = []
    for a in range(re.c.ACQUISITIONS):
        sample, aseed = re.c.sample_id(SEED, a), re.c.acquisition_seed(SEED, a)
        strengths = re.randomise.draw(re.PRESET, aseed)
        shot = re.oi.render(scene, aseed, strengths, re.SLABS)
        labels, _ = re.make_labels(scene, shot, mine)
        pictures = {"svc": shot.images["superficial"], "dvc": shot.images["deep"]}
        rows.append(dict(sample=sample, **compare("export", network, sample, pictures, labels)))
        print(rows[-1], f"peak {re.c.peak_mb():.0f} MB", flush=True)
        re.drop_defocused(scene)
        del shot
    return rows


def main() -> None:
    instrument, network = sys.argv[1], sys.argv[2]
    start = time.time()
    rows = physics(network) if instrument == "physics" else export(network)
    everything = all(v for r in rows for k, v in r.items() if isinstance(v, bool))
    import json

    out = CHECK / "out" / f"reproduce_6001_{instrument}_{network}.json"
    out.write_text(json.dumps(dict(instrument=instrument, network=network, seed=SEED, all_identical=everything, rows=rows, seconds=round(time.time() - start, 1)), indent=1) + "\n")
    print(f"{instrument} {network} eye {SEED}: every picture and label identical to the stored files: {everything} ({time.time() - start:.0f} s)")


if __name__ == "__main__":
    main()
