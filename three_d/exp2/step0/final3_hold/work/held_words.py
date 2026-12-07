"""Hold the words that each reader gives to put instead against the text now, word by word.
Read only; prints, and writes nothing."""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

STEP = Path(__file__).resolve().parents[2]
FINAL2 = STEP / "final2"
KEPT = FINAL2 / "as_the_two_readers_read_it"


def flat(words: str) -> str:
    return " ".join(words.split())


def tokens(words: str) -> list[str]:
    return flat(words).split(" ")


def best_window(reader: list[str], text: list[str]) -> tuple[int, int]:
    """The stretch of the text that holds the reader's words: from the first place where its
    first five words stand to the last place where its last five stand after that."""
    head = reader[:5]
    tail = reader[-4:]
    starts = [i for i in range(len(text) - len(head) + 1) if text[i : i + len(head)] == head]
    best = None
    for start in starts:
        for end in range(start + len(reader) - 12, min(len(text), start + len(reader) + 40)):
            if end - len(tail) >= start and text[end - len(tail) : end] == tail:
                if best is None or abs((end - start) - len(reader)) < abs((best[1] - best[0]) - len(reader)):
                    best = (start, end)
    return best if best else (-1, -1)


def compare(name: str, words: str, now: list[str]) -> dict:
    reader = tokens(words)
    joined_now = " ".join(now)
    if flat(words) in joined_now:
        return {"finding": name, "stands": "word for word", "added": [], "left_out": []}
    start, end = best_window(reader, now)
    if start < 0:
        # the last words may be followed by a bracket: try with a shorter tail
        head = reader[:5]
        starts = [i for i in range(len(now) - 5) if now[i : i + 5] == head]
        if not starts:
            return {"finding": name, "stands": "NOT FOUND", "added": [], "left_out": []}
        start = starts[0]
        end = min(len(now), start + len(reader) + 12)
    window = now[start:end]
    matcher = difflib.SequenceMatcher(a=reader, b=window, autojunk=False)
    added, left_out = [], []
    for op, a0, a1, b0, b1 in matcher.get_opcodes():
        if op == "equal":
            continue
        if a1 > a0:
            left_out.append(" ".join(reader[a0:a1]))
        if b1 > b0:
            added.append(" ".join(window[b0:b1]))
    return {"finding": name, "stands": "with differences", "added": added, "left_out": left_out}


def main() -> int:
    before = flat((KEPT / "text_of_step_0.md").read_text())
    now_text = (FINAL2 / "text_of_step_0.md").read_text()
    now = tokens(now_text)
    carried = json.loads((STEP / "final2_check_carried" / "check.json").read_text())["new_findings"]
    builder = json.loads((STEP / "final2_check_builder" / "check.json").read_text())["findings"]
    assert (len(carried), len(builder)) == (4, 26)

    print("== carried 1: its advice is to change nothing. The two changes that it does not advise:")
    for change in carried[0]["words_to_put_instead"]["to_keep_ruling_32_to_its_letter"]["the_two_changes"]:
        print("   its old (the text as it is) stands in the text now:", flat(change["old"]) in " ".join(now),
              "| its new (the words of before ruling 30) stands:", flat(change["new"]) in " ".join(now))
    for number in (2, 3):
        entry = carried[number - 1]["words_to_put_instead"]
        print(f"== carried {number}: old stood before: {flat(entry['old']) in before}; old stands now: "
              f"{flat(entry['old']) in ' '.join(now)}; new stands now: {flat(entry['new']) in ' '.join(now)}")
    for i, change in enumerate(carried[3]["words_to_put_instead"]["if_yes"], 1):
        print(f"== carried 4, change {i}: old stood before: {flat(change['old']) in before}; old stands now: "
              f"{flat(change['old']) in ' '.join(now)}; new stands now: {flat(change['new']) in ' '.join(now)}")
        if flat(change["new"]) not in " ".join(now):
            print("   ", compare(f"carried 4.{i}", change["new"], now))
    for number, finding in enumerate(builder, 1):
        sentence_before = flat(finding["sentence"]) in before
        sentence_now = flat(finding["sentence"]) in " ".join(now)
        result = compare(f"second builder {number}", finding["words_to_put_instead"], now)
        print(f"== second builder {number}: its sentence stood before: {sentence_before}; stands now unchanged: "
              f"{sentence_now}; its words: {result['stands']}")
        if result["added"] or result["left_out"]:
            print("     added in the text:", result["added"])
            print("     left out of the reader's words:", result["left_out"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
