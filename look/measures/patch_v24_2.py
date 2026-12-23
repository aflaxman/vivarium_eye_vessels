"""The lumens of the widest drawn vessels rise faster above the knee, where asked."""
from pathlib import Path

f = Path(__file__).resolve().parent / "to_comb_v24.py"
t = f.read_text(encoding="utf-8")
mark = 'put("import json\\n", "import heapq\\nimport json\\n")\n'
assert t.count(mark) == 1
t = t.replace(mark, """put('''        new = np.where(um < knee, knee * (um / knee) ** p["steep_power"], um)
''', '''        new = knee * (um / knee) ** np.where(um < knee, p["steep_power"], p["steep_power_up"])
''')
put('''    # branches of every size by one rule (twigs_from "self")
''', '''    "steep_power_up": 1.0,  # and above the knee: the wide ones wider
    # branches of every size by one rule (twigs_from "self")
''')
""" + mark)
f.write_text(t, encoding="utf-8")
