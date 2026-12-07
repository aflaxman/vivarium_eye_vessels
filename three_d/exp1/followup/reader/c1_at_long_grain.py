"""C1 where the grain is long: drawn scans of the random and the held family made again
with G set to an end value (the table changed in memory, every other number as drawn), to
see how much room the bound 0.95 has when the other numbers are not at their ends.
The reader's own C1 (reader_checks.c1) beside the maker's. Eyes 6001 to 6006 only.

    c1_at_long_grain.py OUT_JSON EYE:Q:FAMILY:G[:NAME=VALUE...][;...]
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
sys.path.insert(0, str(EXP / "volumes"))
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import reader_checks as mine  # noqa: E402
import volumes  # noqa: E402

NETWORKS = EXP.parents[1] / "octa" / "round3" / "combined" / "networks"
rows, kept = [], None
for item in sys.argv[2].split(";"):
    number, q, family, grain, *more = item.split(":")
    number, q, grain = int(number), int(q), float(grain)
    others = {}
    for pair in more:
        name, value = pair.split("=")
        others[name] = None if value == "none" else float(value)
    assert number in (6001, 6002, 6003, 6004, 6005, 6006, 7001, 7006)
    if kept is None or kept.field != number:
        kept = None
        prefix = (
            EXP / "harness" / "cache_few" / "tubes" / f"field{number}"
            if number > 7000
            else NETWORKS / f"eye{number}_3mm_fovea"
        )
        kept = volumes.open_eye(prefix, number)
    changed = copy.deepcopy(volumes.numbers())
    changed["families"][family].update(G_um=grain)
    if "D_um" in others:
        changed["families"][family].update(no_fade=others["D_um"] is None)
    changed["families"][family].update({k: v for k, v in others.items() if v is not None})
    at = volumes.Eye(kept.field, kept.prefix, kept.scene, changed, kept.kept)
    made = volumes.scan(at, family, q, with_chain=False)
    own = mine.c1(made.flow, made.tail, made.tail_free, made.tail_label)
    theirs = checks.c1(made.tail, made.tail_free, made.flow)
    physics = made.physics
    rows.append(
        {
            "script": "followup/reader/c1_at_long_grain.py",
            "eye": number,
            "q": q,
            "family": family,
            "instrument_seed": physics["instrument_seed"],
            "generator_seed": physics["generator_seed"],
            "G_um_set": grain,
            "G_um_drawn": physics["drawn"]["G_um"],
            "other_numbers_set": others,
            "numbers": {k: physics.get(k) for k in ("W_um", "m", "c_um", "D_um", "f", "composition")},
            "C1_reader": own["largest"],
            "C1_maker": theirs["largest_correlation_of_grain"],
            "pairs_read": own["pairs_read"],
            "by_pair_sample_voxels_correlation": [
                [s, n, None if r is None else round(r, 4)] for s, n, r in own["by_pair"]
            ],
            "passes": own["passes"],
            "C1_in_the_wording_of_version_2": own["largest_in_the_wording_of_version_2"],
        }
    )
    print(number, q, family, "G", grain, "(drawn %.1f)" % physics["drawn"]["G_um"],
          "C1 %.4f (maker %.4f)" % (own["largest"], theirs["largest_correlation_of_grain"]),
          "passes" if own["passes"] else "FAILS", others,
          {k: (round(v, 2) if isinstance(v, float) else v) for k, v in rows[-1]["numbers"].items()}, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(rows, indent=1))
