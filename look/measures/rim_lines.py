"""The lines beside the dark centre as they were laid and as they stand after the removal, and the
distance between lines that was asked there.

    python rim_lines.py OUT.png SETTINGS.json EYE [EYE ...]
"""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
import chain
from vivarium_eye_vessels.retina import capillaries, lines
out, s, eyes = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3:]
H, W, S = 0.6, 700, 2
sheet = Image.new("RGB", (len(eyes) * (W + 6), 2 * (W + 6)), (70, 70, 70))
kept_steps = capillaries._STEPS
names = [f.__name__ for f in kept_steps]
after_lines, after_removal = names.index("_superficial_bed"), names.index("_ties_of_bare_terminals")
for k, eye in enumerate(eyes):
    held = {}
    def look(which):
        def step(build):
            g = build.graph
            held[which] = dict(x=np.array(g.x), y=np.array(g.y), a=np.array(g.a), b=np.array(g.b), r=np.array(g.radius), role=np.array(g.role), bed=np.array(g.bed), kind=np.array(g.kind), gone=np.array(g.gone) if hasattr(g, "gone") else None)
            held["build"] = build
            return build
        return step
    capillaries._STEPS = (*kept_steps[: after_lines + 1], look("laid"), *kept_steps[after_lines + 1 : after_removal + 1], look("left"), *kept_steps[after_removal + 1 :])
    asked = {}
    was = lines.lay
    def lay(key, bed, box, length, depth, stands, banks, places, lumen, rule=None, outside=None, **more):
        asked["length"], asked["outside"], asked["rule"] = length, outside, rule
        return was(key, bed, box, length, depth, stands, banks, places, lumen, rule, outside=outside, **more)
    lines.lay = lay
    try:
        chain.built(eye, s, side=1.4)
    finally:
        capillaries._STEPS, lines.lay = kept_steps, was
    gx, gy = np.meshgrid(np.arange(-0.6, 0.6, 0.01), np.arange(-0.6, 0.6, 0.01))
    off = asked["outside"](gx, gy)
    ask = asked["length"](gx, gy)
    rule = asked["rule"]
    line = []
    for lo, hi in ((0, 0.03), (0.03, 0.06), (0.06, 0.1), (0.1, 0.15), (0.15, 0.25), (0.25, 0.4)):
        m = (off > lo) & (off <= hi)
        between = np.clip(rule.amount / np.maximum(ask[m], 1e-3) * (1 + rule.edge_wider * np.exp(-((off[m] / rule.edge_wider_mm) ** 2))), *rule.between)
        line.append(f"{int(1000*lo)}-{int(1000*hi)} um: asked {np.median(ask[m]):.1f}, between {1000*np.quantile(between, .25):.0f}/{1000*np.median(between):.0f}/{1000*np.quantile(between, .75):.0f}")
    print(eye, "; ".join(line), flush=True)
    for row, which in enumerate(("laid", "left")):
        g = held[which]
        im = Image.new("RGB", (W * S, W * S), (8, 8, 10)); pen = ImageDraw.Draw(im); f = W * S / (2 * H)
        near = np.flatnonzero((np.abs(g["x"][g["a"]]) < H + .05) & (np.abs(g["y"][g["a"]]) < H + .05))
        order = near[np.lexsort((g["r"][near], np.where(g["role"][near] <= 3, 2, np.where(g["bed"][near] == 1, 1, 0))))]
        for i in order:
            role, kind, bed = g["role"][i], g["kind"][i], g["bed"][i]
            if role <= 1: c = (225, 45, 35) if kind == 1 else (40, 85, 235)
            elif role in (2, 3): c = (255, 150, 90) if kind == 1 else (110, 170, 255)
            elif bed == 1: c = (225, 225, 225)
            elif bed == 0: c = (150, 120, 150)
            else: c = (45, 105, 55)
            pen.line([((g["x"][u] + H) * f, (H - g["y"][u]) * f) for u in (g["a"][i], g["b"][i])], fill=c, width=max(2, int(round(2 * g["r"][i] * f))))
        sheet.paste(im.resize((W, W), Image.LANCZOS), (k * (W + 6), row * (W + 6)))
sheet.save(out); print(out, sheet.size)
