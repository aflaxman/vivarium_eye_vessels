"""Independent check: is each of the 16 saved starts the network of the record that says what it was trained on?

For every start: the weight file is loaded, the real VALIDATION part is predicted (the harness's forward pass), and my
own scores at the threshold of the network's development record are held against (a) the rows of that record for the
same images and (b) the zero-shot record of few_dev. Both memory formats of the weights are read (as loaded; and
channels_last, as the process that trained a network leaves it). One process, nice 15, under the lock of the stage.
No training. Numbers only are written.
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
held = m.lock("zero-shot readings of the 16 starts")
waited = m.wait_free("zero-shot readings of the 16 starts")
t_start = time.time()
sys.path.insert(0, str(c.EVAL / "code"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import datasets  # noqa: E402
import models  # noqa: E402
import train  # noqa: E402
import v_score as vs  # noqa: E402

torch.set_num_threads(1)
rows_out = []
try:
    for test in c.TESTS:
        val = datasets.load(test, "val")
        assert [s.sid for s in val] == c.sids(test, "val")
        prim = c.PRIMARY[test]
        for init in c.INITS[test][1:]:
            w = c.EVAL / "weights" / f"{init}__{test}__unet__s0.pt"
            dev = json.loads((c.EVAL / "runs_dev" / f"dev__sim__{init}__{test}__unet__s0.json").read_text())
            few = json.loads((c.RUNS / f"{c.zero_name(test, init)}.json").read_text())
            thr = dev["threshold"]
            ref = {r["sid"]: r[prim] for r in dev["per_image"]}
            out = {"test": test, "init": init, "threshold_of_its_record": thr, "record_made_in_the_training_process": dev.get("weights_from_run") is None}
            for fmt in ("as_loaded", "channels_last"):
                model = models.build("unet")
                model.load_state_dict(torch.load(w, map_location="cpu", weights_only=True))
                if fmt == "channels_last":
                    model = model.to(memory_format=torch.channels_last)
                probs = train.predict(model, val)
                mine = [vs.primary(test, p, thr, s) for p, s in zip(probs, val)]
                out[fmt] = {"mean": float(np.mean(mine)),
                            "largest_difference_to_its_development_record": float(max(abs(a - ref[s.sid]) for a, s in zip(mine, val))),
                            "largest_difference_to_the_few_dev_zero_record": float(max(abs(a - r[prim]) for a, r in zip(mine, few["per_image"])))}
                if fmt == "as_loaded":
                    keep = probs
                else:
                    out["largest_difference_of_an_output_between_the_two_formats"] = float(max(np.abs(a - b).max() for a, b in zip(keep, probs)))
                    out["highest_output"] = float(max(p.max() for p in probs))
            out["mean_in_the_few_dev_zero_record"] = few["summary"][prim]["mean"]
            out["mean_of_the_validation_rows_of_its_development_record"] = float(np.mean([ref[s.sid] for s in val]))
            rows_out.append(out)
            best = min(out["as_loaded"]["largest_difference_to_its_development_record"], out["channels_last"]["largest_difference_to_its_development_record"])
            print(f"{m.utc()} {test:11s} {init:20s} thr {thr:<5} mean {out['channels_last']['mean']:.6f} | to its dev record: as loaded {out['as_loaded']['largest_difference_to_its_development_record']:.2e}, "
                  f"channels_last {out['channels_last']['largest_difference_to_its_development_record']:.2e} | to the few_dev zero record: {out['as_loaded']['largest_difference_to_the_few_dev_zero_record']:.2e} / "
                  f"{out['channels_last']['largest_difference_to_the_few_dev_zero_record']:.2e} | best {best:.2e}", flush=True)
finally:
    m.unlock(held)
doc = {"written_utc": m.utc(), "waited_for_a_free_machine_s": round(waited, 1), "seconds_with_pytorch": round(time.time() - t_start, 1), "nice": os.nice(0), "threads": torch.get_num_threads(),
       "watch": watch.report(), "starts": rows_out}
(c.OUT / "zero_mine.json").write_text(json.dumps(doc, indent=1))
print("watch:", {k: v for k, v in doc["watch"].items()})
print(f"{doc['seconds_with_pytorch']} s with PyTorch loaded; waited {doc['waited_for_a_free_machine_s']} s")
