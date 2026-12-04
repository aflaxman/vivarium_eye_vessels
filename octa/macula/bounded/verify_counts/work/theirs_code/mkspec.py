"""Write one model specification per variant from the shipped one of my copy of the package: specs/NAME.yaml,
the shipped specification with the variant's parameters under retinal_vasculature.plexus and without a window
(as the check's mkspec.py does)."""
import sys

import yaml

from common import HERE, variant

shipped = HERE / "src/vivarium_eye_vessels/model_specifications/model_spec.yaml"
(HERE / "specs").mkdir(exist_ok=True)
for name in sys.argv[1:]:
    spec = yaml.safe_load(shipped.read_text())
    spec["configuration"]["retinal_vasculature"]["plexus"].update(variant(name))
    spec["configuration"]["vessel_visualizer"]["open_window"] = False
    out = HERE / "specs" / f"{name}.yaml"
    out.write_text(yaml.safe_dump(spec, sort_keys=False))
    print(out, variant(name))
