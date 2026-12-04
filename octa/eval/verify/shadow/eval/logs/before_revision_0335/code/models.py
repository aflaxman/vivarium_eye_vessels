"""Two small segmentation networks for en face OCTA.

frnet   a full-resolution residual network: no down-sampling anywhere, six residual blocks of
        `width` channels with mixed dilation. With width 32: about 0.11 million parameters.
unet    a small U-Net with two poolings (channels 16, 32, 64): about 0.12 million parameters,
        most of them at reduced resolution, so it costs about a quarter of frnet per pixel.

Both take one grey channel and return one logit per pixel at the input size. Sizes that are not a
multiple of the network's stride are padded by reflection and cropped back, so 91 x 91 regions and
304 x 304 images go through the same code.
"""
from __future__ import annotations

import torch
import torch.nn.functional as F
from torch import nn


def _norm(channels: int) -> nn.Module:
    return nn.GroupNorm(num_groups=4, num_channels=channels)


class ResidualBlock(nn.Module):
    def __init__(self, channels: int, dilation: int) -> None:
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, 3, padding=dilation, dilation=dilation, bias=False)
        self.norm1 = _norm(channels)
        self.conv2 = nn.Conv2d(channels, channels, 3, padding=dilation, dilation=dilation, bias=False)
        self.norm2 = _norm(channels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = F.relu(self.norm1(self.conv1(x)), inplace=True)
        y = self.norm2(self.conv2(y))
        return F.relu(x + y, inplace=True)


class FullResolutionNet(nn.Module):
    """Residual network without down-sampling; receptive field 47 px with the default dilations."""

    stride = 1

    def __init__(self, width: int = 32, dilations: tuple[int, ...] = (1, 1, 2, 2, 4, 1)) -> None:
        super().__init__()
        self.stem = nn.Sequential(nn.Conv2d(1, width, 3, padding=1, bias=False), _norm(width), nn.ReLU(inplace=True))
        self.blocks = nn.Sequential(*[ResidualBlock(width, d) for d in dilations])
        self.head = nn.Conv2d(width, 1, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.blocks(self.stem(x)))


def _double_conv(c_in: int, c_out: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv2d(c_in, c_out, 3, padding=1, bias=False),
        _norm(c_out),
        nn.ReLU(inplace=True),
        nn.Conv2d(c_out, c_out, 3, padding=1, bias=False),
        _norm(c_out),
        nn.ReLU(inplace=True),
    )


class SmallUNet(nn.Module):
    """U-Net with two 2 x 2 poolings and bilinear up-sampling."""

    stride = 4

    def __init__(self, channels: tuple[int, int, int] = (16, 32, 64)) -> None:
        super().__init__()
        c0, c1, c2 = channels
        self.enc0 = _double_conv(1, c0)
        self.enc1 = _double_conv(c0, c1)
        self.bottom = _double_conv(c1, c2)
        self.dec1 = _double_conv(c2 + c1, c1)
        self.dec0 = _double_conv(c1 + c0, c0)
        self.head = nn.Conv2d(c0, 1, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        e0 = self.enc0(x)
        e1 = self.enc1(F.max_pool2d(e0, 2))
        b = self.bottom(F.max_pool2d(e1, 2))
        d1 = self.dec1(torch.cat([F.interpolate(b, size=e1.shape[-2:], mode="bilinear", align_corners=False), e1], 1))
        d0 = self.dec0(torch.cat([F.interpolate(d1, size=e0.shape[-2:], mode="bilinear", align_corners=False), e0], 1))
        return self.head(d0)


NETWORKS = {"frnet": FullResolutionNet, "unet": SmallUNet}


def build(name: str) -> nn.Module:
    if name not in NETWORKS:
        raise ValueError(f"unknown network {name!r}; known: {sorted(NETWORKS)}")
    return NETWORKS[name]()


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def forward_padded(model: nn.Module, x: torch.Tensor) -> torch.Tensor:
    """Logits at the size of x for any height and width (reflection padding to the stride)."""
    stride = getattr(model, "stride", 1)
    h, w = x.shape[-2:]
    ph, pw = (-h) % stride, (-w) % stride
    if ph or pw:
        x = F.pad(x, (0, pw, 0, ph), mode="reflect")
    y = model(x)
    return y[..., :h, :w]
