"""Time, memory and disk of the pilot, from the records of the stages (work/records) and the folders.

    /opt/vev/bin/python -I -B 08_summary.py

Prints a table per stage and writes work/summary.json. Wall time is the time of this machine while other
jobs ran (the load is recorded with every run); CPU seconds are the measure to compare.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402


def folder_mb(path: Path) -> float:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file()) / 1e6 if path.exists() else 0.0


def main() -> None:
    out: dict = {}
    eyes = [json.loads(p.read_text()) for p in sorted(c.RECORDS.glob("eye*.json"))]
    out["eyes"] = dict(n=len(eyes), wall_s=round(sum(e["seconds_growth"] + e["seconds_geometry"] for e in eyes)), cpu_s=round(sum(e["cpu_s"] for e in eyes)),
                       peak_mb=max(e["peak_mb"] for e in eyes), load=[round(float(np.min([e["load"][0] for e in eyes])), 1), round(float(np.max([e["load"][0] for e in eyes])), 1)])
    out["networks"] = {}
    for network in c.NETWORK_NAMES:
        recs = [json.loads(p.read_text()) for p in sorted(c.RECORDS.glob(f"net_{network}_*.json"))]
        if recs:
            out["networks"][network] = dict(n=len(recs), wall_s=round(sum(r["wall_s"] for r in recs)), cpu_s=round(sum(r["cpu_s"] for r in recs)), peak_mb=max(r["peak_mb"] for r in recs),
                                            megabytes=round(sum(r["megabytes"] for r in recs)), segments_median=int(np.median([r["segments"] for r in recs])))
    out["renders"] = {}
    for network, instrument in c.COMBINATIONS:
        recs = [json.loads(p.read_text()) for p in sorted(c.RECORDS.glob(f"render_{instrument}_{network}_*.json"))]
        if not recs:
            continue
        seconds = [r["seconds"] for r in recs]
        wall = sum(s["all"] for s in seconds)
        if instrument == "export":  # the scene is made once per eye; its time is recorded with each acquisition of the eye
            wall += sum(s["scene_once_per_eye"] for s in seconds) / c.ACQUISITIONS
        entry = dict(n=len(recs), wall_s=round(wall), cpu_s_acquisitions=round(sum(r["cpu_s"] for r in recs)), peak_mb=max(r["peak_mb"] for r in recs),
                     render_s_median=float(np.median([s["render"] for s in seconds])), labels_s_median=float(np.median([s["labels"] for s in seconds])),
                     load=[round(float(np.min([r["load_start"] for r in recs])), 1), round(float(np.max([r["load_start"] for r in recs])), 1)])
        if instrument == "physics":
            first = [r["seconds"]["render"] for r in recs if r["acquisition"] == 0]
            later = [r["seconds"]["render"] for r in recs if r["acquisition"] > 0]
            entry.update(render_s_first_of_eye_median=float(np.median(first)), render_s_later_median=float(np.median(later)),
                         clean_scans=int(sum(r["clean"] for r in recs)), removal_none=int(sum(r["preset"]["removal"] == "none" for r in recs)),
                         with_motion_events=int(sum(any(e for e in r["events"]) for r in recs)))
        else:
            entry.update(defocus=int(sum(r["strengths"]["defocus_um"] > 0 for r in recs)), tilt=int(sum(r["strengths"]["tilt"] > 0 for r in recs)),
                         floaters=int(sum(r["strengths"]["floaters"] > 0 for r in recs)), blinks=int(sum(r["strengths"]["blinks"] > 0 for r in recs)),
                         with_breaks=int(sum(any(e["breaks"] for e in r["events"]) for r in recs)), with_lines=int(sum(any(e["lines"] for e in r["events"]) for r in recs)))
        out["renders"][f"{network}_{instrument}"] = entry
    sets = {p.name: round(folder_mb(p), 1) for p in sorted(c.SETS.iterdir()) if p.is_dir()}
    out["disk_mb"] = dict(sets=sets, sets_total=round(sum(sets.values()), 1), eyes=round(folder_mb(c.EYES)), networks=round(folder_mb(c.NETWORKS)), records=round(folder_mb(c.RECORDS), 1),
                          logs=round(folder_mb(c.LOGS), 1), physics_responses=round(folder_mb(c.WORK / "physics_responses"), 1), sheets=round(folder_mb(c.SHEETS), 1),
                          code=round(folder_mb(c.CODE), 1), pilot_total=round(folder_mb(c.PILOT)))
    c.write_json(c.WORK / "summary.json", out)
    print("eyes:", out["eyes"])
    for name, entry in out["networks"].items():
        print("network", name, entry)
    for name, entry in out["renders"].items():
        print("render", name, entry)
    print("disk MB:", {k: v for k, v in out["disk_mb"].items() if k != "sets"})
    print("sets MB:", out["disk_mb"]["sets"])
    totals = dict(
        wall_h=round((out["eyes"]["wall_s"] + sum(e["wall_s"] for e in out["networks"].values()) + sum(e["wall_s"] for e in out["renders"].values())) / 3600.0, 2),
        cpu_h=round((out["eyes"]["cpu_s"] + sum(e["cpu_s"] for e in out["networks"].values()) + sum(e["cpu_s_acquisitions"] for e in out["renders"].values())) / 3600.0, 2),
    )
    print("sum of the recorded stages (without interpreter starts, response tables, checks and sheets):", totals)


if __name__ == "__main__":
    main()
