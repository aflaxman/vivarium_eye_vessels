"""The rule test by itself: fields of one eye by a candidate's builder (three; two with --no-odd), each built in
a process of its own, compared piece for piece where they overlap.

    ./py.sh rules.py --builder "CMD with {seed} {cx} {cy} {side} {prefix}" --seed 6001 [--no-odd] [--keep] [--out FILE.json]

Example (the bed generator of this study, or a builder's copy of it):

    ./py.sh rules.py --builder "./py.sh build_field.py ../bed_proto_snapshot {seed} {cx} {cy} {side} {prefix}" --seed 6001

Exit status 0 when no piece, lumen or label differs in a field proper, 1 otherwise. See mh_rules.py for what
is compared and what the test cannot say.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mh_paths as P  # noqa: E402
import mh_rules as MR  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--builder", required=True)
    parser.add_argument("--seed", type=int, default=6001)
    parser.add_argument("--no-odd", action="store_true")
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--work", default=str(P.HARNESS / "out" / "rules_work"))
    parser.add_argument("--out")
    args = parser.parse_args()
    start = time.time()
    result = MR.two_fields(args.builder, args.seed, Path(args.work), odd=not args.no_odd, keep=args.keep)
    result["seconds"] = round(time.time() - start, 1)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
    for name, value in result["rows"].items():
        print(f"{name}: {value}")
    print("same tissue in the field proper:", result["same_tissue_in_the_field_proper"], f"({result['seconds']} s)")
    sys.exit(0 if result["same_tissue_in_the_field_proper"] else 1)


if __name__ == "__main__":
    main()
