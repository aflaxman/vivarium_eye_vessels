"""Are the repeated renders identical to the first ones?"""
import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
first = json.loads((WORK / "first_run_checksums.json").read_text())
for name, sums in first.items():
    folder = WORK / "renders" / name
    same = {p: hashlib.md5((folder / p).read_bytes()).hexdigest() == s for p, s in sums.items()}
    print(name, "identical" if all(same.values()) else f"DIFFERENT: {[p for p, ok in same.items() if not ok]}", f"({len(same)} pictures)")
