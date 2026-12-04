"""runs_answer.md from code/answer_prose.md (written by hand) and out/tables.md, out/results.json (written by report_g1.py).

    python -I make_answer.py

Markers in the prose: <<TABLES>> (the whole of out/tables.md), <<STATE>> (how many trainings are in, which are missing,
when the tables were written), <<MISSING>> (the missing jobs as a list). Nothing else is changed.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent


def main() -> None:
    doc = json.loads((RUNS / "out" / "results.json").read_text())
    q = doc["queue"]
    prose = (HERE / "answer_prose.md").read_text()
    state = (f"{q['with_a_record']} of {q['planned']} planned trainings have a record ({q['read_again']} of them read again from their weights), {len(q['failed'])} failed; "
             f"tables written {doc['written']}")
    missing = "none" if not q["missing"] else ", ".join(f"`{x}`" for x in q["missing"])
    out = prose.replace("<<TABLES>>", (RUNS / "out" / "tables.md").read_text()).replace("<<STATE>>", state).replace("<<MISSING>>", missing)
    assert "<<" not in out, "a marker was not filled"
    (RUNS / "runs_answer.md").write_text(out)
    print(f"runs_answer.md written ({len(out.splitlines())} lines); {state}")


if __name__ == "__main__":
    main()
