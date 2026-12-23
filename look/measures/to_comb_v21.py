"""comb_v21.py from comb_v20.py: distances of lines that differ more from place to place, and blood
that is brighter in some neighbourhoods than in others."""
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v20.py").read_text(encoding="utf-8")


def swap(old: str, new: str, times: int = 1) -> None:
    global text
    if text.count(old) != times:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    if p["stem_wider"] > 0.0:\n        low = math.floor(',
    '    if p["stem_wider"] > 0.0 or p["between_spread"] > 0.18:\n        low = math.floor(',
)
swap(
    '    "signal_until_um": 11.0,',
    '    # what the camera sees of the blood of a thin line differs from neighbourhood to neighbourhood:\n'
    '    # the spread of its logarithm, over so many mm, never above all of it\n'
    '    "signal_patch": 0.0,\n'
    '    "signal_patch_mm": 0.09,\n'
    '    "signal_until_um": 11.0,',
)
swap(
    "    signal_of_pair: dict[tuple[int, int], float] = {}\n",
    '''    signal_of_pair: dict[tuple[int, int], float] = {}
    patch = np.ones((n, n))
    if p["signal_patch"] > 0.0:
        patch = np.exp(p["signal_patch"] * (smooth_noise(rng, n, p["signal_patch_mm"] / cell) - 0.7))
        patch = np.minimum(patch, 1.0)
''',
)
swap(
    "                signal_of_edge[e] = signal * beads(at, rng, p)\n",
    '''                cell_ = np.clip(((xy + half) / cell).astype(int), 0, n - 1)
                signal_of_edge[e] = signal * beads(at, rng, p) * patch[cell_[:, 0], cell_[:, 1]]
''',
)
(S / "comb_v21.py").write_text(text, encoding="utf-8")
print("comb_v21.py", len(text.splitlines()), "lines")
