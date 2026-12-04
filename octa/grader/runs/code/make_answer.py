"""runs_answer.md from code/answer_prose.md (written by hand) and out/tables.md, out/results.json (written by report_g1.py).

    python -I make_answer.py

Markers in the prose: <<TABLES>> (the whole of out/tables.md), <<STATE>> (how many trainings are in, which are missing,
when the tables were written), <<MISSING>> (the missing jobs as a list), <<PATTERNS>> (the main sets of both patterns
beside the label before, one row each, from results.json). Nothing else is changed.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent


MAIN = [("all (Giarratano), Dice", "giarratano", ["g1_units_svc", "g1_sprouts_svc"]),
        ("thick and thin (ROSE-1 superficial), Dice", "rose1_svc", ["g1_units_svc", "g1_sprouts_svc"]),
        ("thin, deep (ROSE-1 deep), cl-F1 at 3 px", "rose1_dvc", ["g1_units_dvc", "g1_sprouts_dvc"]),
        ("large, read from the picture (OCTA-500), Dice", "octa500_3m", ["g1_units_inner", "g1_sprouts_inner"]),
        ("large, cut by lumen (OCTA-500), Dice", "octa500_3m", ["g1lumen_units_inner", "g1lumen_sprouts_inner"])]


def mean3(v) -> str:
    v = [x for x in (v or []) if x is not None]
    return "-" if not v else f"{sum(v) / len(v):.3f}"


def pt(d) -> str:
    if not d:
        return "-"
    return f"{100.0 * d['mean']:+.1f}" + ("" if d.get("n", 1) == 1 else f" ({100.0 * d['min']:+.1f} to {100.0 * d['max']:+.1f})")


def patterns_table(doc: dict) -> str:
    """The main sets of both patterns beside the label before on the same pictures: one row per set, from results.json."""
    L = ["| label kind | new set (trainings) | score at its own threshold / at the graders' fraction | the label before, same pictures (trainings): the same two | new minus old, points: own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' | carried |",
         "|---|---|---|---|---|---|---|---|---|"]
    for words, test, tags in MAIN:
        t = doc["tests"][test]
        for tag in tags:
            r, old_tag, p = t["sets"].get(tag), t["old_of"][tag], t["new_minus_old"].get(tag)
            o = t["sets"].get(old_tag)
            if r is None:
                L.append(f"| {words} | `{tag}` | not trained when this was written | `{old_tag}` | | | | | |")
                continue
            old_txt = f"`{old_tag}` ({len(o['seeds'])}): {mean3(o['own'])} / {mean3(o.get('graders'))}" if o else f"`{old_tag}`: not trained"
            if p is None:
                L.append(f"| {words} | `{tag}` ({len(r['seeds'])}) | {mean3(r['own'])} / {mean3(r.get('graders'))} | {old_txt} | - | - | - | - | - |")
                continue
            L.append(f"| {words} | `{tag}` ({len(r['seeds'])}) | {mean3(r['own'])} / {mean3(r.get('graders'))} | {old_txt} | {pt(p['own'])} | {pt(p.get('equal_marked_fraction'))} | "
                     f"{pt(p.get('graders'))} | {pt(p['own_validation_part'])} / {pt(p.get('graders_validation_part'))} | {p['carried']} |")
    return "\n".join(L)


def main() -> None:
    doc = json.loads((RUNS / "out" / "results.json").read_text())
    q = doc["queue"]
    prose = (HERE / "answer_prose.md").read_text()
    state = (f"{q['with_a_record']} of {q['planned']} planned trainings have a record ({q['read_again']} of them read again from their weights), {len(q['failed'])} failed; "
             f"tables written {doc['written']}")
    missing = "none" if not q["missing"] else ", ".join(f"`{x}`" for x in q["missing"])
    out = (prose.replace("<<TABLES>>", (RUNS / "out" / "tables.md").read_text()).replace("<<STATE>>", state).replace("<<MISSING>>", missing)
           .replace("<<PATTERNS>>", patterns_table(doc)))
    assert "<<" not in out, "a marker was not filled"
    (RUNS / "runs_answer.md").write_text(out)
    print(f"runs_answer.md written ({len(out.splitlines())} lines); {state}")


if __name__ == "__main__":
    main()
