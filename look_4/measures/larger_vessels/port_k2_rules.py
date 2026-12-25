from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/retina")
def change(name, pairs):
    p = WT / name; t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    p.write_text(t)
change("lines.py", [("    around: float = 0.735 ", "    around: float = 1.5 "), ("    around_mm: float = 0.639 ", "    around_mm: float = 2.0 ")])
change("crowns.py", [("= (6, 9)  # how many leave", "= (7, 10)  # how many leave"), ("unequal: float = 0.5 ", "unequal: float = 0.45 "), ("trunks: float = 0.15 ", "trunks: float = 0.3 "), ("clear: float = 0.0302 ", "clear: float = 0.024 "), ("free: float = 0.035 ", "free: float = 0.05 "), ("wander_deg: float = 6.0 ", "wander_deg: float = 10.0 "), ("= (0.30, 0.70)  # at this", "= (0.12, 0.45)  # at this"), ("= (22.0, 42.0)  # and by", "= (18.0, 34.0)  # and by"), ("fork_again: float = 0.568 ", "fork_again: float = 0.85 "), ("lumen: float = 0.92  # a branch", "lumen: float = 1.04  # a branch"), ("more: float = 0.9  # and so", "more: float = 0.455  # and so"), ("trunk_lumen: float = 2.3 ", "trunk_lumen: float = 1.95 ")])
