"""Diagnosis (numbers only): is the difference between a record made in the training process and a reading of the saved
file the memory format of the weights? fit() leaves the model in channels_last; a freshly loaded model is not.
    FEW_DEV_ROOT=<a test root> python -I -B zero_format.py"""
import json, os, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/code")
import fd_paths
os.environ.update(fd_paths.THREAD_ENV)
import fd_machine
assert not fd_paths.STRICT
with fd_machine.TorchLock("diagnosis of the memory format"):
    free, _ = fd_machine.wait_until_free("the diagnosis", timeout_s=3600)
    assert free
    import numpy as np
    import fd_core, fd_plan, models, torch, train, datasets, experiments as ex
    plan, _ = fd_plan.load()
    out = []
    for test in plan["tests"]:
        val = fd_core.REAL.val_part(test)
        info = datasets.INFO[test]
        for tag in plan["inits"][test][1:]:
            ref = fd_core.REAL.zero_reference(tag, test, "unet", 0)
            thr = ref["threshold"]
            row = {"test": test, "tag": tag, "record_made_in_the_training_process": json.loads((ex.paths.RUNS_DEV / f"{ref['record']}.json").read_text()).get("weights_from_run") is None}
            for name, fmt in (("as_loaded", None), ("channels_last", torch.channels_last)):
                model = models.build("unet")
                model.load_state_dict(torch.load(ex.weights_path(tag, test, "unet", 0), map_location="cpu", weights_only=True))
                if fmt is not None:
                    model = model.to(memory_format=fmt)
                probs = train.predict(model, val)
                rows = train.evaluate(probs, val, thr, info)
                row[name] = max(abs(v - ref["rows"][r["sid"]][k]) for r in rows for k, v in r.items() if k != "sid")
                row[name + "_probs"] = probs
            row["largest_difference_of_an_output_between_the_two"] = float(max(np.abs(a - b).max() for a, b in zip(row.pop("as_loaded_probs"), row.pop("channels_last_probs"))))
            out.append(row)
            print(json.dumps(row), flush=True)
    open(os.path.join(os.path.dirname(__file__), "zero_format.json"), "w").write(json.dumps(out, indent=1))
