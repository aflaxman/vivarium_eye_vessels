"""One stated resolution again, from E27d's validation-part records (eval/draws/build/runs; small network, five labels, 0.002): the gain per draw, its SD, the half width for six draws."""
import json, math, statistics as st, sys
R = sys.argv[1] + "/draws/build/runs"
def rec(variant, d, init):
    r = json.load(open(f"{R}/draws__{variant}__octa500_3m__unet__k5__d{d}__{init}.json"))
    assert r["scored_ids"] == [str(i) for i in range(10441, 10451)] and r["k"] == 5 and r["draw"] == d and r["net"] == "unet", "not a validation-part record of that cell"
    return r
def S(variant, d, init):
    return rec(variant, d, init)["summary"]["dice"]["mean"]
P4 = ("U_s0", "U_s1", "null_s0", "null_s1")
for variant in ("fast", "slow"):
    scr = [S(variant, d, "scratch") for d in range(3)]
    pro = [st.mean(S(variant, d, a) for a in P4) for d in range(3)]
    G = [p - s for p, s in zip(pro, scr)]
    m, sd = st.mean(G), st.stdev(G)
    print(variant, "scratch", [round(x, 4) for x in scr], "four project starts", [round(x, 4) for x in pro], "gain per draw", [f"{g:+.4f}" for g in G], f"mean {m:.4f} SD {sd:.4f}")
    if variant == "fast":
        for label, s_dd in (("the SD of one gain", sd), ("the sizes scatter independently", sd * math.sqrt(2))):
            print(f"   half width of DD on six draws, t = 2.571, if {label}: {2.571 * s_dd / math.sqrt(6):.4f}")
        print(f"   on three draws (t = 4.303): {4.303 * sd / math.sqrt(3):.4f} to {4.303 * sd * math.sqrt(2) / math.sqrt(3):.4f}")
        print("   end loss of scratch (mean of the last 50 steps):", [round(rec('fast', d, 'scratch')['loss_last'], 3) for d in range(3)], "lr", rec("fast", 0, "scratch")["lr"], "steps", rec("fast", 0, "scratch")["steps"], "seed", rec("fast", 0, "scratch")["seed"])
    else:
        print("   end loss of scratch at 0.0003:", [round(rec('slow', d, 'scratch')['loss_last'], 3) for d in range(3)])
# two draws of the project's set after labels: N minus U, per draw, both rates
for variant in ("fast", "slow"):
    d_ = [st.mean((S(variant, d, "null_s0"), S(variant, d, "null_s1"))) - st.mean((S(variant, d, "U_s0"), S(variant, d, "U_s1"))) for d in range(3)]
    print(variant, "N minus U per draw", [f"{x:+.4f}" for x in d_], f"mean {st.mean(d_):+.4f}")
