import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
import channels, octa_instrument as oi

preset = oi.PRESETS[sys.argv[1]]
if len(sys.argv) > 2:
    preset = oi.replace(preset, beam_fwhm_um=float(sys.argv[2]))
if len(sys.argv) > 3:
    preset = oi.replace(preset, overlap_b=float(sys.argv[3]))
t = time.time()
su = channels.su_phantom(preset)
ref = {8: 0.278, 12: 0.303, 24: 0.338, 32: 0.342, 64: 0.362}
print("Su phantom (bench beam 8.6, step 11.5): value by width, ratio to 64 um; published ratio")
for w, v in su.items():
    print("  %4.0f um  %.3f  %.3f   %.3f" % (w, v, v / su[64.0], ref[int(w)] / ref[64]))
for step, plateau in ((17.4, 0.33), (23.0, 0.31)):
    s2 = channels.su_phantom(preset, widths_um=(64,), step_um=step)
    print("  step %.1f: 64 um channel %.3f, ratio to step 11.5: %.3f (published plateau ratio %.3f)" % (step, s2[64.0], s2[64.0] / su[64.0], plateau / 0.37))
print("seconds %.1f" % (time.time() - t))
lumens = [3.6, 5.0, 6.0, 8.0, 10.0, 14.0, 20.0, 25.0, 30.0, 38.7, 50.0, 60.0]
rows = channels.widening(preset, lumens)
print("beam %.1f B %.2f axial %.1f" % (preset.beam_fwhm_um, preset.overlap_b, preset.axial_fwhm_um))
print("lumen  peak  fwhm  deriv  otsu | widening: fwhm deriv otsu | picture fwhm deriv")
for r in rows:
    print("%5.1f  %.3f %5.1f %5.1f %5.1f | %5.1f %5.1f %5.1f | %5.1f %5.1f" % (r["lumen_um"], r["peak"], r["fwhm_um"], r["derivative_um"], r["otsu_um"], r["fwhm_um"] - r["lumen_um"], r["derivative_um"] - r["lumen_um"], r["otsu_um"] - r["lumen_um"], r["picture_fwhm_um"], r["picture_derivative_um"]))
sel = [r for r in rows if 3.6 <= r["lumen_um"] <= 38.7]
d = np.array([r["derivative_um"] - r["lumen_um"] for r in sel])
print("Mo range 3.6-38.7: widening by derivative rule mean %.1f sd %.1f, min apparent %.1f (published +5.7 sd 3.2, min 11)" % (d.mean(), d.std(), min(r["derivative_um"] for r in sel)))
print("seconds %.1f" % (time.time() - t))
