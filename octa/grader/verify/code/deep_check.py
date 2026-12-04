"""Task 3, added after the restart: the deep label of set pictures made again by my own reading of the deep rule
(my own zone finder: the text names the judge's rule only), and the files of the sets held against their sources by hash.

    python -I -B deep_check.py deep | hashes        -> out/deep_recompute.json, out/set_hashes.json (numbers only)
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
import sets_check as sc

EIGHT = np.ones((3, 3), bool)
RING = {"g1": 25.0, "g1s": 20.0, "g1l": 30.0}


def my_zone(img: np.ndarray):
    """My reading of 'vessel mask at 0.35 of the plateau; the vessel-free region round the centre':
    the picture smoothed with 2 px; plateau = its median; the largest connected region below 0.35 of it whose
    centroid lies within 60 px of the middle of the picture."""
    sm = ndi.gaussian_filter(np.asarray(img, float), 2.0)
    free = sm < 0.35 * float(np.median(sm))
    lab, n = ndi.label(free)
    if n == 0:
        return None
    mid = np.array(img.shape) / 2.0
    best, size = None, 0
    for k, c in enumerate(ndi.center_of_mass(free, lab, range(1, n + 1)), start=1):
        if np.hypot(c[0] - mid[0], c[1] - mid[1]) <= 60.0:
            s = int((lab == k).sum())
            if s > size:
                best, size = k, s
    return None if best is None else ndi.binary_fill_holes(lab == best)


def deep():
    out = []
    for tag in ("g1_units_dvc", "g1_sprouts_dvc", "g1s_units_dvc"):
        prefix, pattern, slab = tag.split("_")
        ring_px = RING[prefix]
        folder = v.SETS / tag
        for sid in ("e6301_a0", "e6306_a1", "e6313_a2", "e6324_a3"):
            seed = int(sid[1:5])
            img = sc.png(folder / "images" / f"{sid}.png").astype(float)
            truth = sc.truth_of(pattern, seed, slab)
            wrong = sc.truth_of(pattern, seed + 1 if seed % 2 else seed - 1, slab)
            file = sc.png(folder / "labels" / "thin" / f"{sid}.png") > 127
            zone = my_zone(img)
            row = dict(set=tag, picture=sid, file_line_px=int(file.sum()), zone_found=zone is not None)
            keep = ndi.binary_dilation(truth, structure=EIGHT)
            row["file_px_off_the_truth"] = int((file & ~keep).sum())
            row["file_px_off_a_wrong_truth"] = int((file & ~ndi.binary_dilation(wrong, structure=EIGHT)).sum())
            if zone is not None:
                d = ndi.distance_transform_edt(~zone)
                row.update(zone_px=int(zone.sum()), zone_equivalent_radius_px=float(np.sqrt(zone.sum() / np.pi)),
                           file_inside_my_zone=float(zone[file].mean()) if file.any() else None,
                           file_within_ring=float(((d[file] > 0) & (d[file] <= ring_px)).mean()) if file.any() else None,
                           file_within_ring_plus_3px=float(((d[file] > 0) & (d[file] <= ring_px + 3)).mean()) if file.any() else None,
                           file_farthest_px_from_my_zone=float(d[file].max()) if file.any() else None)
                f = mr.front(img, with_wide=False)
                pick = f.step >= 1.5
                lines = mr.marked(f, pick) & (d > 0) & (d <= ring_px) & keep
                from skimage.morphology import skeletonize
                lines = skeletonize(lines) if lines.any() else lines
                near_mine, near_file = ndi.binary_dilation(lines, structure=EIGHT), ndi.binary_dilation(file, structure=EIGHT)
                near2_mine, near2_file = mr.near(lines, 2.0) if lines.any() else lines, mr.near(file, 2.0) if file.any() else file
                row.update(mine_line_px=int(lines.sum()), file_within_1px_of_mine=float(near_mine[file].mean()) if file.any() else None,
                           mine_within_1px_of_file=float(near_file[lines].mean()) if lines.any() else None,
                           file_within_2px_of_mine=float(near2_mine[file].mean()) if file.any() else None,
                           mine_within_2px_of_file=float(near2_file[lines].mean()) if lines.any() else None,
                           all_my_step_lines_in_ring_before_truth=int((mr.marked(f, pick) & (d > 0) & (d <= ring_px)).sum()))
            out.append(row)
            print(json.dumps({k: (round(x, 4) if isinstance(x, float) else x) for k, x in row.items()}), flush=True)
    (v.OUT / "deep_recompute.json").write_text(json.dumps(out, indent=1))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def hashes():
    """Every picture of every g1 set against its source; the lumen sets' labels against round 2's; the code hashes of meta.json
    against the code as it stands; every label file inside the truth where the rule says so (inner sets: label within reach)."""
    code = v.OCTA / "grader" / "code"
    now = {n: sha(code / n) for n in ("grader.py", "rules.py", "make_sets.py")}
    out = {"code_now": now, "sets": {}}
    for folder in sorted(p for p in v.SETS.iterdir() if p.is_dir()):
        meta = json.loads((folder / "meta.json").read_text())
        src = v.R2SETS / meta.get("pictures_from", "")
        names = sorted(p.name for p in (folder / "images").glob("*.png"))
        same = sum(sha(folder / "images" / n) == sha(src / "images" / n) for n in names) if src.is_dir() else None
        row = dict(pictures=len(names), pictures_equal_to_source=same, source=meta.get("pictures_from"),
                   code_hashes_in_meta_equal_code_now={k: (meta.get("code_sha256", {}).get(k) == h) for k, h in now.items()} if "code_sha256" in meta else None,
                   label_kinds=sorted(p.name for p in (folder / "labels").iterdir()),
                   newest_label_file=max(p.stat().st_mtime for p in (folder / "labels").rglob("*.png")),
                   oldest_label_file=min(p.stat().st_mtime for p in (folder / "labels").rglob("*.png")))
        if folder.name.startswith("g1lumen_"):
            pattern = folder.name.split("_")[1]
            other = v.R2SETS / f"r2_{pattern}_loss_inner_large2" / "labels" / "large"
            row["labels_equal_to_round2_large2"] = sum(sha(folder / "labels" / "large" / n) == sha(other / n) for n in names)
        out["sets"][folder.name] = row
        print(folder.name, json.dumps(row), flush=True)
    (v.OUT / "set_hashes.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"deep": deep, "hashes": hashes}[sys.argv[1]]()
