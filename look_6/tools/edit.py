"""edit.py FILE EDITS.py: replacements in a file, each of which has to be found exactly once. EDITS.py defines E = [(old, new), ...]."""
import runpy, sys
path, edits = sys.argv[1:3]
text = open(path, encoding="utf-8").read()
for k, (old, new) in enumerate(runpy.run_path(edits)["E"]):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"edit {k}: found {n} times: {old[:120]!r}")
    text = text.replace(old, new)
open(path, "w", encoding="utf-8").write(text)
print("done", path)
