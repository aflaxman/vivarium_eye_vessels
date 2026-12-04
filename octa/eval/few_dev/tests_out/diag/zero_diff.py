"""Diagnosis (numbers only): where does a saved network not give the validation scores of its development record again?
    FEW_DEV_ROOT=<a test root> python -I -B zero_diff.py TEST TAG [TAG ...]
Takes the lock of the stage and waits for a machine without another PyTorch process, like every process of this stage."""
import json, os, sys
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/code")
import fd_paths
os.environ.update(fd_paths.THREAD_ENV)
import fd_machine
assert not fd_paths.STRICT
with fd_machine.TorchLock("diagnosis of a zero-shot reading"):
    free, _ = fd_machine.wait_until_free("the diagnosis", timeout_s=3600)
    assert free
    import numpy as np
    import fd_core, models, torch, train, datasets, experiments as ex
    test = sys.argv[1]
    val = fd_core.REAL.val_part(test)
    info = datasets.INFO[test]
    out = {}
    for tag in sys.argv[2:]:
        ref = fd_core.REAL.zero_reference(tag, test, "unet", 0)
        thr = ref["threshold"]
        model = models.build("unet")
        model.load_state_dict(torch.load(ex.weights_path(tag, test, "unet", 0), map_location="cpu", weights_only=True))
        probs = train.predict(model, val)
        rows = train.evaluate(probs, val, thr, info)
        diffs = {}
        for r in rows:
            old = ref["rows"][r["sid"]]
            diffs[r["sid"]] = {k: (round(v, 6), round(old[k], 6)) for k, v in r.items() if k != "sid" and abs(v - old[k]) > 1e-9}
        near = []
        for p, s in zip(probs, val):
            v = p[s.valid] if s.valid is not None else p.ravel()
            near.append({"sid": s.sid, "marked_at_thr": int((v >= thr).sum()), "within_1e-6_of_thr": int((np.abs(v - thr) < 1e-6).sum()), "within_1e-4": int((np.abs(v - thr) < 1e-4).sum()),
                         "within_1e-3": int((np.abs(v - thr) < 1e-3).sum()), "max": float(v.max()),
                         "most_common_output": [(float(a), int(b)) for a, b in zip(*np.unique(np.round(v[v > 0.5], 6), return_counts=True)) if b > 50][:5]})
        mean_new = float(np.mean([r[train.primary_key(info)] for r in rows])); mean_old = float(np.mean([ref["rows"][r["sid"]][train.primary_key(info)] for r in rows]))
        out[tag] = {"threshold": thr, "primary_now": mean_new, "primary_in_record": mean_old, "scores_that_differ": diffs, "outputs_near_the_threshold": near,
                    "record_written": ref["source"]["written"], "threads_then": ref["source"]["threads"], "threads_now": torch.get_num_threads()}
    print(json.dumps(out, indent=1))
    Path(__file__).with_name(f"zero_diff__{test}.json").write_text(json.dumps(out, indent=1))
