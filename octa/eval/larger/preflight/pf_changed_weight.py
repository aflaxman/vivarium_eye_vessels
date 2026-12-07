"""The saved U_s0 network with ONE weight moved to the next float32, saved under the gate's file name: the mended gate check must refuse it. Nothing is trained."""
import hashlib, json, sys
from pathlib import Path
import torch
torch.set_num_threads(1)
P = Path(sys.argv[1]); src = Path(sys.argv[2])
state = torch.load(src, map_location="cpu", weights_only=True)
key = "head.bias"
state[key] = torch.nextafter(state[key], torch.full_like(state[key], float("inf")))
file = P / "weights" / "larger__precheck__U__octa500_3m__unet__s0.pt"
torch.save(state, file)
rec_path = P / "runs" / "larger__precheck__U__octa500_3m__unet__s0.json"
rec = json.loads(rec_path.read_text())
rec["weights"]["sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
rec_path.write_text(json.dumps(rec, indent=1))
print("one weight of", key, "moved by one step of float32; file", rec["weights"]["sha256"][:12])
