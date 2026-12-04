from pathlib import Path
P = Path("proto")
def sub(path, old, new, count=1):
    text = (P / path).read_text()
    assert text.count(old) == count, (path, old[:60], text.count(old))
    (P / path).write_text(text.replace(old, new))
sub("beds.py", "    trunk_exponent=0.25,  # ... by this power, when the division of the flow is solved (see assemble.solve)", "    trunk_exponent=0.12,  # ... by this power, when the division of the flow is solved (see assemble.solve)")
sub("beds.py", "    capillary_flow=(5e-6, 18e-6),  # mm^3 per second: between these flows a vessel has the capillary lumen of the eye",
    "    capillary_flow=(6e-6, 40e-6),  # mm^3 per second: between these flows a vessel has the capillary lumen of the eye (red cells at 0.35 to 2.3 mm/s)")
sub("beds.py", "    regress_below=0.0,  # mm per second: a capillary whose red cells would be slower is taken out (0: none; the handle for capillary dropout)\n    regress_rounds=6,",
    "    regress_below=0.1,  # mm per second: a capillary whose red cells would be slower is taken out as unperfused (0: none; also the handle for capillary dropout)\n    regress_rounds=3,")
print("ok")
