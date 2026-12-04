"""The parameters of the prototype as they are in force after every override of beds.py: PARAMS and sprout.GROW,
and the rules of a tip per bed as bedgrow.grow_bed merges them."""
import json, sys
P = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/proto"
sys.path.insert(0, P)
import beds, sprout, hashing
def plain(v):
    if isinstance(v, dict):
        return {k: plain(w) for k, w in v.items()}
    if isinstance(v, (tuple, list)):
        return [plain(w) for w in v]
    if isinstance(v, float) and v == float("inf"):
        return "inf"
    return v
out = dict(PARAMS=plain(beds.PARAMS), GROW=plain(sprout.GROW), STREAMS_hashing=hashing.STREAMS, STREAMS_beds=beds.STREAMS,
           per_bed={name: plain({**sprout.GROW, **beds.PARAMS["grow"]["all"], **beds.PARAMS["grow"][name]}) for name in ("svp", "icp", "dcp")})
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(beds.PARAMS), "names in PARAMS;", len(sprout.GROW), "in GROW;", len(beds.PARAMS["grow"]["all"]), "in grow.all")
for k, v in beds.PARAMS.items():
    if k != "grow":
        print(k, "=", v)
print("--- grow.all"); print(beds.PARAMS["grow"]["all"])
for name in ("svp", "icp", "dcp"):
    print("--- grow." + name); print(beds.PARAMS["grow"][name])
print("--- GROW"); print(sprout.GROW)
