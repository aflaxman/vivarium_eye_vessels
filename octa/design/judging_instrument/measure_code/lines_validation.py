"""How well the line detector of measures.py finds lines that were planted.

    python -I lines_validation.py OUT.json

1  False alarms: renderings made without eye motion (tag nomotion), superficial slab.
2  Lines planted by me on those renderings: bright lines (a B-scan whose values rise towards the
   plateau by a share d, with a texture, as bulk motion does) and breaks (all lines from one on
   displaced along the fast axis by k pixels): share found, by strength.
3  Events that the prototypes planted themselves in their nominal renderings (records.jsonl):
   share found, by kind and strength, and detections where nothing was planted.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import measures as ms
import realdata as rd

WORK = HERE.parent / "work"
SHARES = (0.03, 0.05, 0.1, 0.2, 0.4)
SHIFTS = (1, 2, 3)


def plant_bright(img: np.ndarray, rows: list[int], d: float, v: float, rng: np.random.Generator) -> np.ndarray:
    out = img.astype(float).copy()
    for row in rows:
        texture = rng.gamma(1 / 0.35**2, 0.35**2, img.shape[1])
        out[row] = out[row] + np.clip(d * texture, 0, 1) * np.maximum(v - out[row], 0.0)
    return np.round(np.clip(out, 0, 255))


def plant_break(img: np.ndarray, row: int, shift_px: int) -> np.ndarray:
    out = img.copy()
    out[row:] = np.roll(img[row:], shift_px, axis=1)
    return out


def detect(img: np.ndarray, device: str, v: float) -> dict:
    valid = rd.valid_mask(device, img.shape)
    return {"rows": ms.line_events(img, valid, v, 0), "cols": ms.line_events(img, valid, v, 1)}


def plateau(img: np.ndarray, device: str) -> float:
    wide = ms.wide_vessels(img, rd.UM[device], rd.valid_mask(device, img.shape))
    return wide["V"] if wide is not None else float(np.percentile(img, 99.5))


def planted_by_me(proto: str) -> dict:
    out = {}
    root = WORK / "renders" / "nomotion" / proto
    if not root.exists():
        return out
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        device = folder.name
        rng = np.random.default_rng(7)
        false_rows, false_cols, pictures = 0, 0, 0
        found = {str(d): [0, 0] for d in SHARES}
        found_break = {str(k): [0, 0] for k in SHIFTS}
        for file in sorted(folder.glob("*__superficial.png")):
            img = rd.read_grey(file)
            v = plateau(img, device)
            base = detect(img, device, v)
            false_rows += base["rows"]["events"]
            false_cols += base["cols"]["events"]
            pictures += 1
            n = img.shape[0]
            for d in SHARES:
                rows = sorted(rng.choice(np.arange(10, n - 10, 12), size=4, replace=False).tolist())
                e = ms.line_events(plant_bright(img, rows, d, v, rng), rd.valid_mask(device, img.shape), v, 0)
                found[str(d)][0] += sum(r in e["bright_lines"] for r in rows)
                found[str(d)][1] += len(rows)
            for k in SHIFTS:
                for row in rng.choice(np.arange(20, n - 20), size=3, replace=False).tolist():
                    e = ms.line_events(plant_break(img, int(row), k), rd.valid_mask(device, img.shape), v, 0)
                    found_break[str(k)][0] += int((row - 1) in e["break_lines"])
                    found_break[str(k)][1] += 1
        out[device] = {
            "pictures_without_motion": pictures,
            "false_alarms_per_picture_rows": false_rows / max(pictures, 1),
            "false_alarms_per_picture_cols": false_cols / max(pictures, 1),
            "bright_lines_found_by_share": {d: (a / b if b else None) for d, (a, b) in found.items()},
            "breaks_found_by_shift_px": {k: (a / b if b else None) for k, (a, b) in found_break.items()},
        }
    return out


def planted_by_prototype(proto: str) -> dict:
    out = {}
    path = WORK / "renders" / "nominal" / proto / "records.jsonl"
    if not path.exists():
        return out
    records = [json.loads(line) for line in path.read_text().splitlines()]
    for device in sorted({r["preset"] for r in records}):
        tally: dict = {}
        unexplained, pictures = 0, 0
        for r in records:
            if r["preset"] != device or r["variant"] != "asis":
                continue
            file = WORK / "renders" / "nominal" / proto / device / f"{r['net']}__asis__s{r['seed']}__superficial.png"
            if not file.exists():
                continue
            img = rd.read_grey(file)
            v = plateau(img, device)
            found = detect(img, device, v)
            pictures += 1
            explained = {"rows": set(), "cols": set()}
            for event in r["events"]:
                if "line" not in event:
                    continue
                axis = "rows" if event["fast_axis"] == "x" else "cols"
                e = found[axis]
                hits = set(e["bright_lines"]) | set(e["dark_lines"]) | set(e["break_lines"]) | {b + 1 for b in e["break_lines"]}
                line = event["line"]
                span = range(line - 1, line + event.get("width", 1) + 1)
                marks = set(span)
                if event["kind"] == "motion" and "hold" in event:  # physics: the offset ends `hold` lines later
                    marks |= {line + event["hold"] - 1, line + event["hold"], line + event["hold"] + 1}
                if event["kind"] == "motion":
                    share = event.get("share", 0.0)
                    kind = "line, share below 0.1" if share < 0.1 else "line, share 0.1 to 0.3" if share < 0.3 else "line, share 0.3 and more"
                elif event["kind"] == "break":
                    step = max(abs(event.get("dx_fine", 0)), abs(event.get("dy_fine", 0))) / 4.0
                    kind = "break, under 1 pixel" if step < 1.0 else "break, 1 pixel and more"
                else:
                    kind = event["kind"]
                hit = bool(hits & set(span))
                tally.setdefault(kind, [0, 0])
                tally[kind][0] += int(hit)
                tally[kind][1] += 1
                explained[axis] |= marks
            for axis in ("rows", "cols"):
                e = found[axis]
                for line in list(e["bright_lines"]) + list(e["dark_lines"]) + list(e["break_lines"]):
                    if line not in explained[axis] and (line + 1) not in explained[axis]:
                        unexplained += 1
        out[device] = {
            "pictures": pictures,
            "planted_events_per_picture": sum(b for _, b in tally.values()) / max(pictures, 1),
            "found_by_kind": {k: {"found": a, "planted": b, "share": a / b} for k, (a, b) in sorted(tally.items())},
            "detected_lines_without_a_planted_event_per_picture": unexplained / max(pictures, 1),
        }
    return out


if __name__ == "__main__":
    result = {"planted_by_me": {p: planted_by_me(p) for p in ("physics", "export")}, "planted_by_the_prototypes": {p: planted_by_prototype(p) for p in ("physics", "export")}}
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")
    for proto, by_device in result["planted_by_me"].items():
        for device, r in by_device.items():
            print(proto, device, "false alarms/picture rows", round(r["false_alarms_per_picture_rows"], 2), "cols", round(r["false_alarms_per_picture_cols"], 2), "bright", r["bright_lines_found_by_share"], "breaks", r["breaks_found_by_shift_px"])
    for proto, by_device in result["planted_by_the_prototypes"].items():
        for device, r in by_device.items():
            print(proto, device, r["pictures"], "pictures;", {k: f"{v['found']}/{v['planted']}" for k, v in r["found_by_kind"].items()}, "unexplained/picture", round(r["detected_lines_without_a_planted_event_per_picture"], 2))
