import math, dataclasses, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/tests")
from vivarium_eye_vessels.octa import presets, scene, randomise, acquire
from vivarium_eye_vessels.octa.presets import PRESETS, EVIDENCE, looks_gain, plateau_gain
print("module file", presets.__file__)
print("presets order", list(PRESETS))
print("Preset fields", len(dataclasses.fields(presets.Preset)))
print("EVIDENCE entries", {k: len(v) for k, v in EVIDENCE.items()}, sum(len(v) for v in EVIDENCE.values()))
print("PARAMS", len(randomise.PARAMS), list(randomise.PARAMS))
print("STREAMS", randomise.STREAMS)
# border and reach
for name, p in PRESETS.items():
    pitch = 1000 * p.field_mm / p.a_scans
    f = pitch / 4
    ends = {}
    for defocus in (0.0, 20.0):
        fw = math.hypot(p.beam_fwhm_um, defocus)
        sig = acquire.beam_sigmas_px(p, fw)
        end = int(4 * max(sig) + 0.5)
        ends[defocus] = (end, min(24, 4 * scene.A_SCANS_BEYOND - end))
    print(f"{name:16s} pitch {pitch:.3f} border {scene.border_um(p):.1f} filter end/reach focus {ends[0.0]} defocus20 {ends[20.0]}  offset_um/f {p.motion.offset_um / f:.2f}  overlap_b {p.overlap_b!r} speckle {p.speckle_cv} looks_max {p.looks_max} corr {p.speckle_corr} smooth {p.smooth_px} tail {p.tail_weight} residue {p.removal_residue}")
# tail weights
tw, h0 = 0.61, 37.5
for d in (6.5, 19.4, 28.9, 35.0, 37.5, 47.0):
    r = (1 - math.exp(-d / h0)) / (1 - math.exp(-35 / h0))
    print(f"calibre {d}: uncapped {tw * r:.3f} capped {tw * min(1, r):.3f}")
# looks gain
for c in (0.45, 0.30):
    print("lognormal", c, [round(looks_gain(c, n), 4) for n in (1, 1.3, 2, 2.3, 3, 4, 8, 12, 16)])
print("at n=8", [round(looks_gain(c, 8), 4) for c in (0, 0.27, 0.30, 0.45, 0.60)])
for n, p in PRESETS.items():
    print(n, "plateau", round(plateau_gain(p), 4), "interscan", p.interscan_ms, "volumes", p.volumes, "repeats", p.repeats, "slabs", {s: (r.top, r.bottom, r.removal, r.gain) for s, r in p.slabs.items()})
