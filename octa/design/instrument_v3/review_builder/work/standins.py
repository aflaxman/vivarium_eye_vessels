import sys, importlib.util
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/tests")
import octa_helpers as h
from vivarium_eye_vessels.retina import interchange as branch_format
from vivarium_eye_vessels.vnv import octa_measures as om
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.scene import build_scene, check_network
spec = importlib.util.spec_from_file_location("interchange_dev", "interchange_3cbe420.py")
dev_format = importlib.util.module_from_spec(spec); spec.loader.exec_module(dev_format)

def verdict(fmt, nodes, segments, meta):
    try:
        fmt.validate(nodes, segments, meta)
        return "passes"
    except Exception as error:
        return f"refused: {str(error)[:160]}"

nets = {
    "gate_network (10.1 a)": h.gate_network(),
    "little_eye": h.little_eye(),
    "bench phantom parallel_vessels": om.parallel_vessels([10.0, 20.0, 40.0, 60.0], 3.0, 10.0)[:3],
    "bench empty_field": om.empty_field(3.0),
}
for name, (nodes, segments, meta) in nets.items():
    print(name)
    print("   check_network (instrument):", end=" ")
    try:
        check_network(nodes, segments, meta); print("accepted")
    except Exception as e:
        print("refused", str(e)[:120])
    print("   interchange.validate (branch):", verdict(branch_format, nodes, segments, meta))
    print("   interchange.validate (3cbe420):", verdict(dev_format, nodes, segments, meta))
    print("   columns:", list(segments.columns), "| strand>=0:", int((segments['strand'] >= 0).sum()), "tree_segment>=0:", int((segments['tree_segment'] >= 0).sum()), "| rows", len(segments), "| meta keys", sorted(meta))
nodes, segments, meta = nets["gate_network (10.1 a)"]
made = build_scene(nodes, segments, meta, h.FLAT, PRESETS["angiovue_3mm"])
print("gate: pieces", len(segments), "in scene", made.counts)
length = np.hypot(*(nodes[["x","y"]].to_numpy()[segments["a"]] - nodes[["x","y"]].to_numpy()[segments["b"]]).T)
print("gate piece length max um", 1000 * length.max())
print("TREE_ROLES in branch", branch_format.TREE_ROLES, "dev", dev_format.TREE_ROLES, "ROLES equal", branch_format.ROLES == dev_format.ROLES, len(dev_format.ROLES))
print("DESCRIPTION_KEYS", len(dev_format.DESCRIPTION_KEYS), list(dev_format.DESCRIPTION_KEYS))
# the role that the lookup of 2.1 finds under the base's tables
first = [i for i, (k, b) in enumerate(zip(dev_format.ROLE_KINDS, dev_format.ROLE_BEDS)) if k == (dev_format.CAPILLARY,) and dev_format.SUPERFICIAL in b]
print("roles whose only kind is capillary and whose beds hold the superficial bed (base):", first)
