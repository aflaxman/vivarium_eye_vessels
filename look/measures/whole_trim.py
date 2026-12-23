"""The drawn vessels of a whole eye before and after the rule that ends them sooner.
   python whole_trim.py OUT.png SETTINGS EYE"""
import json, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
import chain, trim
from vivarium_eye_vessels.retina import capillaries, wiring, bed_params
out, s, eye = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
state = chain.build_field.state_of(eye)
nodes = chain.network.vessel_network(state, int(state["seed"]))
nodes2 = nodes.copy(); nodes2.attrs = dict(nodes.attrs)
nodes2["radius"] = chain.steep(nodes["radius"].to_numpy(), s["steep_low"], s["steep_up"], s["knee_um"])
params = {k: v for k, v in s.items() if k in bed_params.PARAMS}
params["fine_trees"] = 1; params["keep_um"] = (s["keep"], s["keep"])
layers = capillaries.eye_layers(state, {k[6:]: v for k, v in s.items() if k.startswith("layer.")})
W, half = 1100, 9.0
sheet = Image.new("RGB", (3 * W + 20, W), (70, 70, 70))
fovea, disc = state["anat"]["fovea"], state["anat"]["disc"]
for k, within in enumerate((0.0, 3.2, 99.0)):
    counts = {}
    wiring.TRIAL_TRIM = lambda *a: trim.trimmed(*a, turn=float(s["trim_turn"]), within=within, counts=counts)
    wiring.TRIAL_TAPER = (float(s["taper_um"]), float(s["taper_um_per_mm"]))
    t = time.time()
    plan = wiring.eye_plan(state, nodes2, capillaries.parameters(params), layers)
    table = plan.table
    x, y, p, r, v = (table[c].to_numpy() for c in ("x", "y", "parent", "radius", "vtype"))
    ok = p >= 0
    long = np.hypot(x[ok] - x[p[ok]], y[ok] - y[p[ok]]).sum()
    print(eye, "within", within, counts, f"{time.time() - t:.1f} s", len(table), "rows", f"{long:.0f} mm", flush=True)
    im = Image.new("RGB", (2 * W, 2 * W), (10, 10, 12)); pen = ImageDraw.Draw(im); f = W / half
    cx = 0.5 * disc[0]
    for i in np.flatnonzero(ok):
        c = (225, 60, 45) if v[i] == 1 else (60, 105, 240)
        pen.line([((x[i] - cx + half) * f, (half - y[i]) * f), ((x[p[i]] - cx + half) * f, (half - y[p[i]]) * f)], fill=c, width=max(1, int(round(2 * r[i] * f))))
    sheet.paste(im.resize((W, W), Image.LANCZOS), (k * (W + 10), 0))
sheet.save(out)
