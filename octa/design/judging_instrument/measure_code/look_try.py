import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sheet_tool import read_grey, sheet
W = Path(__file__).resolve().parents[1] / "work"
for slab in ("superficial", "deep"):
    tiles = []
    for proto in ("physics", "export"):
        for net in ("standin_2001_3", "mesh_2001_3", "units_2001_3", "growth_2001_3"):
            tiles.append((f"{proto} {net} {slab}", read_grey(W / f"renders/try/{proto}/angiovue_3mm/{net}__asis__s1__{slab}.png")))
    sheet(tiles, 4, W / f"look_try_{slab}.png", scale=2, title=f"first renders, angiovue_3mm, {slab}")
