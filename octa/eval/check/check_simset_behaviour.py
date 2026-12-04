"""Audit, task 6: what the harness does with the fake set and its faulty variants AFTER --check-only
has passed them, without the 2,000 training steps: the set is read with the harness's reader for
each test's label policy and one training batch is drawn with the harness's sampler.

    python -I check_simset_behaviour.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import simset  # noqa: E402
import train  # noqa: E402

F = HERE / "out" / "fakesets"
notes = json.loads((F / "variants.json").read_text())
lines = []


def say(t: str = "") -> None:
    print(t, flush=True)
    lines.append(t)


ref = {}
for name in ["fake_ok"] + sorted(notes):
    folder = F / "fake_ok" if name == "fake_ok" else F / "variants" / name
    say(f"=== {name}" + (f"  ({notes[name]})" if name in notes else ""))
    for test in ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"):
        info = datasets.INFO[test]
        try:
            tr, warn = simset.load(folder, info, "train")
            va, _ = simset.load(folder, info, "val")
        except Exception as exc:  # noqa: BLE001
            say(f"    {test:11s} reader: {type(exc).__name__}: {str(exc)[-150:]}")
            continue
        msg = f"    {test:11s} read: {len(tr)} training and {len(va)} threshold images"
        if tr:
            fr = float(np.mean([s.target.mean() for s in tr]))
            lo, hi = min(float(s.image.min()) for s in tr), max(float(s.image.max()) for s in tr)
            raw = sorted({int(v) for s in tr for v in np.unique(s.target.view(np.uint8))})
            msg += f", shape {tr[0].image.shape}, grey {lo:.2f} to {hi:.2f}, label fraction {fr:.4f}, bytes of the bool target {raw}"
            if name == "fake_ok":
                ref[test] = (fr, np.stack([s.image for s in tr]).mean())
            elif test in ref and tr[0].image.shape == (128, 128) and len(tr) == 10:
                msg += f" (fake_ok: fraction {ref[test][0]:.4f}; mean grey {np.stack([s.image for s in tr]).mean():.4f} against {ref[test][1]:.4f})"
        say(msg)
        try:
            rng = np.random.default_rng(0)
            items = train.make_items(tr)
            for _ in range(8):
                x, y, v = train.batch(rng, items, info.crop, info.norm_scope)
            say(f"                batches of {tuple(x.shape)}: drawn without error; mean target of the last batch {float(y.mean()):.4f}")
            probs = [np.full(s.image.shape, 0.3, np.float32) for s in va]
            thr, score = train.choose_threshold(probs, va, info)
            say(f"                threshold choice on a constant probability map of 0.3: threshold {thr}, score {score:.3f}")
        except Exception as exc:  # noqa: BLE001
            say(f"                training batch: {type(exc).__name__}: {str(exc)[:160]}")
(HERE / "out" / "check_simset_behaviour.log").write_text("\n".join(lines) + "\n")
