### 4.1 Runs on networks its designer did not use

Same runs, with `python -I -B`: `Scene` once, two acquisitions of seed 1 (the second is timed, when the layer signals are cached), labels with the fine grid. The designs' layers reach it through my mapping of node depths (section 2), so each device's slab rule is applied from outside. "Segments below both slabs" are dropped by the prototype.

@@TABLE matrix_export@@

- **It ran on every network with every preset that fits the field**: 42 runs with the designs' layers and 7 as delivered, none with an error; every picture and linear array is finite, 8 bit and of the device's size.
- **Time.** At 3 mm the scene costs 2.8 to 4.6 CPU s, a further acquisition 1.7 to 2.9 CPU s and the labels 5.9 to 9.8 CPU s. That is two to three times the cost on the stand-in networks (1.3, 0.9 and 4.8 CPU s at AngioVue 3 mm, table below; the design gives 1.0 to 1.5, 0.5 to 0.6 and 3.3 to 4.9 s there, and 0.7 GB with labels at 3 mm and 0.7 to 1.4 GB at 6 mm). At 6 mm 5.1 to 13.1, 2.1 to 6.6 and 10.9 to 28.3 CPU s, growing with the number of pixels (Triton 320, AngioVue 400, PLEX 500) more than with the number of segments. The labels cost three times an acquisition.
- **Memory.** 0.84 to 1.14 GB at 3 mm. At 6 mm 1.1 to 1.2 GB (Triton), 1.8 to 2.0 GB (AngioVue) and 2.3 to 2.45 GB (PLEX): the peak is in the labels with the fine grid of 2,000 px; scene and acquisition alone stay near 1.0 GB.
- **The slabs.** By itself the prototype cuts every device's slabs at the same two flat depths. With the rule of each device applied from outside it shows the same nearly empty PLEX deep slab as the thin volume (section 3.1): in the 6 mm picture of the units design the left two thirds of the deep slab have no vessels, with a sharp line where they begin (`out/sheets/fovea6_export_units.png`).
- **Away from the fovea, wide vessels leave the superficial slab.** A segment is in one slab, by the depth of its axis. The share of the length of vessels with a lumen of 20 um and more whose axis lies below the superficial slab, computed from the networks and the designs' layers without rendering (`tools/wide_in_slab.py`; in brackets the share that lies below the deep slab as well and is dropped); it is 0.00 in both 3 mm fields at the fovea for every design and rule:

@@TABLE wide@@

  In the field 6 mm from the fovea, with the AngioVue rule, 79 to 88 % of that length has a lumen that reaches 5 um or more into the superficial slab: a device, and the thin volume, show those vessels in the superficial picture; here they are in the deep picture only.
- **On the disc** it runs. On the mesh design, whose layer file lets all inner boundaries meet inside the disc, the trunks come out in capsule-shaped pieces, some in the superficial and the rest in the deep picture, and with the Zeiss rule the whole disc is black in both slabs, vessels included (the slab shrinks to 24 to 81 um there and the trunks lie below it; 6.7 % of the segments are dropped; `out/sheets/disc_export_mesh.png`). On the units and growth designs the trunks are whole in the superficial picture, with a few pieces where an axis dips through the boundary (`out/sheets/disc_export_units_growth.png`). Nothing is raised or reported in either case.

**As delivered** (the raw tables, the prototype's `StandinLayers` with flat boundaries at 91 and 200 um):

@@TABLE asis_export@@

- **As delivered, AngioVue, Triton and PLEX cut the same slabs**: on the units network the superficial slab holds a lumen area fraction of 0.303 and the deep slab 0.238 to 0.239 with all three presets. With each device's rule applied from outside they hold 0.284 and 0.261 (AngioVue), 0.385 and 0.139 (Triton), 0.456 and 0.015 (PLEX); the thin volume, which applies the rules itself, gives 0.291 and 0.265, 0.397 and 0.144, 0.466 and 0.015 on the same eye. So the two prototypes agree on what a slab holds once they are given the same layers and rules.
- **On the disc as delivered, a fifth of the network disappears without a word**: 20.2 % of the segments of the units disc field lie below the flat deep boundary at 200 um and are dropped, and most of what is left lands in the deep slab (mean grey 58 in the superficial picture, 93 in the deep one).
