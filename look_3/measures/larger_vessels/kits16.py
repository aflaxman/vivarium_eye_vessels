"""The kit of the early deep test 7: eyes 141 to 149 with the two-layer bed and the veil."""
import json, shutil
from pathlib import Path
T = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"); P = T / "port/fin3"; P.mkdir(exist_ok=True)
for e in range(141, 150):
    for t in (".png", ".export.png", "_deep.png", "_deep.export.png"): shutil.copy(f"/dev/shm/look2/fin3/fin3_{e}{t}", P / f"fin3_{e}{t}")
s = json.loads((T / "spec_deep_6.json").read_text()); s["seed"] = 20261423; s["readers"] = 3; s["simulated"] = {f"fin3_{e}": str(P / f"fin3_{e}_deep.png") for e in range(141, 150)}; (T / "spec_deep_7.json").write_text(json.dumps(s, indent=1)); print(s["readers"], s["simulated_a_reader"], len(s["real"]), len(s["simulated"]))
