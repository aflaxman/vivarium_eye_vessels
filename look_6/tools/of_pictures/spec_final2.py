"""The two kits of the blind test of the version that goes into the package next: the same published pictures as
at the test of 28 December, nine simulated eyes that nobody has looked at."""
import json
from pathlib import Path

S = Path("SCRATCH")
EYES = (432, 433, 435, 438, 439, 440, 449, 457, 458)
for layer, seed, tail in (("deep", 20261681, "_deep"), ("up", 20261682, "")):
    spec = json.loads((S / f"kits_keys/spec_final_{layer}.json").read_text(encoding="utf-8"))
    spec["seed"] = seed
    spec["versions"] = {"F": {str(eye): f"/dev/shm/d/final2/pk_{eye}{tail}.png" for eye in EYES}}
    for name, picture in {**spec["real"], **spec["versions"]["F"]}.items():
        assert Path(picture).is_file(), picture
    (S / f"kits_keys/spec_final2_{layer}.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
    print(layer, seed, len(spec["versions"]["F"]), "eyes", spec["of_each"], "of each for a reader")
