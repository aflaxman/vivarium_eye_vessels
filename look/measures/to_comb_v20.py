"""comb_v20.py from comb_v19.py: a second, shorter wandering of the ways, so that lines are wavy."""
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v19.py").read_text(encoding="utf-8")


def swap(old: str, new: str, times: int = 1) -> None:
    global text
    if text.count(old) != times:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    "wander_mm": 0.045,\n',
    '    "wander_mm": 0.045,\n'
    '    "wiggle_deg": 0.0,  # and once more over a shorter distance\n'
    '    "wiggle_mm": 0.028,\n',
)
swap(
    '''            outline, cell, rng, p,
        )
        theta = theta + math.radians(p["wander_deg"]) * smooth_noise(rng, n, p["wander_mm"] / cell)
''',
    '''            outline, cell, rng, p,
        )
        theta = theta + math.radians(p["wander_deg"]) * smooth_noise(rng, n, p["wander_mm"] / cell)
        if p["wiggle_deg"] > 0.0:
            theta = theta + math.radians(p["wiggle_deg"]) * smooth_noise(rng, n, p["wiggle_mm"] / cell)
''',
)
(S / "comb_v20.py").write_text(text, encoding="utf-8")
print("comb_v20.py", len(text.splitlines()), "lines")
