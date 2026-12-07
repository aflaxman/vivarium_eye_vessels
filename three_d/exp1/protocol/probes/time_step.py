"""Scratch: one training step of the protocol's 3D network, timed on random numbers (no data).
Five outputs, the three losses of the protocol in a plain form, AdamW. Usage: time_step.py OUT THREADS"""
import json
import statistics
import sys
import time

import torch
from torch import nn

out, threads = sys.argv[1], int(sys.argv[2])
torch.set_num_threads(threads)
torch.manual_seed(0)


def block(cin: int, cout: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv3d(cin, cout, 3, padding=1), nn.GroupNorm(4, cout), nn.ReLU(inplace=True),
        nn.Conv3d(cout, cout, 3, padding=1), nn.GroupNorm(4, cout), nn.ReLU(inplace=True),
    )


class UNet3D(nn.Module):
    """Widths 8 / 16 / 32; the first pooling leaves depth alone; five outputs."""

    def __init__(self, outputs: int = 5) -> None:
        super().__init__()
        self.down1, self.down2, self.bottom = block(1, 8), block(8, 16), block(16, 32)
        self.up2, self.up1 = block(48, 16), block(24, 8)
        self.head = nn.Conv3d(8, outputs, 1)
        self.pool1, self.pool2 = nn.MaxPool3d((1, 2, 2)), nn.MaxPool3d(2)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        d1 = self.down1(x)
        d2 = self.down2(self.pool1(d1))
        bottom = self.bottom(self.pool2(d2))
        up = nn.functional.interpolate(bottom, size=d2.shape[2:], mode="trilinear")
        u2 = self.up2(torch.cat([up, d2], 1))
        up = nn.functional.interpolate(u2, size=d1.shape[2:], mode="trilinear")
        return self.head(self.up1(torch.cat([up, d1], 1)))


def soft_dice(logit: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    p = torch.sigmoid(logit)
    return 1.0 - (2.0 * (p * target).sum() + 1.0) / (p.sum() + target.sum() + 1.0)


net = UNet3D()
optimiser = torch.optim.AdamW(net.parameters(), lr=2e-3, weight_decay=1e-4)
bce = nn.BCEWithLogitsLoss()
shape = (2, 1, 16, 64, 64)
seconds = []
for step in range(9):
    x = torch.randn(shape)
    lumen = (torch.rand(shape) > 0.92).float()
    kind = torch.randint(0, 3, (shape[0],) + shape[2:])
    tail = (torch.rand(shape) > 0.9).float()
    start = time.time()
    optimiser.zero_grad(set_to_none=True)
    y = net(x)
    loss = bce(y[:, :1], lumen) + soft_dice(y[:, :1], lumen)
    of_lumen = lumen[:, 0] > 0
    loss = loss + 0.5 * nn.functional.cross_entropy(y[:, 1:4].permute(0, 2, 3, 4, 1)[of_lumen], kind[of_lumen])
    loss = loss + 0.5 * (bce(y[:, 4:], tail) + soft_dice(y[:, 4:], tail))
    loss.backward()
    optimiser.step()
    if step:
        seconds.append(time.time() - start)
found = {
    "script": "protocol/probes/time_step.py",
    "torch": torch.__version__,
    "threads": threads,
    "window": list(shape),
    "parameters": sum(p.numel() for p in net.parameters()),
    "steps_timed": len(seconds),
    "step_s_median": round(statistics.median(seconds), 4),
    "step_s_least_greatest": [round(min(seconds), 4), round(max(seconds), 4)],
    "load_average": open("/proc/loadavg").read().split()[:3],
}
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found))
