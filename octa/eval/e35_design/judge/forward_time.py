"""Time of the SCORING part of a cell for three widths: whole pictures of 304 px through the network, one thread.
Random numbers only: no picture of any set is opened, nothing is trained, nothing is written but this output."""
import json, os, sys, time
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["MKL_NUM_THREADS"] = "1"; os.environ["OCTA_EVAL_THREADS"] = "1"
import torch
torch.set_num_threads(1)
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/code")
import models
out = {"threads": torch.get_num_threads(), "load_before": os.getloadavg()[0]}
torch.manual_seed(0)
x = torch.randn(1, 1, 304, 304).contiguous(memory_format=torch.channels_last)
for c in (16, 32, 48):
    m = models.SmallUNet((c, 2 * c, 4 * c)).eval().to(memory_format=torch.channels_last)
    n = models.count_parameters(m)
    with torch.no_grad():
        models.forward_padded(m, x)  # warm-up
        ts = []
        for _ in range(8):
            t0 = time.perf_counter(); models.forward_padded(m, x); ts.append(time.perf_counter() - t0)
    ts.sort()
    out[f"w{c}"] = {"parameters": n, "s_per_304px_picture_median": round(ts[len(ts) // 2], 4), "fastest": round(ts[0], 4), "slowest": round(ts[-1], 4)}
out["load_after"] = os.getloadavg()[0]
print(json.dumps(out, indent=1))
