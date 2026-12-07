"""Scratch timing for the 3D design (folder design_u): what one forward and backward pass of a
small 3D U-Net costs on this machine's processor.

No data is read, nothing is learned and nothing is kept: the input is random numbers, there is no
optimiser, and the gradients are thrown away. It is a stopwatch, not a training.

Usage: time_net3d.py OUT_JSON THREADS
"""
import json
import sys
import time

import torch
from torch import nn

out, threads = sys.argv[1], int(sys.argv[2])
torch.set_num_threads(threads)
torch.manual_seed(0)


def block(dim: int, cin: int, cout: int) -> nn.Sequential:
    conv = nn.Conv3d if dim == 3 else nn.Conv2d
    return nn.Sequential(
        conv(cin, cout, 3, padding=1), nn.GroupNorm(4, cout), nn.ReLU(inplace=True),
        conv(cout, cout, 3, padding=1), nn.GroupNorm(4, cout), nn.ReLU(inplace=True),
    )


class UNet(nn.Module):
    """Two poolings, widths as given, bilinear or trilinear up-sampling: the 2D form is the shape of
    the harness's small U-Net (16 / 32 / 64). In 3D the first pooling leaves depth alone."""

    def __init__(self, dim: int, widths: tuple[int, int, int], outputs: int = 1) -> None:
        super().__init__()
        self.dim = dim
        a, b, c = widths
        self.down1, self.down2, self.bottom = block(dim, 1, a), block(dim, a, b), block(dim, b, c)
        self.up2, self.up1 = block(dim, c + b, b), block(dim, b + a, a)
        self.head = (nn.Conv3d if dim == 3 else nn.Conv2d)(a, outputs, 1)
        if dim == 3:
            self.pool1, self.pool2 = nn.MaxPool3d((1, 2, 2)), nn.MaxPool3d(2)
        else:
            self.pool1, self.pool2 = nn.MaxPool2d(2), nn.MaxPool2d(2)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        mode = "trilinear" if self.dim == 3 else "bilinear"
        d1 = self.down1(x)
        d2 = self.down2(self.pool1(d1))
        bottom = self.bottom(self.pool2(d2))
        u2 = self.up2(torch.cat([nn.functional.interpolate(bottom, size=d2.shape[2:], mode=mode), d2], 1))
        u1 = self.up1(torch.cat([nn.functional.interpolate(u2, size=d1.shape[2:], mode=mode), d1], 1))
        return self.head(u1)


def timed(net: nn.Module, shape: tuple[int, ...], repeats: int) -> dict:
    x = torch.randn(shape)
    target = (torch.rand((shape[0], net.head.out_channels) + shape[2:]) > 0.9).float()
    loss_of = nn.BCEWithLogitsLoss()
    seconds = []
    for n in range(repeats + 1):
        start = time.time()
        net.zero_grad(set_to_none=True)
        loss = loss_of(net(x), target)
        loss.backward()
        if n:  # the first pass warms up
            seconds.append(time.time() - start)
    with torch.no_grad():
        start = time.time()
        net(x)
        forward = time.time() - start
    seconds.sort()
    voxels = 1
    for s in (shape[0],) + shape[2:]:
        voxels *= s
    return {
        "shape": list(shape),
        "voxels_or_pixels": voxels,
        "parameters": sum(p.numel() for p in net.parameters()),
        "forward_backward_s_median": round(seconds[len(seconds) // 2], 4),
        "forward_backward_s_min_max": [round(seconds[0], 4), round(seconds[-1], 4)],
        "forward_only_s": round(forward, 4),
    }


found = {"threads": threads, "torch": torch.__version__}
found["unet2d_16_32_64_batch4_96x96"] = timed(UNet(2, (16, 32, 64)), (4, 1, 96, 96), 12)
found["unet3d_16_32_64_batch2_16x64x64"] = timed(UNet(3, (16, 32, 64), 4), (2, 1, 16, 64, 64), 8)
found["unet3d_8_16_32_batch2_16x64x64"] = timed(UNet(3, (8, 16, 32), 4), (2, 1, 16, 64, 64), 8)
found["unet3d_8_16_32_batch2_16x96x96"] = timed(UNet(3, (8, 16, 32), 4), (2, 1, 16, 96, 96), 6)
found["unet3d_16_32_64_batch1_16x304x304_forward_only"] = None
with torch.no_grad():
    net = UNet(3, (8, 16, 32), 4)
    x = torch.randn((1, 1, 16, 304, 304))
    start = time.time()
    net(x)
    found["unet3d_8_16_32_whole_volume_16x304x304_forward_only_s"] = round(time.time() - start, 3)
del found["unet3d_16_32_64_batch1_16x304x304_forward_only"]
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
