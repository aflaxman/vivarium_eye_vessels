"""Make the runs directory of every case anew and keep its texts (bundles/). A case that
has a bundle with the digest of the records is left; the others are made."""

from __future__ import annotations

import json
import sys
import time

import tools

sys.dont_write_bytecode = True
MADE = tools.HERE / "bundles_made.json"


def main() -> int:
    started = time.time()
    made: dict[str, str] = json.loads(MADE.read_text()) if MADE.exists() else {}
    held = tools.digests_of_the_cases()
    for case in tools.cases():
        name = f"{case}.json.xz"
        kept = (tools.BUNDLES / name).exists() or (tools.BUNDLES_OF_ROUND_2 / name).exists()
        if made.get(case) == held.get(case) and kept:
            continue
        if time.time() - started > 240:
            print("time: run again for the rest")
            break
        made[case] = tools.make_bundle(case)
        MADE.write_text(json.dumps(made, indent=1) + "\n")
    wrong = [case for case in tools.cases() if made.get(case) != held.get(case)]
    print(f"{len(made)} bundles; not the digest of the records: {wrong}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
