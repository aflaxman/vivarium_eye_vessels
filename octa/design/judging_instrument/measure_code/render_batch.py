"""Render a list of jobs with one prototype and save the exported pictures as PNG.

    python [-I -B] render_batch.py physics|export JOBS.json

JOBS.json: {"tag": "nominal", "jobs": [{"net": "mesh_2001_3", "variant": "asis", "preset": "angiovue_3mm",
            "seeds": [1, 2, 3], "strengths": null, "changes": null, "keep_linear": false}, ...]}
Pictures: work/renders/<tag>/<prototype>/<preset>/<net>__<variant>__s<seed>__<slab>.png
One record per acquisition in work/renders/<tag>/<prototype>/records.jsonl. Finished acquisitions are skipped.
One process, one network at a time.
"""
from __future__ import annotations

import gc
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from PIL import Image

import render_lib as rl


def main() -> None:
    prototype, job_file = sys.argv[1], Path(sys.argv[2])
    spec = json.loads(job_file.read_text())
    out_dir = rl.WORK / "renders" / spec["tag"] / prototype
    out_dir.mkdir(parents=True, exist_ok=True)
    record_path = out_dir / "records.jsonl"
    done = set()
    if record_path.exists():
        for line in record_path.read_text().splitlines():
            r = json.loads(line)
            done.add((r["net"], r["variant"], r["preset"], r["seed"]))
    jobs = sorted(spec["jobs"], key=lambda j: (j["net"], j["variant"]))
    loaded = (None, None)
    for job in jobs:
        seeds = [s for s in job["seeds"] if (job["net"], job["variant"], job["preset"], s) not in done]
        if not seeds:
            continue
        if loaded[0] != (job["net"], job["variant"]):
            loaded = (None, None)
            gc.collect()
            nodes, segments, meta = rl.network(job["net"])
            segments = rl.apply_variant(segments, job["variant"])
            loaded = ((job["net"], job["variant"]), (nodes, segments, meta))
        nodes, segments, meta = loaded[1]
        folder = out_dir / job["preset"]
        folder.mkdir(parents=True, exist_ok=True)
        for seed in seeds:
            start = time.time()
            if prototype == "physics":
                res = rl.render_physics(nodes, segments, meta, job["preset"], seed, job.get("strengths"), job.get("changes"), job.get("slabs"), rules=job.get("rules"))
            else:
                res = rl.render_export(nodes, segments, meta, job["preset"], seed, job.get("strengths"), job.get("changes"), scene_key=(job["net"], job["variant"]), layers=job.get("layers"))
            stem = f"{job['net']}__{job['variant']}__s{seed}"
            for slab, picture in res["pictures"].items():
                Image.fromarray(np.asarray(picture, dtype=np.uint8)).save(folder / f"{stem}__{slab}.png")
            if job.get("keep_linear"):
                np.savez_compressed(folder / f"{stem}__linear.npz", **{k: np.asarray(v, dtype=np.float32) for k, v in res["linear"].items()})
            record = {
                "net": job["net"], "variant": job["variant"], "preset": job["preset"], "seed": seed, "prototype": prototype,
                "slabs": sorted(res["pictures"]), "events": res["events"], "seconds": round(res["seconds"], 2),
                "segments_in_field": res["segments_in_field"], "strengths": job.get("strengths"), "changes": job.get("changes"),
                "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
            }  # fmt: skip
            with record_path.open("a") as handle:
                handle.write(json.dumps(record, default=float) + "\n")
            print(f"{prototype} {job['preset']} {stem}: {time.time() - start:.1f} s, peak {record['peak_rss_mb']:.0f} MB", flush=True)
            del res
            gc.collect()


if __name__ == "__main__":
    main()
