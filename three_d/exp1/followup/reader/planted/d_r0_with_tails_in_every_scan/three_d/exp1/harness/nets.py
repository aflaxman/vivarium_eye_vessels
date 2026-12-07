"""The two networks of experiment 3D-1 (protocol, 4.2, 4.3 and 12.6).

``UNet3D``: blocks of two 3 x 3 x 3 convolutions with group normalisation (4 groups) and
ReLU, widths 8 / 16 / 32, the first pooling in the plane only, the second in all three
axes, trilinear up-sampling, one input and five outputs (lumen 1, kind 3, tail 1):
88,869 parameters.

``unet_2d()``: the U-Net of the 2D harness (16 / 32 / 64, two poolings), read from that
harness's own file, with four outputs (lumen and the three kinds) for its one.

Loading this module loads PyTorch, so it leaves the line that amendment A11 asks for.
"""

from __future__ import annotations

import importlib.util
import os
import sys

THREADS = 2
os.environ.setdefault("OMP_NUM_THREADS", str(THREADS))
os.environ.setdefault("MKL_NUM_THREADS", str(THREADS))

import places  # noqa: E402

places.log_torch(
    (" ".join(sys.argv)[:300] or "interactive")
    + (f" [{os.environ['EXP3D_JOB']}]" if os.environ.get("EXP3D_JOB") else "")
)

import torch  # noqa: E402
from torch import nn  # noqa: E402

torch.set_num_threads(THREADS)
try:
    torch.set_num_interop_threads(1)
except RuntimeError:
    pass

PARAMETERS_3D = 88869
OUTPUTS_3D = 5
OUTPUTS_2D = 4


def block(c_in: int, c_out: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv3d(c_in, c_out, 3, padding=1),
        nn.GroupNorm(4, c_out),
        nn.ReLU(inplace=True),
        nn.Conv3d(c_out, c_out, 3, padding=1),
        nn.GroupNorm(4, c_out),
        nn.ReLU(inplace=True),
    )


class UNet3D(nn.Module):
    """Widths 8 / 16 / 32; the first pooling leaves depth alone. The outputs are logits:
    channel 0 lumen, 1 to 3 the kinds artery, vein and capillary, 4 the tail."""

    def __init__(self, outputs: int = OUTPUTS_3D) -> None:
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


def unet_2d() -> nn.Module:
    """The 2D harness's ``SmallUNet`` with four outputs. The file of the 2D harness is
    loaded as it is; only its last layer is replaced."""
    spec = importlib.util.spec_from_file_location(
        "models_of_the_2d_harness", places.MODELS_2D
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"{places.MODELS_2D} cannot be loaded.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    net = module.SmallUNet()
    net.head = nn.Conv2d(net.head.in_channels, OUTPUTS_2D, 1)
    return net


def build(arm: str) -> nn.Module:
    """The network of an arm: the 2D U-Net for ``2D-V`` and ``2D-P``, else the 3D one."""
    return unet_2d() if arm in places.ARMS_2D else UNet3D()


def parameters(net: nn.Module) -> int:
    return sum(p.numel() for p in net.parameters() if p.requires_grad)
