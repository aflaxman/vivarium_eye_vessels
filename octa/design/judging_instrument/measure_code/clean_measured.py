"""Remove my own measurement files that match a pattern (before measuring again with changed code).

    python -I clean_measured.py PATTERN     e.g. "real__*" or "nominal__export"
"""
import sys
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / "work" / "measured"
for path in sorted(folder.glob(sys.argv[1] + ".jsonl")):
    path.unlink()
    print("removed", path.name)
