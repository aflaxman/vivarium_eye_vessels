"""Short table of verify/work/two_fields.json."""
import json
from pathlib import Path
r = json.loads((Path(__file__).resolve().parent.parent / "work" / "two_fields.json").read_text())
for design, e in r.items():
    print(f"=== {design}: units listed in the 3 mm / 6 mm description {e['units_listed']}; {e['seconds']} s")
    for rule in ("asdelivered", "T0", "T6@20", "T6+T3@20"):
        cells = []
        for half in ("half_1.3", "half_1.5", "half_1.7"):
            c = e[rule][half]
            cells.append(f"{half[5:]} mm: drawn {c['small_in_large']['drawn']['pieces']}: {c['small_in_large']['drawn']['not_there']}/{c['large_in_small']['drawn']['not_there']} missing, {c['small_in_large']['drawn']['different']}/{c['large_in_small']['drawn']['different']} different (bed {c['small_in_large']['drawn']['different_bed']}, role {c['small_in_large']['drawn']['different_role']}); other {c['small_in_large']['other']['pieces']}: {c['small_in_large']['other']['not_there']}/{c['large_in_small']['other']['not_there']} missing, {c['small_in_large']['other']['different']}/{c['large_in_small']['other']['different']} different")
        print(f"  {rule:12s} " + " | ".join(cells) + f" | t3 {e[rule]['t3']}")
    print("  T3 decisions at the cut of 20 um:", json.dumps(e["t3_decisions_cut20"])[:1200])
