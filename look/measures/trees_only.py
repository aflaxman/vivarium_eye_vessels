"""The drawn vessels and the fine trees of some eyes in the field, in colour, without the net; and the
settings of a file with changes.

    python trees_only.py OUT.png SETTINGS.json '{"changes": 1}' EYE [EYE ...]
"""
import json, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
import chain
from vivarium_eye_vessels.retina import bed_params, capillaries, network, wiring
out, s, eyes = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[4:]
s.update(json.loads(sys.argv[3]))
H, S, W = 1.5, 2, 800
sheet = Image.new("RGB", (len(eyes) * (W + 6), W), (70, 70, 70))
chain.capillaries.interchange  # the package of the port
for k, eye in enumerate(eyes):
    # the steps of a build as far as the trees
    kept = capillaries._STEPS
    held = {}
    def stop(build):
        held["build"] = build
        raise StopIteration
    capillaries._STEPS = (*kept[:4], stop)
    t = time.time()
    try:
        chain.built(eye, s)
    except StopIteration:
        pass
    finally:
        capillaries._STEPS = kept
    b = held["build"]
    g = b.graph
    image = Image.new("RGB", (W * S, W * S), (10, 10, 12))
    pen = ImageDraw.Draw(image)
    f = W * S / (2 * H)
    for i in range(len(g.a)):
        u, v = g.a[i], g.b[i]
        if abs(g.x[u]) > H + .1 or abs(g.y[u]) > H + .1:
            continue
        own = g.role[i] <= 1
        c = ((225, 45, 35) if own else (255, 135, 100)) if g.kind[i] == 1 else ((40, 85, 235) if own else (115, 155, 255))
        pen.line([(g.x[u] + H) * f, (H - g.y[u]) * f, (g.x[v] + H) * f, (H - g.y[v]) * f], fill=c, width=max(2, int(round(2 * g.radius[i] * f))))
    o = b.fields.outline
    pen.line([((p + H) * f, (H - q) * f) for p, q in np.vstack([o, o[:1]])], fill=(230, 230, 230), width=3)
    sheet.paste(image.resize((W, W), Image.LANCZOS), (k * (W + 6), 0))
    of = capillaries._side_trees_of_the_eye(b)
    print(eye, f"{time.time() - t:.0f} s", of.forest.record, "longest", round(of.longest, 2), "lumens um", np.round(1000 * np.quantile(of.lumen, (0.1, 0.5, 0.9, 0.99, 1.0)), 1))
sheet.save(out)
