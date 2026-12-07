"""The six draws of the five labelled images, from eval/splits.json and the harness's rule written out again (no harness module imported, no picture opened)."""
import json, sys, zlib
import numpy as np
E = sys.argv[1]
doc = json.load(open(f"{E}/splits.json"))
sp = doc["splits"]["octa500_3m"]
train, val, test = sp["train"], sp["val"], sp["test"]
print("parts:", len(train), train[0], train[-1], "|", len(val), val[0], val[-1], "|", len(test), test[0], test[-1])
print("the parts share nothing:", not (set(train) & set(val)) and not (set(train) & set(test)) and not (set(val) & set(test)))
plan = json.load(open(f"{E}/larger/preflight/plan.json"))
listed = plan["draw_ids"]["octa500_3m"]["5"]
ok = True
for d in range(6):
    seed = zlib.crc32(f"octa500_3m|k=5|draw={d}".encode())
    ids = sorted(np.random.RandomState(seed).choice(train, size=5, replace=False).tolist())
    in_file = doc["few_label_draws"]["octa500_3m"].get("5", [None] * 3)
    in_file = in_file[d] if d < len(in_file) else None
    row = (ids == listed[d], set(ids) <= set(train), not (set(ids) & set(val)), not (set(ids) & set(test)), in_file is None or in_file == ids)
    ok = ok and all(row)
    print(d, ids, "= the plan's:", row[0], "| in the training part:", row[1], "| no validation eye:", row[2], "| no test eye:", row[3], "| splits.json:", "not listed" if in_file is None else in_file == ids)
print("the plan's scored eyes are the validation part in its order:", plan["scored_ids"]["octa500_3m"] == val)
flat = [i for d in listed for i in d]
print("different eyes among the 30:", len(set(flat)), "; eyes in two draws:", sorted({i for i in flat if flat.count(i) > 1}))
print("ALL HOLD:", ok)
