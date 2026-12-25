import subprocess
exec(open("/dev/shm/look2/no_run_on.py").read().split('cut(S+"lines.py"')[0])
old=subprocess.run(["git","-C",str(WT),"show","dcd9216:"+S+"lines.py"],capture_output=True,text=True,check=True).stdout
def part(s): a=s.index("@dataclass(frozen=True, eq=False)\nclass _Strands:"); b=s.index("def _straight_on("); return s[a:b]
p=WT/(S+"lines.py"); s=p.read_text(); assert s.count(part(s))==1; s=s.replace(part(s),part(old)); p.write_text(s)
edit(S+"lines.py",[('''    farther than 0.5 mm, and lumens that are shared over more than that along a line; ties of
    more than five times the lumen of a line; branches that go on for more than 1 mm, or are
    wider there by more than five lumens; and lines that leave the plane more than once in a
    cell of their length.
''','''    farther than 0.5 mm, and lumens that are shared over more than that along a line; ties of
    more than five times the lumen of a line; and lines that leave the plane more than once in
    a cell of their length.
''')])
