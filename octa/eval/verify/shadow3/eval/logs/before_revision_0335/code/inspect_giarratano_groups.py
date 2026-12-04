"""Rebuild the scans of the Giarratano regions from shared border rows and columns.

Run with python -I. Two regions belong to one scan when the last row (column) of one is identical to
the first row (column) of the other: the five regions of a scan are tiles around the foveal one that
share one pixel row or column with it. Regions that touch only at a corner share one pixel; that is
tested for the regions left without a neighbour.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

G = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
    "/data/giarratano_edinburgh/unpacked"
)
im = {i: np.asarray(Image.open(G / "original_images" / f"{i}.tif")).astype(int) for i in range(1, 56)}
lab = {i: np.asarray(Image.open(G / "segmented_images" / f"{i}.png")).astype(int) for i in range(1, 56)}
links = []
for a in im:
    for b in im:
        if a == b:
            continue
        if np.array_equal(im[a][-1, :], im[b][0, :]):
            links.append((a, b, "above", int((lab[a][-1, :] != lab[b][0, :]).sum())))
        if np.array_equal(im[a][:, -1], im[b][:, 0]):
            links.append((a, b, "left_of", int((lab[a][:, -1] != lab[b][:, 0]).sum())))
parent = {i: i for i in im}


def find(i: int) -> int:
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for a, b, rel, d in links:
    print(f"{a:2d} is {rel:8s} {b:2d}   label pixels that differ on the shared line: {d} of 91")
    parent[find(a)] = find(b)
groups: dict[int, list[int]] = {}
for i in im:
    groups.setdefault(find(i), []).append(i)
gl = sorted(groups.values(), key=lambda g: g[0])
print("groups from shared lines:", gl)
single = [g[0] for g in gl if len(g) == 1]
print("regions without a neighbour:", single)
# corner test: a parafoveal tile shares exactly one pixel with each tile at 90 degrees to it
corners = {"tl": (0, 0), "tr": (0, -1), "bl": (-1, 0), "br": (-1, -1)}
# superior tile S (above centre C), right tile R, inferior I, left L:
# S.br == R.tl ; S.bl == L.tr ; I.tr == R.bl ; I.tl == L.br
pairs = [("br", "tl"), ("bl", "tr"), ("tr", "bl"), ("tl", "br")]
hits = []
for a in im:
    for b in im:
        if a >= b:
            continue
        for ca, cb in pairs:
            if im[a][corners[ca]] == im[b][corners[cb]]:
                hits.append((a, b, ca, cb, int(im[a][corners[ca]])))
same = {i: find(i) for i in im}
n_in = sum(1 for h in hits if same[h[0]] == same[h[1]])
print("corner coincidences:", len(hits), "of which inside a known group:", n_in)
print("coincidences that involve a region without a neighbour or cross groups (chance level about",
      round(55 * 54 / 2 * 4 / 60, 0), "if grey values were uniform over 60 levels):")
for h in hits:
    if same[h[0]] != same[h[1]]:
        print("  ", h)
