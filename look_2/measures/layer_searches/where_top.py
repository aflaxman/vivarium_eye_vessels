"""How deep the top of the deep slab lies beside the beds 2 and 3, by distance from the fovea: python where_top.py EYE"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import *
e = int(sys.argv[1]); base = json.loads(Path(__file__).with_name("deep_centre_4.json").read_text()); d.nets[e] = net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); nd, sg, meta, grid = net
cam = d.cam({"top": 16.0, "offset": 0.02, "scale": 0.038, "corr_fast_px": 0.8, "corr_slow_px": 0.64, "gain": 1.0, "residue": 0.08}); one = d.scene.build_scene(nd, sg, meta, d.surfaces.from_layer_grid(grid), cam, (0.0, 0.0)); s = one.slabs["deep"]; print({f.name: (np.shape(getattr(s, f.name)) or getattr(s, f.name)) for f in dataclasses.fields(s)}); print(cam.slabs)
top = np.asarray(s.top_um); n = top.shape[0]; yy, xx = np.mgrid[:n, :n]; r = np.hypot(yy - n / 2, xx - n / 2) * 3.0 / n; z = 1000 * nd["depth"].to_numpy(float); a = sg["a"].to_numpy(); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); ra = np.hypot(x[a], y[a])
for lo in np.arange(0.0, 2.1, 0.2):
    k = (r >= lo) & (r < lo + 0.2); q = [np.median(z[a[(sg["bed"] == b) & (sg["role"] == 7) & (ra >= lo) & (ra < lo + 0.2)]]) if ((sg["bed"] == b) & (sg["role"] == 7) & (ra >= lo) & (ra < lo + 0.2)).any() else np.nan for b in (1, 2, 3)]; print(f"{lo:.1f} to {lo + 0.2:.1f} mm: top of the slab {np.mean(top[k]) if k.any() else np.nan:6.1f}; beds 1, 2, 3 at " + " ".join(f"{v:6.1f}" for v in q))
