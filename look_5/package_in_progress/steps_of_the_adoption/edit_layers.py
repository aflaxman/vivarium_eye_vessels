import json
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:90]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/retina/layers.py",[
("""    a list of another length than its default has. Three values are held to what they
    mean: the distances of ``svp_fall`` and ``dcp_fall`` ascend, ``zone_cap`` is above 0
    and ``sheet_level`` is a share from 0 to 1. Every value comes back as a number or as
""","""    a list of another length than its default has. Four values are held to what they
    mean: the distances of ``svp_fall`` and ``dcp_fall`` ascend, ``zone_cap`` is above 0,
    ``sheet_level`` is a share from 0 to 1 and ``pit_oval`` makes the pit at the most three
    times as wide as high, or as high as wide. Every value comes back as a number or as
"""),
("""            f"{LAYER_PARAMS['sheet_level']}; got {merged['sheet_level']}."
        )
    return merged
""","""            f"{LAYER_PARAMS['sheet_level']}; got {merged['sheet_level']}."
        )
    if not abs(merged["pit_oval"]) <= _MOST_OVAL:
        raise ValueError(
            f"Parameter 'pit_oval' of the layer model is a number from -{_MOST_OVAL:g} to "
            f"{_MOST_OVAL:g}, like {SIDE_TREE_LAYERS['pit_oval']}; got {merged['pit_oval']}."
        )
    return merged
"""),
])
t=json.loads(open("tests/reference/layer_params.json").read()); out={}
for k,v in t.items():
    out[k]=v
    if k=="pit_scale_reach": out["pit_oval"]=0.0
assert len(out)==len(t)+1; open("tests/reference/layer_params.json","w").write(json.dumps(out,indent=1)+"\n")
