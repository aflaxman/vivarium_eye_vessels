"""Step time of the U-Net and the full-resolution net for a thread setting given by the environment."""
from __future__ import annotations

import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models

n = int(os.environ.get("BENCH_THREADS", "2"))
torch.set_num_threads(n)
torch.manual_seed(0)
out = []
for name in ("unet", "frnet"):
    net = models.build(name).to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3)
    x = torch.rand(4, 1, 96, 96).contiguous(memory_format=torch.channels_last)
    y = (torch.rand(4, 1, 96, 96) > 0.7).float()
    ts = []
    for i in range(25):
        t = time.perf_counter()
        opt.zero_grad(set_to_none=True)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(net(x), y)
        loss.backward()
        opt.step()
        ts.append(time.perf_counter() - t)
    ts = sorted(ts[3:])
    out.append(f"{name}: median {ts[len(ts)//2]*1000:.0f} ms, mean {sum(ts)/len(ts)*1000:.0f} ms")
print(f"threads={n} wait={os.environ.get('OMP_WAIT_POLICY','-')} load={os.getloadavg()[0]:.1f}: " + "; ".join(out))
