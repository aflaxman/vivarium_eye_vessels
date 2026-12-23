"""The vessels of the engine that a field draws, in colour, for some eyes.

    python draw_own.py OUT.png KEEP EYE [EYE ...]
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
import chain, build_field
from vivarium_eye_vessels.retina import capillaries, network, wiring
out, keep, eyes = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
if "trim" in eyes:
    eyes.remove("trim")
    import trim
    counts = {}
    wiring.TRIAL_TRIM = lambda *a: trim.trimmed(*a, counts=counts)
H, S = 1.5, 2
W = 620
sheet = Image.new("RGB", (len(eyes) * (W + 6), W), (70, 70, 70))
for k, eye in enumerate(eyes):
    state = build_field.state_of(eye)
    nodes = network.vessel_network(state, int(state["seed"]))
    layers = capillaries.eye_layers(state, None)
    plan = wiring.eye_plan(state, nodes, capillaries.parameters({"fine_trees": 1, "keep_um": [keep, keep]}), layers)
    t = plan.table
    x, y, up, r, v, role = (t[c].to_numpy() for c in ("x", "y", "parent", "radius", "vtype", "role"))
    image = Image.new("RGB", (W * S, W * S), (10, 10, 12))
    pen = ImageDraw.Draw(image)
    f = W * S / (2 * H)
    for i in np.flatnonzero((up >= 0) & (np.abs(x) < H + 0.1) & (np.abs(y) < H + 0.1)).tolist():
        j = up[i]
        c = ((235, 60, 45) if role[i] == 0 else (255, 160, 130)) if v[i] == 1 else ((50, 100, 240) if role[i] == 0 else (140, 175, 255))
        pen.line([(x[j] + H) * f, (H - y[j]) * f, (x[i] + H) * f, (H - y[i]) * f], fill=c, width=max(2, int(round(2 * r[i] * f))))
    o = layers.inner_edge(0.0, 0.032)
    pen.line([((a + H) * f, (H - b) * f) for a, b in np.vstack([o, o[:1]])], fill=(200, 200, 200), width=2)
    sheet.paste(image.resize((W, W), Image.LANCZOS), (k * (W + 6), 0))
sheet.save(out)
print(globals().get("counts"))
