"""The dark middle of the deep picture for twenty of the forty eyes, with the slab as the preset has it and with the new top and noise (nominal camera, as printed)."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_noise import *
was = {"offset": 0.0776, "scale": 0.0413, "corr_fast_px": 0.7, "corr_slow_px": 0.5, "top": 0.0, "gain": 1.0, "residue": 0.26}; now = {"offset": 0.02, "scale": 0.038, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 16.0, "gain": 1.0, "residue": 0.26}
got = {"was": [], "now": []}
for e in range(101, 141, 2):
    nets[e] = interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6")
    for n, x in (("was", was), ("now", now)):
        got[n].append(deep_numbers(picture(e, x, 5)))
    del nets[e]
Path("/dev/shm/look2/deep_twenty.json").write_text(json.dumps(got))
for n, v in got.items():
    r = np.array([d["radius"][0] for d in v]); print(n, "radius median", np.median(r), "10-90 %", np.percentile(r, [10, 90]), "least, most", r.min(), r.max())
    for g in ("grey", "vessel", "grain", "tones", "spectrum"):
        print("   ", g, np.round(np.nanmean([d[g] for d in v], 0), 3))
for g in ("radius", "grey", "vessel", "grain", "tones", "spectrum"):
    print("prints", g, np.round(target[at[g]], 3))
