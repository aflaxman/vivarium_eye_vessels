"""Put the parts and the lists together as by_texts.json.

Usage: python -I -B build.py WRITTEN_UTC OUT.json

WRITTEN_UTC is the clock as the calling command read it (date -u). Every source of every entry and of
the two lists that carry sources is held against its file first; with a fault nothing is written.
"""

import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_part  # noqa: E402
import lists  # noqa: E402
import runs  # noqa: E402

MOST_EXACT = 2**53 - 1


def main() -> None:
    written, out = sys.argv[1], Path(sys.argv[2])
    cache: dict[str, list[str]] = {}
    entries: list[dict[str, object]] = []
    faults: list[str] = []
    for part in sorted(Path(HERE, "parts").glob("part_*.json")):
        _, _, found = check_part.check(part, cache)
        faults += found
        entries += json.loads(part.read_text(encoding="utf-8"))
    for name, rows in (("heard", lists.HEARD_OF_NOT_FOUND), ("not seeds", lists.NOT_SEEDS)):
        for row in rows:
            for source in row["sources"]:
                lines = check_part.lines_of(source["path"], cache)
                line = lines[source["line"] - 1] if 1 <= source["line"] <= len(lines) else ""
                if check_part.squeeze(source["words"]) not in check_part.squeeze(line):
                    near = [
                        n + 1
                        for n in range(max(0, source["line"] - 6), min(len(lines), source["line"] + 5))
                        if check_part.squeeze(source["words"]) in check_part.squeeze(lines[n])
                    ]
                    faults.append(f"{name} {row['numbers']!r}: words not on {source['path']}:{source['line']} {near}")
    for entry in entries:
        if not (0 <= entry["from"] <= entry["to"] <= MOST_EXACT):
            faults.append(f"{entry['numbers']!r}: span {entry['from']} to {entry['to']}")
        try:
            entry["runs"], entry["runs_are"] = runs.runs_of(entry)
        except (KeyError, ValueError) as error:
            faults.append(str(error))
    if faults:
        print("\n".join(faults))
        raise SystemExit(f"{len(faults)} faults: nothing written")
    result = {
        "written_utc": written,
        "reader": "by the texts",
        "how_to_read": (
            "'from' and 'to' span an entry, as asked; an entry of single seeds (a panel's seeds, say) spans numbers "
            "that it does not hold. 'runs' gives the numbers of every entry exactly, as pairs [first, last] with "
            "both ends included, and 'runs_are' says where that is not the whole truth. Seeds above 2^53 are named "
            "in 'numbers' and a note and stand in no span and no run. Two more keys than were asked for: "
            "'could_not_determine', and 'sources' in the two lists beside the entries."
        ),
        "entries": entries,
        "heard_of_not_found": lists.HEARD_OF_NOT_FOUND,
        "not_seeds_but_look_like_them": lists.NOT_SEEDS,
        "could_not_determine": lists.COULD_NOT_DETERMINE,
        "what_i_searched": lists.SEARCHED,
        "what_i_did_not_search": lists.NOT_SEARCHED,
    }
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    kinds: dict[str, int] = {}
    for entry in entries:
        kinds[entry["kind"]] = kinds.get(entry["kind"], 0) + 1
    sources = sum(len(entry["sources"]) for entry in entries)
    print(f"{out}: {len(entries)} entries with {sources} sources; by kind {kinds}")
    print(f"written_utc {written}; {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
