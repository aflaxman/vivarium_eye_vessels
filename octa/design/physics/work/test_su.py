import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import channels, octa_instrument as oi
ref = {8: 0.278, 12: 0.303, 24: 0.338, 32: 0.342, 64: 0.362}
for duty in (1.0, 0.0):
    for b in (0.257, 0.2):
        for axial in (18.0,):
            preset = oi.replace(oi.ANGIOVUE_3MM, overlap_b=b, scan_duty=duty, axial_fwhm_um=axial)
            su = channels.su_phantom(preset)
            print("duty %.0f B %.3f axial %.0f: " % (duty, b, axial) + "  ".join("%d: %.3f" % (w, v / su[64.0]) for w, v in su.items()), " | published", "  ".join("%.3f" % (ref[w] / ref[64]) for w in ref))
