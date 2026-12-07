"""The four simulated sets: are U and N two draws of one set (same eyes and trees, other bed and noise), and C1 and C2
two draws of the random curves (same generator, other seed)?  NumPy and Pillow only; simulated pictures only."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
SETS = {"U": O / "macula/transfer_by_trees/build/sets/U/g1lumen_units_inner", "N": O / "macula/transfer_by_trees/verify/work/null2/sets/U/g1lumen_units_inner",
        "C1": O / "eval/simsets/null_curves", "C2": O / "eval/larger/build/sets/null_curves_b"}

def load(p):
    return np.asarray(Image.open(p))

out = {}
for name, folder in SETS.items():
    imgs = sorted((folder / "images").glob("*.png"))
    labs = sorted((folder / "labels" / "large").glob("*.png"))
    assert [p.name for p in imgs] == [p.name for p in labs], name
    shapes = {load(p).shape for p in imgs}
    lf = [float((load(p) > 0).mean()) for p in labs]
    im = [float(load(p).mean()) / 255.0 for p in imgs]
    sd = [float(load(p).std()) / 255.0 for p in imgs]
    n = len(imgs); n_sel = max(1, n // 10) if False else None
    out[name] = {"pictures": n, "shapes": sorted(map(str, shapes)), "label_fraction_mean": float(np.mean(lf)), "label_fraction_sd": float(np.std(lf, ddof=1)),
                 "grey_mean": float(np.mean(im)), "grey_sd_within_picture_mean": float(np.mean(sd)),
                 "distinct_image_files": len({hashlib.sha256(p.read_bytes()).hexdigest() for p in imgs}),
                 "distinct_label_files": len({hashlib.sha256(p.read_bytes()).hexdigest() for p in labs}),
                 "first": imgs[0].name, "last": imgs[-1].name, "train_part": [p.name for p in imgs[: n - n // 10]][-1], "threshold_part_first": [p.name for p in imgs[n - n // 10:]][0],
                 "n_train_by_tenth": n - n // 10, "n_threshold_by_tenth": n // 10}
# U against N, picture by picture (e65xx_ak against e75xx_ak)
u, n = SETS["U"], SETS["N"]
same_label = same_image = 0
corr = []
lab_dice = []
names = sorted(p.name for p in (u / "images").glob("*.png"))
for nm in names:
    nn = "e7" + nm[2:]
    lu, ln = load(u / "labels/large" / nm) > 0, load(n / "labels/large" / nn) > 0
    iu, inn = load(u / "images" / nm).astype(float), load(n / "images" / nn).astype(float)
    same_label += bool(np.array_equal(lu, ln))
    same_image += bool(np.array_equal(iu, inn))
    corr.append(float(np.corrcoef(iu.ravel(), inn.ravel())[0, 1]))
    den = lu.sum() + ln.sum()
    lab_dice.append(float(2 * (lu & ln).sum() / den) if den else 1.0)
out["U_against_N"] = {"pairs": len(names), "label_equal_pixel_for_pixel": same_label, "image_equal_pixel_for_pixel": same_image,
                      "dice_of_the_two_labels_min_mean": [min(lab_dice), float(np.mean(lab_dice))], "correlation_of_the_two_pictures_min_mean_max": [min(corr), float(np.mean(corr)), max(corr)]}
# within U: two acquisitions of one eye (label equal by the meta; picture differs by noise)
a0, a1 = load(u / "images" / "e6501_a0.png").astype(float), load(u / "images" / "e6501_a1.png").astype(float)
out["U_two_acquisitions_of_eye_6501"] = {"label_equal": bool(np.array_equal(load(u / "labels/large/e6501_a0.png"), load(u / "labels/large/e6501_a1.png"))),
                                         "correlation_of_the_pictures": float(np.corrcoef(a0.ravel(), a1.ravel())[0, 1])}
# C1 against C2: same index, are they different pictures
c1, c2 = SETS["C1"], SETS["C2"]
cc = []
for i in range(0, 300, 10):
    nm = f"null{i:04d}.png"
    cc.append(float(np.corrcoef(load(c1 / "images" / nm).astype(float).ravel(), load(c2 / "images" / nm).astype(float).ravel())[0, 1]))
h1 = {hashlib.sha256(p.read_bytes()).hexdigest() for p in (c1 / "images").glob("*.png")} | {hashlib.sha256(p.read_bytes()).hexdigest() for p in (c1 / "labels/large").glob("*.png")}
h2 = {hashlib.sha256(p.read_bytes()).hexdigest() for p in (c2 / "images").glob("*.png")} | {hashlib.sha256(p.read_bytes()).hexdigest() for p in (c2 / "labels/large").glob("*.png")}
m1, m2 = json.loads((c1 / "meta.json").read_text()), json.loads((c2 / "meta.json").read_text())
diff_keys = sorted(k for k in set(m1) | set(m2) if m1.get(k) != m2.get(k))
out["C1_against_C2"] = {"files_shared_by_sha256": len(h1 & h2), "correlation_of_pictures_of_one_number_min_max": [min(cc), max(cc)], "meta_keys_that_differ": diff_keys,
                        "seeds": [m1.get("seed"), m2.get("seed")]}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(json.dumps(out, indent=1))
