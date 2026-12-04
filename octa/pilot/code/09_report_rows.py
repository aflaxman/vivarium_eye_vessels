"""One row per set for the report of the pilot: what it is, its label fractions beside the real ones,
and what the harness's check said. Reads work/fractions.json (stage 6) and work/check/ (stage 7).

    /opt/vev/bin/python -I -B 09_report_rows.py        prints JSON and writes work/report_rows.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common as c  # noqa: E402

CAPILLARIES = {
    "mesh": "design mesh (prototype, default parameters)",
    "units": "design units (prototype, default parameters)",
    "growth": "design growth (prototype, default parameters)",
    "trees": "ablation a: trees only, no capillary (tree segments of the mesh network)",
    "meshnotwigs": "ablation b: design mesh on a node table without twigs thinner than 12 um",
}
INSTRUMENT = {"physics": "physics (thin volume), AngioVue 3 mm", "export": "export (picture plane), AngioVue 3 mm"}


def main() -> None:
    table = json.loads((c.WORK / "fractions.json").read_text())["sets"]
    rows = []
    for network, instrument in c.COMBINATIONS:
        for slab in c.SLABS:
            name = c.set_name(network, instrument, slab)
            entry = table.get(name)
            if not entry or not entry.get("complete"):
                rows.append(dict(name=name, path=str(c.SETS / name), problem="not complete"))
                continue
            f = entry["fractions"]
            if slab == "svc":
                fractions = (f"all {f['all']['mean']:.3f} (Giarratano 0.39); large {f['large']['mean']:.3f} (OCTA-500 0.068); "
                             f"thick or thin {f['thick_or_thin']['mean']:.3f} (ROSE-1 superficial 0.185); thick alone {f['thick']['mean']:.3f}, thin lines alone {f['thin']['mean']:.3f}")
            else:
                empty = int(round(f["empty_label"]["mean"] * entry["images"]))
                fractions = (f"thin grown by one pixel {f['deep_thin_grown']['mean']:.3f} (ROSE-1 deep 0.033); lines {f['deep_thin']['mean']:.4f} (0.0087)"
                             + (f"; label empty in {empty} of {entry['images']} images" if empty else ""))
            check_path = c.WORK / "check" / f"{name}.txt"
            check = " | ".join(line.strip() for line in check_path.read_text().splitlines() if line.strip()) if check_path.exists() else "not checked"
            rows.append(dict(name=name, path=str(c.SETS / name), capillaries=CAPILLARIES[network], instrument=INSTRUMENT[instrument],
                             slab="superficial (svc)" if slab == "svc" else "deep complex (dvc)", n_images=entry["images"],
                             n_eyes=len({q.stem.split("_")[0] for q in (c.SETS / name / "images").glob("*.png")}),
                             label_fractions=fractions, check_only=check))
    c.write_json(c.WORK / "report_rows.json", rows)
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
