"""The judge's own recomputation from the records of E27d (eval/draws/build/runs: validation-part records only) and
of the draws of the labelled images from eval/splits.json alone. No picture is opened; no PyTorch is loaded."""
import json, glob, os, zlib, statistics as st, itertools
import numpy as np
E = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval"
recs = {}
for p in sorted(glob.glob(E + "/draws/build/runs/draws__*.json")):
    r = json.load(open(p))
    if r.get("k", 0) in (1, 5, 20) and r.get("variant") in ("fast", "slow"):
        recs[(r["variant"], r["k"], r["draw"], r["init"])] = r
inits = sorted({k[3] for k in recs})
print("starts in the records:", inits, "; records:", len(recs))
def S(v, k, d, i): return recs[(v, k, d, i)]["summary"]["dice"]["mean"]
out = {}
for v in ("fast", "slow"):
    for k in (1, 5, 20):
        scr = [S(v, k, d, "scratch") for d in range(3)]
        four = [i for i in inits if i in ("U_s0", "U_s1", "null_s0", "null_s1")]
        P = [st.mean(S(v, k, d, i) for i in four) for d in range(3)]
        G = [p - s for p, s in zip(P, scr)]
        row = {"scratch": [round(x, 4) for x in scr], "P_four_starts": [round(x, 4) for x in P], "G_per_draw": [round(x, 4) for x in G],
               "G_mean": round(st.mean(G), 4), "G_sd_over_draws": round(st.stdev(G), 4), "P_sd_over_draws": round(st.stdev(P), 4), "scratch_sd": round(st.stdev(scr), 4),
               "loss_last_scratch": [round(recs[(v, k, d, "scratch")]["loss_last"], 3) for d in range(3)],
               "loss_last_U_s0": [round(recs[(v, k, d, "U_s0")]["loss_last"], 3) for d in range(3)],
               "job_wall_s_median": round(st.median(recs[(v, k, d, i)]["wall_s"] for d in range(3) for i in ["scratch"] + four), 1),
               "train_time_s_median": round(st.median(recs[(v, k, d, i)]["train_time_s"] for d in range(3) for i in ["scratch"] + four), 1),
               "eval_time_s_median": round(st.median(recs[(v, k, d, i)]["eval_time_s"] for d in range(3) for i in ["scratch"] + four), 2)}
        # single starts: spread of one training about its set mean
        out[f"{v} k={k}"] = row
print(json.dumps(out, indent=1))
# what six draws and three draws resolve, for a paired difference of two gains (two sizes), under two assumptions
import math
T = {3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571}
for key in ("fast k=5", "fast k=20", "fast k=1"):
    sd = out[key]["G_sd_over_draws"]
    for n in (3, 6):
        lo, hi = T[n] * sd / math.sqrt(n), T[n] * sd * math.sqrt(2) / math.sqrt(n)
        print(f"{key}: SD of the gain over the three draws {sd:.4f}; half width of a 95 % interval for the difference of two gains with {n} draws: "
              f"{lo:.4f} (draws act alike on both sizes: SD as one gain) to {hi:.4f} (independent)")
# the draws of the labelled images, from splits.json alone
sp = json.load(open(E + "/splits.json"))
pool = sp["splits"]["octa500_3m"]["train"]
def draw(k, d):
    rng = np.random.RandomState(zlib.crc32(f"octa500_3m|k={k}|draw={d}".encode()))
    return sorted(rng.choice(pool, size=k, replace=False).tolist())
ok = all(draw(k, d) == sp["few_label_draws"]["octa500_3m"][str(k)][d] for k in (1, 5, 20) for d in range(3))
print("my copy of the rule gives the draws 0-2 of splits.json:", ok)
ids = {str(k): [draw(k, d) for d in range(6)] for k in (1, 5, 20)}
val, test = set(sp["splits"]["octa500_3m"]["val"]), set(sp["splits"]["octa500_3m"]["test"])
allid = {i for k in ids for d in ids[k] for i in d}
print("draws 0-5 all in the training part:", allid <= set(pool), "; any validation or test eye:", bool(allid & (val | test)))
print("k=1:", ids["1"]); print("k=5:", ids["5"]); print("k=5 distinct eyes:", len({i for d in ids["5"] for i in d}), "of 30; k=20 draws 0-2 distinct:", len({i for d in ids["20"][:3] for i in d}))
a = json.load(open(E + "/e35_design/design_a/draw_ids.json"))
print("design A's draw_ids.json keys:", list(a)[:6])
json.dump({"spreads": out, "draw_ids_octa500_3m": ids}, open(os.path.dirname(os.path.abspath(__file__)) + "/recompute.json", "w"), indent=1)
