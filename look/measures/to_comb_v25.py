"""comb_v25.py from comb_v24.py: less even: the free strip beside a vessel differs from place to
place, branches leave at more unequal distances and angles, and ends thin over a longer way."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = HERE.parent / "sheet1"
text = (S / "comb_v24.py").read_text(encoding="utf-8")


def put(old: str, new: str, times: int = 1) -> None:
    global text
    assert text.count(old) == times, (text.count(old), old)
    text = text.replace(old, new)


put('''    "ways_twigs_um": 999.0,''', '''    "self_uneven": 0.0,  # above 0: distances between branches lognormal with this spread of the logarithm
    "self_deg_sd": 9.0,
    "self_ease_mm": 0.25,  # over which the end of a drawn vessel goes over to the lumens of a branch
    "sleeve_patches": 0.0,  # the spread of the logarithm of the free strip beside a vessel
    "sleeve_patch_mm": 0.10,
    "ways_twigs_um": 999.0,''')
put('''+ 9.0 * self.rng.standard_normal())''', '''+ self.p["self_deg_sd"] * self.rng.standard_normal())''')
put('''            own = gap * rng.uniform(0.45, 1.75)
''', '''            own = gap * (
                rng.uniform(0.45, 1.75) if p["self_uneven"] <= 0.0
                else float(np.clip(math.exp(p["self_uneven"] * rng.standard_normal()), 0.25, 3.0))
            )
''')
put('''            s += p["self_every_twig"] * rng.uniform(0.5, 1.8)
''', '''            s += p["self_every_twig"] * (
                rng.uniform(0.5, 1.8) if p["self_uneven"] <= 0.0
                else float(np.clip(math.exp(p["self_uneven"] * rng.standard_normal()), 0.3, 3.5))
            )
''')
put('''        ease = np.clip(1.0 - along / 0.25, 0.0, 1.0)
''', '''        ease = np.clip(1.0 - along / p["self_ease_mm"], 0.0, 1.0)
''')
put('''        sleeve = np.minimum(sleeve, 2.0 * p["sleeve_by_lumen"] * wall_r[nearest_wall].reshape(n, n))
''', '''        sleeve = np.minimum(sleeve, 2.0 * p["sleeve_by_lumen"] * wall_r[nearest_wall].reshape(n, n))
    if p["sleeve_patches"] > 0.0:
        sleeve = sleeve * np.clip(
            np.exp(p["sleeve_patches"] * smooth_noise(rng, n, p["sleeve_patch_mm"] / cell)), 0.0, 3.0
        )
''')
(S / "comb_v25.py").write_text(text, encoding="utf-8")
print("lines", text.count("\n"))
