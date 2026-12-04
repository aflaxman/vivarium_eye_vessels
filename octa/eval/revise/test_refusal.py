"""In the SHADOW copy: a weights file that is not the network of its record must be refused, and nothing written."""
import json, os, sys
from pathlib import Path
assert "shadow" in os.environ.get("OCTA_EVAL_ROOT", "")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import experiments as ex, paths, train
name, src = "dev__sim__kreitner__giarratano__unet__s0", "sim__kreitner__giarratano__unet__s0"
train.record_path(name).unlink()
rec = json.loads(train.record_path(src).read_text())
rec["select_score"] += 0.01  # as if the set had changed under the same tag since the network was trained
train.record_path(src).write_text(json.dumps(rec))
try:
    ex.simulated(paths.SIMSETS / "kreitner2024", "kreitner", "giarratano", "unet", part="dev")
    print("NOT REFUSED")
except RuntimeError as exc:
    print("refused:", str(exc)[:230])
print("record written:", train.record_path(name).exists())
