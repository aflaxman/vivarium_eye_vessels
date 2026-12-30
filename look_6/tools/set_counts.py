"""set_counts.py TREE : writes the numbers of tests that pytest collects in TREE into the documents of TREE (CLAUDE.md, README.rst, docs/model.md, docs/validation.md, the first
unreleased entry of CHANGELOG.rst), by the patterns of tests/test_documents.py. Prints what it changed. Line breaks between a file and its count are kept."""
import re, subprocess, sys, os
from collections import Counter
from pathlib import Path
tree = Path(sys.argv[1]).resolve()
env = {**os.environ, "PYTHONPATH": str(tree / "src"), "SDL_VIDEODRIVER": "dummy"}
run = subprocess.run([sys.executable, "-B", "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"], cwd=tree, env=env, capture_output=True, text=True)
tests = [l for l in run.stdout.splitlines() if "::" in l]; by = Counter(t.split("::", 1)[0] for t in tests)
total = sum(by.values()); octa = sum(n for f, n in by.items() if re.match(r"tests/test_(vnv_)?octa_", f)); vnv = sum(n for f, n in by.items() if f.startswith("tests/test_vnv_") and not f.startswith("tests/test_vnv_octa_")); rest = total - octa - vnv
print("total", total, "instrument", octa, "rest of the validation", vnv, "others", rest)
C = r"(\d[\d,]*)"
def like(old, new): return f"{new:,}" if "," in old else str(new)
def put(text, pattern, values, times=None, name=""):
    """Puts values for the groups of a pattern (None: the group is left)."""
    n = [0]
    def of(m):
        out, at = m.group(0), m.start(); n[0] += 1
        for k in range(len(values), 0, -1):
            v = values[k - 1](m) if callable(values[k - 1]) else values[k - 1]
            if v is None: continue
            a, b = m.start(k) - at, m.end(k) - at; new = like(m.group(k), v)
            if out[a:b] != new: print(f"  {name}: {out[a:b]} -> {new}   ({' '.join(m.group(0).split())[:70]})")
            out = out[:a] + new + out[b:]
        return out
    text = re.sub(pattern, of, text, flags=re.M)
    if times is not None and n[0] != times: print(f"  LOOK {name}: found {n[0]} times, not {times}: {pattern}")
    return text
S = r"\s+"
p = tree / "CLAUDE.md"; t = p.read_text(encoding="utf-8")
t = put(t, r"# all tests \(" + C + r"\)", [total], 1, "CLAUDE"); t = put(t, r"instrument and its measures \(" + C + r"\)", [octa], 1, "CLAUDE")
t = put(t, r"`pytest tests/test_vnv_\*\.py [^`]*` \(" + C + " tests", [vnv], 1, "CLAUDE"); t = put(t, r"`pytest tests --ignore-glob[^`]*` \(" + C + " tests", [rest], 1, "CLAUDE"); p.write_text(t, encoding="utf-8")
p = tree / "README.rst"; t = p.read_text(encoding="utf-8"); t = put(t, r"of" + S + "the" + S + C + S + "tests" + S + "are" + S + "skipped", [total], None, "README"); t = put(t, r"143 of the " + C + r"\b", [total], 1, "README"); p.write_text(t, encoding="utf-8")
of_file = lambda k: (lambda m: by.get(m.group(k)))
for name in ("model", "validation"):
    p = tree / "docs" / f"{name}.md"; t = p.read_text(encoding="utf-8")
    t = put(t, r"`(tests/test_\w+\.py)`,?" + S + r"\(?" + C + S + r"tests\b", [None, of_file(1)], None, name)
    t = put(t, r"\| `(tests/test_\w+\.py)` \| " + C + r" \|", [None, of_file(1)], None, name)
    t = put(t, r"\bthe" + S + C + S + "tests" + S + "of" + S + r"`(tests/test_\w+\.py)`", [of_file(2), None], None, name)
    def goes_on(m):
        return m.group(1) + re.sub(r"`(_\w+)\.py`,(\s+)(\d[\d,]*)", lambda q: f"`{q.group(1)}.py`,{q.group(2)}{by.get(m.group(2) + q.group(1) + '.py', q.group(3))}", m.group(3))
    t = re.sub(r"(`(tests/test_\w+)\.py`,\s+\d[\d,]*\s+tests)((?:;\s+`_\w+\.py`,\s+\d[\d,]*)+)", goes_on, t)
    def section(m):
        n = by.get(f"tests/test_retina_{m.group(1)}.py"); return m.group(0) if n is None else put(m.group(0), r"\b(?:The|Of the)" + S + C + S + "tests" + S + "of" + S + "the" + S + r"module\b", [n], None, name + " " + m.group(1))
    t = re.sub(r"^### [^\n]*\(`(\w+)\.py`\)\n(.*?)(?=^##)", section, t, flags=re.M | re.S)
    if name == "model":
        t = put(t, r"test suite \(" + C + " tests\\)", [total], 1, name); t = put(t, r"the " + C + S + "tests of the OCTA" + S + "instrument" + S + "and its measures", [octa], 1, name)
        t = put(t, C + r" of the rest of the validation and 28 for the " + C + " others", [vnv, rest], 1, name)
    else:
        t = put(t, r"The \d+ tests \(of " + C + r"\)" + S + "that need the data", [total], 1, name); t = put(t, r"Of the " + C + " tests of the package " + C + " are of the instrument", [total, octa], 1, name)
        t = put(t, r"# " + C + " tests, about", [octa], 1, name); t = put(t, r"Without" + S + "them" + S + r"\d+" + S + "of" + S + "the" + S + C, [octa], 1, name)
    p.write_text(t, encoding="utf-8")
p = tree / "CHANGELOG.rst"; t = p.read_text(encoding="utf-8"); head, sep, tail = t.partition("**Tests and documents.**")
q = re.sub(r"\A(\s+)(\d[\d,]*)(\s+tests,\s+)(\d[\d,]*)(\s+of\s+them)", lambda m: f"{m.group(1)}{total}{m.group(3)}{octa}{m.group(5)}", tail)
if q != tail: print("  CHANGELOG set")
p.write_text(head + sep + q, encoding="utf-8")
