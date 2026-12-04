"""The fitted numbers, written down once: out/fit_all.json, fit_svc.json, fit_deep.json -> out/rules.json.

    /opt/vev/bin/python -I -B freeze.py

Each rule's parameters are the first row of its fit (lowest cost on the training part). The variants are set here, by reasons
that the training parts gave, before any set is made; none of them was fitted on anything.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g

fit_all = json.loads((g.OUT / "fit_all.json").read_text())["rows"][0]
fit_svc = json.loads((g.OUT / "fit_svc.json").read_text())["best"]
fit_deep = json.loads((g.OUT / "fit_deep.json").read_text())["rows"][0]
p = dict(T_ALL=fit_all["T_ALL"], N_ALL=fit_all["N_ALL"], **fit_svc, D_RING=fit_deep["D_RING"], S_DEEP=fit_deep["S_DEEP"], L_DEEP=fit_deep["L_DEEP"])
doc = dict(
    parameters=p,
    units=dict(T_ALL="grey level of the export, 0 to 255", N_ALL="pixels", Z_HI="SDs of the picture above its mean, grey on the ridge", Z_LO="the same", L_THICK="pixels of connected centre line",
               SIGMA_THICK="px (0: the picture as it is)", REACH_THICK="px from a chosen centre line", LEVEL_THICK="SDs of the picture above its mean, grey of the pixel", S_THIN="SDs of the picture, ridge above the gap beside it",
               L_THIN="pixels of connected centre line", D_RING="px outside the edge of the avascular zone", S_DEEP="SDs of the picture, ridge above the gap beside it", L_DEEP="pixels of connected centre line"),
    fitted_on=dict(all="Giarratano, training regions 1 to 21 (T_ALL, N_ALL)", thick_and_thin="ROSE-1 superficial, train folder 01 to 25 (Z_HI, Z_LO, L_THICK, SIGMA_THICK, REACH_THICK, LEVEL_THICK, S_THIN, L_THIN)",
                   deep="ROSE-1 deep, train folder 01 to 25 (D_RING, S_DEEP, L_DEEP)", large="not fitted here: the set maker's Z_STAR 1.61 and stroke margin 0.51 px, from OCTA-500 eyes 10301 to 10440",
                   validation_parts="read once after the fit, nothing fitted: Giarratano 22 to 30, ROSE-1 26 to 30, OCTA-500 10441 to 10450", test_parts="never opened"),
    fixed_and_not_fitted=dict(K0="0.10 SD per px2: least curvature of a candidate ridge", SPUR_PX="4 px: free-ended paths shorter than this are no lines", PIECE_PX="8 px of path share one cross-section",
                              wide_vessels="the measuring judge's rule (35 um, 250 um, half way from the median to the plateau)", zone="the measuring judge's fixed rule (vessel mask at 0.35 of the plateau)",
                              truth_reach="pixels: 2 px; centre lines and pieces: 1 px (the eight neighbours)"),
    variants={
        "s": dict(changes=dict(T_ALL=p["T_ALL"] + 6.0, Z_HI=p["Z_HI"] + 0.25, Z_LO=p["Z_LO"] + 0.25, S_THIN=p["S_THIN"] + 0.25, D_RING=p["D_RING"] - 5.0),
                  reason="a stricter cut of what is visible: all 6 grey levels up (one SD of the graders' own cut between the training regions is 5.6), thick and capillary lines a quarter of an SD of the picture up "
                         "(the graders' choice of thick goes from a quarter to three quarters marked over 1 SD), the ring of the deep label 5 px narrower (its marked share falls from 0.76 to 0.25 between 10 and 30 px)"),
        "l": dict(changes=dict(T_ALL=p["T_ALL"] - 6.0, Z_HI=p["Z_HI"] - 0.25, Z_LO=p["Z_LO"] - 0.25, S_THIN=p["S_THIN"] - 0.25, D_RING=p["D_RING"] + 5.0),
                  reason="a looser cut of what is visible: the same steps the other way"),
    },
)
(g.OUT / "rules.json").write_text(json.dumps(doc, indent=1))
print(json.dumps(p))
