import json
p="tests/test_retina_bed_params.py"; s=open(p).read()
a="""    side_tree_meander_lengths side_tree_meander_fade side_tree_away side_tree_away_mm
    side_tree_eddy side_tree_eddy_mm side_tree_eddy_every side_tree_eddy_within
    side_tree_course_mm side_tree_course_um side_tree_keep_um side_tree_end_apart
"""
b="""    side_tree_meander_lengths side_tree_meander_fade side_tree_away side_tree_away_mm
    side_tree_arch side_tree_arch_mm side_tree_eddy side_tree_eddy_mm side_tree_eddy_every
    side_tree_eddy_within side_tree_course_mm side_tree_course_um side_tree_keep_um
    side_tree_end_apart
"""
assert s.count(a)==1; s=s.replace(a,b); open(p,"w").write(s)
for path,after,new in (("tests/reference/params.json","side_tree_away_mm",[("side_tree_arch",0.0),("side_tree_arch_mm",[0.5,1.6])]),):
    t=open(path).read(); j=json.loads(t); print(path,len(j),"side_tree_arch" in j, t[:120].replace("\n"," "))
    if "side_tree_arch" not in j:
        out={}
        for k,v in j.items():
            out[k]=v
            if k==after:
                for n,w in new: out[n]=w
        assert len(out)==len(j)+len(new)
        import re
        text=json.dumps(out,indent=1)+"\n"
        open(path,"w").write(text)
t=open("tests/reference/layer_params.json").read(); j=json.loads(t); print("layers",len(j),"pit_oval" in j,[k for k in j if k.startswith("pit")])
