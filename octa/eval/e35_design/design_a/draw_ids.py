"""Design stage of E35: the identifiers of draws 0 to 5 of the labelled images (OCTA-500 3 mm), by the harness's own rule
(datasets.few_label_draw: a CRC of 'name|k=..|draw=..' seeds numpy's RandomState, which chooses k of the training part).
Reads eval/splits.json only: no picture, no record, no file of a test part. Loads no PyTorch."""
import json
import sys
import zlib

import numpy as np

doc = json.loads(open(sys.argv[1]).read())
name = "octa500_3m"
pool = doc["splits"][name]["train"]
val = set(doc["splits"][name]["val"])
out = {}
for k in (1, 5, 20):
    out[k] = []
    for draw in range(6):
        rng = np.random.RandomState(zlib.crc32(f"{name}|k={k}|draw={draw}".encode()))
        ids = sorted(rng.choice(pool, size=k, replace=False).tolist())
        out[k].append(ids)
        written = doc["few_label_draws"][name].get(str(k), {})
        w = written.get(str(draw)) if isinstance(written, dict) else (written[draw] if draw < len(written) else None)
        print(f"k={k} draw={draw} ids={ids if k < 20 else str(ids[:3]) + '...'} same_as_splits_json={None if w is None else w == ids} "
              f"all_in_training_part={set(ids) <= set(pool)} none_in_validation={not (set(ids) & val)}")
for k in (1, 5):
    flat = [i for ids in out[k] for i in ids]
    print(f"k={k}: {len(flat)} images drawn over six draws, {len(set(flat))} different")
    for a in range(6):
        for b in range(a + 1, 6):
            shared = set(out[k][a]) & set(out[k][b])
            if shared:
                print(f"   draws {a} and {b} share {sorted(shared)}")
json.dump({str(k): v for k, v in out.items()}, open(sys.argv[2], "w"), indent=1)
