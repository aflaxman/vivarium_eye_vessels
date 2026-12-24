"""The kits of the last two blind tests: whole pictures of the eyes 132 to 140, upper layer (whole_15) and deep layer (deep_6)."""
import json, shutil
from pathlib import Path
T = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"); P = T / "port/fin2"; P.mkdir(exist_ok=True)
for e in range(132, 141):
    for t in (".png", ".export.png", "_deep.png", "_deep.export.png"): shutil.copy(f"/dev/shm/look2/fin2/fin_{e}{t}", P / f"fin_{e}{t}")
for old, new, seed, tail in (("spec_whole_14.json", "spec_whole_15.json", 20261421, ""), ("spec_deep_5.json", "spec_deep_6.json", 20261422, "_deep")):
    s = json.loads((T / old).read_text()); s["seed"] = seed; s["simulated"] = {f"fin2_{e}": str(P / f"fin_{e}{tail}.png") for e in range(132, 141)}; (T / new).write_text(json.dumps(s, indent=1)); print(new, s["readers"], s["simulated_a_reader"], len(s["real"]), len(s["simulated"]))
