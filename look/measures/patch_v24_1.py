"""A bound on how far a branch may turn away from the heading at which it left."""
from pathlib import Path

f = Path(__file__).resolve().parent / "to_comb_v24.py"
t = f.read_text(encoding="utf-8")


def put(old: str, new: str) -> None:
    global t
    assert t.count(old) == 1, (t.count(old), old)
    t = t.replace(old, new)


put('''            heading += bend + pull + p["self_back"] * back
''', '''            heading += bend + pull + p["self_back"] * back
            off = math.atan2(math.sin(heading - first_heading), math.cos(heading - first_heading))
            most = math.radians(p["self_turn_deg"][0 if spec["run"] else 1])
            if abs(off) > most:
                heading, bend = first_heading + math.copysign(most, off), 0.0
''')
put('''    "self_room": 0.35,''', '''    "self_turn_deg": [55.0, 75.0],  # never farther from it than that: ends of drawn vessels, branches
    "self_room": 0.35,''')
f.write_text(t, encoding="utf-8")
