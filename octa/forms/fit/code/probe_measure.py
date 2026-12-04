"""Which parts of stats.measure cost the time on a scan."""
import sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "code"))
import cases as C, forms as F, layouts as L, stats
pc, ms, cm = stats.pc, stats.ms, stats.cm
name, kind = "octagon", "self_w"
device = C.EXPORT[name][0]
item = L.items(name, "fit")[1]
picture = L.rd.read_grey(item["slabs"]["superficial"])
img = np.asarray(picture, dtype=float); um = item["um"]
t = time.time(); reg = pc.regions(img, um, device); print("regions %.2f" % (time.time() - t), list(reg.keys()))
t = time.time(); b = stats.bed_statistics(img, um, reg["ring"]); print("bed_statistics %.2f" % (time.time() - t))
t = time.time(); wide = ms.wide_vessels(img, um, reg["valid"]); print("wide_vessels %.2f" % (time.time() - t))
t = time.time(); thin = ms.thin_vessel_measures(img, um, reg["valid"], float(reg["V"]), ~reg["bed"]); print("thin %.2f" % (time.time() - t))
t = time.time(); wm = ms.wide_vessel_measures(img, um, reg["valid"], wide); print("wide measures %.2f" % (time.time() - t))
# inside bed statistics
w = cm.white(img); full = reg["ring"]
t = time.time(); c = cm.crests(img, um, full, w); print("  crests %.2f" % (time.time() - t))
t = time.time(); sl = cm.strands(c["crest"], c["brightness"]); units = cm.strand_image(sl, img.shape); print("  strands %.2f" % (time.time() - t))
t = time.time(); cut, lengths = stats.cut_for_length(c, w, full, um, units); print("  cut_for_length %.2f" % (time.time() - t))
t = time.time(); ls = cm.line_set(c, cut * w, full, um, units=units); raw = cm.runs_and_gaps(sl, c["brightness"], cut * w, um); rg = cm.summarise_runs(raw, ls["area_mm2"], um); print("  line_set + runs %.2f" % (time.time() - t))
t = time.time(); cc = cm.closed_cells(img >= cut * w, um); print("  closed %.2f" % (time.time() - t))
t = time.time(); bead = cm.beading(sl, c["brightness"], w); fl = cm.floor(img, full, w, um); print("  beading + floor %.2f" % (time.time() - t))
