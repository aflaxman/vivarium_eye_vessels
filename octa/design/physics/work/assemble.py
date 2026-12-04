"""Put design.md together: the template, the cost measured by the bench, the tables of the
measurements and the hand-written section on misses.

    python assemble.py TEMPLATE.md TABLE.md MISSES.md TESTS.json OUT.md
"""

import json
import re
import sys
from pathlib import Path

template, table, misses, tests, out = (Path(p) for p in sys.argv[1:6])
cost = json.loads(tests.read_text())["cost"]


def span(names: list[str], key: str, step: float = 1.0, digits: int = 0) -> str:
    values = [cost[n][key] for n in names]
    low, high = step * round(min(values) / step), step * round(max(values) / step)
    return f"{low:.{digits}f} to {high:.{digits}f}"


three, six = ["angiovue_3mm", "triton_3mm", "plex_3mm"], ["angiovue_6mm_hd", "triton_6mm", "plex_6mm"]
text = (
    "Cost on the stand-in eyes (one process on a shared machine): `render` for three slabs (four pictures, the deep "
    f"complex also without removal) takes {span(three, 'render_seconds')} s at 3 mm (16,800 segments) and "
    f"{span(six, 'render_seconds')} s at 6 mm (61,600 segments); their labels take {span(three, 'label_seconds', 0.1, 1)} s and "
    f"{span(six, 'label_seconds', 0.1, 1)} s. Peak memory: {span(three, 'peak_rss_mb', 10)} MB at 3 mm, "
    f"{span(six, 'peak_rss_mb', 10)} MB at 6 mm. The response table of the labels takes half a minute per preset, once."
)
body = template.read_text().replace("@@COST@@", text).replace("@@TABLE@@", table.read_text().strip()).replace("@@MISSES@@", misses.read_text().strip())
out.write_text(body)
words = [t for t in body.split() if re.search(r"[A-Za-z0-9]", t)]
print(out, "words with letters or digits:", len(words), "| all tokens:", len(body.split()))
