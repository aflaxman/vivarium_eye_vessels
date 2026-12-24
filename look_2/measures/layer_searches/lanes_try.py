"""Lanes under wide vessels for a few cameras: python lanes_try.py"""
import sys, dataclasses
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_search import *
from vivarium_eye_vessels.octa.randomise import Acquisition
import lanes as ln
from numbers14 import targets_14, numbers14
m, sd, groups = targets_14(); rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
print(" " * 34 + " ".join(f"{a}-{b}".rjust(8) for a, b in zip(ln.E[:-1], ln.E[1:])))
for name, looks, res in (("looks 8, residue 0.08", 8.0, 0.08), ("looks 8, residue 0.26", 8.0, 0.26), ("looks 16, residue 0.08", 16.0, 0.08), ("looks 40, residue 0.08", 40.0, 0.08), ("looks 40, residue 0.02", 40.0, 0.02)):
    rows, sup = [], []
    for e in (107, 119, 131):
        net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); cam = dataclasses.replace(d.cam({**CAMERA, "residue": res}), looks_max=looks)
        shot = d.acquire.acquire(d.scene.build_scene(*net[:3], d.surfaces.from_layer_grid(net[3]), cam, (0.0, 0.0)), 5, Acquisition(), slabs=("superficial", "deep")); s, p = (d.as_print(shot.images[k]) for k in ("superficial", "deep"))
        Image.fromarray(s).save("/dev/shm/look2/lt_s.png"); Image.fromarray(p).save(f"/dev/shm/look2/lt_{int(looks)}_{res}_{e}.png"); far = 10 * ln.nd.distance_transform_edt(~ln.axis("/dev/shm/look2/lt_s.png")); yy, xx = np.mgrid[:300, :300]; ok = np.hypot(yy - 150, xx - 150) > 90
        v = [p[ok & (far >= a) & (far < b)].mean() for a, b in zip(ln.E[:-1], ln.E[1:])]; rows.append(np.array(v) / v[-1]); n14 = numbers14(s, "lt"); sup.append(np.mean([rms((np.array(n14[g]) - m[g]) / sd[g]) for g in groups if g in n14 and g != "zone"]))
    print(f"{name:34s}" + " ".join(f"{x:8.2f}" for x in np.mean(rows, 0)), f"   superficial numbers14 {np.nanmean(sup):.2f}", flush=True)
