"""Verification: networks under rules through the renderer of the round 2 judging AS IT STANDS (not the
colleague's frozen copy), judging mode, form "loss", no motion, noise seed = eye (as the colleague did).

    run.sh verify/code/render_jobs.py JOBS.txt     # lines: design eye rule device ; a picture that exists is skipped

The rule is applied with the colleague's `twigs.apply` (that function is what is being verified); the node
table of the eye is the one grown by this verification (verify/work/eyes). Writes
verify/work/renders/DESIGN/DEVICE/eye{eye}__{rule}__loss.png and ..__deep.png, and one line per picture in
verify/work/renders/log.jsonl (seconds; what the rule changed in the network).
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(OCTA / "round2/judging/render"))
sys.path.insert(0, str(HERE.parent / "code"))  # the colleague's twigs.py
import octa_render as R  # noqa: E402
import twigs as T  # noqa: E402

PREFIX = {"lobules": str(OCTA / "round2/lobules/networks/{eye}_fovea3mm"), "fitted": str(OCTA / "round2/fitted/networks/{eye}_fovea3mm"), "sprouts": str(OCTA / "round2/sprouts/networks/eye{eye}_3mm_fovea")}
OUT = HERE / "work" / "renders"


def eye_table(seed: int):
    path = HERE / "work" / "eyes" / f"eye{seed}.pkl"
    if not path.exists():
        from vivarium_eye_vessels.retina import network

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(network.generate(seed)))
    return pickle.loads(path.read_bytes())


def changes(before: T.Network, after: T.Network) -> dict:
    nb, na, sb, sa = before.nodes, after.nodes, before.segments, after.segments
    moved = np.hypot(na["x"].to_numpy() - nb["x"].to_numpy(), na["y"].to_numpy() - nb["y"].to_numpy()) * 1000.0
    return {
        "nodes_moved_in_the_plane": int((moved > 1e-9).sum()), "largest_move_um": float(moved.max()),
        "nodes_moved_in_depth": int((np.abs(na["depth"].to_numpy() - nb["depth"].to_numpy()) > 1e-12).sum()),
        "pieces_bed_changed": int((sa["bed"].to_numpy() != sb["bed"].to_numpy()).sum()),
        "pieces_lumen_changed": int((np.abs(sa["radius"].to_numpy() - sb["radius"].to_numpy()) > 1e-15).sum()),
        "pieces_role_changed": int((sa["role"].to_numpy() != sb["role"].to_numpy()).sum()),
        "t3": after.meta.get("t3"),
    }


def main(job_file: str) -> None:
    jobs = [line.split() for line in Path(job_file).read_text().splitlines() if line.strip() and not line.startswith("#")]
    loaded: dict = {}
    for design, eye_id, rule, device in jobs:
        eye_id = int(eye_id)
        folder = OUT / design / device
        stem = f"eye{eye_id}__{rule}__loss"
        if (folder / f"{stem}.png").exists():
            continue
        start = time.time()
        key = (design, eye_id)
        if key not in loaded:
            loaded.clear()
            loaded[key] = (T.load(PREFIX[design].format(eye=eye_id)), eye_table(eye_id))
        net, eye = loaded[key]
        record = {"design": design, "eye": eye_id, "rule": rule, "device": device}
        try:
            changed = net if rule == "asdelivered" else T.apply(net, rule, eye)
            record["changes"] = changes(net, changed)
            rnet = R.Network(changed.nodes, changed.segments, changed.meta, changed.layers or None, f"{design}_{eye_id}_{rule}", coded=False)
            R.check_network(rnet)
            scene = R.build_scene(rnet, device, label_layers=False)
            shot = R.render(scene, seed=eye_id, form="loss")
            folder.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.asarray(shot.images["deep"])).save(folder / f"{stem}__deep.png")
            Image.fromarray(np.asarray(shot.images["superficial"])).save(folder / f"{stem}.png")
            record["seconds"] = round(time.time() - start, 1)
            del scene, shot
        except Exception as error:  # a rule that cannot be applied to a design is a finding, not a crash
            record["error"] = f"{type(error).__name__}: {error}"
        with open(OUT / "log.jsonl", "a") as handle:
            handle.write(json.dumps(record, default=float) + "\n")
        print(json.dumps(record, default=float), flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main(sys.argv[1])
