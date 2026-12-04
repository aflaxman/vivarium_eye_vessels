"""One model specification per variant: the shipped specification of my copy of the package with the variant's
parameters under retinal_vasculature.plexus and without a window.   py.sh code/mkspec.py U Bs"""
import sys

import yaml

from common import HERE, variant

shipped = HERE / "src/vivarium_eye_vessels/model_specifications/model_spec.yaml"
for name in sys.argv[1:]:
    spec = yaml.safe_load(shipped.read_text())
    spec["configuration"]["retinal_vasculature"]["plexus"].update(variant(name))
    spec["configuration"]["vessel_visualizer"]["open_window"] = False
    out = HERE / "specs" / f"{name}.yaml"
    out.write_text(yaml.safe_dump(spec, sort_keys=False))
    print(out, variant(name))
