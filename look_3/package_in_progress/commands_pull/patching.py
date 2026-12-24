"""put(FILE, OLD, NEW, count=1): OLD, which stands so many times in a file of the tree that is worked on, becomes NEW; an error where it stands otherwise often."""
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(name, old, new, count=1):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    found = text.count(old)
    if found != count:
        raise SystemExit(f"{name}: {found} places and not {count} for: {old[:120]!r}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def block(name, begin, end, new):
    """What stands in a file from BEGIN up to END, which stays, becomes NEW."""
    path = WT / name
    text = path.read_text(encoding="utf-8")
    assert text.count(begin) == 1, (name, begin, text.count(begin))
    first = text.index(begin)
    last = text.index(end, first)
    path.write_text(text[:first] + new + text[last:], encoding="utf-8")
