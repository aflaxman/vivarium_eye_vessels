"""Find files that repeat words of the notice of the three presets. Reads only.

Usage: notice_words_of_the_text.py MODULE_PY EXTRA_PHRASES_FILE OUT_FILE TREE_DIR [TREE_DIR ...]
The notice is read from the module of the package (its constant NOTICE); every run of six words of it is looked for
in every file of the trees, without regard to case, line breaks and marks of quotation. EXTRA_PHRASES_FILE: further
phrases, one per line (earlier wordings of the notice; '-' for none). Writes file, number of runs found.
"""
import importlib.util, re, sys
from pathlib import Path
module_py, extra, out = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("m", module_py); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def words(text): return re.findall(r"[a-z0-9]+", text.lower())
w = words(m.NOTICE)
runs = {" ".join(w[i:i + 6]) for i in range(len(w) - 5)}
if extra != "-":
    for line in Path(extra).read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            x = words(line)
            runs |= {" ".join(x[i:i + 6]) for i in range(max(1, len(x) - 5))}
rows = []
for tree in sys.argv[4:]:
    tree = Path(tree)
    for p in sorted(q for q in tree.rglob("*") if q.is_file()):
        try: text = " ".join(words(p.read_bytes().decode("utf-8")))
        except UnicodeDecodeError: continue
        n = sum(1 for r in runs if r in text)
        if n: rows.append(f"{p.relative_to(tree.parent).as_posix()}\t{n}")
Path(out).write_text("".join(r + "\n" for r in rows))
print(len(runs), "runs of six words;", len(rows), "files hold one or more")
