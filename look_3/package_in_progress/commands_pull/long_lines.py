"""long_lines.py [LIMIT]: the lines of the Python files of the tree that have more characters than the limit and were not there before the work."""
import sys
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
BEFORE = Path("/dev/shm/pull_g/before")
limit = int(sys.argv[1]) if len(sys.argv) > 1 else 94
total = 0
for path in sorted([*WT.glob("src/**/*.py"), *WT.glob("tests/**/*.py")]):
    old = BEFORE / path.relative_to(WT)
    known = set(old.read_text(encoding="utf-8").splitlines()) if old.exists() else set()
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if len(line) > limit:
            total += 1
            if line not in known:
                print(path.relative_to(WT), n, len(line), line[:100])
print(total, "lines in all")
