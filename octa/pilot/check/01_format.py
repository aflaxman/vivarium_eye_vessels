"""Check 4 (format) on the stored files of every set, with code of the check's own.

    /opt/vev/bin/python -I -B 01_format.py

Per set: the files that are there; size, mode and bit depth of every picture and label (read from the
PNG header, not from what Pillow converts to); the values a label holds; names; the harness's split
(first 90 % of the sorted names train, the last len // 10 give the threshold) and whether an eye is on
both sides; meta.json. Across sets: files that are byte-identical or pixel-identical where they should
or should not be. Writes out/format.json.
"""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import checklib as cl  # noqa: E402

REQUIRED_META = ("layout", "name", "pixel_size_um", "device", "slab", "labels")


def png_header(path: Path) -> tuple[int, int, int, int, int]:
    """(width, height, bit depth, colour type, interlace) from the IHDR chunk."""
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise ValueError(f"{path}: not a PNG file")
    width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", head[16:29])
    return width, height, depth, colour, interlace


def pixel_hash(array: np.ndarray) -> str:
    return hashlib.sha1(np.ascontiguousarray(array).tobytes()).hexdigest()


def main() -> None:
    result: dict = {"sets": {}}
    image_hashes: dict[str, dict[str, str]] = {}
    label_hashes: dict[str, dict[str, dict[str, str]]] = {}
    for name in cl.set_names():
        folder = cl.SETS / name
        network, instrument, slab = cl.parts(name)
        row: dict = {"problems": []}
        files = sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())
        other = [f for f in files if not (f == "meta.json" or f.endswith(".png"))]
        row["files"] = len(files)
        row["bytes"] = sum((folder / f).stat().st_size for f in files)
        if other:
            row["problems"].append(f"files that are neither PNG nor meta.json: {other[:5]}")
        label_folders = sorted(p.name for p in (folder / "labels").iterdir() if p.is_dir())
        row["label_folders"] = label_folders
        if tuple(sorted(cl.labels_of(name))) != tuple(label_folders):
            row["problems"].append(f"label folders {label_folders}, expected {sorted(cl.labels_of(name))}")
        names = cl.ids(name)
        expected = sorted(f"e{s}_a{a}" for s in cl.SEEDS for a in range(cl.ACQUISITIONS))
        row["images"] = len(names)
        if names != expected:
            row["problems"].append(f"names differ from the 128 expected: {sorted(set(names) ^ set(expected))[:6]}")
        for kind in label_folders:
            have = sorted(p.stem for p in (folder / "labels" / kind).glob("*.png"))
            if have != names:
                row["problems"].append(f"labels/{kind}: stems differ from the pictures: {sorted(set(have) ^ set(names))[:6]}")

        # the split as simset.load makes it
        n_val = max(1, len(names) // 10)
        train, val = names[:-n_val], names[-n_val:]
        eyes_train, eyes_val = {cl.seed_of(i) for i in train}, {cl.seed_of(i) for i in val}
        row["split"] = dict(train=len(train), val=len(val), val_first=val[0], val_last=val[-1], eyes_train=len(eyes_train), eyes_val=sorted(eyes_val),
                            eyes_on_both_sides=sorted(eyes_train & eyes_val))
        if eyes_train & eyes_val:
            row["problems"].append(f"eyes on both sides of the split: {sorted(eyes_train & eyes_val)}")

        headers, modes = Counter(), Counter()
        grey_levels, label_values = [], defaultdict(Counter)
        empty = Counter()
        image_hashes[name], label_hashes[name] = {}, {k: {} for k in label_folders}
        for sample in names:
            path = folder / "images" / f"{sample}.png"
            headers[("image",) + png_header(path)] += 1
            with Image.open(path) as im:
                modes[("image", im.mode, im.size)] += 1
                array = np.asarray(im)
            grey_levels.append(len(np.unique(array)))
            image_hashes[name][sample] = pixel_hash(array)
            for kind in label_folders:
                path = folder / "labels" / kind / f"{sample}.png"
                headers[(f"labels/{kind}",) + png_header(path)] += 1
                with Image.open(path) as im:
                    modes[(f"labels/{kind}", im.mode, im.size)] += 1
                    lab = np.asarray(im)
                for value, count in zip(*np.unique(lab, return_counts=True)):
                    label_values[kind][int(value)] += int(count)
                if not (lab > 127).any():
                    empty[kind] += 1
                label_hashes[name][kind][sample] = pixel_hash(lab > 127)
        row["png_headers"] = {" ".join(map(str, k)): v for k, v in sorted(headers.items(), key=str)}
        row["pillow_modes"] = {" ".join(map(str, k)): v for k, v in sorted(modes.items(), key=str)}
        for key in headers:
            if key[1:] != (cl.PIXELS, cl.PIXELS, 8, 0, 0):
                row["problems"].append(f"{key[0]}: PNG header (width, height, bit depth, colour type, interlace) {key[1:]}, expected (304, 304, 8, 0, 0)")
        row["grey_levels_per_picture"] = dict(min=int(min(grey_levels)), median=float(np.median(grey_levels)), max=int(max(grey_levels)))
        row["label_values"] = {k: dict(v) for k, v in label_values.items()}
        for kind, values in label_values.items():
            if set(values) - {0, 255}:
                row["problems"].append(f"labels/{kind}: values other than 0 and 255: {sorted(set(values) - {0, 255})[:8]}")
        row["empty_labels"] = dict(empty)
        row["distinct_pictures"] = len(set(image_hashes[name].values()))
        row["distinct_labels"] = {k: len(set(v.values())) for k, v in label_hashes[name].items()}

        meta = json.loads((folder / "meta.json").read_text())
        missing = [k for k in REQUIRED_META if k not in meta]
        row["meta"] = {k: meta.get(k) for k in ("layout", "name", "pixel_size_um", "device", "slab")}
        row["meta"]["labels_described"] = sorted(meta.get("labels", {}))
        if missing:
            row["problems"].append(f"meta.json lacks {missing}")
        if meta.get("name") != name:
            row["problems"].append(f"meta name {meta.get('name')!r} is not the folder's")
        if meta.get("slab") != slab:
            row["problems"].append(f"meta slab {meta.get('slab')!r}, folder says {slab}")
        if abs(float(meta.get("pixel_size_um", 0)) - cl.UM) > 1e-6:
            row["problems"].append(f"pixel size {meta.get('pixel_size_um')}, expected {cl.UM}")
        if sorted(meta.get("labels", {})) != label_folders:
            row["problems"].append("meta 'labels' does not describe exactly the label folders")
        result["sets"][name] = row
        print(f"{name}: {row['images']} pictures, {row['files']} files, {row['bytes'] / 1e6:.1f} MB, split {len(train)}/{len(val)} "
              f"(validation eyes {sorted(eyes_val)}), distinct pictures {row['distinct_pictures']}, distinct labels {row['distinct_labels']}, "
              f"empty {dict(empty)}, grey levels {row['grey_levels_per_picture']}, problems: {row['problems'] or 'none'}", flush=True)

    # across sets
    across: dict = {}
    names = list(result["sets"])
    same_pictures = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            shared = sum(image_hashes[a][s] == image_hashes[b].get(s) for s in image_hashes[a])
            if shared:
                same_pictures.append((a, b, shared))
    across["pairs_of_sets_with_identical_pictures_of_the_same_name"] = same_pictures
    # the same picture under two names anywhere
    seen: dict[str, list[str]] = defaultdict(list)
    for a in names:
        for sample, h in image_hashes[a].items():
            seen[h].append(f"{a}/{sample}")
    across["pictures_stored_under_several_names"] = [v for v in seen.values() if len(v) > 1][:20]

    def equal_labels(a: str, b: str, kind: str) -> int:
        return sum(label_hashes[a][kind][s] == label_hashes[b][kind].get(s) for s in label_hashes[a][kind])

    rows = []
    for instrument in cl.INSTRUMENTS:
        for kind, slab in (("large", "svc"), ("thin", "dvc")):
            present = [n for n in names if cl.parts(n)[1] == instrument and cl.parts(n)[2] == slab]
            for i, a in enumerate(present):
                for b in present[i + 1:]:
                    rows.append(dict(a=a, b=b, label=kind, identical=equal_labels(a, b, kind)))
    for network in cl.NETWORKS:
        for kind, slab in (("large", "svc"), ("thin", "dvc"), ("all", "svc"), ("thick", "svc"), ("thin", "svc")):
            a, b = f"{network}_physics_{slab}", f"{network}_export_{slab}"
            if a in names and b in names:
                rows.append(dict(a=a, b=b, label=kind, identical=equal_labels(a, b, kind)))
    across["identical_labels_of_the_same_name"] = rows
    result["across"] = across
    result["total_bytes"] = sum(r["bytes"] for r in result["sets"].values())
    result["total_files"] = sum(r["files"] for r in result["sets"].values())
    cl.write_json(cl.OUT / "format.json", result)
    print(f"\nall sets: {result['total_files']} files, {result['total_bytes'] / 1e6:.1f} MB")
    print("pairs of sets with identical pictures of the same name:", same_pictures or "none")
    print("pictures stored under several names:", across["pictures_stored_under_several_names"] or "none")
    print("identical labels of the same name (of 128):")
    for r in rows:
        print(f"  {r['label']:6s} {r['a']:26s} {r['b']:26s} {r['identical']}")
    bad = {n: r["problems"] for n, r in result["sets"].items() if r["problems"]}
    print("\nsets with problems:", json.dumps(bad, indent=1) if bad else "none")


if __name__ == "__main__":
    main()
