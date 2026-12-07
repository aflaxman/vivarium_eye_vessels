"""Add up the hours and the disk as the text states them, and hold the page for the owner.
Read only; prints."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

STEP = Path(__file__).resolve().parents[2]
FINAL2 = STEP / "final2"
KEPT = FINAL2 / "as_the_two_readers_read_it"
RANGE = re.compile(r"\*{0,2}(?:about )?(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)")


def section(text: str, head: str) -> list[str]:
    lines = text.split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith("### " + head))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith(("## ", "### ")))
    return lines[start:end]


def main() -> int:
    now = (FINAL2 / "text_of_step_0.md").read_text()
    before = (KEPT / "text_of_step_0.md").read_text()

    # 10.1: the rows of the hours
    rows = [line for line in section(now, "10.1") if line.startswith("|")][2:]
    rows_before = [line for line in section(before, "10.1") if line.startswith("|")][2:]
    print("10.1: the rows of the table are those of the text before:", rows == rows_before, len(rows))
    low = high = 0.0
    for row in rows:
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        found = RANGE.search(cells[3])
        a, b = float(found.group(1)), float(found.group(2))
        if "sum" in cells[0]:
            print(f"   the sum of the text: {a} to {b}; the rows add up to {low:.2f} to {high:.2f}")
        else:
            low, high = low + a, high + b
            print(f"   {cells[0][:60]:60s} {a:5.2f} {b:5.2f}")
    # the rows worked out again from their own cells
    first, further = (3.9, 11.3), (1.8, 3.1)
    again = {
        "growing": (68 * 20 / 3600, 68 * 30 / 3600),
        "truth": (34 * 14.7 / 3600, 34 * 23.3 / 3600),
        "volumes": ((22 * first[0] + 114 * further[0]) / 3600, (22 * first[1] + 114 * further[1]) / 3600),
        "short run": (2161 / 3600, 2482 / 3600),
        "long run": (2 * 2161 / 3600, 2 * 2482 / 3600),
        "looks": (17 * (2 * 25 + 16 * 2.5) / 3600, 17 * (2 * 30 + 16 * 3.9) / 3600),
        "scenes": (19 * 4 * 3.9 / 3600, 19 * 4 * 11.3 / 3600),
        "counts": (34 * 10 / 3600, 34 * 20 / 3600),
    }
    for name, (a, b) in again.items():
        print(f"   worked out from its cells: {name:10s} {a:.3f} to {b:.3f}")
    # 10.2
    print("10.2: the same lines as before:", section(now, "10.2") == section(before, "10.2"))
    print(f"   24,000 steps at 1.67 and 1.94 s: {24000 * 1.67 / 3600:.2f} to {24000 * 1.94 / 3600:.2f} h")
    print(f"   5.9 / 2.3 = {5.9 / 2.3:.2f}; 6.5 / 2.3 = {6.5 / 2.3:.2f}")
    print(f"   the looks: {0.45 * 2.6:.2f} to {0.61 * 2.8:.2f} h; the scenes: {0.08 * 2.6:.2f} to {0.24 * 2.8:.2f} h")
    others_low = 0.38 + 0.14 + 0.08 + 0.16 + 0.09 + 0.05
    others_high = 0.57 + 0.22 + 0.17 + 0.25 + 0.19 + 0.15
    rehearsal_low = 0.11 + 500 * (1.67 - 0.26) / 3600
    rehearsal_high = 0.26 + 500 * (1.94 - 0.34) / 3600
    total_low = others_low + 24000 * 1.67 / 3600 + 0.45 * 2.6 + 0.08 * 2.6 + rehearsal_low
    total_high = others_high + 24000 * 1.94 / 3600 + 0.61 * 2.8 + 0.24 * 2.8 + rehearsal_high
    print(f"   the whole step without priority, by this arithmetic: {total_low:.2f} to {total_high:.2f} h")
    for words in ("3.3 to 4.7", "11.1 to 12.9", "1.2 to 1.7", "0.2 to 0.7", "about 14 to 17", "13.7 to 17.3", "2.6 to 2.8"):
        print(f"   {words!r} stands {now.count(words)} time(s) now, {before.count(words)} before")

    # 10.4: the rows of the disk
    rows = [line for line in section(now, "10.4") if line.startswith("|")][2:]
    rows_before = [line for line in section(before, "10.4") if line.startswith("|")][2:]
    print("10.4: the rows of the table are those of the text before:", rows == rows_before, len(rows))
    low = high = 0.0
    for row in rows:
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        found = RANGE.search(cells[1])
        a, b = float(found.group(1)), float(found.group(2))
        if "sum" in cells[0]:
            print(f"   the sum of the text: about {a:.0f} to {b:.0f}; the rows add up to {low:.0f} to {high:.0f}")
        else:
            low, high = low + a, high + b
            print(f"   {cells[0][:60]:60s} {a:6.1f} {b:6.1f}")
    print(f"   scratch: 12 x 7.7 = {12 * 7.7:.1f}, 12 x 9.0 = {12 * 9.0:.1f}; with one second growth {12 * 7.7 + 7.7:.1f} to {12 * 9.0 + 9.0:.1f}")
    print(f"   sealed for four looks: {4 * 16 * 0.17 + 1:.1f} to {4 * 16 * 0.45 + 1:.1f}; for the two ends {2 * 16 * 0.17 + 1:.1f} to {2 * 16 * 0.45 + 1:.1f}")
    fullest_low = 169 + 150 + 29 + 12 * 7.7 + 7.7
    fullest_high = 198 + 190 + 33 + 12 * 9.0 + 9.0
    print(f"   at its fullest (22 networks, the whole cache, scratch): {fullest_low:.0f} to {fullest_high:.0f} MB before copies, scripts and records (10 to 14)")
    print(f"   with 4 MB of files written before the step and 14 MB of copies and records: at most {fullest_high + 14 + 4:.0f} MB, the bound is 600")

    # the page for the owner
    settled = json.loads((FINAL2 / "settled.json").read_text())
    page = settled["page_for_the_owner"]
    print("the page for the owner:", len(page.split()), "words;", settled["words_of_the_page_for_the_owner"], "by the record")
    earlier = json.loads((KEPT / "apply.json").read_text())
    for key, value in earlier.items():
        if isinstance(value, str) and value == page:
            print("   the same page stands in the kept record under", key)
    flat_now = " ".join(now.split())
    for number in re.findall(r"\d[\d,]*(?:\.\d+)?", page):
        number = number.rstrip(",")
        print(f"   {number:8s} stands in the text {len(re.findall(r'(?<![0-9.,])' + re.escape(number) + r'(?![0-9])', flat_now))} time(s)")
    for words in ("3.3 to 4.7", "about 14 to 17", "half a day", "about 0.05", "more than 0.03", "8,000", "16,000", "22 eyes"):
        print(f"   {words!r} in the page: {words in page}; in the text: {words in flat_now}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
