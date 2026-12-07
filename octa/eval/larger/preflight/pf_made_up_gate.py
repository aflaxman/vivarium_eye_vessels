"""MADE-UP records for the gate's check, in the preflight copy only (nothing trained): what the gate's five jobs would leave if every one of them came out as it should.
The small cells are copies of E27d's record of the cell; the pre-training's record takes the tree builder's numbers; its network file is the saved network saved again under
the gate's file name (pf_zipname.py); the two wide cells have made-up finite losses. Every record says that it is made up."""
import hashlib, json, shutil, sys
from pathlib import Path
E = Path(sys.argv[1]); P = E / "larger" / "preflight"
plan = json.load(open(P / "plan.json"))
sha = hashlib.sha256((P / "addendum.md").read_bytes()).hexdigest()
theirs = json.load(open(plan["gate"]["planted_cell_record"]))
mark = {"MADE_UP_FOR_THE_PREFLIGHT": "no training ran; this is not a record of the experiment", "addendum_sha256": sha}
counts = {"thresholds": [0.0] * 103, "scored": [{}] * 10, "trained": [{}] * 5, "check": {"largest_difference_of_dice_to_the_record_at_its_threshold": 0.0}}
small = {**theirs, **mark, "net": "unet", "made_again": {"equal": True}, "counts": counts, "variant": "fast", "steps_factor": 1, "init": "scratch", "init_weights": None}
asfile = {**small, "init": "scratch_as_file", "init_weights": {"sha256": plan["untrained"]["unet"]["scratch_as_file"]["0"]["sha256"]}}
def put(name, rec):
    (P / "runs" / f"{name}.json").write_text(json.dumps({**rec, "name": name}, indent=1))
put("larger__fast__octa500_3m__unet__k5__d0__scratch", small)
put("larger__fast__octa500_3m__unet__k5__d0__scratch_as_file", asfile)
file = P / "weights" / "larger__precheck__U__octa500_3m__unet__s0.pt"
shutil.copyfile(P / "zipname" / "b" / "larger__precheck__U__octa500_3m__unet__s0.pt", file)
old = json.load(open(plan["starts"]["octa500_3m"]["unet"]["U_s0"]["record"]))
put("larger__precheck__U__octa500_3m__unet__s0", {**mark, "weights": {"sha256": hashlib.sha256(file.read_bytes()).hexdigest()}, "per_image": old["per_image"], "threshold": old["threshold"],
                                                  "loss_first": old["loss_first"], "loss_last": old["loss_last"]})
for init in ("scratch", "scratch_b"):
    put(f"larger__fast__octa500_3m__unet_w32__k5__d0__{init}", {**mark, "parameters": 471617, "loss_not_finite": False, "losses": [0.3] * 600, "loss_last": 0.3,
                                                                "output_check": {"ceiling": False, "mean_share_of_pixels_at_the_highest_output": 0.0}})
print("made-up records:", sorted(p.name for p in (P / "runs").glob("*.json")))
