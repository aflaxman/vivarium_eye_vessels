"""What of the built core breaks when interchange carries the twelve roles of capillary
specification 3 (its section 1.3) in place of the thirteen of the base?  The tables are
swapped in memory; no file is changed."""
import sys, importlib
import numpy as np
from vivarium_eye_vessels.retina import interchange as fmt
A, V, C = 1, 2, 3
port = (
    ("kept segment of the node table", (A, V), (1,)),
    ("stem", (A, V), (1,)),
    ("arteriole of a bed", (A,), (0, 1, 2, 3)),
    ("venule of a bed", (V,), (0, 1, 2, 3)),
    ("arteriole between beds", (A,), (4,)),
    ("venule between beds", (V,), (4,)),
    ("collecting venule of the deep bed", (V,), (3,)),
    ("capillary of a bed", (C,), (1, 2, 3)),
    ("terminal ring", (C,), (1,)),
    ("innermost capillary of a deeper bed", (C,), (2, 3)),
    ("radial capillary of the nerve fibre layer", (C,), (0,)),
    ("capillary between beds", (C,), (4,)),
)
fmt.ROLES = tuple(n for n, _, _ in port)
fmt.ROLE_KINDS = tuple(k for _, k, _ in port)
fmt.ROLE_BEDS = tuple(b for _, _, b in port)
fmt.TREE_ROLES = (0, 1); fmt.PATHWAY_ROLES = (1, 2, 3, 4, 5, 6); fmt.RING_ROLE = 8

from vivarium_eye_vessels.octa import scene
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.vnv import octa_measures as om
# 1. the phantoms of the measures
nodes, segments, meta, _ = om.parallel_vessels([6.5, 45.0], 1.0, 10.0)
print("phantom: roles written", sorted(set(segments["role"])), "-> names", [fmt.ROLES[r] for r in sorted(set(segments["role"]))])
scene.check_network(nodes, segments, meta); print("phantom: check_network accepts it")
try:
    fmt.validate(nodes, segments, meta); print("phantom: interchange.validate (old checks, new tables) passes")
except Exception as e:
    print("phantom: validate:", str(e)[:200])
# 2. the adapter on a cached legacy network
import pandas as pd, json, pathlib
d = pathlib.Path.home() / ".cache/vivarium_eye_vessels/octa_gate"
n = pd.read_parquet(d / "units_2001_3_nodes.parquet"); s = pd.read_parquet(d / "units_2001_3_segments.parquet"); m = json.loads((d / "units_2001_3.json").read_text())
n2, s2, m2, surf = scene.legacy_network(n, s, m)
print("legacy_network: roles written", sorted(set(s2["role"])), "roles in meta", len(m2["roles"]))
# 3. a network of twelve roles under the THIRTEEN roles of the base (tables swapped back)
importlib.reload(fmt)
segments12 = segments.copy(); meta12 = dict(meta); meta12["roles"] = [n for n, _, _ in port]
scene.check_network(nodes, segments12, meta12); print("base tables installed, network with 12 role names: check_network accepts it")
made = scene.build_scene(nodes, segments12, meta12, scene.flat(scene.FLAT_DEPTHS_UM), scene.Preset.__mro__[0] and __import__("dataclasses").replace(PRESETS["angiovue_3mm"], field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100))
print("  and a scene is built:", made.counts["segments_in_field"], "pieces")
# 4. the helpers of the tests
fmt.ROLES = tuple(n for n, _, _ in port)
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/tests")
try:
    import octa_helpers
    print("tests/octa_helpers.py imports")
except Exception as e:
    print("tests/octa_helpers.py does not import:", type(e).__name__, str(e)[:120])
