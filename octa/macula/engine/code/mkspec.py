"""Write the model specification of a variant: the shipped model_spec.yaml of the copy with the variant's
parameters under retinal_vasculature.plexus and .geometry, and no window.

    py.sh code/mkspec.py NAME [NAME ...]  -> variants/specs/NAME.yaml
"""
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
shipped = HERE / "src/vivarium_eye_vessels/model_specifications/model_spec.yaml"
for name in sys.argv[1:]:
    variant = json.loads((HERE / "variants" / f"{name}.json").read_text())
    spec = yaml.safe_load(shipped.read_text())
    section = spec["configuration"]["retinal_vasculature"]
    for part in ("plexus", "geometry"):
        for key, value in (variant.get(part) or {}).items():
            section.setdefault(part, {})[key] = value
    spec["configuration"]["vessel_visualizer"]["open_window"] = False
    out = HERE / "variants" / "specs" / f"{name}.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"# {name}: {variant.get('note', '')}\n" + yaml.safe_dump(spec, sort_keys=False))
    print(out)
