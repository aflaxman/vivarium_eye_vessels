"""How the upper picture changes with the depth of its cut: python cut_depth.py SETTINGS.json EYE,EYE AMOUNT,AMOUNT CUT,CUT OUT_FOLDER   (nets are built with the settings, their line_amount as given; what each cut holds of the beds is counted)"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
from search15 import *
from check14 import any_eye
from outline import outline
from fit16 import targets_15
from fit14_parts import rms
NETS = Path("/dev/shm/look2/nets_cut"); NETS.mkdir(exist_ok=True)


def held(net, border):
    """Share of the length of each bed (capillaries alone) that lies above the cut, 0.45 to 1.4 mm from the fovea, and mm per mm2 of it."""
    nd, sg, meta, grid = net; x, y, z = (nd[c].to_numpy(float) for c in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mz = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, (z[a] + z[b]) / 2; r = np.hypot(mx, my); long = np.hypot(x[a] - x[b], y[a] - y[b])
    s = surfaces.from_layer_grid(grid); inside = (r > 0.45) & (r < 1.4) & (np.abs(mx) < 1.6) & (np.abs(my) < 1.6); cut = np.full(len(r), np.nan); cut[inside] = s.boundary("IPL_INL", mx[inside], my[inside]) - border; deep = mz * (1000.0 if np.nanmax(mz) < 5 else 1.0); out = {}
    area = np.pi * (1.4**2 - 0.45**2)
    for bed in (1, 2, 3):
        k = inside & (sg["bed"].to_numpy() == bed) & (sg["role"].to_numpy() >= 2); up = k & (deep < cut); out[bed] = (round(long[up].sum() / max(long[k].sum(), 1e-9), 2), round(long[up].sum() / area, 1))
    return out


if __name__ == "__main__":
    base = json.loads(Path(sys.argv[1]).read_text()); eyes, amounts, cuts = sys.argv[2].split(","), [float(v) for v in sys.argv[3].split(",")], [float(v) for v in sys.argv[4].split(",")]; out = Path(sys.argv[5]); out.mkdir(exist_ok=True); m, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]; design = json.loads(Path("design17.json").read_text())
    for e in eyes:
        for q in amounts:
            f = NETS / f"{Path(sys.argv[1]).stem}_{e}_{q}.pkl"
            if not f.exists():
                p, c = split15(design, {**base, "p:line_amount": q}); state, nodes = any_eye(e); made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); pickle.dump(made, open(f, "wb"))
            made = pickle.load(open(f, "rb"))
            for b in cuts:
                p, c = split15(design, {**base, "c:border": b}); pic = as_print(pictured(made, camera(c), 5000 + int(e))); path = out / f"{q}_{b}_{e}.png"; Image.fromarray(pic).save(path); v = {**numbers14(pic, "cut"), "cells about": about_the_middle(pic), "threads about": outline(pic)[4:]}; (out / f"{q}_{b}_{e}.json").write_text(json.dumps({"eye": e, "amount": q, "cut": b, "held": held(made, b), "numbers": v}, default=float)); z = {g: rms((np.array(v[g], float) - m[g]) / sd[g]) for g in groups}; print(e, "amount", q, "cut", b, "held", held(made, b), "mean", round(float(np.nanmean(list(z.values()))), 2), flush=True)
