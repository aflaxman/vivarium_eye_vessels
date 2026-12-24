import sys, os
sys.path.insert(0, "/dev/shm/look2/src_p")
from vivarium_eye_vessels.octa import presets
import dataclasses
p = presets.preset("plex_3mm_matched") if hasattr(presets, "preset") else presets.PRESETS["plex_3mm_matched"]
def walk(o, pre=""):
    for f in dataclasses.fields(o):
        v = getattr(o, f.name)
        if dataclasses.is_dataclass(v): walk(v, pre + f.name + ".")
        else: print(f"{pre}{f.name} = {v}"[:200])
walk(p)
