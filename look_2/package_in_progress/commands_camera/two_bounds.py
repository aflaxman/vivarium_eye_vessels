"""Whether the evidence of the two bounds at the cut is one text, by preset."""
from vivarium_eye_vessels.octa.presets import EVIDENCE, PRESETS

for name, device in PRESETS.items():
    slabs = device.slabs
    print(
        name,
        slabs["superficial"].bottom,
        slabs["deep"].top,
        EVIDENCE[name]["slabs.superficial.bottom"] == EVIDENCE[name]["slabs.deep.top"],
        {slab: (rule.top, rule.bottom, rule.removal, rule.gain) for slab, rule in slabs.items()},
    )
