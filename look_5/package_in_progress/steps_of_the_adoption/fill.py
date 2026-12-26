"""Write the blocks of the evidence into presets.py with the measured numbers: python fill.py VALUES.json"""
import json,pathlib,re,sys
W="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/"; H=pathlib.Path("/dev/shm/look2/adopt"); V=json.load(open(sys.argv[1]))
def block(n):
    s=(H/n).read_text()
    for k in set(re.findall(r"@@(\w+)@@",s)): s=s.replace(f"@@{k}@@",V[k])
    return s
p=pathlib.Path(W+"src/vivarium_eye_vessels/octa/presets.py"); t=p.read_text()
def between(t,a,b,new): i=t.index(a); j=t.index(b,i); assert t.count(a)==1; return t[:i]+new+t[j:]
if "# What was counted on the pairs of published pictures, the superficial and the deep one of one" in t: a="# What was counted on the pairs of published pictures, the superficial and the deep one of one"
if "# The numbers of the noise of the inner zone and of the display, and what asks for them." in t: a="# The numbers of the noise of the inner zone and of the display, and what asks for them."
t=between(t,a,"# What is to be said of a number of the table beside its search.",block("upper_block.txt")+block("deep_block.txt"))
b="# The place at which the two single slabs meet, and the bounds of the noise zones that follow." if "# The place at which the two single slabs meet, and the bounds" in t else "# The cut of the superficial slab, the top of the deep one, and the bounds of the noise zones"
t=between(t,"# What is to be said of a number of the table beside its search.","# The step of the drift was read on the same pictures",block("beside_block.txt")+block("cut_block.txt"))
t=between(t,"def _matched_evidence(place: str) -> str:","_VALUES[_MATCHED] = {**_VALUES[_MATCHED_FROM]",block("matched_block.txt"))
p.write_text(t); print("written")
