"""Print one source (the first with a line) of each chosen entry, with the line before and after; for run
notes, logs and reports the cited line alone.  Groups: 1 = entries that one list has; 2 = ranges of more
than 20 numbers; 3 = every fourth of the others."""
import json
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = "/home/user/vivarium_eye_vessels/"
SEEDS = S + "three_d/seeds/"
lists = {"T": json.load(open(SEEDS + "by_texts.json"))["entries"], "C": json.load(open(SEEDS + "by_code.json"))["entries"]}
ONE = {"T": [11, 12, 13, 14, 16, 17, 32, 40, 42, 45, 46, 49, 50, 88, 89, 90, 113, 122, 123, 124, 128, 131],
       "C": [2, 7, 19, 24, 27, 29, 34, 39, 40, 43, 48, 63, 70, 76, 110, 112, 113, 114, 117, 122, 123]}
WIDE = {"T": [6, 7, 21, 24, 28, 33, 41, 51, 52, 53, 58, 59, 61, 62, 63, 64, 65, 66, 78, 80, 81, 83, 86, 87, 97, 98, 102, 103, 112],
        "C": [1, 3, 13, 15, 16, 17, 18, 20, 25, 36, 37, 38, 41, 42, 58, 59, 77, 79, 80, 85, 86, 91, 92, 96, 97, 98, 105, 111]}
group = sys.argv[1]
which = int(sys.argv[2]) if len(sys.argv) > 2 else 0
QUIET = ("RUNS.md", "log.md", "report.md", "runs_log.md", "LOG.md", "results.md")
for tag in ("T", "C"):
    entries = lists[tag]
    if group == "1":
        chosen = ONE[tag]
    elif group == "2":
        chosen = WIDE[tag]
    else:
        rest = [i for i in range(len(entries)) if i not in ONE[tag] and i not in WIDE[tag]]
        chosen = rest[which::4]
    print(f"##### list {tag}: {len(chosen)} entries: {chosen}")
    for i in chosen:
        entry = entries[i]
        sources = [s for s in entry["sources"] if s.get("line")]
        if group == "3":
            sources = sources[-1:] if sources else []
        else:
            sources = sources[:2]
        print(f"=== {tag}{i:03d} | {entry['kind']} | {entry['numbers'][:100]} | {entry['done'][:150]}")
        if not sources:
            print("     (names only)")
        for source in sources:
            path, line = source["path"], source["line"]
            rows = open(path, encoding="utf-8", errors="replace").read().split("\n")
            quiet = path.endswith(QUIET)
            lo, hi = (line, line) if quiet else (max(1, line - 1), min(len(rows), line + 1))
            print(f"   {path.replace(S, '$S/').replace(R, '$R/')}:{line}")
            for k in range(lo, hi + 1):
                print(f"     {'>>' if k == line else '  '} {rows[k - 1].strip()[:230]}")
