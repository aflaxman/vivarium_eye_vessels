"""put(path, [(old, new), ...]): replaces every old, which stands exactly once in the file, by its new."""
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/joined")
def put(path, pairs):
    p = ROOT / path
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        n = t.count(old)
        assert n == 1, (n, old[:160])
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")
    print("written", path, len(pairs))
