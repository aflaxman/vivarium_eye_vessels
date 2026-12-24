"""The counts of tests as the documents have them, from what pytest collects:  counts.py [--write]   (run in the work tree)
All tests, those of the instrument and its measures, the two other parts of CLAUDE.md, and the tests of every file in the table of docs/validation.md, 7.5."""
import os
import re
import subprocess
import sys
from pathlib import Path

write = "--write" in sys.argv


def collected(*arguments):
    ran = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--collect-only", *arguments], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "src", "PYTHONDONTWRITEBYTECODE": "1"})
    return [line for line in ran.stdout.splitlines() if "::" in line]


every = collected("tests")
by_file = {}
for one in every:
    by_file[one.split("::")[0]] = by_file.get(one.split("::")[0], 0) + 1
instrument = sum(count for file, count in by_file.items() if file.startswith(("tests/test_octa_", "tests/test_vnv_octa_")))
of_vnv = sum(count for file, count in by_file.items() if file.startswith("tests/test_vnv_") and not file.endswith(("test_vnv_octa_continuity.py", "test_vnv_octa_measures.py")))
others = sum(count for file, count in by_file.items() if not file.startswith(("tests/test_octa_", "tests/test_vnv_")))
print(f"all {len(every)}, the instrument {instrument}, vnv {of_vnv}, others {others}, files {len(by_file)}")
before = {"all": 5431, "instrument": 2142, "vnv": 448, "others": 2841}
now = {"all": len(every), "instrument": instrument, "vnv": of_vnv, "others": others}
for document in ("CLAUDE.md", "README.rst", "CHANGELOG.rst", "docs/validation.md", "docs/model.md"):
    path = Path(document)
    text = path.read_text(encoding="utf-8")
    made = text if document != "CHANGELOG.rst" else text
    for key, old in before.items():
        for number, new in ((str(old), str(now[key])), (f"{old:,}", f"{now[key]:,}")):
            if document == "CHANGELOG.rst":
                head, rest = made.split("\n - ", 2)[0:2], made.split("\n - ", 2)[2]
                first = "\n - ".join(head)
                first, count = re.subn(rf"\b{number}\b(?= tests| of them)", new, first)
                made = first + "\n - " + rest
            else:
                made, count = re.subn(rf"(?<![\d.,]){number}(?![\d.,]\d|\d)(?=[\s)]*(?:tests|of the instrument|are of|\)|of the))", new, made)
            if count:
                print(f"{document}: {number} -> {new}, {count} times")
    if document == "docs/validation.md":
        for file, count in by_file.items():
            row = re.search(rf"^\| `{re.escape(file)}` \| (\d+) \|", made, re.M)
            if row and int(row.group(1)) != count:
                print(f"  row of {file}: {row.group(1)} -> {count}")
                made = made.replace(row.group(0), f"| `{file}` | {count} |")
    if write:
        path.write_text(made, encoding="utf-8")
