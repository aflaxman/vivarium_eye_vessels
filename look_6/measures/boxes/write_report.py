"""report.md: report_text.md with the tables that tables.py makes of the stored results."""
import contextlib
import io
import json
import re

import fields_of as f
import tables


def of(part):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        part()
    return [line for line in out.getvalue().splitlines() if line.startswith("|")]


one = of(tables.first)
two = of(tables.second)
three = [re.sub(r"2\.2e\+02 %", "220 %", line) for line in of(tables.third)]
three = [re.sub(r"; [\d,]+ of [\d,]+ pieces", "", line) for line in three]
three = [line.replace("| 5 about the fovea", "| five within 3 mm of the fovea").replace("| 2 on the nerve head", "| two on the nerve head").replace("| 7 6 mm and more from the fovea", "| seven 6 mm and more from the fovea").replace("| 14 all", "| all fourteen") for line in three]
four = of(tables.fourth)
text = open(f.HERE + "/report_text.md").read()
for mark, lines in (("TABLE1", one), ("TABLE2", two), ("TABLE3", three), ("TABLE4", four)):
    assert text.count(f"@@{mark}@@") == 1, mark
    text = text.replace(f"@@{mark}@@", "\n".join(lines))
left = re.findall(r"@@\w+@@", text)
print("left open:", left or "nothing")
open(f.HERE + "/report.md", "w").write(text)
print(len(text), "characters")
