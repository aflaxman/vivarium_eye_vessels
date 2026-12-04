"""Diagnosis only: why my reading of the text marks less thick than the stated numbers. Their front end is run beside mine on training pictures (numbers only)."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
sys.path.insert(0, str(v.OCTA / "grader" / "code"))
import grader as gr, rules as R
p = R.params()
out = []
for s in v.rose1("SVC", "train")[:3]:
    img = 255.0 * s["image"].astype(float)
    mine = mr.front(img, s["valid"])
    theirs = gr.front(img, s["valid"])
    tz, mz = theirs.z(), mine.z
    t_thick, t_lines, _ = R.rule_svc(img, theirs, p, valid=s["valid"])
    m_thick, m_lines = mr.rule_svc(img, mine, valid=s["valid"])
    tpick = R.pick_thick(theirs, p)
    row = dict(sid=s["sid"], skeleton_px=(int(mine.skeleton.sum()), int(theirs.skeleton.sum())), pieces=(mine.n, theirs.n),
               skeleton_within_1px_of_theirs=float((ndi.distance_transform_edt(~theirs.skeleton)[mine.skeleton] <= 1).mean()),
               theirs_within_1px_of_mine=float((ndi.distance_transform_edt(~mine.skeleton)[theirs.skeleton] <= 1).mean()),
               z_quantiles_mine=[round(float(x), 2) for x in np.nanquantile(mz, [0.1, 0.5, 0.9, 0.97])], z_quantiles_theirs=[round(float(x), 2) for x in np.nanquantile(tz, [0.1, 0.5, 0.9, 0.97])],
               share_z_hi=(float((mz >= 1.5).mean()), float((tz >= 1.5).mean())), share_no_profile=(float(np.isnan(mine.peak).mean()), float(np.isnan(theirs.peak).mean())),
               wide_pieces_theirs=float(theirs.wide.mean()), thick_fraction=(float(m_thick.mean()), float(t_thick.mean()), float((s["thick"] & s["valid"]).mean())),
               thick_dice_mine_theirs=v.dice(m_thick, t_thick), dice_with_graders=(v.dice(m_thick & s["valid"], s["thick"] & s["valid"]), v.dice(t_thick & s["valid"], s["thick"] & s["valid"])),
               lines_px=(int(m_lines.sum()), int(t_lines.sum()), int((s["centre"] & s["valid"]).sum())),
               step_quantiles=([round(float(x), 2) for x in np.quantile(mine.step, [0.25, 0.5, 0.75, 0.9])], [round(float(x), 2) for x in np.quantile(theirs.step(), [0.25, 0.5, 0.75, 0.9])]),
               mean_sd=((mine.mean, mine.sd), (theirs.mean, theirs.sd)), thick_pieces_share_theirs=float(tpick.mean()))
    out.append(row); print(json.dumps(row), flush=True)
(v.OUT / "diag_front.json").write_text(json.dumps(out, indent=1))
