"""(second agent) The tables of work/tables_holes.md (jb_holetables.py) that the findings carry; the rest stays in that file.  python jc_holes_extract.py"""
from pathlib import Path
J = Path(__file__).resolve().parent.parent
text = (J / "work" / "tables_holes.md").read_text().split("\n")
sections, cur = [], None
for line in text:
    if line.startswith("**"):
        cur = [line]; sections.append(cur)
    elif cur is not None:
        cur.append(line)
keep = {
    "**What each view holds**": None,
    "**The largest circle that holds no vessel of the view**": None,
    "**A large circle that only one state has**": None,
    "**Deficits by the rule of 30 um: the share": None,
    "**Deficits by the rule of 30 um: the mean of the ten largest": None,
    "**Deficits above 28,000 um2": None,
    "**Closed spaces between vessels within 1 mm": lambda row: row.startswith("| slab |") or row.startswith("| bed1 |"),
    "**The ten and the twenty largest spaces": None,
    "**Mean area (um2) and mean width": lambda row: row.startswith("| slab15 |") or row.startswith("| slab |"),
    "**The rule of two standard deviations**": lambda row: (row.startswith("| slab15 |") or row.startswith("| slab |")) and "its own eyes" in row,
}
out = [text[0], ""]
for sec in sections:
    for key, flt in keep.items():
        if sec[0].startswith(key):
            rows = [l for l in sec if l.strip()]
            head = [l for l in rows[:3]]
            body = rows[3:]
            if flt is not None:
                body = [l for l in body if not l.startswith("|") or flt(l)]
            out += [head[0], ""] + head[1:] + body + [""]
print("\n".join(out))
