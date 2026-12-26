def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("docs/model.md",[
("""lines (12.15) were set with six parameters of the layers at other values than the defaults,
`layers.SIDE_TREE_LAYERS`: `ring_wobble` (0.045, 0.10, 0.40), `sheet_level` 1.0, `rise_svp`
(0.69, 60, 0), `rise_icp` (0, 90, 32), `icp_blend` (0, 30) and `rise_dcp` (0, 90, 40). With them
""","""lines (12.15) were set with seven parameters of the layers at other values than the defaults,
`layers.SIDE_TREE_LAYERS`: `pit_oval` 0.09, `ring_wobble` (0.045, 0.10, 0.40), `sheet_level` 1.0,
`rise_svp` (0.69, 60, 0), `rise_icp` (0, 90, 32), `icp_blend` (0, 30) and `rise_dcp` (0, 90, 40).
With `pit_oval` the pit is wider than high: its radial scale in the direction t from the fovea, 0
being the horizontal, is multiplied by 1 + 0.09 cos 2t. The smooth contour of the avascular zone,
and any line inside it, is that of the same retina without this, so that the zone stays as round as
it was; every surface, and the lines at which the two deeper beds begin, are oval with the pit.
What asks for it is the dark middle of pictures of 3 mm: in four published pairs that of the deep
slab is 1.31 times as wide as high (by its second moments; 1.18 to 1.55) and that of the superficial
slab 1.05 times (0.90 to 1.19), in nine eyes of the model 1.25 and 1.13 times, and before the pit
was oval 1.09 and 1.12 times. With the other six
"""),
("""retina beyond the critical thickness, and begins at 32 um, at its own depth. No thickness, no
surface and no smooth contour of a zone is another by them, nor the length of a bed beyond the
slope of the pit. The
layer model never takes them by itself.""","""retina beyond the critical thickness, and begins at 32 um, at its own depth. No thickness, no
surface and no smooth contour of a zone is another by these six, nor the length of a bed beyond the
slope of the pit. The
layer model never takes the seven by itself."""),
("""- *The layers.* Six parameters of the layer model have values that belong to the side trees, where
  nothing else is said (`layers.SIDE_TREE_LAYERS`, 12.2): the superficial bed stays in the ganglion
  cell layer up to the zone, the two deeper beds begin farther out, and the outline of the zone is
  half as ragged.""","""- *The layers.* Seven parameters of the layer model have values that belong to the side trees, where
  nothing else is said (`layers.SIDE_TREE_LAYERS`, 12.2): the pit is wider than high, the
  superficial bed stays in the ganglion cell layer up to the zone, the two deeper beds begin farther
  out, and the outline of the zone is half as ragged."""),
("""  where eddies turn them, and wind beside them, are ironed to arcs where they are thin, lose ends
""","""  where eddies turn them, arch past it, wind beside them, are ironed to arcs, lose ends
"""),
("""larger vessels that run round the fovea as often as towards it, where those of the engine run
towards it, and they are no finding about how vessels grow.""","""larger vessels that run round the fovea as often as towards it, where those of the engine run
towards it, and they are no finding about how vessels grow."""),
])
edit("src/vivarium_eye_vessels/retina/layers.py",[("OVAL_DEEP","1.25"),("OVAL_UPPER","1.13")])
