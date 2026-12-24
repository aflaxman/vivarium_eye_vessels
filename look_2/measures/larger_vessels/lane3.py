import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_search import *
from vivarium_eye_vessels.octa.randomise import Acquisition
from scipy import ndimage as nd2
for e in (119, 104, 127):
    net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); cam = d.cam(CAMERA); one = d.scene.build_scene(*net[:3], d.surfaces.from_layer_grid(net[3]), cam, (0.0, 0.0)); shot = d.acquire.acquire(one, 5, Acquisition(), slabs=("superficial", "deep"))
    x, y = net[0]["x"].to_numpy(), net[0]["y"].to_numpy(); sg = net[1]; wide = ((sg["role"] <= 1) & (2000 * sg["radius"] > 35)).to_numpy(); m = np.zeros((300, 300), bool)
    for a, b in zip(sg["a"].to_numpy()[wide], sg["b"].to_numpy()[wide]):
        for t in np.linspace(0, 1, 4):
            i, j = int(100 * (1.5 - (y[a] + t * (y[b] - y[a])))), int(100 * (x[a] + t * (x[b] - x[a]) + 1.5))
            if 0 <= i < 300 and 0 <= j < 300: m[i, j] = True
    dist = nd2.distance_transform_edt(~m) * 10; yy, xx = np.mgrid[:300, :300]; ok = np.hypot(yy - 150, xx - 150) > 90; raw, pic = np.asarray(shot.raw["deep"], float), np.asarray(shot.images["deep"], float); lin = np.asarray(getattr(shot, "linear", {}).get("deep", raw), float) if hasattr(shot, "linear") else raw
    print(e, [k for k in shot.__dataclass_fields__][:20]); print("  um from the axis of a wide vessel:", " ".join(f"{a}-{b}" for a, b in ((0, 20), (20, 40), (40, 60), (60, 90), (90, 130), (130, 200), (200, 400))))
    for n, p in (("picture", pic), ("linear", lin)):
        print("  ", n, " ".join(f"{p[ok & (dist >= a) & (dist < b)].mean():7.3f}" for a, b in ((0, 20), (20, 40), (40, 60), (60, 90), (90, 130), (130, 200), (200, 400))))
