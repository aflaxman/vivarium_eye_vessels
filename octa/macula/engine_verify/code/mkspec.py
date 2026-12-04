"""Write the two model specifications of the verification from the shipped one of the patched copy:
specs/base.yaml (no new parameter set) and specs/best.yaml (the study's best variant, read from its file).
Both without a window."""
import yaml
from common import HERE, best_variant

shipped = HERE / "src/vivarium_eye_vessels/model_specifications/model_spec.yaml"
for name, extra in (("base", {}), ("best", best_variant())):
    spec = yaml.safe_load(shipped.read_text())
    spec["configuration"]["retinal_vasculature"]["plexus"].update(extra)
    spec["configuration"]["vessel_visualizer"]["open_window"] = False
    out = HERE / "specs" / f"{name}.yaml"
    out.write_text(yaml.safe_dump(spec, sort_keys=False))
    print(out, extra)
