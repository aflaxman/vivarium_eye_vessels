"""Put everything that was measured into measure.json (one file beside measure.md).

    python -I assemble.py

Reads work/tables/*.json, work/bench_*.json, work/analytic_bench.json, work/insitu.json,
work/lines_validation.json, work/network_stats.json, work/test_measures.json and
work/claims.json (the list of designers' claims that I could not reproduce, written by hand).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"


def read(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def slim_bench(bench: dict | None) -> dict | None:
    """The bench results without the long per-lumen rows of intermediate readings."""
    if bench is None:
        return None
    out = {}
    for test, value in bench.items():
        if test == "mo":
            entry = {}
            for name, part in value.items():
                if isinstance(part, dict) and "rows" in part:
                    entry[name] = {k: v for k, v in part.items() if k != "rows"}
                    entry[name]["by_lumen"] = [{"lumen_um": r["lumen_um"], "width_um": round(r["derivative_um"], 2), "widening_um": round(r["widening_derivative_um"], 2), "peak_over_plateau": round(r["peak_over_plateau"], 3)} for r in part["rows"]]
                else:
                    entry[name] = part
            out[test] = entry
        else:
            out[test] = value
    return out


def main() -> None:
    analytic = read(WORK / "analytic_bench.json")
    result = {
        "what": "Both OCTA instrument prototypes (thin volume: 'physics'; exported picture: 'export') measured against real exports with one measurement code written from definitions (measure_code/measures.py), on the stand-in networks and on the networks of the three capillary designs.",
        "units": "lengths um unless a key says otherwise; grey levels 0 to 255; V = plateau of wide vessels of a picture; rates per picture",
        "rendering": {
            "networks": "stand-ins as they are; the designs' networks bed-coded (render_lib.bed_coded): slabs are cut by bed label for both prototypes, because neither reads a design's layer file",
            "slabs_by_bed": {"physics": {"angiovue": "superficial beds 0, 1; deep beds 2, 3", "triton and plex": "superficial beds 0, 1, 2; deep bed 3"}, "export": {"all devices": "superficial beds 0, 1; deep beds 2, 3"}},
            "acquisition": "each prototype's nominal strengths and fitted presets; noise seeds 1, 2, 3 per network (more on the stand-ins for line rates)",
        },
        "tests_of_the_measurement_code": read(WORK / "test_measures.json"),
        "networks": read(WORK / "network_stats.json"),
        "tables": read(WORK / "tables" / "main.json"),
        "network_against_instrument": read(WORK / "tables" / "network_against_instrument.json"),
        "darkness": read(WORK / "tables" / "darkness.json"),
        "experiments": read(WORK / "tables" / "experiments.json"),
        "bench": {"physics": slim_bench(read(WORK / "bench_physics.json")), "export": slim_bench(read(WORK / "bench_export.json"))},
        "overlap_law_calculated_without_a_prototype": None if analytic is None else {"picture_fwhm_um": analytic["picture_fwhm_um"], "cases": analytic["cases"]},
        "in_the_rendered_eye": read(WORK / "insitu.json"),
        "line_detector": read(WORK / "lines_validation.json"),
        "claims_not_reproduced": read(WORK / "claims.json"),
    }
    (ROOT / "measure.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    print("measure.json written,", round((ROOT / "measure.json").stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
