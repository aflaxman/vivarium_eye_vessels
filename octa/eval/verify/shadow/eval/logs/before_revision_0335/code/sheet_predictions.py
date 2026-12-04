"""Pictures of what a network trained on a simulated set predicts on real test images.

    python -I sheet_predictions.py --tag kreitner --net unet

One sheet per test set: image | label | prediction of the simulated-only network, for the first
test images. Sheets of the open sets go to eval/sheets/; a sheet that shows ROSE images goes to
restricted/_sheets/eval/ and nowhere else. Uses the weights that evaluate_simulated.py saved (they
come from simulated images only) and the threshold of the run record.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import train  # noqa: E402


def panel(a: np.ndarray, scale: int) -> np.ndarray:
    a = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return np.kron(a, np.ones((scale, scale), np.uint8))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="kreitner")
    ap.add_argument("--net", default="unet")
    ap.add_argument("--n", type=int, default=3)
    args = ap.parse_args()
    for test in ex.TESTS:
        name = f"sim__{args.tag}__{test}__{args.net}__s{ex.SEED}"
        weights = ex.weights_path(args.tag, test, args.net)
        if not train.have(name) or not weights.exists():
            print("no run", name)
            continue
        rec = train.load_record(name)
        info = datasets.INFO[test]
        samples = datasets.load(test, "test")[: args.n if info.crop > 90 else 2 * args.n]
        model = models.build(args.net)
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        probs = train.predict(model, samples)
        scale = 1 if samples[0].image.shape[0] > 200 else 3
        rows = []
        for s, p in zip(samples, probs):
            pred = p >= rec["threshold"]
            if s.valid is not None:
                pred = pred & s.valid
            rows.append(np.concatenate([panel(s.image, scale), panel(s.target, scale), panel(pred, scale)], axis=1))
        sheet = np.concatenate(rows, axis=0)
        out_dir = paths.RESTRICTED_SHEETS if info.restricted else paths.SHEETS
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"pred_sim_{args.tag}_{test}_{args.net}.png"
        Image.fromarray(sheet).save(out)
        print("wrote", out, "threshold", rec["threshold"])


if __name__ == "__main__":
    main()
