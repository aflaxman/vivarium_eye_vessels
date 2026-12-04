## 4. The gain at OCTA scale

3 mm networks of the eyes 6001 and 6002 at the fovea, built by this study's copy of the bed generator
(`bed_proto/`, the snapshot, checksums equal) on the trees of the unchanged engine, of the closing stage as
first built (`ref40_f15_tm1_nt`), of the stage that holds every vessel of 0.485 mm2
(`ref40_f15_tm1_nt_hold`, the best variant) and of the rules that act while the eye develops
(`tthinneg_f15`), and measured by the harness's quick table (`harness/measure.py PREFIX --quick`: AngioVue
3 mm, form VL, one acquisition, the network part; no flow rows). `code/octa_step.sh`; the harness's own table
of every network is `work/harness_out/NAME_SEED.md`, all rows of all of them side by side in
`tables/octa_two_eyes.md`. The bed generator took the changed trees without a change (16 to 33 s a field).
Cells are the mean of the two eyes (each eye in brackets where it matters); "real" is the harness's (ROSE-1
training folders, 30 scans, numbers only; Ma et al. 2021). By the harness, one acquisition scatters by 1 to 3
per circle for the counts of lines, by 0.5 to 1.6 for spokes and by 0.010 to 0.023 for the closed share at
equal length, and in quick mode less than three such SDs between two networks is nothing.

**Pictures, lines on circles of 0.6 / 0.8 / 1.0 / 1.2 mm:**

OCTA_LINES

**Pictures, the layout of the bed (the rows at equal length of line first):**

OCTA_LAYOUT

**Network (the harness's counts on the three-dimensional network):**

OCTA_NETWORK

What this says, row by row:

1. **The long bright lines on the outer circles come down to the real numbers.** Bright lines at 0.50 of the
   plateau on the 1.2 mm circle: 45 on the unchanged trees, 24 to 28 on the changed ones, 20.0 +- 4.1 in real
   pictures; at 0.60: 28 against 17 to 18, real 14.9 +- 2.8; spokes there 12.5 against 4.5 to 5.5, real 4.0 +-
   2.0. These differences (17 to 21 and 10 to 11 lines against an SD of 1 to 3 for one acquisition, 7 to 8
   spokes against 0.5 to 1.6) are in both eyes. On the 1.0 mm circle the bright lines fall as well (25.5 ->
   16.0 to 18.5 at 0.50; real 18.2); on 0.6 and 0.8 mm little moves.
2. **The straightness of the trunks shows in the picture as the node tables said it would**: straight radial
   lines 5.5 / 7.5 on the two outer circles with the unchanged trees, 7.0 / 5.0 and 6.0 / 5.0 with the closing
   stage (which holds the trunks), 1.5 / 2.5 with the rules that act while the eye develops (real 1.6 / 2.1).
3. **The layout of the bed does not change**: the closed share at equal length stays three times the real one
   (0.285 on the unchanged trees; 0.268, 0.314 and 0.236 on the changed ones; real 0.089), and the alignment
   between strands stays negative (-0.17 to -0.20 against +0.19). With the stage it is 0.268 without the hold (0.282; 0.254) and
   0.314 with it (0.332; 0.295): in eye 6001 higher than on the unchanged trees by three SDs of an acquisition
   and more, in eye 6002 lower; nothing that points to a gain. For the rules while developing it is lower in
   one eye of two (0.311 -> 0.211) and equal in the other. The reason is in the network rows: the drawn length
   of the superficial ring is nearly what it was (7.45 -> 7.23, 7.20 and 6.95 mm/mm2; under 15 um 4.23 -> 4.02,
   4.01 and 3.86). A change of the trees moves the thin vessels from long ways towards the fovea into short
   branches; it does not take them away, because the trees still carry the blood of every tissue site down
   to rows of three sites. What the continuity experiment found to close the picture (the drawn length under
   15 to 20 um, with the bed of the nerve fibre layer) is therefore still there, and so is the bed's own
   pattern. This part of the tell is not the growth engine's to mend; it belongs to how the network draws the
   thin rows and lays the beds.
4. **Labels**: the kept length at the 15 um cut falls from 4.06 to 3.4 to 3.5 mm/mm2 (graders mark 4.4); the
   crossings stay (16; 16, 15 and 14.5; real 17.2 +- 8.4); bifurcations with a kept parent rise from 102 to 126
   to 134 (80.5 +- 18.5 marked, by another definition).
5. **Where the beds hang**: the share of feeding places on arteries under 15 um stays at 0.88 to 0.91 and the
   ways through the bed are as long as before (median 0.48 to 0.53 mm). The dependence of the bed generator
   on the thin twigs is neither helped nor hurt in these rows; its flow was not solved here.
6. **One fault, of the first form of the stage only**: in eye 6002 its network has one crossing of a drawn
   artery and a drawn vein whose lumens overlap in depth (the specification's G4 asks for none; the bed
   generator lays the depths). The stage that holds the vessels of a photograph has none in either eye.
