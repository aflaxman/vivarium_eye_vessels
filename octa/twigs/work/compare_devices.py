"""Is the frozen copy of the renderer, with the calibrated numbers that work/renderer/calibrated.py puts in, the
renderer of round2/judging/render as it stands now? Compares the two device records field by field and the text
of the two modules outside the table of devices."""
import dataclasses, difflib, hashlib, importlib.util, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOW = ROOT.parent / "round2" / "judging" / "render" / "octa_render.py"
sys.path.insert(0, str(ROOT / "work" / "renderer"))
import calibrated

spec = importlib.util.spec_from_file_location("octa_render_now", NOW)
now = importlib.util.module_from_spec(spec)
sys.modules["octa_render_now"] = now
spec.loader.exec_module(now)
print(time.strftime("%H:%M UTC", time.gmtime()), "module now:", hashlib.md5(NOW.read_bytes()).hexdigest(), "file time", time.strftime("%H:%M", time.gmtime(NOW.stat().st_mtime)))
for name in ("triton_3mm", "angiovue_3mm"):
    mine, theirs = dataclasses.asdict(calibrated.device(name)), dataclasses.asdict(now.device(name))
    differ = {k: (mine.get(k), theirs.get(k)) for k in sorted(set(mine) | set(theirs)) if mine.get(k) != theirs.get(k)}
    print(name, "fields:", len(mine), "that differ:", differ or "none")
a = (ROOT / "work" / "renderer" / "octa_render.py").read_text().splitlines()
b = NOW.read_text().splitlines()
changed = [line for line in difflib.unified_diff(a, b, lineterm="", n=0) if line[:1] in "+-" and not line.startswith(("+++", "---"))]
print("lines of the module that differ:", len(changed))
for line in changed:
    print("   ", line[:170])
