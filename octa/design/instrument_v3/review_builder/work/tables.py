import dataclasses
from vivarium_eye_vessels.octa.presets import PRESETS
names = list(PRESETS)
def row(label, f):
    print(f"{label:34s}", " | ".join(str(f(PRESETS[n])) for n in names))
print(" " * 34, " | ".join(names))
for fld in ("device","field_mm","a_scans","b_scans","export_pixels","volumes","repeats","interscan_ms","beam_fwhm_um","scan_duty","overlap_b","scatter_inset_um","flow_alpha_per_ms","flow_v_ref","flow_coupling","speckle_cv","speckle_corr","speckle_depth_um","looks_max","tail_weight","removal_residue","smooth_px","display_gain_sd"):
    row(fld, lambda p, fld=fld: getattr(p, fld))
for z in (0, 1):
    for fld in ("top","bottom","family","scale","offset","cells_min","cells_per_um","corr_fast_px","corr_slow_px"):
        row(f"noise.{z}.{fld}", lambda p, z=z, fld=fld: getattr(p.noise[z], fld))
for fld in [f.name for f in dataclasses.fields(type(PRESETS[names[0]].motion))]:
    row(f"motion.{fld}", lambda p, fld=fld: getattr(p.motion, fld))
for fld in [f.name for f in dataclasses.fields(type(PRESETS[names[0]].display))]:
    row(f"display.{fld}", lambda p, fld=fld: getattr(p.display, fld))
