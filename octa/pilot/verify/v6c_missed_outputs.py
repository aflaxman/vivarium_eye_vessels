"""OCTA-500: what output do the label pixels get that a network leaves unmarked at its own threshold?

    python -I v6c_missed_outputs.py

From the histograms of v4_rescore.py (the network's output over the labelled pixels of the development images):
the share of the label left unmarked at the record's threshold, and of that the share with an output under 0.01
and under 0.05. Output: out/v6c_missed.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

V4 = vlib.OUT / "v4"


def main() -> int:
    out = {}
    for p in sorted(V4.glob("hist__dev__sim__*__octa500_3m__unet__s*.npz")):
        d = json.loads((V4 / (p.stem.removeprefix("hist__") + ".json")).read_text())
        h = np.load(p)
        lab = h["hist_lab"].sum(axis=0).astype(float)
        upper = np.concatenate([h["edges"], [np.inf]])  # the upper edge of every bin, in logits

        def below(q: float) -> float:
            return float(lab[upper <= np.log(q / (1.0 - q)) + 1e-9].sum())

        missed = below(d["threshold_of_the_record"])
        out[d["record"]] = {"tag": d["tag"], "seed": d["seed"], "threshold": d["threshold_of_the_record"], "label_left_unmarked": missed / lab.sum(),
                            "of_it_output_under_0.01": below(0.01) / missed, "of_it_output_under_0.05": below(0.05) / missed, "of_all_label_output_under_0.01": below(0.01) / lab.sum()}
        o = out[d["record"]]
        print(f"{d['tag']:32s} s{d['seed']}: unmarked {o['label_left_unmarked']:.3f} of the label; of that under 0.01: {o['of_it_output_under_0.01']:.2f}, under 0.05: {o['of_it_output_under_0.05']:.2f}")
    (vlib.OUT / "v6c_missed.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
