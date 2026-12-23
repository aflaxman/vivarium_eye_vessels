"""comb_v18.py from comb_v17.py: the ways of the ground go by the larger vessels alone and do not
fan out about a tip."""
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v17.py").read_text(encoding="utf-8")


def swap(old: str, new: str) -> None:
    global text
    if text.count(old) != 1:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    "ways_within": 0,\n',
    '    "ways_within": 0,\n'
    '    # with ways_within: the ways go by the drawn vessels of so many um and more alone, and twigs\n'
    '    # and thinner vessels lie in them as they come (0: by every vessel and twig)\n'
    '    "ways_from_um": 0.0,\n'
    '    # with ways_within: beyond the tip of a vessel the ways part like a fan (1), or go on side by\n'
    '    # side in the direction of the vessel (0)\n'
    '    "tip_fan": 1.0,\n',
)
swap(
    "    away = np.where(beside[..., None], square, outward)\n",
    '    ahead = p["tip_fan"] * outward + (1.0 - p["tip_fan"]) * along[..., None] * tangent\n'
    "    away = np.where(beside[..., None], square, ahead)\n",
)
swap(
    '''        theta, beyond_wall = ways_within(
            stand_xy, stand_r, stand_of, stand_way, centres, (walls > 0) | twig_line, zone, from_zone,
            outline, cell, rng, p,
        )
''',
    '''        by = np.ones(len(stand_xy), dtype=bool)
        barrier_ = (walls > 0) | twig_line
        if p["ways_from_um"] > 0.0:
            by = np.concatenate([2000.0 * wall_r >= p["ways_from_um"], np.zeros(s.n, dtype=bool)])
            barrier_ = walls > 0
        theta, beyond_wall = ways_within(
            stand_xy[by], stand_r[by], stand_of[by], stand_way[by], centres, barrier_, zone, from_zone,
            outline, cell, rng, p,
        )
''',
)
(S / "comb_v18.py").write_text(text, encoding="utf-8")
print("comb_v18.py", len(text.splitlines()), "lines")
