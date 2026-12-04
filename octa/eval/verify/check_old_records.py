"""Item 4: are the records behind the unchanged rows byte for byte what they were?

Compares eval/runs/ (now) with the checker's copy of 01:57 (check/out/shadow_root/eval/runs), the eight
moved filter records with that copy, the weights with the checker's copy, and the code files that the
colleague says are unchanged with the md5 list of the check (check/out/code_md5_before.txt).
Reads only; writes verify/out/old_records.json.
"""
import hashlib
import json
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent.parent
OLD = EVAL / "check" / "out" / "shadow_root" / "eval"
OUT = EVAL / "verify" / "out"
OUT.mkdir(exist_ok=True)


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main() -> int:
    res = {}
    old = {p.name: md5(p) for p in sorted((OLD / "runs").glob("*"))}
    new = {p.name: md5(p) for p in sorted((EVAL / "runs").glob("*"))}
    same = sorted(n for n in old if n in new and old[n] == new[n])
    differ = sorted(n for n in old if n in new and old[n] != new[n])
    gone = sorted(n for n in old if n not in new)
    added = sorted(n for n in new if n not in old)
    res["runs"] = {"in_old_copy": len(old), "now": len(new), "identical": len(same), "differ": differ, "gone_from_runs": gone, "added": added}
    print(f"runs/: old copy {len(old)} files, now {len(new)}; identical {len(same)}; differ {len(differ)}; gone {len(gone)}; added {len(added)}")
    print("  differ:", differ)
    print("  gone:", gone)
    print("  added by kind:", {k: sum(1 for a in added if a.startswith(k)) for k in sorted({a.split('__')[0] for a in added})})
    # the eight old filter records under their new names
    moved = {}
    for n in sorted(old):
        if n.startswith("filter__"):
            q = EVAL / "runs_superseded" / "filter_search_two_step" / n.replace("filter__", "filter_twostep__")
            moved[n] = q.exists() and md5(q) == old[n]
    res["old_filter_records_kept_byte_for_byte"] = moved
    print("  old filter records kept byte for byte under runs_superseded/filter_search_two_step:", moved)
    # the md5 list the colleague wrote for them
    listed = {}
    for line in (EVAL / "logs" / "before_revision_0335" / "md5_filter_records_two_step.txt").read_text().splitlines():
        h, name = line.split()
        listed[name] = (md5(EVAL / name) == h)
    res["colleague_md5_list_of_moved_records_holds"] = all(listed.values())
    # weights
    oldw = {p.name: md5(p) for p in sorted((OLD / "weights").glob("*.pt"))}
    neww = {p.name: md5(p) for p in sorted((EVAL / "weights").glob("*.pt"))}
    res["weights"] = {"identical": sorted(n for n in oldw if n in neww and oldw[n] == neww[n]),
                      "differ": sorted(n for n in oldw if n in neww and oldw[n] != neww[n]),
                      "only_in_old_copy": sorted(n for n in oldw if n not in neww), "new": sorted(n for n in neww if n not in oldw)}
    print("weights:", {k: (len(v), v if k != "identical" else "") for k, v in res["weights"].items()})
    # code
    code = {}
    for line in (EVAL / "check" / "out" / "code_md5_before.txt").read_text().splitlines():
        h, name = line.split()
        p = Path(name)
        rel = str(p.relative_to(EVAL)) if p.is_absolute() else name
        q = EVAL / rel
        code[rel] = "missing" if not q.exists() else ("same" if md5(q) == h else "changed")
    res["code_against_md5_of_the_check_before_its_fixes"] = code
    print("code against the check's md5 list (taken before the checker's own fixes):")
    print("  changed:", sorted(k for k, v in code.items() if v == "changed"))
    print("  same:", sorted(k for k, v in code.items() if v == "same"))
    # splits.json, and the other top-level files of the old copy
    top = {}
    for p in sorted(OLD.glob("*")):
        if p.is_file():
            q = EVAL / p.name
            top[p.name] = "missing" if not q.exists() else ("same" if md5(q) == md5(p) else "changed")
    res["top_level_files"] = top
    print("top-level files against the old copy:", top)
    # runs_superseded of the old copy
    sup = {}
    for p in sorted((OLD / "runs_superseded").rglob("*")):
        if p.is_file():
            q = EVAL / "runs_superseded" / p.relative_to(OLD / "runs_superseded")
            sup[str(p.relative_to(OLD / "runs_superseded"))] = q.exists() and md5(q) == md5(p)
    res["runs_superseded_of_old_copy_unchanged"] = all(sup.values())
    print("runs_superseded of the old copy unchanged:", all(sup.values()), len(sup), "files")
    (OUT / "old_records.json").write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
