"""put(path, [(old, new), ...]): replaces every old, which stands exactly once in the file of the work tree, by its new."""
from pathlib import Path

ROOT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(path, pairs, root=ROOT):
    place = Path(root) / path
    text = place.read_text(encoding="utf-8")
    for old, new in pairs:
        count = text.count(old)
        assert count == 1, (count, old[:200])
        text = text.replace(old, new)
    place.write_text(text, encoding="utf-8")
    print("written", path, len(pairs))
