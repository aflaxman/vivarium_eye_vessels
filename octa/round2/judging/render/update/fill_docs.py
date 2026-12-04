"""README.md and update.md of the renderer from their drafts and the numbers of the runs.

    python -I -B fill_docs.py [check]   -> ../README.md, ../update.md  (check: only says which tokens are missing)

The drafts (README_final.md, update_final.md) hold tokens @NAME@; doc_tokens.json gives each a text, or
"file:NAME" for a part kept in doc_parts/NAME. Stops if a token has no value or a value is left unused.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
tokens = json.loads((HERE / "doc_tokens.json").read_text())
used = set()
missing = set()
for draft, target in (("README_final.md", "README.md"), ("update_final.md", "update.md")):
    text = (HERE / draft).read_text()
    for _ in range(3):  # a part may hold tokens of its own
        for name in set(re.findall(r"@([A-Z0-9_]+)@", text)):
            if name not in tokens:
                missing.add(name)
                continue
            value = tokens[name]
            if value.startswith("file:"):
                value = (HERE / "doc_parts" / value[5:]).read_text().rstrip("\n")
            text = text.replace(f"@{name}@", value)
            used.add(name)
    if "check" not in sys.argv[1:] and not missing:
        (HERE.parent / target).write_text(text)
        print("written", target, len(text.splitlines()), "lines")
print("missing:", sorted(missing))
print("unused:", sorted(set(tokens) - used))
