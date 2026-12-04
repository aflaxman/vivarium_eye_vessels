"""All 48 rendered tiles, one process at a time (run with python -I -B; it starts each prototype as that prototype asks).

    python -I -B run_renders.py [PROTOTYPE ...]

Tile i of the fixed order below gets the noise seed 4101 + i. A rendering is kept if it is a good scan: no
blink, no band of changed gain (export), and no line whose background stands out by more than
quality.STRONG_LINE grey levels (the same screen as for the real pictures). Otherwise the seed is raised by 100
and the tile rendered again. Every attempt is kept under raw/ and recorded in renders.json.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import quality  # noqa: E402

WORK = HERE.parent
RAW = WORK / "raw"
PYTHON = "/opt/vev/bin/python"
PROTOTYPES, DESIGNS, EYES, DEVICES, SLABS = ("physics", "export"), ("mesh", "units", "growth"), (2001, 57), ("triton", "plex"), ("superficial", "deep")
ORDER = [(p, d, e, v, s) for p in PROTOTYPES for d in DESIGNS for e in EYES for v in DEVICES for s in SLABS]
FIRST_SEED, SEED_STEP, MAX_ATTEMPTS = 4101, 100, 12
ENV_PHYSICS = {
    **os.environ,
    "PYTHONPATH": "/home/user/vivarium_eye_vessels/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit",
    "SDL_VIDEODRIVER": "dummy", "MPLBACKEND": "Agg", "PYTHONDONTWRITEBYTECODE": "1",
}


def command(prototype: str, design: str, eye: int, device: str, slab: str, seed: int, prefix: Path) -> tuple[list[str], dict | None]:
    args = [design, str(eye), device, slab, str(seed), str(prefix)]
    if prototype == "physics":
        return [PYTHON, str(HERE / "render_physics.py"), *args], ENV_PHYSICS
    return [PYTHON, "-I", "-B", str(HERE / "render_export.py"), *args], None


def main() -> None:
    wanted = set(sys.argv[1:]) or set(PROTOTYPES)
    RAW.mkdir(exist_ok=True)
    path = WORK / "renders.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    for index, (prototype, design, eye, device, slab) in enumerate(ORDER):
        name = f"{prototype}_{design}_{eye}_{device}_{slab}"
        if prototype not in wanted or (name in done and done[name].get("accepted")):
            continue
        attempts = []
        accepted = None
        for k in range(MAX_ATTEMPTS):
            seed = FIRST_SEED + index + SEED_STEP * k
            prefix = RAW / f"{name}_seed{seed}"
            started = time.time()
            cmd, env = command(prototype, design, eye, device, slab, seed, prefix)
            run = subprocess.run(cmd, env=env, capture_output=True, text=True)
            if run.returncode != 0 or not Path(str(prefix) + ".png").exists():
                attempts.append({"seed": seed, "failed": True, "stderr": run.stderr[-1500:]})
                print(f"{name} seed {seed}: FAILED\n{run.stderr[-1500:]}", flush=True)
                break
            record = json.loads(Path(str(prefix) + ".json").read_text())
            lines = quality.line_excess(np.asarray(Image.open(str(prefix) + ".png")))
            reasons = []
            if record.get("blink"):
                reasons.append("blink")
            if record.get("band"):
                reasons.append("band of changed gain")
            if lines["largest"] > quality.STRONG_LINE:
                reasons.append(f"line stands out by {lines['largest']:.0f} grey levels")
            attempts.append({"seed": seed, "reasons": reasons, "line_statistic": lines["largest"], "seconds": round(time.time() - started, 1),
                             "peak_memory_mb": record["peak_memory_mb"], "plan": {k: record.get(k) for k in ("blink", "band", "strong_lines", "largest_line", "largest_raise", "largest_line_share")}})
            print(f"{name} seed {seed}: {'kept' if not reasons else 'not kept: ' + '; '.join(reasons)}  (line statistic {lines['largest']:.1f}, {time.time() - started:.0f} s, {record['peak_memory_mb']} MB, mean grey {record['mean']:.1f})", flush=True)
            if not reasons:
                accepted = {"seed": seed, "file": str(prefix) + ".png", "record": str(prefix) + ".json"}
                break
        done[name] = {"index": index, "prototype": prototype, "design": design, "eye": eye, "device": device, "slab": slab, "accepted": accepted, "attempts": attempts}
        path.write_text(json.dumps(done, indent=1))
    kept = sum(1 for v in done.values() if v.get("accepted"))
    print(f"finished: {kept} of {len(ORDER)} tiles kept", flush=True)


if __name__ == "__main__":
    main()
