"""Time one training step and one inference pass of each network on this machine (two threads)."""
from __future__ import annotations

import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models

torch.set_num_threads(2)
torch.manual_seed(0)
print("torch", torch.__version__, "threads", torch.get_num_threads())
for name in ("frnet", "unet"):
    net = models.build(name)
    print(name, "parameters", models.count_parameters(net))
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3)
    for batch, size in ((4, 96), (8, 64), (4, 128), (2, 192), (1, 304)):
        x = torch.rand(batch, 1, size, size)
        y = (torch.rand(batch, 1, size, size) > 0.7).float()
        for fmt in ("nchw", "nhwc"):
            if fmt == "nhwc":
                net = net.to(memory_format=torch.channels_last)
                xx = x.contiguous(memory_format=torch.channels_last)
            else:
                net = net.to(memory_format=torch.contiguous_format)
                xx = x
            times = []
            for i in range(6):
                t = time.perf_counter()
                opt.zero_grad(set_to_none=True)
                loss = torch.nn.functional.binary_cross_entropy_with_logits(models.forward_padded(net, xx), y)
                loss.backward()
                opt.step()
                times.append(time.perf_counter() - t)
            s = min(times[1:])
            print(f"  train {fmt} batch {batch} x {size}^2: {s*1000:7.1f} ms/step  {batch*size*size/s/1e3:7.1f} kpx/s")
    net = net.to(memory_format=torch.contiguous_format).eval()
    with torch.no_grad():
        x = torch.rand(1, 1, 304, 304)
        ts = []
        for i in range(4):
            t = time.perf_counter()
            models.forward_padded(net, x)
            ts.append(time.perf_counter() - t)
        print(f"  inference 304^2: {min(ts)*1000:.1f} ms")
