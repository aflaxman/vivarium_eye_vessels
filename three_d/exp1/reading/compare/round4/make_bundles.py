"""Make the runs directory of every case anew, hold its texts against the texts kept for
the case, and write what was found (bundles_made.json). Run again while it says so."""

from __future__ import annotations

import json
import sys
import time

import tools

sys.dont_write_bytecode = True
MADE = tools.HERE / "bundles_made.json"


def main() -> int:
    started = time.time()
    made: dict[str, dict[str, str]] = json.loads(MADE.read_text()) if MADE.exists() else {}
    held = tools.digests_of_the_cases()
    for case in tools.cases():
        if case in made and made[case]["digest"] == held.get(case):
            continue
        if time.time() - started > 240:
            print("time: run again for the rest")
            break
        digest, texts = tools.make_bundle(case)
        made[case] = {"digest": digest, "texts": texts}
        MADE.write_text(json.dumps(made, indent=1) + "\n")
    wrong = [
        case for case in tools.cases() if made.get(case, {}).get("digest") != held.get(case)
    ]
    anew = [case for case, of_case in made.items() if of_case["texts"] == "kept anew"]
    print(f"{len(made)} of {len(tools.cases())} made; not the digest of the records: {wrong}")
    print(f"texts that are not those an earlier round kept: {anew}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
