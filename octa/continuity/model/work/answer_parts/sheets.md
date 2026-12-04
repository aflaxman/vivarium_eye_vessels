All under `sheets/` (made by `code/sheets2.py 6001 VLB D20_VLB FD15_VLB`; pictures of eye 6001; one acquisition
each; no ROSE picture is read or drawn; real pictures: OCTAGON, one healthy eye, and two Giarratano regions of
the development part). The sheets of 14:19 with four columns are kept under `work/sheets_before_1527/`.

| File | What it shows |
|---|---|
| `triton_lobules_6001.png`, `triton_sprouts_6001.png`, `triton_units_6001.png` | Triton geometry, 1.9 mm of the field, superficial row and deep row. Columns: a real OCTAGON scan; the chain as specified (A0); the instrument changed (VLB); VLB on the slab without its drawn vessels under 20 um (probe); VLB on the slab without the bed of the nerve fibre layer and without its drawn vessels under 15 um (the closest probe, (25)) |
| `angiovue_lobules_6001.png`, `angiovue_sprouts_6001.png`, `angiovue_units_6001.png` | AngioVue geometry, regions of 0.9 mm beside the fovea, the same columns: two superficial rows with a real Giarratano region each, one deep row (renderings only: there is no open real deep slab of this device on disk) |
| `tracings_triton_<design>_6001.png`, `tracings_angiovue_<design>_6001.png` | the same pictures drawn by the common tracer (the colleague's `tracer.py`: centre lines at 0.25 of the white level, nothing removed), free ends in red |

What an AI vision model sees on them (the writer's own look at the Triton sheet of lobules at 15:27 and at
the sheets of 14:19; no panel). Superficial, Triton: A0 is a mesh of smooth wires of every calibre; VLB is
the same mesh, grainier; the two probes show a few wide vessels over a dotted bed whose capillaries are
chains of dots, as the real scan does, and the probe at 15 um keeps more of the middle-sized vessels than
the one at 20 um. Things that remain off in the probes: their wide vessels end where a thin continuation
was taken (that is the probe, not a model of an eye); the wide vessels of the real scan are fewer, thicker,
brighter against their bed and taper into side branches that can be followed; the real avascular zone is
smaller and the real bed shows rows beside it. Deep: every rendered column is a crisp bright net of closed
polygons, a little more broken with the instrument changed; the real deep slab is dimmer, dotted and lumpy
on a brighter floor, with clusters. The deep slab is where the pictures still differ at a glance. Superficial,
AngioVue regions beside the fovea (the sheet of lobules, looked at at 15:28): the lines of the two real
regions are broad and lumpy, two to three pixels wide, with thick bright wide vessels; every rendered
column has thin sharp lines, and the arcs that the design draws round the fovea show as arcs. The probes
thin the wires out and leave a dotted bed, but the texture of this export (its interpolation and its
brightness: the colleague's finding on the display of the Giarratano regions) is not that of the preset;
that was not measured here. Looks at
the size of pixels that led to experiments are under `work/` (`look_pixels_*.png`, `look_cut_*.png`): they
are working pictures, not sheets.
