"""The 23 rows of the summary that was handed on (build/return_rows.json) held against my own tables. No PyTorch."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402
import v_tables as vt  # noqa: E402

NUM = re.compile(r"[+-]?\d+\.\d+")


def expected(c: dict) -> list[float]:
    return [c["mean"], c["sd"], *c["per_draw"], *c["without_one_image"]]


def words(c: dict) -> str:
    return c["reading"] + (", " + c["mark"] if c["mark"] else "")


def main() -> int:
    T = vt.build()
    rows = json.loads((vc.BUILD / "return_rows.json").read_text())
    n_num = n_word = 0
    bad = []
    for r in rows:
        test, k = r["test"], str(r["k"])
        sname = r["start"].split(" ")[0]
        kd = T["tests"][test]["k"][k]
        members = vc.SETS[test][sname]
        srow = kd["sets"][sname]
        for col, v in (("both_fast", "fast"), ("both_slow", "slow")):
            want: list[float] = []
            wwords = []
            for m in members:
                c = kd["vs_scratch"][m][v]
                want += expected(c)
                wwords.append(words(c))
            if len(members) == 2:
                want += [srow["apart"][v]["mean"], srow["apart"][v]["sd"]]
            got = [float(x) for x in NUM.findall(r[col].replace("training 1", "").replace("training 2", ""))]
            if len(got) != len(want):
                bad.append((test, k, sname, col, "count of numbers", len(got), len(want)))
                continue
            for g, w in zip(got, want):
                n_num += 1
                if abs(g - w) > 5.01e-5:
                    bad.append((test, k, sname, col, g, w))
            for w in wwords:
                n_word += 1
                if f"): {w}" not in r[col]:
                    bad.append((test, k, sname, col, "reading or mark", w))
            if len(members) == 2:
                n_word += 1
                sr = {"differ": "the two trainings differ"}.get(srow[v], srow[v])
                if f"the set reads {sr}" not in r[col]:
                    bad.append((test, k, sname, col, "set reading", sr))
        u = kd["vs_scratch"][members[0]].get("first_test_unequal")
        if u is None:
            n_word += 1
            if "not a start of the first test" not in r["first_test_unequal"]:
                bad.append((test, k, sname, "first_test_unequal", "should say it is no start of the first test"))
        else:
            got = [float(x) for x in NUM.findall(r["first_test_unequal"])]
            for g, w in zip(got, expected(u)):
                n_num += 1
                if abs(g - w) > 5.01e-5:
                    bad.append((test, k, sname, "first_test_unequal", g, w))
            n_word += 1
            if f"): {words(u)}" not in r["first_test_unequal"]:
                bad.append((test, k, sname, "first_test_unequal", "reading or mark", words(u)))
        st = srow["statement"]
        n_word += 1
        first = {"helps": "helps", "no difference shown": "no difference shown", "it depends on the rate": "it depends on the rate", "it depends on the training": "it depends on the training"}[st]
        if not r["reads"].startswith(first):
            bad.append((test, k, sname, "reads", r["reads"], st))
        if st in ("it depends on the rate", "it depends on the training"):
            n_word += 1
            f_ = {"differ": "the two trainings differ"}.get(srow["fast"], srow["fast"])
            s_ = {"differ": "the two trainings differ"}.get(srow["slow"], srow["slow"])
            c_ = {"differ": "the two trainings differ"}.get(srow["chosen"], srow["chosen"])
            if f"at 0.002: {f_}; at 0.0003: {s_}; chosen on the k images: {c_}" not in r["reads"]:
                bad.append((test, k, sname, "reads", r["reads"], (f_, s_, c_)))
    print(f"{len(rows)} rows of the summary handed on: {n_num} numbers and {n_word} readings, marks and statements held against my tables; {len(bad)} differ")
    for b in bad[:20]:
        print("  DIFFERS", b)
    (vc.OUT / "rows_compare.json").write_text(json.dumps({"rows": len(rows), "numbers": n_num, "words": n_word, "differ": bad}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
