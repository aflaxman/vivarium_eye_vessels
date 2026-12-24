import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import *
from vivarium_eye_vessels.octa import surfaces as sf
for e in (102, 114, 119):
    nd, sg, meta, grid = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); s = sf.from_layer_grid(grid); z = 1000 * nd["depth"].to_numpy(float); a = sg["a"].to_numpy(); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); ra = np.hypot(x[a], y[a]); t = np.linspace(0, 2 * np.pi, 60, endpoint=False); names = ["GCL", "IPL", "INL", "OPL", "ZEISS_IPL", "ZEISS_OPL"]; names = [n for n in names if n in sf.SURFACES]
    print("eye", e); print("   r mm  " + " ".join(f"{n:>10s}" for n in names) + "      bed 2      bed 3")
    for r in (0.45, 0.55, 0.65, 0.8, 1.0, 1.2, 1.5, 1.8, 2.05):
        v = [np.mean(s.boundary(n, r * np.cos(t), r * np.sin(t))) for n in names]; q = [np.median(z[a[(sg["bed"] == b) & (sg["role"] == 7) & (np.abs(ra - r) < 0.06)]]) if ((sg["bed"] == b) & (sg["role"] == 7) & (np.abs(ra - r) < 0.06)).any() else np.nan for b in (2, 3)]; print(f"   {r:4.2f}  " + " ".join(f"{u:10.1f}" for u in v + q))
