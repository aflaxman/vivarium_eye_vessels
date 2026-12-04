"""The fit and check parts of every set of real layouts, written BEFORE any fit (out/splits.json).

    run.sh splits.py            writes out/splits.json (refuses to overwrite: the parts are fixed once)

Rules, set without looking at any picture:
  giarratano   the task's: regions 1 to 21 fit, 22 to 30 check (31 to 55 are a test part and are never opened)
  rose1        training folder only; scan numbers sorted; every third (03, 06, ..., 30) is for checking
  octagon      by subject, so that both eyes of a person lie on one side: subject 3 of every age group is for
               checking (12 eyes), subjects 1 and 2 for fitting (24 eyes)
  aroma        scans graded Good, numbered as continuity/real/code/run_measure.py numbers them (good000 ...:
               folder names are subject codes and stay out of every output); sorted by the eye code of
               pictures._aroma_eye (all codes are single), every third in that order is for checking
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import pictures as pc  # noqa: E402

rd = pc.rd
PATH = HERE / "out" / "splits.json"


def parts() -> dict:
    return json.loads(PATH.read_text())["parts"]


def aroma_items() -> list[dict]:
    """The AROMA 3 mm scans graded Good with their numbered keys (good000 ...)."""
    items = rd.scans("plex_3mm", quality=("Good",))
    for n, item in enumerate(items):
        item["eye_code"] = pc._aroma_eye(item["key"].split("_", 1)[1])
        item["key"] = f"good{n:03d}"
    return items


def main() -> None:
    if PATH.exists():
        raise SystemExit(f"{PATH} exists: the parts are fixed once and are not written again")
    out: dict = {}
    numbers = pc.development_regions()
    out["giarratano"] = {"fit": [n for n in numbers if int(n) <= 21], "check": [n for n in numbers if int(n) >= 22]}
    rose = sorted(item["key"] for item in pc.rose1_training())
    out["rose1"] = {"fit": [k for i, k in enumerate(rose) if i % 3 != 2], "check": [k for i, k in enumerate(rose) if i % 3 == 2]}
    octagon = [item["key"] for item in rd.scans("triton_3mm")]
    out["octagon"] = {"fit": [k for k in octagon if k.split("_")[1] != "3"], "check": [k for k in octagon if k.split("_")[1] == "3"]}
    aroma = sorted(aroma_items(), key=lambda item: item["eye_code"])
    assert len({item["eye_code"] for item in aroma}) == len(aroma)
    out["aroma"] = {"fit": sorted(item["key"] for i, item in enumerate(aroma) if i % 3 != 2), "check": sorted(item["key"] for i, item in enumerate(aroma) if i % 3 == 2)}
    for name, part in out.items():
        assert not set(part["fit"]) & set(part["check"])
    assert len(out["rose1"]["fit"]) == 20 and len(out["rose1"]["check"]) == 10 and all(k.startswith("train_") for k in rose)
    PATH.write_text(json.dumps({"written": "before any fit; see code/splits.py for the rules", "parts": out, "counts": {k: {p: len(v) for p, v in part.items()} for k, part in out.items()}}, indent=1) + "\n")
    print(json.dumps({k: {p: len(v) for p, v in part.items()} for k, part in out.items()}))


if __name__ == "__main__":
    main()
