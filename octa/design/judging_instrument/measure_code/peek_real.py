"""Peek at the real exports: mode, size, grey range of a few files of every set (read only)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
def info(p):
    im = Image.open(p)
    a = np.asarray(im)
    extra = ""
    if a.ndim == 3:
        extra = f" chan_equal={bool((a[...,0]==a[...,1]).all() and (a[...,1]==a[...,2]).all())}"
        if a.shape[2] == 4:
            extra += f" alpha_min={a[...,3].min()}"
    g = a if a.ndim == 2 else a[..., 0]
    print(f"  {p.name[:70]:70s} fmt={im.format} mode={im.mode} size={im.size} dtype={a.dtype} min={g.min()} p50={np.median(g):.0f} p99={np.percentile(g,99):.0f} max={g.max()} zeros={np.mean(g==0):.3f} n_levels={len(np.unique(g))}{extra}")
groups = {
 "rose SVC train img": sorted((S/"restricted/rose/unpacked/ROSE/ROSE-1/SVC/train/img").iterdir())[:3],
 "rose DVC train img": sorted((S/"restricted/rose/unpacked/ROSE/ROSE-1/DVC/train/img").iterdir())[:2],
 "rose SVC_DVC train img": sorted((S/"restricted/rose/unpacked/ROSE/ROSE-1/SVC_DVC/train/img").iterdir())[:2],
 "rose SVC thick": sorted((S/"restricted/rose/unpacked/ROSE/ROSE-1/SVC/train/thick_gt").iterdir())[:1],
 "rose SVC thin": sorted((S/"restricted/rose/unpacked/ROSE/ROSE-1/SVC/train/thin_gt").iterdir())[:1],
 "rose DVC gt": sorted((S/"restricted/rose/unpacked/ROSE/ROSE-1/DVC/train/gt").iterdir())[:1],
 "giarratano img": sorted((S/"data/giarratano_edinburgh/unpacked/original_images").iterdir())[:2],
 "giarratano seg": sorted((S/"data/giarratano_edinburgh/unpacked/segmented_images").iterdir())[:2],
 "edmond sup": sorted((S/"data/behcet_control_edmond/unpacked/Control/Superficial PNG").iterdir())[:2],
 "edmond deep": sorted((S/"data/behcet_control_edmond/unpacked/Control/Deep PNG").iterdir())[:2],
 "octagon": sorted((S/"data/octagon/unpacked/OCTAGON2.0/health_labeled/10-19/3/ojo derecho").iterdir()),
 "cardiff": sorted((S/"data/cardiff_menstrual_octa/unpacked").rglob("*.jpg"))[:2],
}
aroma = sorted((S/"data/aroma/unpacked/AROMA_test").iterdir())
for d in aroma:
    if d.is_dir() and "3x3" in d.name:
        groups["aroma 3x3 " ] = sorted(d.iterdir()); break
for d in aroma:
    if d.is_dir() and "6x6" in d.name:
        groups["aroma 6x6"] = sorted(d.iterdir()); break
for name, files in groups.items():
    print(name)
    for p in files:
        try: info(p)
        except Exception as e: print("  ", p.name, "ERR", e)
