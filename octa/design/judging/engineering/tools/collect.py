"""Collect the numbers of the trial from the logs into engineering_numbers.json."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FIELDS = ["3011_fovea3", "4242_fovea3", "3011_disc4p5", "4242_disc4p5", "3011_off3", "3011_fovea6", "3011_fovea12"]
SIDES = {"3011_fovea3": 3, "4242_fovea3": 3, "3011_disc4p5": 4.5, "4242_disc4p5": 4.5, "3011_off3": 3, "3011_fovea6": 6, "3011_fovea12": 12}


def load(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


out: dict = {"eyes": load(HERE / "eyes" / "eyes.json"), "static": {d: v["total"] for d, v in load(HERE / "static.json").items()}}
for design in ("mesh", "units", "growth"):
    logs = HERE / design / "logs"
    d: dict = {"runs": {}, "checks": {}}
    for name in FIELDS:
        r = load(logs / f"{name}.run.json")
        if r:
            built = (SIDES[name] + 2 * r["built_beyond_field_mm"]) ** 2
            d["runs"][name] = dict(segments=r["segments"], nodes=r["nodes"], cpu_build_s=r["cpu_s"]["build"], wall_build_s=r["wall_s"]["build"], peak_mb=r["peak_mb"],
                                   rss_before_build_mb=r["rss_after_eye_mb"], load_at_start=round(r["load_average_start"][0], 1), built_mm2=round(built, 1),
                                   cpu_s_per_built_mm2=round(r["cpu_s"]["build"] / built, 3), cpu_s_per_field_mm2=round(r["cpu_s"]["build"] / SIDES[name] ** 2, 3), own_timing=r["own_timing"])
        c = load(logs / f"{name}.check.json")
        if c:
            d["checks"][name] = c
    d["twice"] = load(logs / "twice.same.json")
    d["fields_3_in_6"] = load(logs / "fields_3_in_6.fields.json")
    d["cpu_paths"] = {v: dict(same=load(logs / f"cpu_{v}.same.json"), fields=(load(logs / f"cpu_{v}.fields.json") or {}).get("field_proper")) for v in ("avx2", "sse")}
    d["untouched"] = load(logs / "untouched.json")
    d["extra"] = {n: load(logs / f"{n}.extra.json") for n in ("3011_fovea3", "4242_fovea3", "3011_fovea6", "3011_disc4p5", "3011_fovea3_twigs")}
    d["variants"] = {v: dict(run=load(logs / f"3011_fovea3_{v}.variant.json"), reach=load(logs / f"3011_fovea3_{v}.reach.json"), check=load(logs / f"3011_fovea3_{v}.check.json")) for v in ("faz", "dropout", "deep", "veins", "twigs")}
    d["edge"] = {n: dict(run=load(logs / f"{n}.run.json"), check=load(logs / f"{n}.check.json")) for n in ("edge_disc1", "edge_fovea0p6", "edge_temporal9", "edge_far13", "edge_tiny0p3")}
    out[design] = d
out["stagnant"] = load(HERE / "stagnant.json")
(HERE / "engineering_numbers.json").write_text(json.dumps(out, indent=1) + "\n")
print("written", (HERE / "engineering_numbers.json").stat().st_size)
for design in ("mesh", "units", "growth"):
    print(design)
    for name, r in out[design]["runs"].items():
        print("  ", name, r["segments"], r["cpu_build_s"], r["wall_build_s"], r["peak_mb"], r["cpu_s_per_built_mm2"], r["cpu_s_per_field_mm2"], r["load_at_start"])
