"""Count, in the raters' one-line reasons, how often each fault is named, per instrument, preset and slab.

A fault is named in a rating when the reason matches one of its patterns (case-insensitive). The
patterns were written after reading all 216 reasons; they are listed in the output. A count is the
number of ratings (of 18 per cell: 6 tiles x 3 raters) and, in brackets, of tiles (of 6) where at least
one rater names the fault.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

res = json.loads(Path(sys.argv[1]).read_text())
rows = [r for r in res["rows"]]

FAULTS = {
    # faults of the vessels (the network)
    "V1 bed drawn as closed cells of one size (honeycomb, foam, polygons, net)": r"honeycomb|foam|closed|polygon|bubble|puzzle|crackle|cells|tiling|voronoi|net\b|lace",
    "V2 trunks: too many, one width, no taper, cross, loop, spokes": r"trunks? (of|that|too|sweep|cross|loop|stop|end|lie|from all)|spokes?\b|loop(s|ing)?\b|cross(es|ing)? (each|freely|and)|one width|constant width|too many|run in pairs|end blind|stop blind",
    "V3 border of the zone drawn: one line, double ring, clean polygon, clean rim": r"ring|rim|outline|border|bordered|contour|polygonal zone|clean oval",
    "V4 stars with straight spokes at nodes (deep)": r"star|asterisk|straight spokes",
    "V5 no order: nothing between trunk and capillary, no capillary-free bands, no fans or lobules": r"no step|nothing between|no capillary-free|no fans|no lobules|second layer|no order|hierarchy|fans or",
    "V6 capillaries as loose hairs or strands that cross without joining": r"hair|strand|wool|spaghetti|fibres|tangle",
    # faults of the picture (the instrument)
    "P1 bed too dim, too sparse or missing": r"faint|dim\b|dimmer|too dim|absent|invisible|missing|sparse|no capillaries|nearly absent|haze|wisps|no bed|no plexus|no mesh|no capillary bed|half the stroke|fragments|scratches|almost nothing|trunks only|trunks alone|spokes only",
    "P2 bed too bright, too dense, thin vessels as bright as trunks": r"as bright as|as white as|too dense|over-dense|twice too dense|too full|half the field|60 %|far too much|solid white|equally bright|one brightness|no brighter than",
    "P3 lines smooth, of one width and brightness; no grain on the vessels": r"smooth|one line width|single line width|even line|even lines|even width|of one width|one brightness|even brightness|antialiased|no grain|without speckle|flat ribbons?|tubes?|unbroken|continuous|clean edges|too clean",
    "P4 grain or dots laid beside the lines; salt; noise confined to a disc or pad in the zone": r"salt|dots?\b|dotted patch|disc of|noise disc|central disc|noise pad|pad\b|dot noise|sprinkled|single-pixel|woven|weave inside|striped weave|stripe weave|regular dashes|streak|hatched|dashes",
    "P5 stripe or row noise over the whole field (banding)": r"stripe noise|striped|corduroy|row noise|banding|banded|stripe texture|weave of row|row-noise|even weave",
    "P6 line faults as full-width hairlines that leave the vessels unchanged": r"hairline|hair-thin|full-width|full width|ruler|row line|straight white line|bright row|drawn line|one thin",
    "P7 regular beads (pearls) along wide vessels": r"pearl|bead|ladder rungs|banded trunks|bead bands|cross-banding",
    "P8 superficial trunks as smooth grey bands, glows or ghosts in the deep slab": r"ghost|glow|lighter bands?|lighter grey|grey bands?|trunk bands|second layer|bands where",
    "P9 zone: clean black, or lighter than its surroundings, or too wide and empty": r"clean black|pure black|black ground|black centre|lighter than|lighter pad|empty centre|empty zone|too wide|far too wide|1\.[0-9] mm wide|hole without|centre is dark|large empty|big dark zone",
    "G1 grain judged instrument-like or about right (praise)": r"instrument-like|grain is good|grain is plausible|about right|ground is right|grainy ground is right",
}

cells = defaultdict(list)
for r in rows:
    if r["source"] == "real":
        continue
    cells[(r["source"], r["preset"], r["slab"])].append(r)

order = [(s, p, sl) for sl in ("superficial", "deep") for p in ("triton_3mm", "plex_3mm") for s in ("physics", "export")]
out = {"patterns": FAULTS, "cells": [f"{s} {p} {sl}" for s, p, sl in order], "counts": {}}
for name, pat in FAULTS.items():
    rx = re.compile(pat, re.I)
    line = []
    for cell in order:
        hits = [r for r in cells[cell] if rx.search(r["why"])]
        line.append((len(hits), len({h["tile"] for h in hits})))
    out["counts"][name] = line
    print(f"{name[:74]:74s} " + "  ".join(f"{a:2d}({b})" for a, b in line))
# the same, pooled over presets and slabs, by instrument
print()
pooled = {}
for name, pat in FAULTS.items():
    rx = re.compile(pat, re.I)
    d = {}
    for s in ("physics", "export"):
        hits = [r for r in rows if r["source"] == s and rx.search(r["why"])]
        d[s] = (len(hits), len({h["tile"] for h in hits}))
    hits = [r for r in rows if r["source"] == "real" and rx.search(r["why"])]
    d["real"] = (len(hits), len({h["tile"] for h in hits}))
    pooled[name] = d
    print(f"{name[:74]:74s} physics {d['physics'][0]:2d}/72 ({d['physics'][1]}/24)  export {d['export'][0]:2d}/72 ({d['export'][1]}/24)  real {d['real'][0]:2d}/72")
out["pooled"] = pooled
Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
print("cells:", out["cells"])
