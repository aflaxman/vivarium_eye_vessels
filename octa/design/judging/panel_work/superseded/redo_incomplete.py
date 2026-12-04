"""Renders made before the script saved the slab ahead of the export step are marked for a
second run; the checksums of their pictures are kept so that the second run can be compared
(same network, preset, seed and centre must give the same pictures)."""
import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
record = {}
for folder in sorted((WORK / "renders").iterdir()):
    if not (folder / "render.json").exists():
        continue
    if not list(folder.glob("*_decorrelation.npy")):
        record[folder.name] = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*.png"))}
        (folder / "render.json").rename(folder / "render_first_run.json")
        print("to repeat:", folder.name)
(WORK / "first_run_checksums.json").write_text(json.dumps(record, indent=1))
