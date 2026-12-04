"""Why a pilot record is not made again to the last digit from its weights file: the memory format of the network.

    python -I v4b_memory_format.py RECORD [RECORD ...]

The harness scores a network straight after training, when its weights lie in PyTorch's "channels last" memory
format (train.fit converts the model); a network loaded from its weights file lies in the default format, and the
convolutions then round differently in the last bits. Hypothesis: with the loaded network converted to channels
last, every score of every image of the record comes out to the last digit. Own scores (vlib), no training.
Output: out/v4b_memory_format.json (appended per record).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

KEYS = ["dice", "pred_fraction", "label_fraction", "cldice", "cl_precision", "cl_recall", "cl_f1", "cl_f1_t1", "cl_precision_t1", "cl_recall_t1"]


def prob(model, s: vlib.S, channels_last: bool) -> np.ndarray:
    import torch
    import torch.nn.functional as F

    v = s.image[s.valid]
    x = (s.image.astype(np.float32) - float(v.mean())) / (float(v.std()) + 1e-6)
    x = np.where(s.valid, x, 0.0).astype(np.float32)
    t = torch.from_numpy(x[None, None])
    if channels_last:
        t = t.contiguous(memory_format=torch.channels_last)
    h, w = t.shape[-2:]
    ph, pw = (-h) % 4, (-w) % 4
    if ph or pw:
        t = F.pad(t, (0, pw, 0, ph), mode="reflect")
    with torch.no_grad():
        return torch.sigmoid(model(t))[0, 0, :h, :w].numpy().copy()


def main() -> int:
    import torch

    path = vlib.OUT / "v4b_memory_format.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    for name in sys.argv[1:]:
        rec = json.loads((vlib.RUNS_DEV / f"{name}.json").read_text())
        test = rec["test_set"]
        deep = test == "rose1_dvc"
        dev = vlib.real_dev(test)
        by = {r["sid"]: r for r in rec["per_image"]}
        keys = KEYS + (["zone_cl_precision", "zone_cl_f1", "dice_rose_tol", "zone_fraction", "zone_pred_fraction"] if deep else [])
        res = {}
        for fmt in ("default", "channels_last"):
            model = vlib.net(vlib.WEIGHTS / f"{rec['sim_tag']}__{test}__unet__s{rec['seed']}.pt")
            if fmt == "channels_last":
                model = model.to(memory_format=torch.channels_last)
            rows = [vlib.scores(prob(model, s, fmt == "channels_last") >= rec["threshold"], s, deep) for s in dev]
            d = {k: float(max(abs(r[k] - by[s.sid][k]) for r, s in zip(rows, dev))) for k in keys}
            res[fmt] = {"largest_difference": max(d.values()), "images_identical_in_every_score": int(sum(all(r[k] == by[s.sid][k] for k in keys) for r, s in zip(rows, dev))),
                        "n_images": len(dev), "by_score": d}
        out[name] = res
        print(f"{name}: loaded as it is: largest difference {res['default']['largest_difference']:.2e}, {res['default']['images_identical_in_every_score']} of {len(dev)} images identical; "
              f"converted to channels last: {res['channels_last']['largest_difference']:.2e}, {res['channels_last']['images_identical_in_every_score']} of {len(dev)} identical", flush=True)
        path.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
