def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/components/vasculature.py",[
("    five of them), and an entry of the section that is not at its default stands over the\n","    seven of them), and an entry of the section that is not at its default stands over the\n"),
("    five cannot be set to the default of the layer model for fields with side trees. The\n","    seven cannot be set to the default of the layer model for fields with side trees. The\n"),
])
edit("src/vivarium_eye_vessels/retina/layers.py",[
("""bump on its rim and fall to a plateau that thins towards the periphery. The pit is as
wide and as oval as the zone that the vessels of the eye keep free. The nerve fibre layer
""","""bump on its rim and fall to a plateau that thins towards the periphery. The pit is as
wide and as oval as the zone that the vessels of the eye keep free, and wider than high by
``pit_oval`` beside that, which the avascular zone below does not follow. The nerve fibre layer
"""),
])
edit("docs/model.md",[
("(`svp_fall`, `dcp_fall`) and a `zone_cap` that is not above 0. `outer` has two numbers,","(`svp_fall`, `dcp_fall`), a `zone_cap` that is not above 0, a `sheet_level` outside 0 to 1 and a\n`pit_oval` of more than 0.5 to either side. `outer` has two numbers,"),
])
