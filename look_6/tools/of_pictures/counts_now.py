"""Counts for the documents: parameters of the beds by family, forms, fields and numbers of the matched preset."""
import dataclasses, sys
from vivarium_eye_vessels.retina import bed_params, layers, geometry, plexus
from vivarium_eye_vessels.octa import presets
P = bed_params.PARAMS
def numbers(v):
    return sum(numbers(x) for x in v) if isinstance(v, (list, tuple)) else 1
print("bed", len(P), sum(numbers(v) for v in P.values()), "layers", len(layers.LAYER_PARAMS))
fam = lambda *p: [n for n in P if n.startswith(p)]
print("side_tree_", len(fam("side_tree_")), "line_", len(fam("line_")), "superficial_patch_", len(fam("superficial_patch_")), "crown_", len(fam("crown_")), "downhill_", len(fam("downhill_")))
two = fam("middle_", "deep_line_", "deep_edge_", "deep_patch_", "deep_rim_", "deep_drain_", "deep_sway_", "deep_held_um", "deep_points_", "deep_crowns_")
print("two deeper", len(two), len([n for n in two if not n.startswith(("deep_points_", "deep_crowns_"))]))
rest = [n for n in P if n not in two and not n.startswith(("side_tree_", "line_", "superficial_patch_", "crown_", "downhill_"))]
print("rest", len(rest))
def flat(v, name=""):
    if dataclasses.is_dataclass(v):
        out = {}
        for f in dataclasses.fields(v):
            out.update(flat(getattr(v, f.name), f"{name}.{f.name}"))
        return out
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            out.update(flat(x, f"{name}.{k}"))
        return out
    if isinstance(v, (list, tuple)):
        out = {}
        for i, x in enumerate(v):
            out.update(flat(x, f"{name}[{i}]"))
        return out
    return {name: v}
a, b, c = (flat(presets.PRESETS[n]) for n in ("plex_3mm", "plex_3mm_matched", "plex_3mm_export"))
def isnumber(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
changed = [k for k in b if k in a and a[k] != b[k]]
new = [k for k in b if k not in a]
gone = [k for k in a if k not in b]
print("matched against plex_3mm: changed", len(changed), "new", len(new), "gone", len(gone))
print("  numbers changed", sum(isnumber(b[k]) for k in changed), "new numbers", sum(isnumber(b[k]) for k in new))
for k in changed: print("   c", k, a[k], "->", b[k])
for k in new: print("   n", k, b[k])
ch = [k for k in c if k in b and b[k] != c[k]]
print("export against matched: changed", len(ch), "new", len([k for k in c if k not in b]))
print("settable", len(P) + len(layers.LAYER_PARAMS) + len(plexus.PARAMS) + len(geometry.GEOMETRY_PARAMS))
