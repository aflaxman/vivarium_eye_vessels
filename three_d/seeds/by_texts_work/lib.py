"""Short names for the files that the reader by the texts cites, and the writer of a part."""

import json
from pathlib import Path

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
REPO = "/home/user/vivarium_eye_vessels"
E1 = S + "/three_d/exp1"
E2 = S + "/three_d/exp2_options"

P = {
    "RUNS": S + "/octa/tools/wf/RUNS.md",
    "PROT": E1 + "/protocol/protocol.md",
    "ADD1": E1 + "/protocol/addendum_1.md",
    "ADD2": E1 + "/protocol/addendum_2.md",
    "COORD": E1 + "/COORDINATOR.md",
    "DISC": E1 + "/DISCLOSURES.md",
    "REP": E1 + "/report/report.md",
    "TRUTH1": E1 + "/truth/README.md",
    "VOL1": E1 + "/volumes/README.md",
    "PLACES": E1 + "/harness/places.py",
    "QUEUE": E1 + "/harness/run_queue.py",
    "TRAIN": E1 + "/harness/train.py",
    "D_SMALL": E2 + "/design_smallest/design.md",
    "D_PACK": E2 + "/design_package/design.md",
    "D_QUEST": E2 + "/design_question/design.md",
    "JUDGE": E2 + "/memo/judgement.md",
    "PKG": E2 + "/package/what_it_can_supply.md",
    "TXT": E2 + "/texts/what_follows.md",
    "FEAS": E2 + "/review_feasibility/findings.md",
}


def s(key: str, line: int, words: str) -> dict[str, object]:
    """One source: a file (by its short name or its path), a line and words of that line."""
    return {"path": P.get(key, key), "line": line, "words": words}


def e(
    numbers: str,
    low: int,
    high: int,
    kind: str,
    done: str,
    use: str,
    sources: list[dict[str, object]],
    note: str = "",
) -> dict[str, object]:
    """One entry of the list."""
    return {
        "numbers": numbers,
        "from": low,
        "to": high,
        "kind": kind,
        "done": done,
        "use": use,
        "sources": sources,
        "note": note,
    }


def write(name: str, entries: list[dict[str, object]]) -> None:
    out = Path(__file__).parent / "parts" / f"{name}.json"
    out.write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out}: {len(entries)} entries")
