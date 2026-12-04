"""The fits of a device as tables (markdown on the screen and in out/tables__DEVICE.md).

    run.sh tables.py DEVICE [tags=real,A,B,...]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402

ORDER = ("cv", "B", "depth", "smooth", "lmax", "wcap", "twide")
HEAD = {"cv": "speckle_cv", "B": "overlap_b", "depth": "speckle_depth_um", "smooth": "smooth_px (preset +)", "lmax": "looks_max", "wcap": "tail under a capillary", "twide": "factor on the tail of wide vessels"}


def cell(rep: dict, d: str) -> str:
    if d not in rep["theta"]:
        fixed = rep.get("fixed", {})
        key = "lnb" if d == "B" else d
        if key in fixed:
            return f"({np.exp(fixed[key]):.3g})" if d == "B" else f"({fixed[key]:.3g})"
        return "-"
    iv = rep.get("interval", {}).get(d)
    box = rep.get("at_the_box", {}).get(d, 0.0)
    text = f"{rep['theta'][d]:.3g}"
    if iv:
        text += f" [{iv[0]:.3g}, {iv[1]:.3g}]"
    if box >= 0.25:
        text += f" (box {box:.0%})"
    return text


def main() -> None:
    device = sys.argv[1]
    opts = dict(a.split("=") for a in sys.argv[2:])
    tags = opts.get("tags", "real,A,B").split(",")
    text = []
    for tag in tags:
        path = fl.OUT / f"fit__{device}__{tag}.json"
        if not path.exists():
            continue
        fits = json.loads(path.read_text())
        title = f"### {device}, fit `{tag}`: target {fits['target']}, sets {', '.join(' '.join(s) for s in fits['sets'])}"
        if fits.get("planted"):
            title += f"; planted {fits['planted']}"
        if fits.get("fixed"):
            title += f"; held: {fits['fixed']}"
        text += [title, "", "| form | least cost | " + " | ".join(HEAD[d] for d in ORDER) + " | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |", "|---|---|" + "---|" * (len(ORDER) + 2)]
        for form, rep in fits["forms"].items():
            pairs = "-"
            if rep.get("cost_by_pairs"):
                share = rep.get("pairs_lowest_cost_share") or {}
                pairs = f"{int(rep['theta']['pairs'])} (" + ", ".join(f"{rep['cost_by_pairs'][p]:.2f}" for p in ("1", "2", "3")) + "; " + ", ".join(f"{share.get(p, float('nan')):.2f}" for p in ("1", "2", "3")) + ")"
            elif "pairs" in rep.get("fixed", {}):
                pairs = f"({int(rep['fixed']['pairs'])})"
            miss = "; ".join(f"{k.split(':')[0][:4]}:{k.split(':')[1]} {v:+.2f}" for k, v in rep["misses_in_sd"].items())
            text.append(f"| {form} | {rep['cost']:.2f} | " + " | ".join(cell(rep, d) for d in ORDER) + f" | {pairs} | {miss} |")
        text.append("")
    (fl.OUT / f"tables__{device}.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
