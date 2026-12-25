"""The kit of the deep test 8: eyes 150 to 158 with the two-layer bed, the loss with its power and the grey under wide vessels."""
import json, shutil
from pathlib import Path
T = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"); P = T / "port/fin4"; P.mkdir(exist_ok=True)
for e in range(150, 159):
    for t in (".png", ".export.png", "_deep.png", "_deep.export.png"): shutil.copy(f"/dev/shm/look2/fin4/fin4_{e}{t}", P / f"fin4_{e}{t}")
s = json.loads((T / "spec_deep_6.json").read_text()); s["seed"] = 20261424; s["readers"] = 6; s["simulated"] = {f"fin4_{e}": str(P / f"fin4_{e}_deep.png") for e in range(150, 159)}; (T / "spec_deep_8.json").write_text(json.dumps(s, indent=1)); print(s["readers"], s["simulated_a_reader"], len(s["real"]), len(s["simulated"]))
