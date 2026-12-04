
## 7. Looks: three rounds of look, compare, change, and what still gives the picture away

Every picture is made by one renderer (`octa/round3/render_v1`, unchanged: `triton_3mm` and `plex_3mm`,
forms "all" and "loss", superficial and deep slab) and stands beside real pictures of the same device at the
same scale: OCTAGON healthy eyes for the Triton, AROMA 3 mm scans graded Good (training folders) for the PLEX
Elite. Neither set is in a test part; no ROSE picture was opened; no file name of a real scan is written
anywhere. Each bed alone as a two-valued drawing (9.9 um per pixel, strokes of 16 um, cut at 91 x 91 px)
stands beside hand tracings of regions 1, 13, 2 and 4 of Giarratano's development part. Scripts:
`work/lookr.py`, `work/lines_sheet.py`. The sheets of the three rounds are in `sheets/rounds/` (`r1_*.png`,
`r2_*.png`, `r3_*.png`, on eyes 6001 and 6002); those of the delivered state are in `sheets/`:

- `sheets/look_final_triton_eyes6001_to_6004.png`, `sheets/look_final_plex_eyes6001_to_6004.png`: the
  delivered eyes 6001 to 6004, both forms, both slabs, beside two real scans of the device;
- `sheets/v1_and_now_eye6001_triton.png`, `sheets/v1_and_now_eye6001_plex.png`: the same eye in v1 and now;
- `sheets/v1_and_now_eye6001_beds_as_drawings_beside_tracings.png`: each bed alone, v1 and now, beside the
  four tracings.

**Round 1** (16:56; the state after the repairs of the intermediate bed, the removal and the ring). Seen:
the deep slab's hollow has a sharp polygonal edge on both devices and is wider than a real one on the
Triton; the deep slab is a net of closed cells of one size; the superficial bed is too even (spread of line
brightness 0.055 of the wide-vessel level against 0.080 real); the dark holes of 0.2 mm that v1's two thin
planes left in the deep slab are gone. Changed: the deeper beds begin nearer and fill in more slowly, the
lumens of the superficial bed differ more, the nerve fibre capillaries are shorter and fewer.

**Round 2** (17:06). Seen: the spread is 0.083 and 9 vessels stand out per circle where 14 did (real 7);
the hollow kept its sharp edge, because the edge is an arcade drawn by tips that turn along it. Changed: a
tip that arrives at the inner edge of a deeper bed joins the bed above or ends (no arcade); the
intermediate bed begins at 2 um of inner retina beyond the critical thickness.

**Round 3** (17:19). Seen: the arcade is gone and the hollow's edge is ragged, made of ends of loops; on the
Triton the hollow is smaller (0.75 x 0.6 mm in eye 6001; 0.95 x 0.75 before), but the net still stands at
full brightness at the edge where a real hollow fades over 100 to 200 um. Behind the ring the oblique
vessels read like the tracings' irregular loops where v1 had spokes. Changed after it: the deep bed turns
faster to its venules (requirement B9). Tried after it and taken back: tips that turn back from a sleeve
(section 0).

**The delivered eyes 6001 to 6004, looked at once at the end** (18:10; `sheets/look_final_*.png`, and eye
6001 in v1 and now in `sheets/v1_and_now_*.png`). What the task says to look for first:

- *Fans in the deep slab.* With the deep bed alone in the slab (PLEX Elite) they show: strands converge on
  bright feet over 100 to 150 um, and the bed between the feet is an open net, in kind like the short curved
  dashes of the real slab. With the intermediate bed in the same slab (Triton) only the feet show, as bright
  spots, and the bed between them is a net of closed polygons of one size; of the two real scans beside it
  neither is such a net, and one shows fans 0.3 mm wide.
- *Rows between artery and vein in the superficial slab.* Not seen as rows: the bed reads as a fine net at
  all angles under many straight bright lines.
- *Unevenness.* The number is at the real level on the Triton (0.079 against 0.080) and above it on the PLEX
  Elite (0.126 against 0.088); by eye the bed is still more even than the real scans of either device,
  whose density differs from patch to patch.
- *The ring.* An even closed line on a smooth outline, with vessels that leave it obliquely; the two
  tracings with a zone (regions 1 and 13) have bays and notches and fewer, larger loops behind the ring.
- *v1 beside now, eye 6001.* Deep slab: the dark holes of 0.1 to 0.2 mm are gone, the arcade along the
  hollow is gone, the hollow is smaller; its edge is as hard as it was. Intermediate bed alone, as a
  drawing: an even net of polygons where v1 had clumps and holes. Deep bed alone: strands that converge on
  a foot. Superficial slab: the band and the spokes round the zone are gone, and in their place the bed is
  visibly thinner in a band of about 0.2 mm round the zone, which the two real scans do not show (the dip
  of the superficial length, section 0, item 3, and the renderer's slab by label: the single sheet near the
  fovea, where the beds merge, does not fall into the superficial slab).

**Measures that read real and rendered pictures alike** (none is this builder's code; the twig
experiment's counter `octa/twigs/code/spokes.py`, the continuity experiment's
`octa/continuity/real/code/cont_measures.py` read at equal length of line as the coordinator's note of
13:45 says, and the sprouts designer's count of bright centres; the experiments they come from were one
agent's work each; the twig experiment has since been verified (note of 15:04) and so has the answer of the
continuity experiment (note of 16:43: its four layout measures "stand as measured"); the application of
those measures to the deep slab, further down, is mine and checked by nobody). Medians over the pictures of
a column:
{PICTURES_TABLE}

Read. On the Triton the spread of line brightness is at the real level in the pictures as they are (it is
what `lumen_sd` of the superficial bed was set on), and fewer vessels stand out than in v1 and in sprouts,
still more than in a real scan. On the PLEX Elite the same networks give a spread above the real one (0.126
against 0.088; v1 0.129, sprouts 0.096) and half as many vessels that stand out as a real scan (3.5 against
7.0): the pictures of two devices disagree about the same bed, so the number set on the Triton's is not
shown to be a property of the bed. The probe below says what is: with the thin drawn vessels and the nerve
fibre bed taken away the two devices agree (0.055 to 0.060, where real scans have 0.080 and 0.088), so the
bed by itself is still more even than a real one, and what the pictures as they are add to its spread is
the thin drawn vessels and the nerve fibre bed. The four layout numbers of the superficial slab (closed
share, largest piece, alignment, links) did not move: sprouts as delivered is nearer to the real ones than
v1 and than this version, and v1's variant with longer strands is no nearer either (log, 17:10).

**Through the probe** of the coordinator's note of 14:21 (the delivered eye 6001 without its drawn pieces
under 15 or under 20 um and without the bed of the nerve fibre layer; `work/probe.py`, rendered and measured
the same way; median of the two probes, Triton, superficial slab, form all / loss): closed share of the dark
ground at 15 mm/mm2 0.205 / 0.165 (real 0.152; the picture as it is 0.39), share of the line in links
0.239 / 0.250 (real 0.302; as it is 0.46), largest piece 0.056 / 0.075 (real 0.089), spread of line
brightness 0.055 / 0.060 (real 0.080), and alignment between strands -0.154 / -0.135 (real +0.093). So what
closes the cells of the rendered slab and cuts its lines into short links is what crosses the bed (thin
drawn vessels and the nerve fibre bed: the verified answer of the continuity experiment says the same), and
two things are the bed's own: it is still more even than a real one once the thin drawn vessels are gone,
and its strands lie across each other where real strands run together.

**The deep slab at equal length of line** (the same measures in the parafoveal ring of the deep picture; my
application of them, checked by nobody): real Triton closed share 0.055, alignment between strands +0.183,
links 0.185; real PLEX 0.063, +0.157, 0.152. The table has the rendered ones: with the deep bed alone in the
slab (PLEX) the alignment is positive and near the real one (+0.137; v1 -0.042, sprouts +0.143) and the
closed share fell (0.153; v1 0.202) but is still more than twice the real one; with the intermediate bed in
the slab (Triton) the two nets lie across each other (alignment -0.14 to -0.17, twice the links, four times
the closed share). The coordinator's note of 16:39 quotes the same sign and size from the model experiment
(one agent's work).

**What still gives the picture away, sorted.**

*The pattern (this prototype's to change):*
1. Deep slab: the edge of the hollow is hard. The beds begin at about half their plateau (the published
   profile near the zone asks for that: B4), so the net is at full brightness at its first vessel; a real
   hollow fades.
2. Deep slab: between the feet of the venules the bed is a net of closed cells of one size (two to four
   times the closed share of a real slab at equal length of line); the fans show as bright stars at the feet
   and as an order that the judge's number carries (cos^2 to the foot 0.62 to 0.68) but the eye does not see
   beyond 100 um. Where the intermediate bed lies in the same slab (Triton) it lies across the deep bed: a
   real slab of both shows strands that run together. Bright centres per mm2: fewer than in real slabs on
   both devices, where v1 and sprouts were too.
3. Superficial bed: between two arteries of 20 um and more that run side by side 0.13 to 0.2 mm apart, and
   in a margin of about 40 um beside every sleeve, the bed is thin or absent (a tip that would enter a
   sleeve ends and its vessel regresses); eye 6001 has such a patch of 0.3 x 0.35 mm 1.2 mm temporal. The
   arteries side by side are the trees'; the empty corridor is the pattern's (tried: tips that turn back,
   taken back for B1).
4. Superficial bed: its strands lie across each other and across the drawn vessels (alignment between
   strands -0.15 through the probe, -0.19 in the picture as it is, +0.09 real). The rows from artery to
   vein (requirement B8, cos^2 0.66) stand at right angles to the drawn vessels they join, and the bed
   passes under veins and thin drawn vessels at any angle (v1's repair of the wiring, kept); sprouts, whose
   capillaries turn along every drawn vessel, has -0.03.
5. Superficial slab: the bed looks thinner in a band of about 0.2 mm round the zone than in v1 and than in
   the real scans. By the judge's rings it is at the level of its plateau there (v1 was 22 % over the
   plateau at 500 to 600 um, which is the hump the dip took away), so what a real scan has more there is
   probably not the superficial bed's own length but the single sheet of the merged beds, which the
   renderer cannot put into the superficial slab (below); untested.
6. The ring is the declared outline: an even line with vessels leaving it; real zones end in a ring with
   bays and notches. The outline is units' (the specification's section 2), so bays would have to be made
   there.
7. The bed of the nerve fibre layer is still round 1's: long parallel capillaries along the fibres, joined
   at their ends only, which stripe the superficial slab.

*The trees (not this prototype's):* two to three times as many bright lines of middle width in the
superficial slab as in a real scan, straight and aimed at the fovea (23 vessels of 20 um and more enter a
3 mm field where a real macula has seven to nine pairs: coordinator's note of 15:04); arteries that run side
by side at 0.15 mm; the calibres of the drawn vessels.

*The renderer (not this prototype's):* clean bright lines on black in the deep slab where a real one is dots
and short dashes in a haze; capillaries of one width; thin crisp lines in the PLEX superficial slab where the
real one is soft and broad; a vessel goes into a slab by the label of its bed, so the single sheet of
capillaries near the fovea cannot fall into the superficial slab as it does on a device, which is part of
why a real deep hollow is wide and soft.

## 8. Not done, and known faults of what is delivered

1. **Flow** (judge's fault 3): F4, F5 and F8 are missed and the solve needs more pressure at the arterial
   roots than the tree has, as in v1 and in every round 2 design (section 6, C1 and C2). Nothing of the
   specification's places, pathways, ties and lumens (5.1 to 5.3) is in the prototype; two cheap changes of
   the places were tried and did not hold on a second eye (log, 17:22).
2. **The bed of the nerve fibre layer is not the specification's rule 3.6** (coordinator's notes of 13:45,
   16:39 and 16:43, which made it part of this stage's repairs): sheets by thickness of the layer, joins between neighbours, links to
   the superficial bed along a capillary, ends before the wall of a drawn vessel are not built. Two numbers
   of round 1's rule were changed (length range, number). It is exempt from the removal of vessels on no
   way, so a capillary of it can be without a way where the saved edge cuts it. What the missing rule
   costs, by the judge's count of crossings at one depth: 142 +- 52 times per 3 mm field a lumen of this
   bed passes through another lumen (v1: 166), 87 of them through a drawn artery and 26 through a drawn
   vein (the specification's rule ends a capillary 4 um before such a wall), 20 through another capillary
   of the bed and 9 through one of the superficial bed. And its reach is 0.85 mm (item 6).
3. **B5, the loop of the intermediate bed**: 7,469 um2 in the mean of the eight eyes, 38 % over the published
   area (sprouts 8,001; the deep and the superficial loop are inside the 25 %). With this growth the loop
   area times the square of the length is the same whatever the knobs (log, 17:10): a net that is one plane
   in plan cannot have the published loop at the published length; the two planes of v1 had it in
   projection only, with the faults that the judge found.
4. **B1**: the superficial bed holds together a little less than in v1 on the eight eyes (0.948 against
   0.956; the dip of its length round the zone, section 0, item 3) and as in v1 on unseen eyes (0.944 on
   six; v1 0.929 to 0.942 on four): under the mark of 0.95 in both. What falls off lies behind an artery
   that leaves the field. Two rules for it were tried and set aside (section 0).
5. **B10, number (1)**: the intermediate bed is not the steepest of the three, neither in the parafoveal ring
   (17.1 degrees; the superficial sheet, which dives along the foveal slope, 22.1) nor at 2 mm nasal (13.7
   against 16.0: the superficial sheet is lowered under every drawn vessel). 9 to 21 % of its length (mean
   15 %) lies above z_ipl_inl - 9 um, the slab border of one instrument preset (v1: 25 %; sprouts 1.5 %): the
   upper level of a bed that uses the thickness the layer model gives it.
6. **Reach**: no strict bound of growth is stated below the 1.0 mm that is built, and the room to spare is
   thin. Measured (section 6, A3; 17 builds of 11 eyes with a halo of 0.8, 0.6, 0.3 mm or none): the
   farthest piece or lumen that changes lies 0.87 mm from the edge of a built box for the grown beds (the
   deep bed of eye 6007: 70 pieces and 55 lumens, the last bed in the chain of superficial, intermediate and
   deep growth, removal and ways) and 0.85 mm for the nerve fibre bed (eye 6003; v1 0.93). The judge found
   0.80 and 0.93 mm for v1 in 30 builds: the reach is where it was, and the first seven builds of this
   stage had shown 0.72 and 0.60 mm, so more builds may find more. What holds the delivery is A1 (in 36
   comparisons of two full builds no piece of what is saved differs) and the other side of the test: built
   with more tissue (halo 1.2 mm), each of the eight delivered 3 mm fields is the delivered build piece for
   piece, lumen for lumen and label for label, in the field proper and in what is saved (`work/reach2.sh`;
   12 to 13 s a field). So nothing of what is delivered depends on where the built box ends. A caller who
   wants more room builds with `halo=1.2`. Bounded by their rules are the removal
   (0.5 mm), a way (0.30 mm) and a capillary of the nerve fibre bed (0.35 mm from its seed, a join within
   0.09 mm); a dead branch wider than 0.5 mm would be left standing, which did not happen in what is saved
   in any field built.
7. **Lumens through lumens off the drawn vessels** (judge's faults 8 and 11). Better: no lumen of the
   intermediate bed runs through one of the deep bed (v1: 10.6 per field). Worse: lumens of the superficial
   and of the intermediate bed pass through each other 8.9 times per field (2 to 16; v1: 3.9), all of them
   within 0.5 mm of the foveal centre, where the intermediate bed now begins 2 um of inner retina beyond the
   critical thickness (v1: 12) and the two sheets are a lumen apart; the price of an intermediate zone of
   the published width, not repaired. As before: a capillary of a bed against a vessel between beds (16.8 /
   33.2 / 24.9 per field for the three beds; v1 15.9 / 46.8 / 25.5), and what every design inherits from
   units.
8. **Behind the ring, the first 60 um**: by the one code for tracings and networks (`measure/ringdir.py`) the
   vessels there run round more than in the tracings (cos^2 to the direction away from the zone 0.243
   against 0.335 +- 0.052; v1 0.304), while the judge's band at 10 to 30 um is at 0.43 (about 0.4 asked; v1
   0.65). The two codes do not agree on what the first 60 um are and I did not find out why (the drawing of
   9.9 um per pixel smears the ring's own line into the band; untested). From 60 um on the network is at
   the tracings' level.
9. **The rule for thin twigs**: T6+T3@20 is withdrawn (note of 15:04); T6@20 was not built; the function
   through which every drawn piece passes (`field.drawn_pieces`) is the identity.
10. **Looks**: three rounds on eyes 6001 and 6002 only; the delivered eyes 6001 to 6004 were rendered once at
   the end. The probe of the note of 14:21 (the picture without drawn vessels under 15 or 20 um and without
   the nerve fibre bed) was made for eye 6001 only and at the end: no round of looks was steered by it.
   B1 fell with the dip of the superficial length (section 0, item 3) and the final run was not repeated
   without it.
11. **Three short experiments at the end, not in the delivery** (`work/last_exp.sh`, two eyes each, one
    parameter changed, judge's code; `measured/last_experiments.json`; log, 18:24). They say what the three
    things that got worse since v1 would cost to take back.
    - The intermediate bed beginning 7 um beyond the critical thickness (delivered 2; v1 12): lumens of the
      superficial and the intermediate bed through each other 14 -> 9 and 16 -> 8 per field (eyes 6002,
      6003); largest circle of the intermediate zone 729 -> 765 and 648 -> 698 um (published 522 +- 120).
      Half of the overlaps for 35 to 50 um of zone.
    - Vessels that leave the ring at 20 to 60 degrees (delivered 35 to 70): the judge's band at 10 to 30 um
      0.34 -> 0.37 and 0.30 -> 0.39 (eyes 6004, 6006); the tracing code at 15 to 60 um 0.19 -> 0.24 and
      0.20 -> 0.20. The lean is not what makes the first 60 um run round by the tracing code.
    - The dip of the superficial length at 9 % (delivered 17 %; v1 none): B1 0.919 -> 0.927 in eye 6004
      (0.964 without any dip) and 0.916 -> 0.919 in eye 6008, with half of the hump back (eye 6004: 28.3
      mm/mm2 at 500 to 600 um against 25.0). What B1 lost in eye 6004 is one bridge of the bed that goes at
      a small dip already; there is no middle value that keeps both.
12. Passed on unverified: the deep-slab numbers of the coordinator's note of 16:39 and my own application of
    the continuity measures to the deep slab (section 7); the count of bright centres (the sprouts
    designer's counter); the first builders' numbers on tracings (`measure/ringdir.py`), which the judge did
    not repeat and which this stage only ran again on the new networks; my reading of the judge's flow solve
    by shares of dissipation (section 6, flow diagnosis) and the counts of places and ways
    (`measured/places_and_ways_note_1421.json`). Verified by others, by the coordinator's notes of 15:04 and
    16:43: the twig experiment and the answer of the continuity experiment; the four layout measures "stand
    as measured".
