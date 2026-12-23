import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from vivarium_eye_vessels.retina import capillaries
for e in ("6001", "11", "12", "2001", "2002", "2003", "2004", "2005", "2006", "2007", "2008"):
    st = chain.build_field.state_of(e)
    l = capillaries.eye_layers(st, None)
    t = l.traits
    print(e, {k: round(float(t[k]), 4) for k in ("lumen",) if k in t}, {k: round(float(v), 3) for k, v in t.items() if "dens" in k or "length" in k or "svp" in k or "icp" in k or "dcp" in k}, {k: round(float(v), 3) for k, v in st["anat"]["eye"].items() if k in ("caliber", "vein_to_artery", "faz_radius")})
