"""kb_e: kb_b with the wide vessels wider."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "kb_b.json").read_text(encoding="utf-8"))
(HERE / "mine" / "kb_e.json").write_text(json.dumps({**A, "steep_power_up": 1.4}), encoding="utf-8")
