"""Runs of the search over the deep bed in lines: python deep_search.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS"""
import dataclasses, json, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_lines import *
from deep_numbers import deep_numbers
from soft_top import softened
from whorls import whorls
from deep_ring import ring
from ranks import ranks
sys.path.append(str(Path(__file__).resolve().parent.parent / "tiles" / "port"))
from numbers10 import newer
from vivarium_eye_vessels.retina import tissue
CAMERA = {"offset": 0.02, "scale": 0.038, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 16.0, "gain": 1.0, "residue": 0.08}
_STREAMS = tissue.STREAMS


def plain(of, c):
    how, centre, width, least, most = of
    return float(np.clip(centre + width * c if how == "lin" else centre * float(np.exp(width * c)), least, most))


def drawn(design, k):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([17, k]).normal(size=len(names)), -1.8, 1.8) if k >= len(design["eyes"]) else np.zeros(len(names)); return {n: plain(design["vary"][n], v) for n, v in zip(names, z)}


def split(x):
    rule = {n: v for n, v in x.items() if n[1:2] != ":" and n not in ("wander_long", "dip_um")};
    h = {n[2:]: v for n, v in x.items() if n.startswith("h:")}
    if h:
        a = h.pop("arms"); rule["hubs"] = {**h, "arms": (max(3, int(round(a - 2.5))), int(round(a + 2.5)))}; rule["way_lumen"] = 0.7
        rule.update({k: rule.pop(k) for k in ("edge_shift", "edge_rough", "edge_wide") if k in rule})
    rule["wander_lengths"] = (0.45 * x["wander_long"], x["wander_long"]); rule["lumen_held"] = (0.45, 1.8); return rule, {**CAMERA, **{n[2:]: v for n, v in x.items() if n.startswith("c:")}}, x["dip_um"]


def dipped(net, seed, um):
    """The nodes of the lines moved in depth by a smooth noise of the tissue of so many um (waves of 0.12 to 0.30 mm)."""
    nd, sg, meta, grid = net; a = np.unique(sg.loc[(sg["bed"] == 3) & (sg["role"] == 7), ["a", "b"]].to_numpy()); xy = nd[["x", "y"]].to_numpy(float)[a]
    rng = np.random.default_rng([seed, 5]); w = 2 * np.pi / rng.uniform(0.12, 0.30, 60); t = rng.uniform(0, 2 * np.pi, 60); f = rng.uniform(0, 2 * np.pi, 60); wave = np.cos(xy @ np.stack([w * np.cos(t), w * np.sin(t)]) + f).sum(1) * np.sqrt(2 / 60)
    nd = nd.copy(); z = nd["depth"].to_numpy().copy(); z[a] += (1e-3 * um * wave).astype(z.dtype); nd["depth"] = z; return nd, sg, meta, grid


LOOKS = 12.0


def picture(e, x, seed=1):
    """The deep picture of a kept network, as printed, by a camera of which a wide vessel hides less than by the preset."""
    nd, sg, meta, grid = d.nets[e]; soft, per_um = x.get("soft", 0.0), x.get("per_um", 0.0); cam = dataclasses.replace(d.cam({k: v for k, v in x.items() if k not in ("soft", "per_um")}), looks_max=LOOKS)
    if per_um > 0:  # the noise as it is where the zone is 35 um thick (the dark middle), and more in thicker tissue
        cam = dataclasses.replace(cam, noise=(cam.noise[0], dataclasses.replace(cam.noise[1], scale=x["scale"] / (1.0 + 35.0 * per_um), scale_per_um=per_um)))
    if soft > 0:
        slabs = dict(cam.slabs); slabs["deep"] = dataclasses.replace(slabs["deep"], fade=(1e-6, 0.0, 1.0)); cam = dataclasses.replace(cam, slabs=slabs)
    one = d.scene.build_scene(nd, sg, meta, d.surfaces.from_layer_grid(grid), cam, (0.0, 0.0)); one = softened(one, soft) if soft > 0 else one
    return d.as_print(d.acquire.acquire(one, seed, d.Acquisition(), slabs=("deep",)).images["deep"])


def one(e, x, seed, path):
    rule, cam, dip = split(x); net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); net, said = relaid(net, e, stars=True, sight=0.9, **rule); d.nets[e] = dipped(net, e, dip)
    pic = picture(e, cam, seed); Image.fromarray(pic).save(path); return pic, said


def numbers(pic, path):
    out = deep_numbers(pic); out.update({k: [float(v) for v in w] for k, w in newer(str(path)).items() if k not in ("grain", "rim along")}); out["whorls"] = whorls(pic)[0]; out["ring"] = ring(pic); out["ranks"] = ranks(pic); return out


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7])
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}.json").exists():
            continue
        e, began = design["eyes"][k % len(design["eyes"])], time.time(); x = drawn(design, k)
        try:
            pic, said = one(e, x, 300 + k, folder / f"{k}.png"); (folder / f"{k}.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "said": said, "numbers": numbers(pic, folder / f"{k}.png"), "seconds": round(time.time() - began, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
