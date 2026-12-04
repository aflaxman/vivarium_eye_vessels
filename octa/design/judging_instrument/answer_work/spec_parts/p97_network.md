## 12. What the instrument requires of the network and of the layer model

Each requirement, and whether `capillaries_spec.md` meets it. That file is still the version 2 against
which version 1 of this text was checked (06:52 on 3 December, md5 b8fdffc680a9d5591edd17c0da925373), so
the interface of section 2 stands; what changed here is the instrument's side (rows Q3, Q9, Q22 to Q25).
"Met" means that the specification says it; nothing of that specification is built yet.

| # | Requirement | State |
|---|---|---|
{{V1 1656 1657}}
| Q3 | The network complete to the border of 2.1 beyond the field on every side (86 to 161 um by preset; version 1 asked 0.1 mm, which was too little for A6 and T6), the same in every field of the eye | **Met**: margin 0.4 mm, "complete and the same in every field" |
{{V1 1659 1663}}
| Q9 | The surface that a device fits to the pigment epithelium, apart from Bruch's membrane, for the Zeiss rule | **Met** in form: `z_rpe` and `z_bm` (version 1 of that specification had Bruch's membrane under the name `z_rpe`). Its place, 20 to 22 um above Bruch's membrane (a quarter of the distance from the external limiting membrane), is assumed (its question 4). With it the Zeiss deep slab holds the deep bed between 1 and 3 mm from the fovea (its target K1: 0.999 in the rig; with Bruch's membrane in its place 0.40). Inside 0.9 mm the cut, 0.7 x (`z_rpe` - 110 um), lies below the deep bed (at 0.5 mm the cut is at 101 to 121 um and INL/OPL at 77 to 98 um), so that 20 to 21 % of the deep bed of a 3 mm field is in the Zeiss superficial slab only (attacker's X9). The pictures are the better for it (3.9); K1, which is measured from 1 mm on, does not see it. Version 1 of this text said the deep bed lies wholly in the Zeiss deep slab, which is wrong for the centre |
{{V1 1665 1676}}
| Q22 | (was implied by version 1: no lumen of a wide vessel in a slab below the one that shows it) | **Not required any more.** The capillary specification lets the lower wall of a drawn vessel come within 6 um of INL/OPL (its 3.4, rule 5), 30 to 45 um below AngioVue's cut: of the length of drawn vessels from 35 um on, 18 % has lumen in the deep slab of a 6 mm field and 96 % in the temporal field (X9). Version 1 showed that lumen at full brightness in the deep slab; with the limit on the looks (3.7) an A-scan does not see it there, and nothing is asked of the network |
| Q23 | The network of a field at any centre, so that the fixation offset of 7.1 can be acquired with the border of 2.1 | **Met** for `fovea` and `disc`: `capillaries.network(state, nodes, centre, side)` takes any centre that `check_field` accepts. **Not met** for `temporal` with a 6 mm preset: the corners of that field lie outside what `check_field` accepts, so the instrument offers `temporal` for the 3 mm presets only |
| Q24 | Networks to build and check the instrument on now | **Not met** by the capillary specification (nothing is built). Met from this side by the adapter of 2.3 and the files of 10.1, which are in a scratch directory (R19) |
| Q25 | A source of variation along a capillary | **Not asked.** The network has one lumen per vessel between two junctions (its 5.3), and rendered capillaries bead 0.02 less than real ones at 3 mm (R6). A lumen that varies from piece to piece does not mend that (A8), so nothing is asked of the network |

**What still does not fit**, in one list:

1. The key of the cell-free layer in the JSON (Q12): the instrument reads `meta["flow"]["cell_free_layer_um"]`
   and takes 0.9 um with a note where it is absent; the capillary specification names the rule and not the
   key.
2. The Triton rule (Q10): its target K1 is stated for the published Topcon offsets, which this specification
   does not use (D16); and no target says where the intermediate bed lies, which decides the Triton and
   PLEX pictures.
3. The Zeiss rule near the fovea (Q9): K1 is measured between 1 and 3 mm, the rule cuts below the deep bed
   inside 0.9 mm.
4. Speeds (Q13): specified at the published level, shown in a rig only; the instrument's slabs are too full
   when capillaries are saturated (R2).
5. The `temporal` field for 6 mm presets (Q23).
6. No network of the specification exists (Q21, Q24).

In the other direction, version 2 of the capillary specification asks three things of the instrument (its
1.3), and risk 24 there says that the instrument prototype cannot read what it writes. All three are in
this specification: the boundaries are read from the layer file (2.2), the depth axis takes its ends from
it (3.1), and a slab from the ILM begins at `z_ilm` (3.7).
