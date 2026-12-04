"""Which real pictures have a row of a RENDERING of their layout in the result files of the
forms experiment (octa/forms/**/*.jsonl), against the check parts that 4.3 of version 3 names
as unread.  A row counts as a rendering when it has a `source` other than "real" (candidate,
planted) or a `variant` other than "real".  Rows of real pictures alone do not count.
A lower bound: results in other file types are not read."""
import json, glob, os, collections
O = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/forms"
check_rose = {f"train_{i:02d}" for i in range(2, 31, 3)}
check_oct = {"10-19_1_L", "10-19_2_L", "20-29_1_L", "20-29_2_R", "30-39_1_R", "30-39_2_R", "30-39_2_L", "40-49_1_L",
             "40-49_2_L", "50-59_1_L", "50-59_2_R", "60-69_1_R", "60-69_2_R", "60-69_2_L"}
rendered = collections.defaultdict(lambda: collections.Counter())
for f in sorted(glob.glob(O + "/**/*.jsonl", recursive=True)):
    for line in open(f, errors="ignore"):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except Exception:
            continue
        if not isinstance(row, dict) or not isinstance(row.get("key"), str):
            continue
        marker = row.get("source", row.get("variant"))
        if marker is not None and marker != "real":
            rendered[row["key"]][(os.path.relpath(f, O), str(marker))] += 1
for name, part in (("ROSE-1", check_rose), ("OCTAGON", check_oct)):
    hit = sorted(set(rendered) & part)
    print(f"{name}: {len(hit)} of the {len(part)} pictures of the named check part have rows of renderings: {hit}")
    for key in hit:
        files = sorted({f for f, _ in rendered[key]})
        print("   ", key, sum(rendered[key].values()), "rows in", files)
    print("    without such a row:", sorted(part - set(rendered)))
