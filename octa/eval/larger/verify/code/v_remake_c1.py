"""Is the saved small network C1_s0 (eval/weights/nullcurves__octa500_3m__unet__s0.pt, whose development record carries
no fingerprint of its set) what the harness's recipe gives on the curve set C1 AS IT LIES NOW?

The harness's own training, call for call as train.run_and_score makes it (set_seed, models.build, make_items, fit), on
the SIMULATED pictures of C1 alone: no real image is loaded, nothing is scored, nothing is written but a line of JSON.
One thread.  The network is held against the saved file tensor by tensor, bit for bit, and is not kept."""
import os, sys, json, time, hashlib
from pathlib import Path

for k in ("OCTA_EVAL_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "1"
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
V = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V / "code_run"))
import fd_paths  # noqa: E402  (puts the harness on the path)
import fd_guards  # noqa: E402

fd_guards.install()  # nothing real is loaded below; the guard is installed all the same
import datasets, models, simset, train  # noqa: E402
import torch  # noqa: E402

SET, SEED, NET = sys.argv[1], int(sys.argv[2]), "unet"
plan = json.loads((V / "addendum.md").read_text().split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().removeprefix("```json").rsplit("```", 1)[0])
start = plan["starts"]["octa500_3m"][NET][f"{SET}_s{SEED}"]
assert start["origin"] == "saved"
folder = Path(plan["sim_sets"][SET]["folder"])
info = datasets.INFO["octa500_3m"]
t0 = time.time()
fingerprint = simset.fingerprint(folder, info.policy)
train_s, _ = simset.load(folder, info, "train")
assert torch.get_num_threads() == 1
train.set_seed(SEED)
model = models.build(NET)
items = train.make_items(train_s)
fitted = train.fit(model, items, int(plan["pretraining"]["steps"]), info.crop, info.norm_scope, float(plan["pretraining"]["lr"]), SEED)
mine = model.state_dict()
saved = torch.load(start["file"], map_location="cpu", weights_only=True)
same = {k: bool(torch.equal(mine[k].contiguous(), saved[k].contiguous())) for k in saved}
worst = max(float((mine[k].double() - saved[k].double()).abs().max()) for k in saved)
out = {"set": SET, "seed": SEED, "net": NET, "set_folder": str(folder), "fingerprint_now": fingerprint, "fingerprint_of_the_plan": plan["sim_sets"][SET]["fingerprint"],
       "pictures_trained_on": len(train_s), "steps": fitted["steps"], "loss_first": fitted["loss_first"], "loss_last": fitted["loss_last"],
       "saved_file": start["file"], "saved_file_sha256": hashlib.sha256(Path(start["file"]).read_bytes()).hexdigest(), "sha256_of_the_plan": start["sha256"],
       "tensors": len(saved), "keys_equal": sorted(mine) == sorted(saved), "tensors_equal_bit_for_bit": sum(same.values()), "largest_difference_of_a_weight": worst,
       "threads": torch.get_num_threads(), "torch": torch.__version__, "seconds": round(time.time() - t0, 1), "real_images_loaded": 0, "network_kept": False,
       "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())}
(V / f"remake_{SET}_s{SEED}_small.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
