"""The texts that fill the marks of the answer's parts (results that came in after the parts were written).
    python marks.py   -> out/marks.json
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
marks = {}

marks["D_ROSE"] = (
    "**The same, with the labels the fit did not render on the ROSE-1 check scans, and with my own measures**\n"
    "  (`out/prop_cost__rose1.md`, `out/mine__rose1__self_w.md`; my renderings of spec, ne:W-D17, ne:W-I1 and fit:LN-D17 give the\n"
    "  fit's rows of those scans exactly, largest difference 0). The variant's own log-normal fit (ne:LN-D17: CV 0.50,\n"
    "  B 0.16) costs 5.80 there (2.37 without the edge), 5.97 with the regions: the lowest again. My grain of wide\n"
    "  vessels on the ten scans (real 0.082): ne:W-D17 and ne:W-I1 - 0.015 (- 4.0 SE both), the log-normal fits + 0.003\n"
    "  and + 0.005 (0.8 and 1.3 SE), spec - 0.001. My brightness of ridges over V* (real 0.436): log-normal fits + 0.001\n"
    "  and + 0.004, ne:W-D17 - 0.016 (- 1.7 SE), ne:W-I1 - 0.040 (- 4.2 SE). The log-normal fits are the farthest in one\n"
    "  thing, the free ends (3.7 too few per mm, 5.6 SE). Over all 30 training scans the real grain by the judge's\n"
    "  measure is 0.103 (SD 0.025); the Weibull forms render 0.093 on the check layouts and the log-normal forms 0.114\n"
    "  to 0.121: the real value lies between the laws."
)
marks["P_ROSE"] = (
    "`out/prop_cost__rose1.md` (the ten ROSE-1 check scans): prop:W-D17 15.16, prop:W-I1 21.80, spec 8.95; with the regions "
    "16.3 and 24.0 for 10.9"
)
marks["GRAIN"] = (
    "with my own grain on the ten check scans the Weibull forms at CV 0.50 to 0.52 are 0.015 too smooth (4.0 SE) and "
    "the log-normal forms right (`out/mine__rose1__self_w.md`); over all 30 scans the real 0.103 lies between the laws' 0.093 "
    "and 0.114 to 0.121"
)
marks["GRAIN2"] = "`out/mine__rose1__self_w.md`: my grain, real 0.082 on the check scans, Weibull forms - 0.015 (4.0 SE), log-normal forms + 0.003 to + 0.005"
marks["ROSE_FILES"] = (
    "One file of mine holds anything of ROSE-1 per scan: `octa/restricted/forms/verify/mine__rose1__self_w.jsonl` (rows of "
    "numbers for the ten CHECK scans of the TRAINING folder: my statistics and the fit's cost statistics of the real "
    "picture and of seven renderings each). Read and not changed: the colleagues' `octa/restricted/forms/fit/*.jsonl` and "
    "`octa/restricted/forms/layouts/rose1/train_*__self_w__superficial.npz`."
)
marks["ROSE_OUT"] = "`out/mine__rose1__self_w.md / .json`, `out/prop_cost__rose1.md`,"
marks["B_LN"] = (
    "`out/circular__ln.md`: truth LN-D17 at CV 0.50 and B 0.16 on the\n"
    "  same 21 hand layouts, fitted with W-D17 on the true layout. At the planted numbers the Weibull form is another\n"
    "  picture (ridges 0.028 W brighter, 9.4 SE; beading 0.022 lower, 2.9 SE). Fitted, it reaches the log-normal truth:\n"
    "  least cost 0.000 at CV 0.66 [0.57, 0.72] and B 0.136 [0.101, 0.199], and at the grid cell next to that point every\n"
    "  statistic of mine is within 2.6 SE of the truth. **On regions the Weibull form reaches a log-normal truth as\n"
    "  well as a Weibull one and pays with the CV**; the laws are parted, if at all, by the wide vessels of scans. And a\n"
    "  CV does not carry from one law to the other."
)

if __name__ == "__main__":
    extra = HERE.parent / "out" / "marks_more.json"
    if extra.exists():
        marks.update(json.loads(extra.read_text()))
    (HERE.parent / "out" / "marks.json").write_text(json.dumps(marks, indent=1) + "\n")
    print(sorted(marks))
