"""Print the rows of measured.json that go into the summary of the design (one line each)."""

import json
import sys
from pathlib import Path

m = json.loads(Path(sys.argv[1]).read_text())
rows = {(r["quantity"], r["device"]): r for r in m["rows"]}
THREE = ["AngioVue 3 mm", "Triton 3 mm", "PLEX 3 mm"]
SIX = ["AngioVue HD 6 mm", "Triton 6 mm", "PLEX 6 mm"]
zone = "background of the avascular zone / grey of wide superficial vessels, {}"
copy = "copy of wide superficial vessels in the deep slab / their own contrast ({})"
corr = "correlation of the deep slab with the superficial outside the zone ({}; pattern-dependent)"
pick = []
for d in THREE:
    pick += [(zone.format("mean"), d + ", superficial"), (zone.format("mean"), d + ", deep"), (zone.format("SD"), d + ", deep")]
pick += [(zone.format("SD"), "AngioVue 3 mm, superficial"), ("share of black pixels in the zone", "AngioVue 3 mm, superficial")]
for d in THREE:
    pick += [("grey level, median (pattern-dependent)", d + ", superficial"), ("grey level, 99th percentile", d + ", superficial")]
for d in THREE + SIX:
    pick += [("width at half height across capillaries, median (um)", d + ", superficial")]
for d in THREE + ["PLEX 6 mm"]:
    pick += [("edge of wide vessels, 20 to 80 % (um)", d + ", superficial")]
for d in THREE:
    pick += [("smallest width at half height in a picture (um)", d + ", superficial"), ("peak of thin vessels / plateau", d + ", superficial"),
             ("brightness / plateau of vessels of apparent width 22-30 um", d + ", superficial"),
             ("grain of the background: autocorrelation at 1 px (rows and columns)", d + ", deep"),
             ("grain of wide vessels: SD of grey / plateau", d + ", superficial"), ("grain of wide vessels: autocorrelation at 2 px", d + ", superficial")]
pick += [(copy.format("no removal"), "AngioVue HD 6 mm"), (corr.format("no removal"), "AngioVue HD 6 mm")]
for d in THREE + ["Triton 6 mm", "PLEX 6 mm"]:
    pick += [(copy.format("device's removal"), d)]
for d in THREE:
    pick += [(corr.format("device's removal"), d)]
for d in THREE:
    pick += [("line events along rows per picture (16 rendered scans)", d + ", superficial"), ("bright line events: excess / (plateau - background), median", d + ", superficial")]
pick += [("spectrum, rows against columns at high frequency", "PLEX 3 mm, superficial")]
bench = [r for r in m["rows"] if r.get("note") and ("201" in r["note"] or "202" in r["note"])]
out = []
for key in pick:
    r = rows.get(key)
    if r is None:
        print("MISSING", key, file=sys.stderr)
        continue
    out.append(r)
out += bench


def text(v) -> str:
    if v is None:
        return "-"
    return f"{v:.3g}" if isinstance(v, float) else str(v)


for r in out:
    quantity = r["quantity"] + (f" [{r['note']}]" if r.get("note") and "20" in r["note"] else "")
    print(json.dumps({"quantity": quantity, "device": r["device"], "real": text(r["real"]), "rendered": text(r["rendered"]), "verdict": r["verdict"]}))
print(len(out), "rows", file=sys.stderr)
