"""insert_before.py FILE EDITS.py MARK: puts NEW of EDITS.py before the section whose title line contains MARK."""
import runpy, sys
path, edits, mark = sys.argv[1:4]
new = runpy.run_path(edits)["NEW"]
lines = open(path, encoding="utf-8").read().split("\n")
hits = [k for k, line in enumerate(lines) if line.startswith("# " + mark) and line.endswith("#")]
if len(hits) != 1:
    raise SystemExit(f"found {hits}")
at = hits[0] - 1
assert set(lines[at]) == {"#"}
lines[at:at] = new.rstrip("\n").split("\n") + ["", ""]
open(path, "w", encoding="utf-8").write("\n".join(lines))
print("done", at)
