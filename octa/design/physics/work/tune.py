"""Quick tuning runs: one eye, selected measurements for one preset with overrides."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import compare, measure_render, octa_instrument as oi
real = json.load(open(Path(__file__).resolve().parent / "real_measures.json"))
preset = oi.PRESETS[sys.argv[1]]
overrides, eyes, seeds, floor = {}, (("eye2001_3mm",) if preset.field_mm < 4 else ("eye2001_6mm",)), (1,), None
for item in sys.argv[2:]:
    k, v = item.split("=")
    if k == "eyes": eyes = tuple(v.split(",")); continue
    if k == "seeds": seeds = tuple(int(x) for x in v.split(",")); continue
    if k == "pit_floor": floor = float(v); continue
    current = getattr(preset, k)
    overrides[k] = type(current)(v) if not isinstance(current, tuple) else tuple(float(x) for x in v.split(","))
if floor is not None:
    original = measure_render.standin_layers
    def patched(meta, original=original, floor=floor):
        layers = original(meta); layers.pit_floor = floor; return layers
    measure_render.standin_layers = patched
compare.show(oi.replace(preset, **overrides), real, eyes=eyes, seeds=seeds)
