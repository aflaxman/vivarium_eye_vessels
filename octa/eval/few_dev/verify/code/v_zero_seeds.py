"""Independent check: what two trainings of ONE set differ by on the VALIDATION part before any real label.

Every saved training (seed 0, 1, 2 where it exists) of the 16 starts is read on the real validation part at the
threshold of its own development record, with my own scores. No training; nice 15; under the lock of the stage.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402
import v_machine as m  # noqa: E402

os.environ.update(m.THREAD_ENV)
watch = m.Watch(refuse=True)
held = m.lock("zero-shot readings of every saved training of the starts")
try:
    waited = m.wait_free("zero-shot readings of every saved training of the starts")
    t0 = time.time()
    sys.path.insert(0, str(c.EVAL / "code"))
    import numpy as np  # noqa: E402
    import torch  # noqa: E402
    import datasets  # noqa: E402
    import models  # noqa: E402
    import train  # noqa: E402
    import v_score as vs  # noqa: E402

    out = []
    for test in c.TESTS:
        val = datasets.load(test, "val")
        prim = c.PRIMARY[test]
        for init in c.INITS[test][1:]:
            row = {"test": test, "init": init, "seeds": [], "scores": [], "thresholds": [], "largest_difference_to_its_record": []}
            for seed in (0, 1, 2):
                w = c.EVAL / "weights" / f"{init}__{test}__unet__s{seed}.pt"
                rec = c.EVAL / "runs_dev" / f"dev__sim__{init}__{test}__unet__s{seed}.json"
                if not (w.exists() and rec.exists()):
                    continue
                dev = json.loads(rec.read_text())
                model = models.build("unet")
                model.load_state_dict(torch.load(w, map_location="cpu", weights_only=True))
                if dev.get("weights_from_run") is None:
                    model = model.to(memory_format=torch.channels_last)
                probs = train.predict(model, val)
                mine = [vs.primary(test, p, dev["threshold"], s) for p, s in zip(probs, val)]
                ref = {r["sid"]: r[prim] for r in dev["per_image"]}
                row["seeds"].append(seed)
                row["scores"].append(float(np.mean(mine)))
                row["thresholds"].append(dev["threshold"])
                row["largest_difference_to_its_record"].append(float(max(abs(a - ref[s.sid]) for a, s in zip(mine, val))))
            row["farthest_two_trainings_apart"] = float(max(row["scores"]) - min(row["scores"])) if len(row["scores"]) > 1 else None
            out.append(row)
            print(f"{test:11s} {init:20s} seeds {row['seeds']} validation {' / '.join(f'{x:.4f}' for x in row['scores'])} thresholds {row['thresholds']} "
                  f"apart {'-' if row['farthest_two_trainings_apart'] is None else format(row['farthest_two_trainings_apart'], '.4f')} "
                  f"(to their records: {max(row['largest_difference_to_its_record']):.1e})", flush=True)
    doc = {"written_utc": m.utc(), "waited_s": round(waited, 1), "seconds_with_pytorch": round(time.time() - t0, 1), "watch": watch.report(), "starts": out}
    (c.OUT / "zero_seeds_mine.json").write_text(json.dumps(doc, indent=1))
    print("watch:", watch.report()["opened"], f"| {doc['seconds_with_pytorch']} s with PyTorch, waited {doc['waited_s']} s")
finally:
    m.unlock(held)
