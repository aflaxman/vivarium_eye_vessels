"""The two initialisations of the from-scratch arm, and the made starts as networks: PyTorch is loaded, NOTHING is trained,
no picture is opened.  (1) each untrained file of the plan is the network that the harness builds under its seed, tensor
for tensor; (2) each scratch_b file differs from the native initialisation of its draw (seed 100 + draw); (3) every start
file of both sizes loads into the network of its size and has the plan's parameter count; no two start files are one
network."""
import os, sys, json, itertools, hashlib
from pathlib import Path

for k in ("OCTA_EVAL_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "1"
sys.dont_write_bytecode = True
V = Path(__file__).resolve().parent.parent
B = V.parent / "build"
sys.path.insert(0, str(V / "code_run"))
import fd_paths  # noqa: E402
import models, train  # noqa: E402
import torch  # noqa: E402

plan = json.loads((V / "addendum.md").read_text().split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().removeprefix("```json").rsplit("```", 1)[0])
models.NETWORKS["unet_w32"] = lambda: models.SmallUNet((32, 64, 128))
out = {"untrained": [], "starts": [], "torch": torch.__version__}


def built(net, seed):
    train.set_seed(seed)
    return models.build(net).state_dict()


def load(path):
    return torch.load(path, map_location="cpu", weights_only=True)


for net, kinds in plan["untrained"].items():
    for kind, by_draw in kinds.items():
        for d, u in by_draw.items():
            f = load(u["file"])
            mine = built(net, u["seed"])
            native = built(net, 100 + int(d))
            convs = [k for k in f if f[k].dim() > 1]
            out["untrained"].append({"net": net, "start": kind, "draw": int(d), "seed": u["seed"], "is_the_network_of_its_seed": all(torch.equal(f[k], mine[k]) for k in f) and sorted(f) == sorted(mine),
                                     "convolutions": len(convs), "convolutions_that_differ_from_the_native_initialisation": sum(not torch.equal(f[k], native[k]) for k in convs),
                                     "parameters": sum(v.numel() for v in f.values()), "largest_weight_difference_to_native": max(float((f[k] - native[k]).abs().max()) for k in convs)})
states = {}
for net, starts in plan["starts"]["octa500_3m"].items():
    want = {k: tuple(v.shape) for k, v in models.build(net).state_dict().items()}
    for name, s in starts.items():
        path = s["file"] if s["origin"] == "saved" else str(B / "weights" / f"larger__pre__{s['set']}__octa500_3m__{net}__s{s['seed']}.pt")
        st = load(path)
        states[(net, name)] = st
        n = sum(v.numel() for v in st.values())
        out["starts"].append({"net": net, "start": name, "origin": s["origin"], "shapes_are_the_networks": {k: tuple(v.shape) for k, v in st.items()} == want, "parameters": n,
                              "parameters_of_the_plan": plan["nets"][net]["parameters"], "all_finite": all(bool(torch.isfinite(v).all()) for v in st.values()),
                              "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]})
pairs = []
for net in plan["nets"]:
    names = [n for (m, n) in states if m == net]
    for a, b in itertools.combinations(names, 2):
        diff = sum(not torch.equal(states[(net, a)][k], states[(net, b)][k]) for k in states[(net, a)] if states[(net, a)][k].dim() > 1)
        pairs.append((net, a, b, diff))
out["pairs_of_starts_of_one_size"] = len(pairs)
out["pairs_with_a_convolution_in_common"] = [p for p in pairs if p[3] < 11]
out["summary"] = {"untrained_files": len(out["untrained"]), "each_is_the_network_of_its_seed": all(u["is_the_network_of_its_seed"] for u in out["untrained"]),
                  "scratch_b_differs_from_native_in_every_convolution": all(u["convolutions_that_differ_from_the_native_initialisation"] == u["convolutions"] for u in out["untrained"] if u["start"] == "scratch_b"),
                  "scratch_as_file_is_the_native_initialisation": all(u["convolutions_that_differ_from_the_native_initialisation"] == 0 for u in out["untrained"] if u["start"] == "scratch_as_file"),
                  "starts": len(out["starts"]), "every_start_is_a_network_of_its_size_with_the_plans_parameters": all(s["shapes_are_the_networks"] and s["parameters"] == s["parameters_of_the_plan"] and s["all_finite"] for s in out["starts"])}
(V / "untrained_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out["summary"], indent=1)); print("pairs:", out["pairs_of_starts_of_one_size"], "with a convolution in common:", out["pairs_with_a_convolution_in_common"])
print("parameters:", sorted({(u["net"], u["parameters"]) for u in out["untrained"]}))
