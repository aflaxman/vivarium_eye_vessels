"""Fill the numbers of the section on misses from measured.json.

    python fill_misses.py MISSES_TEMPLATE.md MEASURED.json OUT.md
"""

import json
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text()
m = json.loads(Path(sys.argv[2]).read_text())
rows = {(r["quantity"], r["device"]): r for r in m["rows"]}


def pair(quantity: str, device: str, digits: int = 2) -> tuple[float, float]:
    r = rows[(quantity, device)]
    return round(r["real"], digits), round(r["rendered"], digits)


def against(quantity: str, device: str, digits: int = 2) -> str:
    real, rendered = pair(quantity, device, digits)
    return f"{rendered:g} against {real:g}"


copy = "copy of wide superficial vessels in the deep slab / their own contrast (device's removal)"
lumen = m["lumen_experiment"]
keys = list(lumen)
lines = m["motion_lines"]
rendered = [lines[n]["rendered_row_events_per_picture"] for n in lines]
real = [lines[n]["real_row_events_per_picture"] for n in lines]
fill = {
    "@@AV_ZONE_REAL@@": f"{m['devices']['angiovue_3mm']['slabs']['superficial']['background.mean']['real']:.1f}",
    "@@T6_COPY@@": against(copy, "Triton 6 mm"),
    "@@P6_COPY@@": against(copy, "PLEX 6 mm"),
    "@@P_LAG1@@": against("grain of wide vessels: autocorrelation at 1 px", "PLEX 3 mm, superficial"),
    "@@T_LAG1@@": against("grain of wide vessels: autocorrelation at 1 px", "Triton 3 mm, superficial"),
    "@@P_ANISO@@": against("spectrum, rows against columns at high frequency", "PLEX 3 mm, superficial"),
    "@@P6_EDGE@@": against("edge of wide vessels, 20 to 80 % (um)", "PLEX 6 mm, superficial", 0),
    "@@LINES@@": f"{min(rendered):.1f} to {max(rendered):.1f} against {min(real):.1f} to {max(real):.1f}",
    "@@LUMEN_A@@": f"{lumen[keys[0]]['superficial']['grey.p50']:.0f}",
    "@@LUMEN_B@@": f"{lumen[keys[1]]['superficial']['grey.p50']:.0f}",
    "@@ROSE_THIN@@": f"{m['labels_on_standin']['rose_thin_mm_per_mm2']:.1f}",
    "@@ROSE_THICK@@": f"{m['labels_on_standin']['rose_thick_mm_per_mm2']:.1f}",
}
for key, value in fill.items():
    assert key in text, key
    text = text.replace(key, value)
assert "@@" not in text, [t for t in text.split() if "@@" in t]
Path(sys.argv[3]).write_text(text)
print(fill)
