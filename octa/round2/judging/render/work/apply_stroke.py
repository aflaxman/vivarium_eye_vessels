"""Write the width found by work/stroke.py into TRACE_STROKE_PX of octa_render.py."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
found = json.loads((HERE / "out" / "stroke.json").read_text())["width_that_gives_the_target_px"]
module = HERE / "octa_render.py"
text, n = re.subn(r"^TRACE_STROKE_PX = [0-9.]+", f"TRACE_STROKE_PX = {found:.2f}", module.read_text(), flags=re.M)
assert n == 1
module.write_text(text)
print("TRACE_STROKE_PX =", f"{found:.2f}")
