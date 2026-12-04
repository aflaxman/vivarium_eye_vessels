"""Every stored file of the sets is opened and decoded to its last pixel; the files of every rendered eye
are counted against its record.

    /opt/vev/bin/python -I -B integrity.py            -> work/logs/integrity.json; exit code = faults

A file that was cut while it was written does not decode (PNG carries checksums) or is missing. Checked
per file: PNG, 304 x 304, 8-bit grey; a label holds 0 and 255 only. Per rendered eye, design and form:
the pictures and labels of every acquisition of the record exist, and no file of an eye exists without a
record. Temporary files left behind are faults.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import common as c  # noqa: E402


def main() -> int:
    faults: list[str] = []
    files = 0
    sets = sorted(p for p in c.HOME.glob("r2_*") if p.is_dir())
    per_set = {}
    for folder in sets:
        stems: dict[str, set] = {}
        for path in sorted(folder.rglob("*")):
            if path.is_dir() or path.name == "meta.json":
                continue
            if path.suffix != ".png":
                faults.append(f"{path.relative_to(c.HOME)}: not a PNG file")
                continue
            files += 1
            try:
                with Image.open(path) as im:
                    im.load()
                    array = np.asarray(im)
                    mode = im.mode
            except Exception as exc:  # noqa: BLE001
                faults.append(f"{path.relative_to(c.HOME)}: does not decode ({exc})")
                continue
            if array.shape != (c.PIXELS, c.PIXELS) or mode != "L" or array.dtype != np.uint8:
                faults.append(f"{path.relative_to(c.HOME)}: {array.shape} {mode}")
            sub = str(path.parent.relative_to(folder))
            if sub.startswith("labels") and not np.isin(array, (0, 255)).all():
                faults.append(f"{path.relative_to(c.HOME)}: a label with other values than 0 and 255")
            stems.setdefault(sub, set()).add(path.stem)
        reference = stems.get("images", set())
        for sub, have in stems.items():
            if have != reference:
                faults.append(f"{folder.name}/{sub}: {len(have)} files, images {len(reference)}")
        per_set[folder.name] = len(reference)
    rendered = 0
    for record_path in sorted(c.RECORDS.glob("render_*.json")):
        record = json.loads(record_path.read_text())
        design, form, seed = record["design"], record["form"], record["seed"]
        rendered += 1
        if record["samples"] != [c.sample_id(seed, a) for a in c.acquisitions_of(seed)]:
            faults.append(f"{record_path.name}: samples {record['samples']}")
        for sample in record["samples"]:
            for slab, spec in c.SLABS.items():
                folder = c.set_dir(design, form, slab)
                for path in [folder / "images" / f"{sample}.png"] + [folder / "labels" / n / f"{sample}.png" for n in spec["labels"]]:
                    if not path.exists():
                        faults.append(f"{path.relative_to(c.HOME)}: missing, although {record_path.name} exists")
    recorded = {(json.loads(p.read_text())["design"], json.loads(p.read_text())["form"], json.loads(p.read_text())["seed"]) for p in c.RECORDS.glob("render_*.json")}
    for folder in sets:
        parts = folder.name.split("_")
        if len(parts) != 4:
            continue  # sets that share the pictures of another set (second rule)
        _, design, form, _slab = parts
        for path in (folder / "images").glob("*.png"):
            seed = int(path.stem[1:5])
            if (design, form, seed) not in recorded:
                faults.append(f"{path.relative_to(c.HOME)}: a picture without a render record")
    leftovers = [str(p.relative_to(c.HOME)) for p in c.HOME.rglob("*.tmp*")]
    faults += [f"{p}: temporary file left behind" for p in leftovers]
    out = dict(sets=len(sets), files_decoded=files, pictures_per_set=per_set, render_records=rendered, faults=faults)
    tmp = c.LOGS / "integrity.json.tmp"
    tmp.write_text(json.dumps(out, indent=1) + "\n")
    tmp.replace(c.LOGS / "integrity.json")
    c.say(f"integrity: {len(sets)} sets, {files} files decoded, {rendered} render records, pictures per set {sorted(set(per_set.values()))}, faults {len(faults)}", faults[:8])
    return len(faults)


if __name__ == "__main__":
    sys.exit(main())
