"""The saved small networks that E35 uses, as the addenda of E27d and E27c name them, and their SHA-256 now. No PyTorch;
only the plan blocks, the records of the pre-trainings on simulated pictures (their training-side fields) and file hashes."""
import json, hashlib, os
O = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
def plan(path):
    t = open(path).read(); b = t.split("<!-- PLAN-JSON-BEGIN -->", 1)[1].split("<!-- PLAN-JSON-END -->", 1)[0].strip()
    if b.startswith("```"): b = b.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(b)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
p = plan(O + "/eval/draws/build/addendum.md")
out = {}
for name in ("U_s0", "U_s1", "null_s0", "null_s1", "earlier_s0", "earlier_s1"):
    s = p["starts"]["octa500_3m"][name]
    rec = json.load(open(s["record"]))
    out[name] = {**s, "sha256_now_is_the_plans": sha(s["file"]) == s["sha256"], "loss_last_of_the_pretraining": rec.get("loss_last"), "loss_first": rec.get("loss_first"),
                 "train_time_s": rec.get("train_time_s"), "n_train": rec.get("n_train"), "steps": rec.get("steps")}
print(json.dumps(out, indent=1))
print("E27d plan: budget", p["budget_minutes"], "planned_seconds", p["planned_seconds"], "draws", p["draws"], "steps", p["steps"], "threads", p["threads"])
p3 = plan(O + "/eval/few_equal/build/addendum.md")
print("E27c plan keys:", sorted(p3)[:40])
print("E27c inits octa:", p3["inits"]["octa500_3m"])
for k in ("starts", "tags", "weights"):
    if k in p3: print(k, json.dumps(p3[k].get("octa500_3m", p3[k]), indent=0)[:1500])
for s in (0, 1):
    f = O + f"/eval/weights/nullcurves__octa500_3m__unet__s{s}.pt"
    r = json.load(open(O + f"/eval/runs_dev/dev__sim__nullcurves__octa500_3m__unet__s{s}.json"))
    print("nullcurves s%d" % s, sha(f), "dev record: threshold", r.get("threshold"), "loss_last", r.get("loss_last"), "n_train", r.get("n_train"), "train_time_s", r.get("train_time_s"),
          "weights sha in record", (r.get("weights") or {}).get("sha256") if isinstance(r.get("weights"), dict) else r.get("weights"), "scored part:", r.get("part") or r.get("scored_on") or r.get("dev_note"))
