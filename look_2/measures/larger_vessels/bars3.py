import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_noise import *
now = {"offset": 0.02, "scale": 0.038, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 14.0, "gain": 1.0, "residue": 0.26}
nets.update({e: interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6") for e in (104, 119)}); S = Image.new("L", (4 * 360, 2 * 360), 255)
for j, (e, (r, c)) in enumerate(((104, (18, 140)), (119, (17, 220)))):
    nd, sg, meta, grid = nets[e]; r0, c0 = max(0, r - 30), c - 30; done = []
    for n, x in (("now", now), ("none left", {**now, "residue": 0.0})):
        shot = acquire.acquire(scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), cam(x), (0.0, 0.0)), 5, Acquisition(), slabs=("superficial", "deep")); pic = shot.images["deep"]; done.append(pic)
        print(e, n, pic[r - 3 : r + 4, c - 12 : c + 13 : 3].tolist()[2:5])
    done.append(shot.images["superficial"]); done.append((shot.replica_left["deep"] * 255).astype(np.uint8) if hasattr(shot, "replica_left") else done[-1])
    for i, p in enumerate(done):
        S.paste(Image.fromarray(p[r0 : r0 + 60, c0 : c0 + 60]).resize((350, 350), Image.NEAREST), (i * 360, j * 360))
S.save("/dev/shm/look2/bars3.png")
