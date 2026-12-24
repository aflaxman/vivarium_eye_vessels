"""The calm of the lines at the inner edge, onto a copy of the package: python patch_calm.py ROOT"""
import sys
R = sys.argv[1] + "/vivarium_eye_vessels/retina/"


def put(f, pairs):
    t = open(R + f).read()
    for a, b in pairs:
        assert t.count(a) == 1, (f, t.count(a), a[:80]); t = t.replace(a, b)
    open(R + f, "w").write(t)


put("lines.py", [('''    around_mm: float = 0.639  # outside the edge, over which that weight fades
''', '''    around_mm: float = 0.639  # outside the edge, over which that weight fades
    edge_calm: float = 0.0  # share of their straying that the ways do without at the edge
    edge_calm_mm: float = 0.35  # outside the edge, over which it comes back
'''), ('''    outside: Field | None,
    rule: Rule,
) -> np.ndarray:
    """The angle of the lines in the cells of the fine lattice (radians, from +x towards
    +y), with what they stray over a long way and over a short one."""
    angle = _on_the_fine(_directions(key, guides, coarse, outside, rule), coarse, fine)
    angle = angle + math.radians(rule.wander_deg) * _noise_over(
        key, "line_wander", rule.wander_lengths, fine
    )
    return angle + math.radians(rule.wiggle_deg) * _noise_over(
        key, "line_wiggle", rule.wiggle_lengths, fine
    )
''', '''    outside: Field | None,
    edge: _Edge | None,
    rule: Rule,
) -> np.ndarray:
    """The angle of the lines in the cells of the fine lattice (radians, from +x towards
    +y), with what they stray over a long way and over a short one, which is less by
    ``edge_calm`` at the inner edge."""
    angle = _on_the_fine(_directions(key, guides, coarse, outside, rule), coarse, fine)
    strays = np.ones(fine.shape)
    if edge is not None and rule.edge_calm > 0.0:
        beyond = np.maximum(edge.outside, 0.0) / rule.edge_calm_mm
        strays = 1.0 - rule.edge_calm * np.exp(-(beyond**2))
    angle = angle + strays * math.radians(rule.wander_deg) * _noise_over(
        key, "line_wander", rule.wander_lengths, fine
    )
    return angle + strays * math.radians(rule.wiggle_deg) * _noise_over(
        key, "line_wiggle", rule.wiggle_lengths, fine
    )
'''), ('''    angle = _angles(key, guides, coarse, fine, outside, rule)
    edge = _edge_of(outside, fine, rule)
''', '''    edge = _edge_of(outside, fine, rule)
    angle = _angles(key, guides, coarse, fine, outside, edge, rule)
''')])
t = open(R + "lines.py").read()
i, j = t.index("def _angles("), t.index("# the lines: how far apart, how closely they keep to their directions, and the ridges")
k = t.index("@dataclass(frozen=True, eq=False)\nclass _Edge:"); e = t.index("def _edge_of(")
edge_class = t[k:e]; t = t[:k] + t[e:]; t = t.replace("def _angles(", edge_class + "def _angles(", 1); open(R + "lines.py", "w").write(t)
put("bed_params.py", [('''    line_around_mm=0.639,
''', '''    line_around_mm=0.639,
    # share of their straying, over the long way and over the short one, that the directions
    # do without at the edge of the avascular zone, and mm outside it over which it comes back
    line_edge_calm=0.7,
    line_edge_calm_mm=0.35,
'''), ('''    deep_line_edge_level=0.3,
''', '''    deep_line_edge_level=0.3,
    # share of their straying that the directions do without at the inner edge of the bed
    deep_line_edge_calm=0.0,
''')])
put("lines.py", [('''        "around_mm",
        "piece",
''', '''        "around_mm",
        "edge_calm_mm",
        "piece",
''')])
t = open(R + "lines.py").read(); i = t.index("_SHARES = ("); j = t.index(")", i); assert '"edge_calm"' not in t[i:j]; t = t[:i] + t[i:].replace("_SHARES = (\n", '_SHARES = (\n    "edge_calm",\n', 1); open(R + "lines.py", "w").write(t)
