"""What the red-cell trains (I3) add to the two changes of the patch, on the eye the model part never used
(lobules 6006, flow solved again in this part): the model part's own chain (chainm.py, read only) as specified
(A0), with the looks by height and the estimate's law (VL), and with the trains (VLB); one acquisition each.
    python holdout_trains.py DEVICE [VARIANT ...]  -> out/holdout_trains.jsonl, pictures under work/holdout_chain/
"""
import json, sys, time
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCTA / "continuity" / "model" / "code"))
import vm
import run_models as R   # the model part's variants and its imports of the colleague's measures; nothing is written by importing it
cmx, rbc, rm = R.cmx, R.rbc, R.rm
device = sys.argv[1]
variants = sys.argv[2:] or ["A0", "VL", "VLB"]
net = "lobules_6006_3"
NETS = HERE.parent / "work" / "nets"
out_path = HERE.parent / "out" / "holdout_trains.jsonl"
done = {(r["device"], r["variant"]) for r in map(json.loads, out_path.read_text().splitlines())} if out_path.exists() else set()
t0 = time.time()
scene = cmx.Scene(net, device, NETS)
arcs = rbc.arcs(scene.nodes, scene.segments)
scene.set_vessels(arcs)
um = R.pc.rd.UM[device]
print(f"{device} {net}: scene in {time.time() - t0:.0f} s", flush=True)
for variant in variants:
    if (device, variant) in done:
        continue
    spec = R.VARIANTS[variant]
    mask = R.drawn_mask(scene, arcs, spec.get("drawn"))
    scene.set_drawn(mask)
    t0 = time.time()
    pics, _ = scene.acquire(1, trains=bool(spec.get("trains")), noise=spec.get("noise", True), looks=spec.get("looks", "spec"), family=spec.get("family", "lognormal"), speckle_cv=(R.CV4[device] if spec.get("cv4") else spec.get("cv")))
    t_render = time.time() - t0
    folder = HERE.parent / "work" / "holdout_chain" / device
    folder.mkdir(parents=True, exist_ok=True)
    pictures = {slab: pics[slab] for slab in ("superficial", "deep")}
    for slab, img in pictures.items():
        Image.fromarray(img).save(folder / f"{net}__{variant}__{slab}.png")
    results, reg = rm.measure_scan(pictures, um, device)
    judged = R.judge(pictures, scene)
    with out_path.open("a") as handle:
        for slab, m in results.items():
            img = np.asarray(pictures[slab], float)
            c15 = m.get("cut_for_15mm")
            direct = vm.closed_share(img, um, c15) if c15 is not None and np.isfinite(c15) else None
            handle.write(json.dumps({"device": device, "net": net, "variant": variant, "slab": slab, "render_seconds": round(t_render, 1), "closed_at_cut15_direct": direct, **m, **judged.get(slab, {})}, default=float) + "\n")
    s, d = results["superficial"], results["deep"]
    print(f"   {variant}: render {t_render:.0f} s | sup: cut15 {s.get('cut_for_15mm'):.3f}, rater {s['cc_rater_rule']:.3f}, tracer {s.get('tr_ends_per_mm'):.2f}, bead {s.get('bead_cv'):.3f} | deep: cut15 {d.get('cut_for_15mm'):.3f}, rater {d['cc_rater_rule']:.3f}, tracer {d.get('tr_ends_per_mm'):.2f}, bead {d.get('bead_cv'):.3f}", flush=True)
