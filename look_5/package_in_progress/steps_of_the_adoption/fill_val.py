"""Write section 7.9 of docs/validation.md from adopt/val79.txt and the outputs of table79.py, deep79.py and more79.py: python fill_val.py UPPER.txt DEEP.txt MORE.txt [--write]"""
import re,sys,pathlib,textwrap
W="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/"
U,D,M=[open(f).read() for f in sys.argv[1:4]]
def of(t,name,first,second,w):
    """lowest and highest of the published (first) and of the simulated kind (second)"""
    (l,)=[q for q in t.splitlines() if q[:w].strip()==name]; v=[float(x) for x in re.findall(r"-?\d+\.\d+|nan",l[w:])]; return v[first:first+2]+v[second:second+2]
def more(name):
    (l,)=[q for q in M.splitlines() if q[:48].strip()==name]; v=[float(x) for x in re.findall(r"-?\d+\.\d+",l[48:])]; return [v[0],v[1],v[3],v[4]]
def say(v,d):
    r=lambda x:(f"{x:.{d}f}" if d else f"{x:.0f}").replace("-0.00","0.00"); return [f"{r(a)} to {r(b)}" for a,b in ((v[0],v[1]),(v[2],v[3]))]
UP=[("how far a fine vessel can be followed, median, um","followed, um",0),("brightness 80 um further along a fine vessel, as a share of that of the place itself, both counted from the mean of the net","brightness 80 um along",2),("fine vessels 30 to 34 um beside a fine vessel that run with it, for one that chance gives","parallel 30-34",2),("the same 46 to 50 um beside it","parallel 46-50",2),("dark places into which a circle of 27 um radius fits, per mm^2","empty 27 um a mm2",1),("closed meshes of the bright part of the net, per mm^2","closed holes a mm2",0),("larger vessels: share of their length that runs within 30 degrees of the way to the fovea (by chance a third)","pointing",2),("larger vessels: share of their length with another one 40 to 130 um beside it that runs with it","beside",2),("larger vessels: how far the straighter way turns at a branch, median, degrees","turn at a branch",1),("axis of the vessels of 26 to 36 um in the picture: share of it that is white","axis 26-36",2),("the same of the wider ones","white axis",2),("displacement of a row against its two neighbours that four quarters of it share, across the rows, um","row to row um",1)]
DE=[("dark middle: width, mm","dark middle: width, mm",2),("dark middle: height, mm","height, mm",2),("ridges up to 80 um inside the rim, mm per mm^2","ridges 80-0 um inside the rim, mm a mm2",1),("ridges up to 60 um outside the rim","ridges 0-60 um outside",1),("ridges 150 to 300 um outside","ridges 150-300",1),("ridges 500 to 900 um outside","ridges 500-900",1),("brightness of the ridges up to 60 um outside the rim, over the mean of the field","brightness of ridges 0-60 um outside",2),("the same 500 to 900 um outside","brightness 500-900",2),("turn of a ridge over 60 um, median, 0.4 mm and more from the rim, degrees","turn over 60 um farther out, deg",1),("ridges 500 to 900 um outside: whether they run with the rim (1) or across it (-1)","along the rim 500-900",2),("share of the places on a ridge from which it goes on for 200 um without a break","!goes on for 200 um",2),("places where ridges gather, per mm^2","gathering points a mm2",1),("the strongest of these places: how well the ridges about it run to one point (1 all of them, 0 by chance)","!strongest place",2),("the eighth of them by that strength","!eighth place",2),("ridges 50 to 80 um from such a place: how far they run towards it (1 all of them, 0 by chance)","50-80",2),("the same 80 to 120 um from it","80-120",2),("spread of the brightness under a Gaussian of 50 um, over its mean","!spread over 50 um",2),("likeness of the finest structure to that of the superficial picture, inside the dark middle, a correlation","!likeness to the upper one in the dark middle",2)]
rows=lambda R,f:"\n".join("| "+" | ".join([n,*say(f(k),d)])+" |" for n,k,d in R)
up=rows(UP,lambda k:of(U,k,0,3,26)); de=rows(DE,lambda k:more(k[1:]) if k[0]=="!" else of(D,k,0,3,42)); print(up,"\n\n"+de)
if "--write" in sys.argv:
    s=pathlib.Path("/dev/shm/look2/adopt/val79.txt").read_text(); s=s.replace("@@UPPER@@",up).replace("@@DEEP@@",de); assert "@@" not in s
    def flow(p):
        if p.startswith(("|","#")): return p
        out=[]
        for b in re.split(r"\n(?=- |\d\. )",p):
            i="  " if b.startswith("- ") else "   " if re.match(r"\d\. ",b) else ""; out.append(textwrap.fill(" ".join(b.split()),98,subsequent_indent=i,break_long_words=False,break_on_hyphens=False))
        return "\n".join(out)
    s="\n\n".join(flow(p) for p in s.strip("\n").split("\n\n"))+"\n"
    p=pathlib.Path(W+"docs/validation.md"); t=p.read_text(); a=t.index("### 7.9 Pictures of the new beds beside published pictures"); b=t.find("\n## ",a); p.write_text(t[:a]+s+t[b:]); print("written",len(s))
