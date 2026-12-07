"""Does the SHA-256 of a file written by torch.save depend on the NAME of the file? No training; a network trained on simulated pictures alone is loaded and saved twice."""
import hashlib, sys, zipfile
from pathlib import Path
import torch
torch.set_num_threads(1)
src, out = Path(sys.argv[1]), Path(sys.argv[2])
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
state = torch.load(src, map_location="cpu", weights_only=True)
same_name = out / "a" / src.name
other_name = out / "b" / "larger__precheck__U__octa500_3m__unet__s0.pt"
torch.save(state, same_name)
torch.save(state, other_name)
print("torch", torch.__version__)
print("the saved file          ", sha(src), src.stat().st_size)
print("saved again, same name  ", sha(same_name), same_name.stat().st_size)
print("saved again, gate's name", sha(other_name), other_name.stat().st_size)
print("entries of the saved file :", zipfile.ZipFile(src).namelist()[:3])
print("entries of the gate's name:", zipfile.ZipFile(other_name).namelist()[:3])
a, b = torch.load(same_name, weights_only=True), torch.load(other_name, weights_only=True)
print("tensors equal:", all(torch.equal(a[k], b[k]) for k in a) and list(a) == list(b), len(a))
