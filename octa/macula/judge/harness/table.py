"""Several measured networks side by side: one column each, the real value first.

    ./py.sh table.py OUT.md RESULT.json[=title] [RESULT.json[=title] ...] [options]

A result is what measure.py wrote. No row is added to another; a column that has nothing in a section is
left out of that section.

  --head TEXT.md       a text to put before the table
  --spread             a last column: the SD of one acquisition, pooled over the columns that have two or
                       more acquisitions; the cells are then means alone
  --devices A,B        picture rows of these devices only
  --parts A,B          of pictures, network, flow, rules (default: all that a result has)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mh_table as MT  # noqa: E402


def read(items: list) -> tuple[list, list]:
    """Results and their titles from `PATH[=title]` items."""
    columns, titles = [], []
    for item in items:
        path, _, title = item.partition("=")
        columns.append(json.loads(Path(path).read_text()))
        titles.append(title or columns[-1]["name"])
    return columns, titles


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out")
    parser.add_argument("results", nargs="+")
    parser.add_argument("--head")
    parser.add_argument("--spread", action="store_true")
    parser.add_argument("--devices")
    parser.add_argument("--parts")
    args = parser.parse_args()
    columns, titles = read(args.results)
    head = Path(args.head).read_text().rstrip() + "\n\n" if args.head else ""
    parts = tuple(args.parts.split(",")) if args.parts else ("pictures", "network", "flow", "rules")
    devices = tuple(args.devices.split(",")) if args.devices else None
    Path(args.out).write_text(head + MT.table(columns, titles, parts=parts, devices=devices, brackets=not args.spread, spread=args.spread))
    print(f"{args.out}: {len(columns)} columns")


if __name__ == "__main__":
    main()
