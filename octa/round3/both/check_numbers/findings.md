# The numbers that decide between order after and order first: a check from outside the stage

Folder `octa/round3/both/check_numbers/`, 4 December 2026, 15:08 to 16:20 UTC. Written by an agent that did not make the probe copy and did not write the stage's measuring scripts. Everything is of simulated eyes; no real picture was opened and no ROSE data used. There is no composite score: every number stands by itself. Nothing went into the package or the repository. The log is `log.md` beside this file.

## 0. In short

**Nothing that I measured speaks against order after (A) for a first data set of macular fields. The three numbers that the choice rests on (what A takes, the holes it leaves, the blood in what order first keeps) come out again on 6 eyes that the stage did not build (6929, 6802, 6930, 6804, 6931, 6932), with code of my own. Three sentences of the stage's findings do not stand as written, one of them in the text for users; each of them makes order first weaker or leaves the choice as it is.**

1. **What A takes (section 2): stands, on the low side.** 12.4 mm of superficial bed per 6 mm field (8.1 to 16.8; 1.10 % of that bed) in 30 parts, where the stage has 15.4 mm (1.29 %) in 32; 4.0 mm per 3 mm field (the stage 5.3). The bed of the nerve fibre layer over it: 9.5 mm (the stage 12.3).
2. **"None of it within 1 mm of the fovea, in any eye" DOES NOT STAND.** In eye 6930 order A takes 0.54 mm of superficial bed within 1 mm of the fovea that order first holds (nearest piece 0.89 mm out) and 0.74 mm that the delivered pattern holds (nearest 0.73 mm). One eye of 6; small; but the sentence for users has to change.
3. **The holes (section 3): A's stand.** Largest circle of the superficial bed 302 um under A against 240 as delivered (the stage 270 against 226; my counter reads 4 to 6 um more than the stage's on the same networks). A device's slab as the stage cut it: 14.2 spaces above 0.03 mm2 per field under A, 7.7 as delivered (the stage 11.8 and 7.4). **Order first does NOT keep the delivered look in that slab on my eyes**: 10.8 under G (the stage 7.8 for F). Separated on two eyes by laying the beds of one network over the other's: most of that surplus is the MENDED BED itself, which leaves more of the slab's cells open than round 1's bed did (with the delivered pattern's own superficial bed under it the slab has 9 such spaces where D has 4 in eye 6929, 15 where D has 12 in eye 6802); the rest is superficial bed that G lacks (3.2 mm per field that the delivered pattern holds). And the count hangs on where the slab is cut: 10 um higher the same fields hold 27 / 32 / 29.
4. **The blood (section 4): stands, by a solve of my own and under two other treatments.** Of the length that only order first keeps in a 6 mm field, 49 % runs below a tenth of its bed's mean speed (the stage 55 %; the bed itself 16 %); with pressures instead of inflows at the arterial roots 54 %; 41 % lies in parts whose mean is below a tenth (the stage 37 to 43 %). My program and the second judge's give the same flow in every piece of the one field where I ran both. Every such part hangs on links of the bed (179 of 179). **"About a third hang on nothing else" does not stand as worded**: the stage's script does not look at drawn vessels; 39 % of that length sits on a drawn vessel, mostly a venule into which its blood leaves (less often an arteriole that feeds it), and 7 % hangs on links alone. The patch of eye 6803 done by hand is of that kind: 39 links in, a drawn venule out.
5. **The cut of a field (section 5): no artefact in WHICH vessels go** (eye 6929: the same pieces in the 6 mm, the 4 mm and the 3 mm field, to the piece). There is one in HOW FAST the blood runs near the edge of a small field: per eye the 3 mm number moves with the cut (eye 6802: 0.56 by the field's own solve, 0.00 read from the 6 mm solve), pooled it does not; the 6 mm number stands in the field proper too.

## 1. What is mine, and what I used of others

**Mine** (all in `check_numbers/code/`, written in this run, importing nothing of the stage or of an earlier judge):

| file | what it does |
|---|---|
| `cn_lib.py` | reads a network; matches pieces between networks by their two ends (x, y, depth rounded to 1 nm, order of the ends ignored) and, for what has no partner, once more by geometry (the middle of a piece within 10 nm of an unmatched piece of the same bed: "the same vessel cut otherwise"; this second pass found 0 pieces in every comparison); parts = pieces that hang together through shared nodes |
| `cn_take.py` | task 1: what one state holds and another does not, by bed; parts, widths, distance from the fovea |
| `cn_holes.py` | task 2: the largest empty circle by true distances (points every 1 um along the pieces, the walls of the drawn lumens, the outline of the zone, the nerve head; grid of 6 um, refined to 0.5 um); the slab by depth against the layer file (my own bilinear reading); a drawn mask painted by my own rule (a pixel of 4 um is vessel when its centre lies within radius + 7.5 um of the axis of a piece); closed spaces by connected components of a graph of pixels (scipy.sparse.csgraph, not ndimage.label) |
| `cn_blood.py` | task 3: Poiseuille with the in vivo viscosity law of Pries and Secomb written down from the published formula, my own tree pressures, my own demand field and its hand-over to the roots, my own sparse solve (nodes of degree 2 taken out first, then the junctions, then the nodes between; conservation at every free node checked: the largest imbalance is below 1e-7 of the throughput in every solve) |
| `cn_cut.py` | task 4: the same pieces in two fields of one eye |
| `cn_why.py` | the slab of one network with the superficial bed of another under it: which bed makes order first's surplus of large spaces (section 3.5) |
| `cn_sum.py`, `cn_hold.py`, `cn_final.py`, `cn_findings.py`, `cn_text.py` | tables from the records; my counter beside the stage's on one field; this file, assembled from the records and from `parts/` written by hand |

**Eyes of mine, none of them built with the probe by the stage** (its `rec/build` holds 6701, 6702, 6801, 6803, 6928, 7113 to 7118 only): the judging eyes 6929, 6802, 6930, 6804, 6931, 6932, grown eyes copied read-only from the cache of the removal's judge (one checksum held against the stage's cache). Fields: 6 mm and 3 mm at the fovea, each in the states D (the pattern as delivered: `{"bed0": "before", "dead_wide": "leave"}`), A (order after: the probe's defaults) and G (order first, the bed's pieces among what may go: `{"bed0_order": "first", "bed0_in_graph": "may_go"}`); for eye 6929 also 4 mm about (0.5, 0) in the three states; for eye 6802 also 6 mm under F (the bed staying); for eyes 6929 and 6802, D and G at 6 mm were built a second time an hour later for `cn_why.py` (the same md5 of all three files as the first time; the same hash seed, so this is not rule A2). One eye of the stage, 6803 at 4 mm about (0.5, 0) under G and A, for the part by hand. No fresh eye (7119 to 7124) was grown: the time went into six states per eye.

**The probe**: `check_numbers/proto` is a copy of `judge/proto` (25 files, every `.py` the same md5); its `nfl.py` and `hashing.py` are the mended bed's files by checksum (51768745..., 901e304e...). I opened neither `nfl.py` nor `assemble.py` nor the mended bed's `design.md`. I did not read the probe's diffs: the copy is the other checker's task; I ran it.

**Used of the stage or of earlier judges, and why:**
- `judge/code/jb_build.py` (copied as `code/build_one.py`): a wrapper that calls `assemble.make` and writes seconds, memory and checksums. It measures nothing.
- `judge/code/jb_holes.py` with the removal judge's `jd_gaps.py` / `jd_holes.py`, unchanged, ONCE, on my three networks of eye 6802: to hold my counter against the stage's on the same field (section 3.4). No number of mine comes from it.
- `judge/code_b/flow_solve.py` (the second judge's solve), unchanged, ONCE, on my network of eye 6803 under G: to say what that solve gives the pieces that join the patch (section 4.2). Every other number of the blood is from my solve.
- Read, not run: `jb_flowstat.py`, `jd_holes.py`, `jd_gaps.py`, the findings of the stage and of the removal's judge, the records `dead/judge/rec/gaps/e6802.json` and `e6804.json` (the removal judge's largest gaps of two of my eyes, to hold my circles against a third counter).

## 2. What order A takes, and where (task 1)

Built for each of my 6 eyes (6929, 6802, 6930, 6804, 6931, 6932): the pattern as delivered (D), order after (A) and order first with the bed's pieces among what may go (G), 6 mm and 3 mm at the fovea; what is saved compared piece by piece (`cn_take.py`). No piece of any comparison was "the same vessel cut otherwise", no drawn piece differs between the states, the deep bed is the same in every pair, and the intermediate bed but for 0.13 mm at the most (eye 6931, in the dead part that the delivered pattern leaves standing).

**6 mm at the fovea** (what is saved: field and margin)

| eye | order first holds, A does not: superficial mm (field proper) | % of that bed | parts | widest, mm (box diagonal) | nearest to the fovea, mm | of it within 1 mm / 1.5 mm, mm | the delivered pattern holds, A does not: mm (%) | nearest, mm | within 1 mm, mm | bed 0 that order first holds and A does not: mm, parts, widest, nearest | A holds, order first does not: superficial mm (nearest) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6929 | 10.88 (8.90) | 1.05 | 25 | 0.45 | 1.09 | 0.00 / 1.54 | 8.13 (0.79) | 1.11 | 0.00 | 9.55, 44, 0.46, 1.17 | 0.41 (1.40) |
| 6802 | 8.06 (6.64) | 0.81 | 21 | 0.34 | 1.94 | 0.00 / 0.00 | 10.90 (1.09) | 1.25 | 0.00 | 6.75, 36, 0.43, 1.92 | 0.38 (0.86) |
| 6930 | 13.96 (12.17) | 1.18 | 32 | 0.36 | 0.89 | 0.54 / 0.95 | 10.87 (0.92) | 0.73 | 0.74 | 9.98, 45, 0.43, 1.28 | 0.51 (1.07) |
| 6804 | 16.07 (13.12) | 1.41 | 37 | 0.50 | 1.56 | 0.00 / 0.00 | 15.29 (1.34) | 1.60 | 0.00 | 13.77, 65, 0.50, 1.37 | 0.42 (1.42) |
| 6931 | 8.73 (5.50) | 0.82 | 25 | 0.35 | 1.36 | 0.00 / 0.34 | 14.65 (1.37) | 1.21 | 0.00 | 6.54, 31, 0.43, 1.41 | 0.40 (1.29) |
| 6932 | 16.81 (16.31) | 1.31 | 39 | 0.40 | 1.06 | 0.00 / 1.12 | 12.60 (0.99) | 1.38 | 0.00 | 10.71, 52, 0.47, 1.21 | 0.55 (1.46) |
| mean (least to most), 6 eyes | 12.42 (8.06 to 16.81) (10.44 (5.50 to 16.31)) | 1.10 (0.81 to 1.41) | 29.8 (21.0 to 39.0) | 0.40 (0.34 to 0.50) | least 0.89 | 0.09 (0.00 to 0.54) / 0.66 (0.00 to 1.54) | 12.07 (8.13 to 15.29) (1.08 (0.79 to 1.37)) | least 0.73 | 0.12 (0.00 to 0.74) | 9.55 (6.54 to 13.77), 45.5 (31.0 to 65.0), 0.45 (0.43 to 0.50), least 1.17 | 0.45 (0.38 to 0.55) (least 0.86) |

**3 mm at the fovea** (what is saved: field and margin)

| eye | order first holds, A does not: superficial mm (field proper) | % of that bed | parts | widest, mm (box diagonal) | nearest to the fovea, mm | of it within 1 mm / 1.5 mm, mm | the delivered pattern holds, A does not: mm (%) | nearest, mm | within 1 mm, mm | bed 0 that order first holds and A does not: mm, parts, widest, nearest | A holds, order first does not: superficial mm (nearest) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6929 | 4.38 (2.72) | 1.26 | 10 | 0.45 | 1.09 | 0.00 / 1.54 | 2.15 (0.62) | 1.11 | 0.00 | 3.77, 18, 0.37, 1.17 | 0.21 (1.40) |
| 6802 | 0.54 (0.00) | 0.15 | 3 | 0.11 | 1.99 | 0.00 / 0.00 | 2.33 (0.64) | 1.25 | 0.00 | 0.29, 2, 0.16, 1.92 | 0.23 (0.86) |
| 6930 | 6.08 (2.74) | 1.50 | 15 | 0.29 | 0.89 | 0.54 / 0.95 | 5.51 (1.36) | 0.73 | 0.74 | 2.75, 14, 0.35, 1.28 | 0.34 (1.07) |
| 6804 | 3.21 (0.00) | 0.83 | 11 | 0.27 | 1.56 | 0.00 / 0.00 | 2.46 (0.64) | 1.60 | 0.00 | 2.32, 19, 0.37, 1.37 | 0.25 (1.42) |
| 6931 | 2.15 (0.74) | 0.62 | 9 | 0.21 | 1.36 | 0.00 / 0.34 | 5.54 (1.58) | 1.21 | 0.00 | 0.66, 5, 0.19, 1.41 | 0.30 (1.29) |
| 6932 | 7.62 (2.72) | 1.73 | 17 | 0.36 | 1.06 | 0.00 / 1.12 | 5.11 (1.16) | 1.38 | 0.00 | 1.35, 16, 0.16, 1.21 | 0.13 (1.46) |
| mean (least to most), 6 eyes | 4.00 (0.54 to 7.62) (1.49 (0.00 to 2.74)) | 1.01 (0.15 to 1.73) | 10.8 (3.0 to 17.0) | 0.28 (0.11 to 0.45) | least 0.89 | 0.09 (0.00 to 0.54) / 0.66 (0.00 to 1.54) | 3.85 (2.15 to 5.54) (1.00 (0.62 to 1.58)) | least 0.73 | 0.12 (0.00 to 0.74) | 1.86 (0.29 to 3.77), 12.3 (2.0 to 19.0), 0.27 (0.16 to 0.37), least 1.17 | 0.24 (0.13 to 0.34) (least 0.86) |

**The stage's numbers beside mine** (the stage: its eyes 6701, 6702, 6801, 6803, 7113 to 7116, order first = F; mine: 6929, 6802, 6930, 6804, 6931, 6932, order first = G, which holds F's superficial bed to the piece on the one eye where I built both, 6802):

| | the stage | mine |
|---|---|---|
| superficial bed that order first holds and A does not, 6 mm, mm | 15.42 (10.38 to 21.46) | 12.42 (8.06 to 16.81) |
| as a share of the superficial bed in what is saved, % | 1.29 (0.88 to 1.82) | 1.10 (0.81 to 1.41) |
| of it in the field proper, mm | 13.79 (8.85 to 19.75) | 10.44 (5.50 to 16.31) |
| in how many parts | 32.5 (22 to 44) | 29.8 (21.0 to 39.0) |
| parts wider than 0.5 mm per field (box diagonal) | 0.6 (in 3 of 8 eyes; the widest 0.78 mm) | 0.17 (in 1 of 6 eyes; the widest 0.50 mm) |
| parts wider than 0.3 mm per field | 2.9 (0 to 4) | 3.0 (1.0 to 4.0) |
| superficial bed that the delivered pattern holds and A does not, 6 mm, mm (%) | 13.59 (8.37 to 20.62); 1.14 % | 12.07 (8.13 to 15.29); 1.08 % |
| bed of the nerve fibre layer that order first holds and A does not, 6 mm, mm | 12.29 (7.91 to 18.47) | 9.55 (6.54 to 13.77) |
| links and ties (between beds) that order first holds and A does not, 6 mm, mm | 10.72 (7.46 to 14.44) | 9.25 (6.68 to 11.51) |
| superficial bed that A holds and order first does not, 6 mm, mm | 0.44 (0.25 to 0.65) | 0.45 (0.38 to 0.55) |
| 3 mm at the fovea: superficial that order first holds and A does not, mm; in the field proper | 5.27 (2.78 to 7.19); 2.01 (0.98 to 4.36) | 4.00 (0.54 to 7.62); 1.49 (0.00 to 2.74) |
| 3 mm: as a share of the bed, %; parts; the widest | 1.32 (0.75 to 1.80); 12.5 (8 to 18); none wider than 0.45 mm | 1.01 (0.15 to 1.73); 10.8 (3.0 to 17.0); the widest 0.45 mm |
| 3 mm: bed 0 that order first holds and A does not, mm | 3.09 (1.30 to 5.13) | 1.86 (0.29 to 3.77) |
| superficial bed that goes within 1 mm of the fovea | NONE, in any eye | against order first: 0.54 mm in eye 6930 (1 of 6 eyes); against the delivered pattern: 0.74 mm in eye 6930 (1 of 6 eyes) |
| the nearest piece that goes, mm from the fovea | beyond 1 mm | against order first 0.89; against the delivered pattern 0.73 |

**What I read from it.**
- **The amount stands, on the low side.** On my eyes order A takes 12.4 mm of superficial bed per 6 mm field that order first holds (8.1 to 16.8; 1.10 % of that bed), where the stage has 15.4 mm (1.29 %): the same kind of number, about a fifth less, in as many parts (30 against 32), which are narrower (1 part wider than 0.5 mm in 6 fields where the stage has five in eight). With it go 9.5 mm of the bed of the nerve fibre layer in about 46 small parts (none wider than 0.50 mm, none nearer to the fovea than 1.17 mm) and 9.2 mm of links and ties. Where it lies: 8.1 mm between 1.5 and 3 mm from the fovea, 3.6 mm beyond 3 mm (the corners and the margin), 0.66 mm within 1.5 mm.
- **"NONE WITHIN 1 mm OF THE FOVEA, IN ANY EYE" DOES NOT STAND.** In eye 6930 order A takes 0.54 mm of superficial bed within 1 mm of the fovea that order first holds: a part of 0.36 mm at (-0.151, -0.931) mm whose nearest piece lies 0.89 mm from the fovea, and most of a part of 0.39 mm at (-1.005, 0.029) mm, nearest 0.93 mm; and it takes 0.74 mm that the delivered pattern holds (a part of 0.83 mm, 0.31 mm across, at (0.317, -0.859) mm, nearest piece 0.73 mm), which order first does not hold either. The 3 mm field of the eye has the same. In my other eyes the nearest piece that goes lies at 1.09, 1.94, 1.56, 1.36, 1.06 mm (against order first). Nothing in the pattern keeps such parts beyond 1 mm: the bed of the nerve fibre layer comes as near as 0.62 mm to the fovea (by eye: 6802: 0.84, 6930: 0.62, 6804: 0.81, 6931: 0.98, 6932: 0.67 mm; eye 6929 was not asked). The amounts are small (half a millimetre in one eye of 6); the sentence for users has to say "little", not "none".
- **Order first is not the delivered pattern in the superficial bed either.** G holds 3.3 mm per 6 mm field that D does not (1.6 to 4.8) and lacks 3.2 mm that D holds (0.9 to 7.8; parts up to 0.72 mm across): the mended bed carries other parts than round 1's bed did, and the bound is wider (in eye 6931, 3.1 mm of what D holds and G does not is the delivered pattern's own fault, the dead part 0.72 mm across that the old bound left standing; in my other eyes the build record of D names nothing left standing in what is saved). The totals agree to a millimetre or two, as the stage says; the places do not.
- **A small thing the other way**: what A holds and order first does not is 0.45 mm of superficial bed per 6 mm field in parts under 0.1 mm (ties of bare tips by their size), one of them 0.86 mm from the fovea in eye 6802. So the superficial bed within 1 mm of the fovea is not the same piece for piece under the two orders in every eye (the stage: "the same in all eight eyes"); it is the same but for a tie.

## 3. The holes (task 2)

### 3.1 My counter (`cn_holes.py`), and how the stage cut the slab

- **The largest circle**: the largest circle with its centre in a window that holds no centre line of the superficial bed (pieces that are not drawn, bed 1), no drawn lumen and no barred place (the inside of the declared outline of the avascular zone; the nerve head). Sleeves beside arteries are not barred, as in the stage. I take TRUE DISTANCES: points every 1 um along every piece, the points of the walls of the drawn lumens, the outline of the zone, in a k-d tree; the field of distances on a grid of 6 um, then refined about the best place on a grid of 0.5 um. Windows: the 6 x 6 mm square (the stage's number), the ring 1.5 to 3 mm from the fovea, within 1.5 mm, and the corners of the square beyond 3 mm.
- **The slab as the stage cut it** (`jd_holes.load`, `jb_holes.pieces`): every drawn vessel with its lumen, and every piece that is not drawn whose MIDDLE lies above the surface `z_ipl_inl` of the layer file of its own network at that place (depth of the middle less the interpolated surface, below 0). I read the layer file with a bilinear reading of my own. What that cut holds on my eyes (share of the length in what is saved, state A): all of the bed of the nerve fibre layer, 99 % of the superficial bed, 45 to 46 % of the intermediate bed, none of the deep bed, about two thirds of what lies between beds.
- **Would I cut it otherwise? Yes, in one respect, and I give both.** The intermediate bed of the pattern lies ON the boundary of the inner plexiform and the inner nuclear layer on two levels, so a cut exactly at that boundary puts the upper level (45 to 46 % of the bed on my eyes; the stage has 47 %) into the "superficial" slab and leaves the lower out: which half of a net is in the view is decided by a surface that runs through the net. A device's superficial slab is meant to end above the intermediate plexus or to hold all of it (the coordinator's note gives "to the inner plexiform layer" for two papers and "15 um below" for a third). The count of large spaces hangs on this more than on the order of the two steps: with the cut 10 um higher (`slab10`, 2 to 5 % of the intermediate bed in it) a 6 mm field holds 8 to 57 spaces above 0.03 mm2 where the stage's cut gives 2 to 20. So I give the stage's cut for the comparison with its numbers and `slab10` beside it, and I would not print either count as "the" number of a device.
- **The drawn mask**: a pixel of 4 um over what the field saves is vessel when its centre lies within (radius + 7.5 um) of the axis of a piece of the view: every vessel 15 um wider than ITS OWN lumen ("own"). The stage's mask is not that: it makes every vessel that is not drawn 21 um wide whatever its lumen (`CAP_HALF` = 10.5 um from the pixels of the centre line), and a drawn vessel its lumen + 15 um. I count with both ("own" and "21um"); the capillaries of the networks have lumens of about 5 to 9 um (median 7.1), so the two masks differ by a micrometre or two in width and by 0 to 2 spaces per field.
- **A closed space**: a 4-connected set of pixels that are not vessel and that does not reach the edge of what is saved; the space that holds the fovea is left out; a space is counted where its centre of area lies. Connected components by a graph of pixels (`scipy.sparse.csgraph`), not by the labeller the stage used.
- **Not measured by me**: the deficits beyond 30 um (Jeremic, Chen), the spaces by distance from the zone (Krawitz), the ten largest within 0.75 mm (Schottenhamml). The task asked for the circle and for the count above 0.03 mm2.


### 3.2 My eyes (6929, 6802, 6930, 6804, 6931, 6932; 6 mm at the fovea)

| eye | state | largest circle of the superficial bed, um: the square (x, y) | ring 1.5 to 3 mm | within 1.5 mm | slab, drawn mask (own lumen + 15 um): spaces above 0.03 mm2 in the square (within 1 mm; ring 1.5 to 3 mm; corners) | the same with the stage's 21 um mask | slab cut 10 um higher | superficial bed alone |
|---|---|---|---|---|---|---|---|---|
| 6929 | D | 235.2 (-2.531, -1.816) | 206.0 | 193.9 | 4 (0; 1; 3) | 5 | 23 | 74 |
| 6929 | A | 282.8 (2.126, -0.824) | 282.8 | 193.9 | 12 (0; 7; 5) | 14 | 26 | 75 |
| 6929 | G | 235.2 (-2.531, -1.816) | 204.8 | 188.2 | 9 (0; 5; 4) | 11 | 23 | 73 |
| 6802 | D | 245.9 (-2.912, 1.514) | 235.2 | 236.5 | 12 (2; 5; 5) | 12 | 46 | 95 |
| 6802 | A | 335.4 (-0.318, -2.161) | 335.4 | 280.9 | 19 (2; 11; 5) | 19 | 56 | 96 |
| 6802 | G | 288.2 (-0.567, -2.515) | 288.2 | 280.9 | 17 (2; 10; 4) | 17 | 51 | 94 |
| 6930 | D | 252.0 (-1.823, -2.476) | 238.8 | 164.7 | 8 (0; 3; 5) | 8 | 18 | 61 |
| 6930 | A | 276.4 (1.809, -1.894) | 276.4 | 164.7 | 14 (1; 7; 6) | 14 | 21 | 65 |
| 6930 | G | 238.8 (-2.274, 1.037) | 238.8 | 164.7 | 8 (1; 3; 4) | 8 | 16 | 62 |
| 6804 | D | 235.1 (-2.369, -1.202) | 235.1 | 167.6 | 11 (1; 5; 4) | 12 | 23 | 65 |
| 6804 | A | 311.3 (2.903, -0.773) | 305.4 | 167.6 | 13 (1; 6; 5) | 13 | 21 | 64 |
| 6804 | G | 252.9 (-1.415, 1.995) | 252.9 | 167.6 | 10 (1; 4; 4) | 10 | 19 | 66 |
| 6931 | D | 255.8 (-1.421, -1.435) | 255.8 | 216.0 | 9 (0; 4; 4) | 10 | 44 | 89 |
| 6931 | A | 352.5 (-2.726, -1.838) | 281.0 | 244.1 | 20 (0; 12; 5) | 21 | 57 | 91 |
| 6931 | G | 352.5 (-2.726, -1.838) | 281.0 | 244.1 | 18 (0; 11; 4) | 19 | 55 | 90 |
| 6932 | D | 213.9 (-2.751, -2.432) | 213.2 | 154.8 | 2 (0; 0; 2) | 3 | 8 | 54 |
| 6932 | A | 255.0 (2.14, 1.32) | 255.0 | 164.1 | 7 (0; 5; 2) | 8 | 13 | 57 |
| 6932 | G | 213.9 (-2.751, -2.432) | 213.2 | 154.8 | 3 (0; 1; 2) | 4 | 11 | 54 |
| mean (least to most), 6 eyes | D | 239.7 (213.9 to 255.8) | 230.7 (206.0 to 255.8) | 188.9 (154.8 to 236.5) | 7.7 (2.0 to 12.0) (0.50 (0.00 to 2.00); 3.0 (0.0 to 5.0); 3.8 (2.0 to 5.0)) | 8.3 (3.0 to 12.0) | 27.0 (8.0 to 46.0) | 73.0 (54.0 to 95.0) |
| mean (least to most), 6 eyes | A | 302.2 (255.0 to 352.5) | 289.3 (255.0 to 335.4) | 202.5 (164.1 to 280.9) | 14.2 (7.0 to 20.0) (0.67 (0.00 to 2.00); 8.0 (5.0 to 12.0); 4.7 (2.0 to 6.0)) | 14.8 (8.0 to 21.0) | 32.3 (13.0 to 57.0) | 74.7 (57.0 to 96.0) |
| mean (least to most), 6 eyes | G | 263.6 (213.9 to 352.5) | 246.5 (204.8 to 288.2) | 200.0 (154.8 to 280.9) | 10.8 (3.0 to 18.0) (0.67 (0.00 to 2.00); 5.7 (1.0 to 11.0); 3.7 (2.0 to 4.0)) | 11.5 (4.0 to 19.0) | 29.2 (11.0 to 55.0) | 73.2 (54.0 to 94.0) |

A's largest circle, and what the other states have about the same centre (um across about that centre; mm of their superficial bed inside A's circle):

- eye 6929: A 282.8 um at (2.126, -0.824), 2.281 mm from the fovea; D: 4.8 um, 0.881 mm; G: 4.8 um, 0.881 mm. G's largest 235.2 um at (-2.531, -1.816); D has 0.0 mm of bed in it.
- eye 6802: A 335.4 um at (-0.318, -2.161), 2.184 mm from the fovea; D: 42.2 um, 1.366 mm; G: 42.2 um, 1.366 mm. G's largest 288.2 um at (-0.567, -2.515); D has 1.247 mm of bed in it.
- eye 6930: A 276.4 um at (1.809, -1.894), 2.619 mm from the fovea; D: 13.7 um, 1.008 mm; G: 13.7 um, 1.008 mm. G's largest 238.8 um at (-2.274, 1.037); D has 0.0 mm of bed in it.
- eye 6804: A 311.3 um at (2.903, -0.773), 3.004 mm from the fovea; D: 26.1 um, 0.254 mm; G: 26.1 um, 0.994 mm. G's largest 252.9 um at (-1.415, 1.995); D has 1.987 mm of bed in it.
- eye 6931: A 352.5 um at (-2.726, -1.838), 3.287 mm from the fovea; D: 59.9 um, 1.721 mm; G: 352.5 um, 0.0 mm. G's largest 352.5 um at (-2.726, -1.838); D has 1.721 mm of bed in it.
- eye 6932: A 255.0 um at (2.14, 1.32), 2.515 mm from the fovea; D: 7.5 um, 1.269 mm; G: 7.5 um, 1.269 mm. G's largest 213.9 um at (-2.751, -2.432); D has 0.0 mm of bed in it.

### 3.3 The stage's numbers beside mine

| | the stage (its 8 eyes; its counter; order first = F) | mine (6 eyes; my counter; order first = G) |
|---|---|---|
| largest circle of the superficial bed alone, the 6 x 6 mm square, um: as delivered | 225.7 (200.0 to 275.5) | 239.7 (213.9 to 255.8) |
| order A | 269.9 (208.0 to 310.7) | 302.2 (255.0 to 352.5) |
| order first | 224.3 (208.0 to 256.5) | 263.6 (213.9 to 352.5) |
| the same in the ring 1.5 to 3 mm only: D / A / order first | not given apart | 230.7 (206.0 to 255.8) / 289.3 (255.0 to 335.4) / 246.5 (204.8 to 288.2) |
| within 1.5 mm of the fovea: D / A / order first | "none of A's holes within 1.5 mm" | 188.9 (154.8 to 236.5) / 202.5 (164.1 to 280.9) / 200.0 (154.8 to 280.9) |
| A's largest circle is a hole that only A has | in 7 eyes of 8 | in 5 eyes of 6 (in those, D and G hold 0.25 to 1.37 mm of superficial bed inside it; in eye 6931 order first has the same hole) |
| slab to the IPL/INL boundary, drawn mask: closed spaces above 0.03 mm2 per 6 mm field: as delivered | 7.4 (5 to 13) | 7.7 (2.0 to 12.0); with the stage's 21 um mask 8.3 (3.0 to 12.0) |
| order A | 11.8 (6 to 18) | 14.2 (7.0 to 20.0); 14.8 (8.0 to 21.0) |
| order first | 7.8 (4 to 13) | 10.8 (3.0 to 18.0); 11.5 (4.0 to 19.0) |
| of them within 1 mm of the fovea (the region of the one published cut): D / A / order first | 0.25 / 0.25 / 0.25 | 0.50 / 0.67 / 0.67 |
| in the ring 1.5 to 3 mm: D / A / order first | 28 / 59 / 28 over eight eyes (3.5 / 7.4 / 3.5 per eye) | 3.0 / 8.0 / 5.7 per eye |
| the slab cut 10 um higher (the intermediate bed out): D / A / order first | not counted on the mask | 27.0 (8.0 to 46.0) / 32.3 (13.0 to 57.0) / 29.2 (11.0 to 55.0) |
| superficial bed alone, drawn mask: D / A / order first | 68.4 / 71.0 / 68.0 | 73.0 / 74.7 / 73.2 |

### 3.4 My counter held against the stage's, on one field

`jb_holes.py` (the stage's counter, unchanged, with the removal judge's rasteriser and labeller) run once on MY three networks of eye 6802:

| eye 6802, 6 mm | largest circle of the superficial bed: mine | the stage's counter | slab, spaces above 0.03 mm2, 21 um mask: mine | the stage's counter |
|---|---|---|---|---|
| D | 245.9 um at (-2.912, 1.514) | 240.0 at (-2.91, 1.514) | 12 | 12 |
| A | 335.4 at (-0.318, -2.161) | 331.5 at (-0.318, -2.166) | 19 | 18 |
| G | 288.2 at (-0.567, -2.515) | 282.8 at (-0.566, -2.514) | 17 | 15 |

The same holes at the same places. **The difference explained**: my circles are 4 to 6 um wider because I measure true distances to the pieces and the stage measures between the centres of pixels of 4 um with the centre lines one pixel wide; my count of spaces is 0 to 2 higher because the stage's mask is a little wider than the 21 um it names (10.5 um from the centres of the pixels that a line passes, which lie up to 2.8 um off the line), so a space or two near 0.03 mm2 fall under the cut there (the eight largest spaces of A are the same places in both, mine 0.0873 mm2 against 0.0865 for the largest). A third counter, the removal judge's, has for its order A of the same eyes (no bed 0; `dead/judge/rec/gaps`) 331.5 um at (-0.318, -2.166) in eye 6802 and 305.7 um at (2.902, -0.77) in eye 6804, where I have 335.4 and 311.3 at the same places. So what differs between my table and the stage's is the eyes, not the counters. And F for G: eye 6802 built under F as well gives the same superficial bed to the piece, the same largest circle (288.2 um) and 16 spaces where G has 17.

### 3.5 What I read from it

- **Order A's holes stand, and are a little larger on my eyes.** The largest circle of the superficial bed is 302 um under A against 240 as delivered (the stage, with a counter that reads 4 to 6 um less: 270 against 226); it lies 2.18 to 3.29 mm from the fovea in my eyes, and in 5 of 6 it is a hole that only A has. The slab holds 14.2 spaces above 0.03 mm2 under A against 7.7 as delivered (+6.5; the stage +4.4).
- **Order first keeps less of the delivered look than the stage's table says.** On my eyes G has +3.2 such spaces over the delivered pattern (the stage: +0.4 for F), and its largest circle is 264 um against 240; in 3 of 6 eyes G's largest hole is one that the delivered pattern does not have (and A has it too); in 1 (6931) the largest hole of the field is the very same circle under G and under A. In eye 6931 that circle (352 um, in a corner of the field, 3.3 mm from the fovea) is where the delivered pattern has its own fault: a dead part 0.72 mm across that its bound of 0.5 mm leaves standing on no way (the build record of D: 280 pieces, 2.97 mm left standing in what is saved); the bound of 1.0 mm takes it under either order, as it was raised to do, and neither bed carries it. Where G's surplus over D comes from was separated on two eyes by laying the beds of one network over the other's (`cn_why.py`; the stage's cut, my mask): Eye 6929: D 4 spaces above 0.03 mm2, G 9; the superficial bed of D under everything else of G (its bed 0, links and ties): 9; the superficial bed of G under everything else of D (round 1's bed): 3. Eye 6802: D 12 spaces above 0.03 mm2, G 17; the superficial bed of D under everything else of G (its bed 0, links and ties): 15; the superficial bed of G under everything else of D (round 1's bed): 13. So most of the surplus is the bed above: the mended bed with its links and ties leaves more of the slab's cells open than round 1's bed did, although it is the longer bed (582 mm of bed 0 and 330 mm between beds above the boundary in eye 6929 against 556 and 66); the smaller part is superficial bed that G lacks (3.2 mm per field that D holds: parts that round 1's bed carried and the mended bed does not, and in eye 6931 the dead part that the old bound left standing). By eye, G over D: eye 6929: 1.5 mm, +5; eye 6802: 4.7 mm, +5; eye 6930: 1.7 mm, +0; eye 6804: 2.7 mm, -1; eye 6931: 7.8 mm, +9; eye 6932: 0.9 mm, +1. (The count of the superficial bed alone, 73 / 75 / 73, does not move with lost bed and shows nothing either way.) The gain of G over A in the slab is 3.3 spaces per field on my eyes (the stage: 4.0).
- **Within 1 mm of the fovea** the count is the same under A and under order first in every eye of mine ([0, 2, 1, 1, 0, 0] and [0, 2, 1, 1, 0, 0]); it differs from the delivered pattern in eye 6930 (1 against 0: a space of 0.0306 mm2 at (0.32, -0.82) mm, where both orders lack the part of 0.83 mm that D holds). Within 1.5 mm the largest circle is the same under A and G in 4 of 6 eyes (not in eye 6929: A 193.9 um at 1.176 mm from the fovea, G 188.2, D 193.9, eye 6932: A 164.1 um at 1.44 mm from the fovea, G 154.8, D 154.8); in eye 6802 it is 281 um under both where D has 237.
- **The count hangs on the cut of the slab more than on the order.** With the cut 10 um higher the same fields hold 27 / 32 / 29 such spaces (D / A / G): two to four times as many, and A's surplus over D is +5.3. "11.8 against 7.4" is a number of one cut and one mask width.

## 4. The blood (task 3)

### 4.1 What the two scripts assume (read, not changed)

**`code_b/flow_solve.py` (the second judge's solve).**
1. Only the pieces that are not drawn are in the solve. The drawn vessels enter through the nodes at which such a piece hangs on them ("roots").
2. A node on a drawn VEIN holds the pressure of the venous tree there: Poiseuille along the eye's node table up from 18 mmHg at the nerve head, the table's flows scaled so that the eye carries 44 uL/min x caliber^3 (haematocrit 0.42). A node on both an artery and a vein counts as venous.
3. A node on a drawn ARTERY receives a GIVEN INFLOW, whatever lies behind it: the demand of the tissue nearer to it than to any other arterial root (site demands under a quartic kernel of 0.35 mm on a grid of 20 um over what is saved, scaled to the blood flow of the eye). Its pressure is whatever the solve needs to push that inflow through. THAT IS THE ASSUMPTION TO KNOW: where a root has a poor way to a vein the pressure runs away. In the 4 mm field of eye 6803 under G the solved pressure at arterial roots is 48.8 mmHg in the median, 147.5 mmHg at the 95th centile and 888 mmHg at the most, where the arterial tree has 45 to 57 mmHg at those roots; in my 6 mm fields the most is 325, 398, 486, 386, 219, 538 mmHg. No eye has such pressures; the solve is a statement about the graph (how the given demand would have to distribute), not about pressures.
4. At the EDGE of a field nothing is given: a vessel that is cut by the edge of what is saved ends blind there, and a part of the graph that reaches no venous root is not solved (NaN). The demand grid ends at the edge too. So what hangs on a vessel that leaves the field has less flow in the saved network than in the eye: numbers are for the middle of a field.
5. Blood: in vivo viscosity of Pries and Secomb, plasma 1.2 cP, haematocrit 0.36 in every piece that is not drawn, length in space, lumens as saved. Three cases are solved; the first ("A: the specification") is the one that is saved and that `jb_flowstat.py` reads.

**`code/jb_flowstat.py` (the first agent's reading of that solve).**
1. Speed of a piece: abs(flow) / (pi (radius - 0.9 um)^2), with a floor of a quarter of the radius. "The bed's mean": the mean by length over the vessels between junctions of that bed that are capillaries (lumen under 10 um), solved, with their middle in the field proper.
2. "What only this network holds": pieces without a partner in the other network within a tolerance on six coordinates (the second judge's `same_tissue.pieces`). My matching by rounded ends gives the same set on the one field held (eye 6803, 4 mm: 16.72 mm of superficial bed in 26 parts, the widest 0.7781 mm, as its table has it).
3. A PART is a set of such SUPERFICIAL pieces that hang together; its width is the diagonal of its bounding box (a part "0.78 mm across" is 0.69 mm across in its widest direction).
4. WHAT JOINS A PART TO THE REST is counted among the pieces THAT ARE NOT DRAWN only (`t_drawn` is an empty array and `outside` runs over the pieces that are not drawn). A part that sits on a drawn venule or arteriole is therefore listed as "joined by links of bed 0 and nothing else" when no other piece that is not drawn touches it. The sentence of the findings "about a third hang on NOTHING ELSE" rests on this count (section 4.2 and 4.3).
5. "The share of the blood that passes through links" is the sum of abs(flow) over the links at a part over the same sum over all joining pieces that are not drawn: inflow and outflow together, drawn vessels left out.
6. The shares "37 to 43 % of the length in parts whose mean speed is below a tenth" are taken over THE TWELVE LARGEST PARTS OF EACH FIELD, pooled over the eyes by length (the findings' own table says "listed (the twelve largest of a field)", and the record of `jb_flowstat.py` keeps twelve parts; I did not read `jc_blood.py`); the shares "53 to 56 %" are piece by piece over all such pieces, pooled over the eyes.

### 4.2 One part by hand: eye 6803, the patch about (1.5, 2.0) mm

Built by me: eye 6803, 4 mm about (0.5, 0), under G and under A (the stage's field for this part). My matching gives the stage's part: 5.9937 mm of superficial bed in 568 pieces, centre of length (1.495, 2.014) mm, bounding box 0.7781 mm in the diagonal (0.69 mm across), 2.22 mm from the fovea at its nearest.

**Which pieces join it to the rest under G** (every piece that touches one of its nodes and is not one of its own):

| kind of piece | pieces | lumen | what the solve gives them |
|---|---|---|---|
| links of the mended bed (role 11, "capillary between the nerve fibre bed and the superficial bed", labelled between beds) | 39 | 5.4 to 9.0 um | 31 carry blood INTO the patch, 271.8 pL/s together (the largest two 41.6 and 40.9 pL/s); 8 carry blood OUT, 20.5 pL/s together. The pressure across a link is 0.001 to 0.25 mmHg |
| pieces of a DRAWN VENULE (role 0, vein) at 12 of its nodes | 23 | 11.7 to 15.3 um | not in the solve; they are where the blood leaves: 271.8 - 20.5 = 251.3 pL/s go into the venule at the nodes of the patch, which hold the venous pressure (22.5 mmHg; the patch lies at 22.5 to 33.4 mmHg, median 24.5) |
| pieces of its own bed that both orders hold, pieces of bed 0, anything else | 0 | - | - |

So the blood has to pass: drawn artery, the bed of the nerve fibre layer, a link, the patch, the drawn venule on whose twigs the patch sits. The patch is not a loop that hangs off the bed and returns to it: it is the superficial bed about a venule with no way from an artery except down through the links. Without the bed it has venous roots and no arterial one, which is why the removal takes it under A (the removal's judge lists the same part as hanging "on places of drawn veins only").

**What the solves give the patch:**

| | bed's mean speed, mm/s | the patch over the bed's mean | of its length below a tenth of the bed's mean | blood through it, pL/s | median flow of a superficial capillary, pL/s |
|---|---|---|---|---|---|
| the second judge's solve (its saved flows, read by my code) | 1.411 | 0.241 | 0.429 | 271.8 in | 11.9 |
| my solve, T1 (the same treatment, my own program) | 1.411 | 0.241 | 0.429 | 271.8 in (20.5 out through links, the rest into the venule) | 11.9 |
| my solve, T2 (pressure of the arterial tree given at the arterial roots, no inflow given) | 1.152 | 0.254 | 0.405 | 232.2 in (16.5 out through links) | 10.0 |
| the stage's findings | - | 0.24 (0.2418) | 0.4291 | - | - |

The two programs agree in every piece that is not drawn of this field (correlation of the logarithm of the flow 1.0000, median of the ratio 1.0000; the 39 links to four digits each). They were written apart from the same description of the law and of the boundary, so this says that the second judge's solve does what its head says; it does not say that the boundary is right. Quantiles of the speed of the patch's pieces over the bed's mean (T1): 5 % 0.011, 25 % 0.046, median 0.137, 75 % 0.30, 95 % 0.76.

**What I make of it.** The stage's numbers for this part stand (0.24 of the bed's mean, 43 % of its length below a tenth, 39 links, no piece of its own bed). Its words do not quite: the patch does not hang "on links and nothing else", it hangs on links AND on its own drawn venule, into which nine tenths of its blood leave; the script does not look at drawn vessels (4.1, point 4). And "all but stands" is true of two fifths of its length, not of the patch: it carries 272 pL/s, the flow of about 23 median superficial capillaries, in 6 mm of bed.


### 4.3 My eyes under G, by my own solve (6929, 6802, 6930, 6804, 6931, 6932; `cn_blood.py`)

What only order first keeps = the superficial pieces of the G network without a partner in the A network of the same field. T1 = the second judge's treatment in my program; T2 = pressure of the arterial tree given at the arterial roots instead of an inflow; T3 = the pieces of the 3 mm field read from the solve of the 6 mm field (the edge 1.5 mm further out). "Below a tenth" = red-cell speed below a tenth of the mean of the superficial capillaries of the field proper in the same solve.

| eye | field | treatment | the bed: share of length below a tenth of its mean | only order first keeps: mm (not solved) | their mean speed over the bed's mean | of their length below a tenth, piece by piece | below a hundredth | parts; with a link | length in parts whose mean is below a tenth / at 0.1 to 0.5 / above 0.5 | parts on links and no other piece that is not drawn (the stage's count): share of length | the same with drawn vessels looked at | parts that sit on a drawn vessel: share of length |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6929 | 6 mm | T1 | 0.144 | 10.88 (0.00) | 0.73 | 0.455 | 0.106 | 25; 25 | 0.38 / 0.32 / 0.30 | 0.29 | 0.17 | 0.27 |
| 6929 | 6 mm | T2 | 0.159 | 10.88 (0.00) | 0.26 | 0.482 | 0.080 | 25; 25 | 0.39 / 0.31 / 0.30 | 0.29 | 0.17 | 0.27 |
| 6929 | 3 mm, its own solve | T1 | 0.136 | 4.02 (0.35) | 1.57 | 0.286 | 0.108 | 10; 10 | 0.28 / 0.03 / 0.61 | 0.40 | 0.17 | 0.23 |
| 6929 | 3 mm, its own solve | T2 | 0.158 | 4.02 (0.35) | 0.43 | 0.293 | 0.099 | 10; 10 | 0.20 / 0.11 / 0.61 | 0.40 | 0.17 | 0.23 |
| 6929 | 3 mm, read from the 6 mm solve (T3) | T1 | 0.137 | 4.38 (0.00) | 1.48 | 0.256 | 0.005 |  | | | |  |
| 6929 | 3 mm, read from the 6 mm solve (T3) | T2 | 0.157 | 4.38 (0.00) | 0.40 | 0.342 | 0.007 |  | | | |  |
| 6802 | 6 mm | T1 | 0.155 | 8.05 (0.00) | 0.44 | 0.481 | 0.141 | 21; 21 | 0.43 / 0.39 / 0.18 | 0.25 | 0.17 | 0.25 |
| 6802 | 6 mm | T2 | 0.146 | 8.05 (0.00) | 0.24 | 0.553 | 0.179 | 21; 21 | 0.50 / 0.35 / 0.14 | 0.25 | 0.17 | 0.25 |
| 6802 | 3 mm, its own solve | T1 | 0.129 | 0.54 (0.00) | 0.22 | 0.557 | 0.557 | 3; 3 | 0.56 / 0.00 / 0.44 | 1.00 | 0.56 | 0.44 |
| 6802 | 3 mm, its own solve | T2 | 0.126 | 0.54 (0.00) | 0.25 | 0.557 | 0.557 | 3; 3 | 0.56 / 0.00 / 0.44 | 1.00 | 0.56 | 0.44 |
| 6802 | 3 mm, read from the 6 mm solve (T3) | T1 | 0.132 | 0.54 (0.00) | 0.89 | 0.000 | 0.000 |  | | | |  |
| 6802 | 3 mm, read from the 6 mm solve (T3) | T2 | 0.127 | 0.54 (0.00) | 0.85 | 0.000 | 0.000 |  | | | |  |
| 6930 | 6 mm | T1 | 0.165 | 13.96 (0.00) | 0.74 | 0.590 | 0.174 | 32; 32 | 0.49 / 0.26 / 0.25 | 0.37 | 0.03 | 0.42 |
| 6930 | 6 mm | T2 | 0.169 | 13.96 (0.00) | 0.31 | 0.599 | 0.176 | 32; 32 | 0.46 / 0.37 / 0.17 | 0.37 | 0.03 | 0.42 |
| 6930 | 3 mm, its own solve | T1 | 0.148 | 5.01 (1.07) | 0.95 | 0.420 | 0.134 | 15; 13 | 0.29 / 0.14 / 0.39 | 0.60 | 0.21 | 0.51 |
| 6930 | 3 mm, its own solve | T2 | 0.156 | 5.01 (1.07) | 0.27 | 0.613 | 0.150 | 15; 13 | 0.34 / 0.34 / 0.14 | 0.60 | 0.21 | 0.51 |
| 6930 | 3 mm, read from the 6 mm solve (T3) | T1 | 0.152 | 6.08 (0.00) | 0.77 | 0.531 | 0.187 |  | | | |  |
| 6930 | 3 mm, read from the 6 mm solve (T3) | T2 | 0.156 | 6.08 (0.00) | 0.25 | 0.613 | 0.109 |  | | | |  |
| 6804 | 6 mm | T1 | 0.180 | 16.07 (0.00) | 0.25 | 0.492 | 0.119 | 37; 37 | 0.36 / 0.55 / 0.09 | 0.38 | 0.07 | 0.37 |
| 6804 | 6 mm | T2 | 0.173 | 16.07 (0.00) | 0.22 | 0.532 | 0.093 | 37; 37 | 0.27 / 0.68 / 0.05 | 0.38 | 0.07 | 0.37 |
| 6804 | 3 mm, its own solve | T1 | 0.164 | 2.68 (0.53) | 0.20 | 0.464 | 0.142 | 11; 10 | 0.29 / 0.55 / 0.00 | 0.22 | 0.00 | 0.50 |
| 6804 | 3 mm, its own solve | T2 | 0.153 | 3.09 (0.12) | 0.14 | 0.629 | 0.245 | 11; 10 | 0.30 / 0.66 / 0.00 | 0.22 | 0.00 | 0.50 |
| 6804 | 3 mm, read from the 6 mm solve (T3) | T1 | 0.164 | 3.21 (0.00) | 0.47 | 0.257 | 0.014 |  | | | |  |
| 6804 | 3 mm, read from the 6 mm solve (T3) | T2 | 0.153 | 3.21 (0.00) | 0.36 | 0.541 | 0.011 |  | | | |  |
| 6931 | 6 mm | T1 | 0.172 | 8.73 (0.00) | 0.53 | 0.394 | 0.040 | 25; 25 | 0.36 / 0.40 / 0.24 | 0.50 | 0.00 | 0.62 |
| 6931 | 6 mm | T2 | 0.160 | 8.73 (0.00) | 0.35 | 0.407 | 0.074 | 25; 25 | 0.39 / 0.37 / 0.24 | 0.50 | 0.00 | 0.62 |
| 6931 | 3 mm, its own solve | T1 | 0.151 | 2.15 (0.00) | 1.00 | 0.245 | 0.164 | 9; 7 | 0.27 / 0.36 / 0.38 | 0.19 | 0.00 | 0.53 |
| 6931 | 3 mm, its own solve | T2 | 0.146 | 2.15 (0.00) | 0.45 | 0.312 | 0.164 | 9; 7 | 0.27 / 0.47 / 0.26 | 0.19 | 0.00 | 0.53 |
| 6931 | 3 mm, read from the 6 mm solve (T3) | T1 | 0.150 | 2.15 (0.00) | 0.94 | 0.240 | 0.000 |  | | | |  |
| 6931 | 3 mm, read from the 6 mm solve (T3) | T2 | 0.146 | 2.15 (0.00) | 0.46 | 0.281 | 0.018 |  | | | |  |
| 6932 | 6 mm | T1 | 0.172 | 16.81 (0.00) | 0.78 | 0.489 | 0.137 | 39; 39 | 0.41 / 0.24 / 0.35 | 0.30 | 0.00 | 0.40 |
| 6932 | 6 mm | T2 | 0.165 | 16.81 (0.00) | 0.27 | 0.587 | 0.150 | 39; 39 | 0.59 / 0.21 / 0.20 | 0.30 | 0.00 | 0.40 |
| 6932 | 3 mm, its own solve | T1 | 0.154 | 7.62 (0.00) | 1.38 | 0.413 | 0.341 | 17; 16 | 0.35 / 0.14 / 0.51 | 0.48 | 0.07 | 0.44 |
| 6932 | 3 mm, its own solve | T2 | 0.161 | 7.62 (0.00) | 0.16 | 0.709 | 0.372 | 17; 16 | 0.61 / 0.29 / 0.10 | 0.48 | 0.07 | 0.44 |
| 6932 | 3 mm, read from the 6 mm solve (T3) | T1 | 0.154 | 7.62 (0.00) | 1.19 | 0.392 | 0.102 |  | | | |  |
| 6932 | 3 mm, read from the 6 mm solve (T3) | T2 | 0.162 | 7.62 (0.00) | 0.17 | 0.681 | 0.172 |  | | | |  |

**Pooled over my 6 eyes by length, the stage's numbers beside them:**

| | the stage (second judge's solve; its eyes) | mine, T1 | mine, T2 |
|---|---|---|---|
| 6 mm: of the length that only order first keeps, below a tenth of the bed's mean, piece by piece | 0.551 (F against A, 8 eyes) | 0.492 (by eye 0.39 to 0.59) | 0.537 (0.41 to 0.60) |
| the same share for the superficial bed of the field | 0.170 (0.152 to 0.192) | 0.165 (0.144 to 0.180) | 0.162 (0.146 to 0.173) |
| below a hundredth of the bed's mean | not given (without flow: 0.02) | 0.124 | 0.127 |
| mean speed of what is kept over the bed's mean | 0.418 (0.196 to 0.826) | 0.58 (0.25 to 0.78) | 0.28 (0.22 to 0.35) |
| length in parts whose MEAN speed is below a tenth of the bed's mean | 0.43 (the twelve largest parts of a field) | 0.41 (all parts) | 0.44 |
| in parts at a tenth to a half | 0.44 | 0.36 | 0.39 |
| in parts at half of the bed's mean or faster | 0.13 | 0.24 | 0.17 |
| parts with a link of the bed | 259 of 260 | 179 of 179 | the same |
| share of the blood at the parts that passes through links | 0.491 (0.280 to 0.639) | 0.47 (0.31 to 0.61) | 0.39 (0.26 to 0.50) |
| length in parts joined by links and by no other piece THAT IS NOT DRAWN (the stage's count) | 0.35 | 0.35 (58 parts) | the same |
| of that, in parts that touch no drawn vessel either: links and truly nothing else | not looked at | 0.07 (9 parts) | the same |
| length in parts that sit on a drawn vessel | not looked at | 0.39 (72 of 179 parts; 198 pieces of drawn veins and 55 of drawn arteries at their nodes) | the same |
| 3 mm: below a tenth, piece by piece, the field's own solve | 0.534 (F against A, 8 eyes) | 0.385 (by eye 0.25 to 0.56) | 0.560 |
| 3 mm: the same pieces read from the 6 mm solve (T3) | - | 0.362 (by eye 0.00 to 0.53) | 0.532 |

### 4.4 What I read from it

- **The claim stands in its number and in two other treatments.** By my own solve with the second judge's boundary, 49 % of the length that only order first keeps in a 6 mm field runs below a tenth of its bed's mean speed (by eye 39 to 59 %), where the bed has 16 %; the stage has 55 % and 17 %. With the pressure of the arterial tree given at the arterial roots instead of an inflow it is 54 %, although the two treatments give a piece quite different speeds (correlation of the logarithm of the speed over the superficial pieces 0.53 to 0.73). By part, 41 % of the length lies in parts whose mean is below a tenth (the stage: 37 to 43 %). So "about half of it all but stands, about two fifths by part" does not hang on the inflows.
- **It is half, not all.** The other half runs: 24 % of the length lies in parts at half of the bed's mean or faster, and the kept length as a whole runs at 0.58 of the bed's mean under T1 (0.28 under T2, where no inflow is forced through). Truly standing (below a hundredth): 12 %.
- **"Every such part hangs on links of the bed": yes** (179 of 179 parts in my 6 mm fields). **"About a third hang on nothing else": by the stage's count yes (35 % of the length), in fact no.** That count does not look at drawn vessels. With them looked at, 7 % of the length lies in parts that hang on links and nothing else, and 39 % in parts that sit on a drawn vessel (198 pieces of drawn veins and 55 of drawn arteries at their nodes): mostly superficial bed about a venule's twigs whose only arterial feed is the bed of the nerve fibre layer above it (4.2), less often bed on an arteriole that has a feed and no drain of its own. That is a different thing from "a loop that hangs off the bed": it is tissue that the pattern gave a drain and no feed, or a feed and no drain. It does not change which order is right; it changes what the fault is (section 6, fault 3).
- **The edge of a field (T3).** For the superficial bed as a whole the edge does not matter in the field proper: the speed of a piece of the 3 mm field proper read from the 6 mm solve over its speed in the field's own solve is 0.98 to 1.00 at the quartiles in every eye (5 % and 95 % points: 0.77 to 1.12 under T1, 0.96 to 1.04 under T2). For the pieces that only G keeps it can matter even there (quartiles 0.77 to 1.01, 5 % and 95 % points 0.57 to 8.4 over the 4 eyes that have such pieces in the field proper, T1), and in the MARGIN it decides: in eye 6802 the 0.54 mm that only G keeps in the 3 mm field (all of it in the margin) run 56 % below a tenth by the field's own solve and 0 % when read from the 6 mm solve; in eye 6804 46 % against 26 %; in eye 6930 42 % against 53 %; and 2.0 mm in 6 fields of 3 mm are not solved at all in the field's own network (they reach no root inside what is saved). In 2 of my 6 eyes (6802, 6804) nothing of what only G keeps in a 3 mm field lies in the field proper. Pooled over the eyes the 3 mm number hardly moves with the cut (0.38 by the fields' own solves, 0.36 read from the larger solve, T1), but it is a less certain number than the 6 mm one: 0.38 under T1 and 0.56 under T2 on my eyes (by eye 0.25 to 0.71), where the stage has 0.53. The 6 mm number stands in the field proper alone (48 %).

## 5. Is any of it an artefact of how a field is cut? (task 4; eye 6929)

Eye 6929 was built by itself in three fields: 6 mm at the fovea, 4 mm about (0.5, 0) and 3 mm at the fovea, each under D, A and G (nine networks, each a process of its own). `cn_cut.py`:

| | 4 mm about (0.5, 0) against the 6 mm field | 3 mm at the fovea against the 6 mm field |
|---|---|---|
| rule A1 by my matching: pieces of the smaller field / of them without the same piece (ends to 1 nm), lumen or label in the larger, and the reverse | D 218,240 / 0; A 238,872 / 0; G 240,698 / 0 | D 135,697 / 0; A 144,283 / 0; G 145,377 / 0 |
| superficial bed that D holds and A does not: taken in the large field where the small one saves, against taken in the small field | 436 pieces, 4.5937 mm, 10 parts in both; 0 pieces in one only | 205 pieces, 2.1512 mm, 7 parts in both; 0 in one only |
| superficial bed that G holds and A does not | 707 pieces, 7.4203 mm, 14 parts in both; 0 in one only | 417 pieces, 4.3759 mm, 10 parts in both; 0 in one only |
| bed of the nerve fibre layer that G holds and A does not | 644 pieces, 6.4665 mm, 27 parts in both; 0 | 375 pieces, 3.7700 mm, 18 parts in both; 0 |
| links and ties (between beds) that G holds and A does not | 690 pieces, 6.5218 mm in both; 0 | 443 pieces, 4.2206 mm in both; 0 |

**The parts that A takes in the 6 mm field are the same parts, piece for piece, in the 4 mm and in the 3 mm field of this eye, as far as those fields save them**, under either yardstick (the delivered pattern or order first). What is taken is a property of the tissue, not of the cut. One eye; three fields; a part that is cut by the edge of what a smaller field saves is compared by the pieces that field holds.

What IS an artefact of the cut is not which vessels there are but HOW FAST THE BLOOD RUNS in a part near the edge of what is saved (section 4.4): the pieces are the same, the solve of a small field leaves them without their feed.


## 6. Faults

None is a fault of order A. They are faults of the findings as the ground of a decision and of a text for users.

| # | severity | fault | evidence | remedy |
|---|---|---|---|---|
| 1 | B | The sentence "NONE of the superficial bed that goes lies within 1 mm of the fovea, in any eye", which the findings hand on as text for users, is false. | Eye 6930 (6 mm and 3 mm field alike): 0.54 mm within 1 mm against order first (parts at (-0.151, -0.931) and (-1.005, 0.029) mm, nearest pieces 0.89 and 0.93 mm), 0.74 mm against the delivered pattern (a part of 0.83 mm at (0.317, -0.859), nearest 0.73 mm). The bed of the nerve fibre layer reaches to 0.62 mm from the fovea in that eye. 6 eyes; 1 of them. | Say "little and rarely within 1 mm (half a millimetre in one eye of 6, none nearer than 0.7 mm)". Count it on all 22 judging eyes before the text is fixed. |
| 2 | B | Order first is shown as keeping the look of the delivered pattern in a device's slab (7.8 against 7.4 large spaces per field); on my eyes it does not. | Slab, spaces above 0.03 mm2: D 7.7, G 10.8, A 14.2 (6 eyes; by eye D [4, 12, 8, 11, 9, 2], G [9, 17, 8, 10, 18, 3], A [12, 19, 14, 13, 20, 7]). F gives G's count on eye 6802 (16 and 17). The stage's own counter on my networks of eye 6802: 12 / 15 / 18. | For the choice: G's gain over A in the slab is 3.3 spaces on my eyes, not 4.0. Both orders leave more large spaces in the slab of the outer ring than the delivered pattern (ring 1.5 to 3 mm: D 3.0, G 5.7, A 8.0 per field). Most of G's surplus is the mended bed's thinner cover of the slab (`cn_why.py`, eyes 6929 and 6802: all 5 of 5 and about 3 to 4 of 5 spaces), the rest superficial bed that only round 1's bed carried or the old bound left standing. Show it to the mended bed's judge before 6 mm fields are read in a slab; it is a property of that bed under either order. |
| 3 | B | "About a third hang on NOTHING ELSE" (than links of the bed) rests on a count that does not look at drawn vessels, and with it the account of the cause is too narrow. | `jb_flowstat.py`: `t_drawn` is empty. Eye 6803, the patch: 39 links and 23 pieces of a drawn venule at 12 of its nodes; 272 pL/s in through links, 251 pL/s out into the venule. My eyes: 35 % of the kept length by the stage's count, 7 % with drawn vessels looked at; 39 % sits on a drawn vessel (198 pieces of veins, 55 of arteries). | Reword. And hand the plan of the blood solve BOTH kinds of dead part: tissue cut off inside the sleeves of arteries (the builder's cause, which I did not check), and superficial bed about a venule that has a drain and no arterial feed in its own bed (the removal's judge lists four of ten wide parts as "on drawn veins only"). |
| 4 | C | "11.8 against 7.4 spaces" is a number of one cut and one mask. | The cut runs through the intermediate bed (45 to 46 % of it above); 10 um higher: D 27.0, A 32.3, G 29.2. The mask is 21 um for every vessel that is not drawn whatever its lumen, and in effect a little wider (0 to 2 spaces per field against a mask of lumen + 15 um). | Give both cuts where the number is used; do not hold the count of a 6 mm field against the paper's cut (its region is the central 2 mm). |
| 5 | C | The blood number for 3 mm fields (0.534) is a less certain number than the one for 6 mm fields, and per eye it hangs on the cut. | Most of what only order first keeps in a 3 mm field lies in the margin. T3, the same pieces read from the 6 mm solve: eye 6802 0.00 against 0.56 by the field's own solve; eye 6804 0.26 against 0.46; eye 6930 0.53 against 0.42; pooled 0.36 against 0.38. 2.0 mm are not solved at all in the small fields. And the treatment of the arterial side moves it: 0.38 (T1) against 0.56 (T2). | Quote the 6 mm number, which stands in the field proper and under both treatments; say of 3 mm fields "a third to a half". |
| 6 | C | The second judge's solve forces the tissue's demand through every arterial root. | Solved pressure at arterial roots up to 538 mmHg in my 6 mm fields (888 mmHg in the 4 mm field of eye 6803), where the tree has 45 to 57 mmHg. | The claim does not hang on it (T2). Whoever uses that solve's speeds for anything else should know. |
| 7 | C | "Within 1 mm of the fovea the superficial bed is the same under the delivered pattern, order A and order first" is not exact. | Eye 6802: a tie of 0.08 mm at 0.86 mm from the fovea that A and D hold and G does not. Eye 6930: fault 1; and there the slab holds one space above 0.03 mm2 within 1 mm under A and G and none under D. | Reword: the same under A and order first but for a tie; not the same as the delivered pattern in one eye of 6. |

## 7. For the coordinator

- **The choice.** Order A can be decided on these numbers. What it costs is what the stage says or less: about 12 mm (1.1 %) of the superficial bed of a 6 mm field, 4.0 mm of a 3 mm field of which 1.5 mm in the field proper, the largest hole of the superficial bed about 302 um instead of 240, 2.2 to 3.3 mm from the fovea.
- **What order first would buy is less than the stage's table shows.** In a device's slab G lies halfway between the delivered pattern and A on my eyes (7.7, 10.8, 14.2 large spaces per field; the stage: 7.4, 7.8, 11.8), and half of the superficial bed that it keeps runs below a tenth of its bed's speed whichever way the solve is driven. So the case for G ("the look of the delivered pattern") is weaker than stated, and its cost (labels on blood that all but stands) is as stated.
- **The text for users has to change in one place**: not "nothing within 1 mm of the fovea" but "little and rarely": in one eye of 6, half a millimetre of superficial bed between 0.9 and 1 mm from the fovea.
- **The root is two things, not one.** 39 % of what only order first keeps (by length) is superficial bed that sits on a drawn vessel: mostly on a venule, with a drain and no arterial feed in its own bed, sometimes on an arteriole, with a feed and no drain; 7 % hangs on links alone; the rest hangs on links and on pieces of its own bed or between beds. The plan of the blood solve should be given both. I did not check the builder's account of the sleeves.
- **6 mm fields in a slab, apart from the order**: with the mended bed the slab of the outer ring has more large spaces than the delivered pattern under EITHER order (ring 1.5 to 3 mm: D 3.0, G 5.7, A 8.0 per field). On the two eyes where I separated it, most of G's surplus is the mended bed's own cover of the slab, not lost superficial bed. That is not a matter of the order and was not my task; it should go to the mended bed's judge and to whoever decides on 6 mm fields. Within 1 mm of the fovea the count is the same under both orders in every eye.
- **The bound** of 1.0 mm: I did not test it apart from the order. In my 6 eyes nothing is recorded as left standing in what is saved under A or G in any build (the build records); under D, the old bound, the 6 mm field of eye 6931 has 280 pieces, 2.97 mm, left standing on no way: the fault that the bound was raised for, on an eye the stage did not build. The widest part that A takes against order first is 0.50 mm across.

## 8. Not checked, what was cut, what was refused

- **The probe's own lines** (the diffs against the two stages): not read; that is the other checker's task. I ran the copy. Its `nfl.py` and `hashing.py` are the mended bed's by checksum; I opened neither, nor `assemble.py`, nor the mended bed's `design.md`.
- **Eyes**: 6 judging eyes that the stage had not built (6929, 6802, 6930, 6804, 6931, 6932); no fresh eye (7119 to 7124) was grown; six states per eye took the time. F on one eye and one field (6802, 6 mm). The 4 mm field on one eye (6929).
- **The holes**: not the deficits beyond 30 um, not the measures of Krawitz and of Schottenhamml; nothing on a rendered picture; no paper read (the yardsticks are the coordinator's note).
- **The blood**: my solve is an independent program of the SAME law as the second judge's (and agrees with it to four digits), with one other treatment of what drives the blood and one other treatment of the edge. Not tried: a solve with the drawn vessels in it, other haematocrit or viscosity, the prototype's or the package's solve. The edge of a 6 mm field itself was not moved (no 8 mm field built); its field-proper number is given instead.
- **Not measured again**: rules A1 to A5 (but A1 on the three fields of eye 6929, which holds), what is left on no way by a counter of mine (the build records of A and G say 0 pieces left standing in what is saved in every build of mine, D of eye 6931 says 280; and in my solve every piece of the field proper of every 6 mm field under G reaches a root: 0.0 mm not solved), the nerve head, the tips, the cost.
- **The cause** of the dead parts (the sleeves of arteries): not checked; what I can say is what the parts hang on.
- **Refused**: one command of mine was refused by a safety check of the tool, a removal of my own scratch folder `work/keep` written with shell variables. I did not work round it; the sixteen hard links were removed later by their literal names. Nothing else was refused. The service stopped nothing.
- **Cut for time**: fresh eyes; the hold of my counter against the stage's on one field only; the blood under G on an eye of the stage other than the one field of eye 6803; no drawing looked at.


## Appendix: every row of the records (`code/cn_sum.py`)


### What is taken, 6 mm at the fovea; eyes [6802, 6804, 6929, 6930, 6931, 6932]

| eye | pair | superficial mm | field proper | % of that bed | parts | widest (box diagonal) mm | widest across mm | parts > 0.5 / > 0.3 mm | nearest to the fovea mm | mm within 1 mm / 1.5 mm | mm at 1.5 to 3 mm | bed 0 mm | between beds mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6802 | in D and not in A | 10.90 | 9.49 | 1.095 | 24 | 0.3429 | 0.2884 | 0 / 2 | 1.251 | 0.0 / 1.2594 | 6.743 | 423.82 | 0.03 |
| 6802 | in A and not in D | 0.16 | 0.16 | 0.017 | 3 | 0.0648 | 0.0647 | 0 / 0 | 1.9107 | 0.0 / 0.0 | 0.1106 | 421.38 | 176.96 |
| 6802 | in G and not in A | 8.06 | 6.64 | 0.811 | 21 | 0.3429 | 0.2884 | 0 / 2 | 1.9364 | 0.0 / 0.0 | 5.2729 | 6.75 | 6.68 |
| 6802 | in A and not in G | 0.38 | 0.38 | 0.038 | 7 | 0.0757 | 0.0753 | 0 / 0 | 0.863 | 0.1301 / 0.1301 | 0.1948 | 0.48 | 2.93 |
| 6802 | in D and not in G | 4.70 | 4.70 | 0.472 | 13 | 0.2985 | 0.2401 | 0 / 0 | 0.863 | 0.1301 / 1.3894 | 2.8878 | 423.82 | 0.12 |
| 6802 | in G and not in D | 1.64 | 1.64 | 0.165 | 5 | 0.251 | 0.2327 | 0 / 0 | 2.3049 | 0.0 / 0.0 | 1.3335 | 427.64 | 180.81 |
| 6804 | in D and not in A | 15.29 | 12.34 | 1.345 | 31 | 0.4211 | 0.3791 | 0 / 5 | 1.5965 | 0.0 / 0.0 | 10.5807 | 493.02 | 0.02 |
| 6804 | in A and not in D | 0.13 | 0.13 | 0.011 | 2 | 0.0581 | 0.058 | 0 / 0 | 1.9291 | 0.0 / 0.0 | 0.1283 | 502.24 | 210.68 |
| 6804 | in G and not in A | 16.07 | 13.12 | 1.412 | 37 | 0.5025 | 0.4745 | 1 / 4 | 1.5584 | 0.0 / 0.0 | 11.2992 | 13.77 | 11.51 |
| 6804 | in A and not in G | 0.42 | 0.42 | 0.038 | 7 | 0.0676 | 0.0675 | 0 / 0 | 1.4237 | 0.0 / 0.0971 | 0.2693 | 0.72 | 5.32 |
| 6804 | in D and not in G | 2.71 | 2.71 | 0.238 | 8 | 0.316 | 0.2491 | 0 / 1 | 1.4237 | 0.0 / 0.0971 | 2.4742 | 493.02 | 0.00 |
| 6804 | in G and not in D | 3.19 | 3.19 | 0.281 | 11 | 0.209 | 0.197 | 0 / 0 | 1.5584 | 0.0 / 0.0 | 3.0518 | 515.30 | 216.86 |
| 6929 | in D and not in A | 8.13 | 5.97 | 0.789 | 22 | 0.332 | 0.3198 | 0 / 2 | 1.1134 | 0.0 / 0.8688 | 4.3097 | 555.99 | 0.13 |
| 6929 | in A and not in D | 0.11 | 0.05 | 0.011 | 3 | 0.0424 | 0.0424 | 0 / 0 | 1.3214 | 0.0 / 0.053 | 0.0 | 573.10 | 257.73 |
| 6929 | in G and not in A | 10.88 | 8.90 | 1.053 | 25 | 0.4529 | 0.4407 | 0 / 3 | 1.0913 | 0.0 / 1.5367 | 6.4684 | 9.55 | 9.31 |
| 6929 | in A and not in G | 0.41 | 0.35 | 0.040 | 8 | 0.0738 | 0.0737 | 0 / 0 | 1.3955 | 0.0 / 0.1599 | 0.1922 | 0.48 | 3.27 |
| 6929 | in D and not in G | 1.49 | 1.01 | 0.144 | 10 | 0.1732 | 0.1525 | 0 / 0 | 1.3955 | 0.0 / 0.1599 | 0.4029 | 555.99 | 0.14 |
| 6929 | in G and not in D | 3.93 | 3.65 | 0.381 | 9 | 0.4529 | 0.4407 | 0 / 1 | 1.0913 | 0.0 / 0.7209 | 2.3693 | 582.17 | 263.78 |
| 6930 | in D and not in A | 10.87 | 9.32 | 0.922 | 23 | 0.3529 | 0.3284 | 0 / 4 | 0.7291 | 0.7449 / 0.8445 | 7.3944 | 615.09 | 0.00 |
| 6930 | in A and not in D | 0.08 | 0.05 | 0.006 | 2 | 0.0399 | 0.0399 | 0 / 0 | 1.7078 | 0.0 / 0.0 | 0.0515 | 612.79 | 258.96 |
| 6930 | in G and not in A | 13.96 | 12.17 | 1.181 | 32 | 0.3564 | 0.3284 | 0 / 4 | 0.8912 | 0.5426 / 0.9456 | 9.0625 | 9.98 | 10.19 |
| 6930 | in A and not in G | 0.51 | 0.51 | 0.044 | 9 | 0.0783 | 0.0782 | 0 / 0 | 1.0653 | 0.0 / 0.2496 | 0.1859 | 0.22 | 4.45 |
| 6930 | in D and not in G | 1.75 | 1.57 | 0.148 | 11 | 0.3149 | 0.2919 | 0 / 1 | 0.7291 | 0.7449 / 1.082 | 0.1344 | 615.09 | 0.13 |
| 6930 | in G and not in D | 4.40 | 3.96 | 0.372 | 14 | 0.3564 | 0.3144 | 0 / 1 | 0.8912 | 0.5426 / 0.9335 | 1.6681 | 622.55 | 264.83 |
| 6931 | in D and not in A | 14.65 | 11.19 | 1.372 | 26 | 0.7169 | 0.6858 | 1 / 4 | 1.2108 | 0.0 / 1.4394 | 6.1885 | 470.24 | 0.22 |
| 6931 | in A and not in D | 0.15 | 0.15 | 0.014 | 2 | 0.0688 | 0.0688 | 0 / 0 | 2.1894 | 0.0 / 0.0 | 0.1515 | 435.20 | 153.54 |
| 6931 | in G and not in A | 8.73 | 5.50 | 0.823 | 25 | 0.3516 | 0.3035 | 0 / 1 | 1.3619 | 0.0 / 0.3369 | 3.5404 | 6.54 | 6.69 |
| 6931 | in A and not in G | 0.40 | 0.40 | 0.038 | 6 | 0.0766 | 0.076 | 0 / 0 | 1.2906 | 0.0 / 0.0764 | 0.2818 | 0.60 | 3.96 |
| 6931 | in D and not in G | 7.79 | 7.14 | 0.729 | 14 | 0.7169 | 0.6858 | 1 / 3 | 1.2108 | 0.0 / 1.5157 | 3.0428 | 470.24 | 0.22 |
| 6931 | in G and not in D | 1.63 | 1.20 | 0.153 | 9 | 0.1493 | 0.1492 | 0 / 0 | 1.3619 | 0.0 / 0.3369 | 0.2643 | 441.14 | 156.27 |
| 6932 | in D and not in A | 12.60 | 11.93 | 0.986 | 30 | 0.3917 | 0.3376 | 0 / 3 | 1.3793 | 0.0 / 0.7078 | 9.6073 | 696.72 | 0.04 |
| 6932 | in A and not in D | 0.23 | 0.23 | 0.018 | 4 | 0.0845 | 0.0844 | 0 / 0 | 2.2516 | 0.0 / 0.0 | 0.1951 | 739.25 | 309.65 |
| 6932 | in G and not in A | 16.81 | 16.31 | 1.312 | 39 | 0.3966 | 0.3705 | 0 / 4 | 1.063 | 0.0 / 1.1155 | 13.0524 | 10.71 | 11.10 |
| 6932 | in A and not in G | 0.55 | 0.48 | 0.043 | 9 | 0.0845 | 0.0844 | 0 / 0 | 1.4556 | 0.0 / 0.0889 | 0.3511 | 0.76 | 6.70 |
| 6932 | in D and not in G | 0.91 | 0.68 | 0.071 | 10 | 0.0869 | 0.0802 | 0 / 0 | 1.4556 | 0.0 / 0.0889 | 0.4081 | 696.72 | 0.05 |
| 6932 | in G and not in D | 4.81 | 4.81 | 0.376 | 16 | 0.2766 | 0.2727 | 0 / 0 | 1.063 | 0.0 / 0.4077 | 3.6972 | 749.20 | 314.06 |
| mean (least to most), 6 eyes | in D and not in A | 12.07 (8.13 to 15.29) | 10.04 (5.97 to 12.34) | 1.085 (0.789 to 1.372) | 26.0 (22.0 to 31.0) | 0.43 (0.33 to 0.72) | 0.39 (0.29 to 0.69) | 0.17 (0.00 to 1.00) / 3.33 (2.00 to 5.00) | least 0.729 | 0.12 (0.00 to 0.74) / 0.85 (0.00 to 1.44) | 7.47 (4.31 to 10.58) | 542.48 (423.82 to 696.72) | 0.07 (0.00 to 0.22) |
| mean (least to most), 6 eyes | in A and not in D | 0.14 (0.08 to 0.23) | 0.13 (0.05 to 0.23) | 0.013 (0.006 to 0.018) | 2.7 (2.0 to 4.0) | 0.06 (0.04 to 0.08) | 0.06 (0.04 to 0.08) | 0.00 (0.00 to 0.00) / 0.00 (0.00 to 0.00) | least 1.321 | 0.00 (0.00 to 0.00) / 0.01 (0.00 to 0.05) | 0.11 (0.00 to 0.20) | 547.33 (421.38 to 739.25) | 227.92 (153.54 to 309.65) |
| mean (least to most), 6 eyes | in G and not in A | 12.42 (8.06 to 16.81) | 10.44 (5.50 to 16.31) | 1.099 (0.811 to 1.412) | 29.8 (21.0 to 39.0) | 0.40 (0.34 to 0.50) | 0.37 (0.29 to 0.47) | 0.17 (0.00 to 1.00) / 3.00 (1.00 to 4.00) | least 0.891 | 0.09 (0.00 to 0.54) / 0.66 (0.00 to 1.54) | 8.12 (3.54 to 13.05) | 9.55 (6.54 to 13.77) | 9.25 (6.68 to 11.51) |
| mean (least to most), 6 eyes | in A and not in G | 0.45 (0.38 to 0.55) | 0.42 (0.35 to 0.51) | 0.040 (0.038 to 0.044) | 7.7 (6.0 to 9.0) | 0.08 (0.07 to 0.08) | 0.08 (0.07 to 0.08) | 0.00 (0.00 to 0.00) / 0.00 (0.00 to 0.00) | least 0.863 | 0.02 (0.00 to 0.13) / 0.13 (0.08 to 0.25) | 0.25 (0.19 to 0.35) | 0.54 (0.22 to 0.76) | 4.44 (2.93 to 6.70) |
| mean (least to most), 6 eyes | in D and not in G | 3.22 (0.91 to 7.79) | 2.97 (0.68 to 7.14) | 0.301 (0.071 to 0.729) | 11.0 (8.0 to 14.0) | 0.32 (0.09 to 0.72) | 0.28 (0.08 to 0.69) | 0.17 (0.00 to 1.00) / 0.83 (0.00 to 3.00) | least 0.729 | 0.15 (0.00 to 0.74) / 0.72 (0.09 to 1.52) | 1.56 (0.13 to 3.04) | 542.48 (423.82 to 696.72) | 0.11 (0.00 to 0.22) |
| mean (least to most), 6 eyes | in G and not in D | 3.27 (1.63 to 4.81) | 3.07 (1.20 to 4.81) | 0.288 (0.153 to 0.381) | 10.7 (5.0 to 16.0) | 0.28 (0.15 to 0.45) | 0.27 (0.15 to 0.44) | 0.00 (0.00 to 0.00) / 0.33 (0.00 to 1.00) | least 0.891 | 0.09 (0.00 to 0.54) / 0.40 (0.00 to 0.93) | 2.06 (0.26 to 3.70) | 556.33 (427.64 to 749.20) | 232.77 (156.27 to 314.06) |

lengths in what is saved, mm (superficial; nerve fibre layer; links):
- eye 6802: D: 996.1, 423.8, 0.0; A: 985.3, 421.4, 176.9; G: 993.0, 427.6, 180.1
- eye 6804: D: 1137.2, 493.0, 0.0; A: 1122.0, 502.2, 210.6; G: 1137.7, 515.3, 216.5
- eye 6929: D: 1030.5, 556.0, 0.0; A: 1022.5, 573.1, 257.5; G: 1032.9, 582.2, 262.8
- eye 6930: D: 1179.4, 615.1, 0.0; A: 1168.6, 612.8, 258.9; G: 1182.1, 622.5, 264.2
- eye 6931: D: 1067.5, 470.2, 0.0; A: 1053.0, 435.2, 153.2; G: 1061.4, 441.1, 155.5
- eye 6932: D: 1277.1, 696.7, 0.0; A: 1264.7, 739.3, 309.7; G: 1281.0, 749.2, 313.6

### What is taken, 3 mm at the fovea; eyes [6802, 6804, 6929, 6930, 6931, 6932]

| eye | pair | superficial mm | field proper | % of that bed | parts | widest (box diagonal) mm | widest across mm | parts > 0.5 / > 0.3 mm | nearest to the fovea mm | mm within 1 mm / 1.5 mm | mm at 1.5 to 3 mm | bed 0 mm | between beds mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6802 | in D and not in A | 2.33 | 1.41 | 0.636 | 5 | 0.2985 | 0.2401 | 0 / 0 | 1.251 | 0.0 / 1.2594 | 1.075 | 94.38 | 0.00 |
| 6802 | in A and not in D | 0.06 | 0.00 | 0.016 | 1 | 0.0539 | 0.0539 | 0 / 0 | 1.9107 | 0.0 / 0.0 | 0.0588 | 85.33 | 46.67 |
| 6802 | in G and not in A | 0.54 | 0.00 | 0.149 | 3 | 0.1084 | 0.1084 | 0 / 0 | 1.9942 | 0.0 / 0.0 | 0.5422 | 0.29 | 0.82 |
| 6802 | in A and not in G | 0.23 | 0.13 | 0.062 | 4 | 0.0757 | 0.0753 | 0 / 0 | 0.863 | 0.1301 / 0.1301 | 0.0971 | 0.00 | 0.33 |
| 6802 | in D and not in G | 2.20 | 1.54 | 0.600 | 6 | 0.2985 | 0.2401 | 0 / 0 | 0.863 | 0.1301 / 1.3894 | 0.8116 | 94.38 | 0.10 |
| 6802 | in G and not in D | 0.24 | 0.00 | 0.066 | 1 | 0.086 | 0.0859 | 0 / 0 | 2.5397 | 0.0 / 0.0 | 0.2404 | 85.62 | 47.26 |
| 6804 | in D and not in A | 2.46 | 0.00 | 0.635 | 8 | 0.2709 | 0.2469 | 0 / 0 | 1.5965 | 0.0 / 0.0 | 2.455 | 107.54 | 0.00 |
| 6804 | in A and not in D | 0.06 | 0.00 | 0.016 | 1 | 0.0497 | 0.0497 | 0 / 0 | 1.9291 | 0.0 / 0.0 | 0.061 | 99.49 | 61.25 |
| 6804 | in G and not in A | 3.21 | 0.00 | 0.829 | 11 | 0.2709 | 0.2469 | 0 / 0 | 1.5584 | 0.0 / 0.0 | 3.2068 | 2.32 | 3.26 |
| 6804 | in A and not in G | 0.25 | 0.11 | 0.065 | 4 | 0.0676 | 0.0675 | 0 / 0 | 1.4237 | 0.0 / 0.0971 | 0.1506 | 0.55 | 1.06 |
| 6804 | in D and not in G | 0.23 | 0.11 | 0.060 | 4 | 0.0676 | 0.0675 | 0 / 0 | 1.4237 | 0.0 / 0.0971 | 0.1334 | 107.54 | 0.00 |
| 6804 | in G and not in D | 0.80 | 0.00 | 0.206 | 4 | 0.1386 | 0.135 | 0 / 0 | 1.5584 | 0.0 / 0.0 | 0.7956 | 101.26 | 63.45 |
| 6929 | in D and not in A | 2.15 | 1.08 | 0.621 | 7 | 0.1586 | 0.1513 | 0 / 0 | 1.1134 | 0.0 / 0.8688 | 1.2823 | 156.08 | 0.13 |
| 6929 | in A and not in D | 0.05 | 0.05 | 0.015 | 1 | 0.0332 | 0.0332 | 0 / 0 | 1.3214 | 0.0 / 0.053 | 0.0 | 141.18 | 73.04 |
| 6929 | in G and not in A | 4.38 | 2.72 | 1.256 | 10 | 0.4529 | 0.4407 | 0 / 1 | 1.0913 | 0.0 / 1.5367 | 2.8392 | 3.77 | 4.22 |
| 6929 | in A and not in G | 0.21 | 0.16 | 0.061 | 4 | 0.0517 | 0.0517 | 0 / 0 | 1.3955 | 0.0 / 0.1599 | 0.049 | 0.04 | 1.14 |
| 6929 | in D and not in G | 0.42 | 0.37 | 0.121 | 5 | 0.0896 | 0.0844 | 0 / 0 | 1.3955 | 0.0 / 0.1599 | 0.2596 | 156.08 | 0.14 |
| 6929 | in G and not in D | 2.49 | 1.90 | 0.714 | 5 | 0.4529 | 0.4407 | 0 / 1 | 1.0913 | 0.0 / 0.7209 | 1.7675 | 144.90 | 76.13 |
| 6930 | in D and not in A | 5.51 | 2.33 | 1.362 | 11 | 0.3149 | 0.2919 | 0 / 1 | 0.7291 | 0.7449 / 0.8445 | 4.6674 | 157.48 | 0.00 |
| 6930 | in A and not in D | 0.05 | 0.00 | 0.013 | 1 | 0.0399 | 0.0399 | 0 / 0 | 1.7078 | 0.0 / 0.0 | 0.0515 | 129.86 | 74.83 |
| 6930 | in G and not in A | 6.08 | 2.74 | 1.502 | 15 | 0.2933 | 0.2584 | 0 / 0 | 0.8912 | 0.5426 / 0.9456 | 5.1378 | 2.75 | 3.62 |
| 6930 | in A and not in G | 0.34 | 0.25 | 0.085 | 6 | 0.0783 | 0.0782 | 0 / 0 | 1.0653 | 0.0 / 0.2496 | 0.0909 | 0.09 | 2.27 |
| 6930 | in D and not in G | 1.12 | 1.08 | 0.277 | 6 | 0.3149 | 0.2919 | 0 / 1 | 0.7291 | 0.7449 / 1.082 | 0.0395 | 157.48 | 0.07 |
| 6930 | in G and not in D | 1.40 | 1.24 | 0.347 | 6 | 0.1705 | 0.1606 | 0 / 0 | 0.8912 | 0.5426 / 0.9335 | 0.4704 | 132.52 | 76.25 |
| 6931 | in D and not in A | 5.54 | 2.68 | 1.584 | 13 | 0.3836 | 0.3633 | 0 / 2 | 1.2108 | 0.0 / 1.4394 | 4.1046 | 76.13 | 0.14 |
| 6931 | in A and not in D | 0.01 | 0.00 | 0.004 | 1 | 0.013 | 0.0129 | 0 / 0 | 2.1894 | 0.0 / 0.0 | 0.0133 | 72.84 | 37.98 |
| 6931 | in G and not in A | 2.15 | 0.74 | 0.619 | 9 | 0.2069 | 0.1937 | 0 / 0 | 1.3619 | 0.0 / 0.3369 | 1.8083 | 0.66 | 1.97 |
| 6931 | in A and not in G | 0.30 | 0.22 | 0.087 | 5 | 0.0766 | 0.076 | 0 / 0 | 1.2906 | 0.0 / 0.0764 | 0.222 | 0.10 | 1.21 |
| 6931 | in D and not in G | 4.21 | 2.68 | 1.202 | 11 | 0.3836 | 0.3633 | 0 / 2 | 1.2108 | 0.0 / 1.5157 | 2.6911 | 76.13 | 0.14 |
| 6931 | in G and not in D | 0.52 | 0.52 | 0.151 | 2 | 0.1318 | 0.1309 | 0 / 0 | 1.3619 | 0.0 / 0.3369 | 0.1861 | 73.40 | 38.74 |
| 6932 | in D and not in A | 5.11 | 1.79 | 1.165 | 10 | 0.3556 | 0.2689 | 0 / 2 | 1.3793 | 0.0 / 0.7078 | 4.3975 | 208.93 | 0.04 |
| 6932 | in A and not in D | 0.04 | 0.00 | 0.010 | 1 | 0.0376 | 0.0376 | 0 / 0 | 2.2516 | 0.0 / 0.0 | 0.0445 | 193.02 | 96.63 |
| 6932 | in G and not in A | 7.62 | 2.72 | 1.729 | 17 | 0.3556 | 0.2689 | 0 / 2 | 1.063 | 0.0 / 1.1155 | 6.5033 | 1.35 | 3.56 |
| 6932 | in A and not in G | 0.13 | 0.09 | 0.031 | 2 | 0.0802 | 0.0802 | 0 / 0 | 1.4556 | 0.0 / 0.0889 | 0.0445 | 0.10 | 2.87 |
| 6932 | in D and not in G | 0.09 | 0.09 | 0.020 | 1 | 0.0802 | 0.0802 | 0 / 0 | 1.4556 | 0.0 / 0.0889 | 0.0 | 208.93 | 0.05 |
| 6932 | in G and not in D | 2.51 | 0.93 | 0.570 | 8 | 0.1947 | 0.1896 | 0 / 0 | 1.063 | 0.0 / 0.4077 | 2.1058 | 194.27 | 97.32 |
| mean (least to most), 6 eyes | in D and not in A | 3.85 (2.15 to 5.54) | 1.55 (0.00 to 2.68) | 1.001 (0.621 to 1.584) | 9.0 (5.0 to 13.0) | 0.30 (0.16 to 0.38) | 0.26 (0.15 to 0.36) | 0.00 (0.00 to 0.00) / 0.83 (0.00 to 2.00) | least 0.729 | 0.12 (0.00 to 0.74) / 0.85 (0.00 to 1.44) | 3.00 (1.07 to 4.67) | 133.42 (76.13 to 208.93) | 0.05 (0.00 to 0.14) |
| mean (least to most), 6 eyes | in A and not in D | 0.05 (0.01 to 0.06) | 0.01 (0.00 to 0.05) | 0.012 (0.004 to 0.016) | 1.0 (1.0 to 1.0) | 0.04 (0.01 to 0.05) | 0.04 (0.01 to 0.05) | 0.00 (0.00 to 0.00) / 0.00 (0.00 to 0.00) | least 1.321 | 0.00 (0.00 to 0.00) / 0.01 (0.00 to 0.05) | 0.04 (0.00 to 0.06) | 120.29 (72.84 to 193.02) | 65.06 (37.98 to 96.63) |
| mean (least to most), 6 eyes | in G and not in A | 4.00 (0.54 to 7.62) | 1.49 (0.00 to 2.74) | 1.014 (0.149 to 1.729) | 10.8 (3.0 to 17.0) | 0.28 (0.11 to 0.45) | 0.25 (0.11 to 0.44) | 0.00 (0.00 to 0.00) / 0.50 (0.00 to 2.00) | least 0.891 | 0.09 (0.00 to 0.54) / 0.66 (0.00 to 1.54) | 3.34 (0.54 to 6.50) | 1.86 (0.29 to 3.77) | 2.91 (0.82 to 4.22) |
| mean (least to most), 6 eyes | in A and not in G | 0.24 (0.13 to 0.34) | 0.16 (0.09 to 0.25) | 0.065 (0.031 to 0.087) | 4.2 (2.0 to 6.0) | 0.07 (0.05 to 0.08) | 0.07 (0.05 to 0.08) | 0.00 (0.00 to 0.00) / 0.00 (0.00 to 0.00) | least 0.863 | 0.02 (0.00 to 0.13) / 0.13 (0.08 to 0.25) | 0.11 (0.04 to 0.22) | 0.15 (0.00 to 0.55) | 1.48 (0.33 to 2.87) |
| mean (least to most), 6 eyes | in D and not in G | 1.38 (0.09 to 4.21) | 0.98 (0.09 to 2.68) | 0.380 (0.020 to 1.202) | 5.5 (1.0 to 11.0) | 0.21 (0.07 to 0.38) | 0.19 (0.07 to 0.36) | 0.00 (0.00 to 0.00) / 0.50 (0.00 to 2.00) | least 0.729 | 0.15 (0.00 to 0.74) / 0.72 (0.09 to 1.52) | 0.66 (0.00 to 2.69) | 133.42 (76.13 to 208.93) | 0.08 (0.00 to 0.14) |
| mean (least to most), 6 eyes | in G and not in D | 1.33 (0.24 to 2.51) | 0.77 (0.00 to 1.90) | 0.342 (0.066 to 0.714) | 4.3 (1.0 to 8.0) | 0.20 (0.09 to 0.45) | 0.19 (0.09 to 0.44) | 0.00 (0.00 to 0.00) / 0.17 (0.00 to 1.00) | least 0.891 | 0.09 (0.00 to 0.54) / 0.40 (0.00 to 0.93) | 0.93 (0.19 to 2.11) | 122.00 (73.40 to 194.27) | 66.52 (38.74 to 97.32) |

lengths in what is saved, mm (superficial; nerve fibre layer; links):
- eye 6802: D: 366.9, 94.4, 0.0; A: 364.6, 85.3, 46.7; G: 364.9, 85.6, 46.9
- eye 6804: D: 386.3, 107.5, 0.0; A: 383.9, 99.5, 61.2; G: 386.9, 101.3, 63.3
- eye 6929: D: 346.3, 156.1, 0.0; A: 344.2, 141.2, 73.0; G: 348.4, 144.9, 75.5
- eye 6930: D: 404.6, 157.5, 0.0; A: 399.1, 129.9, 74.8; G: 404.9, 132.5, 76.1
- eye 6931: D: 350.1, 76.1, 0.0; A: 344.5, 72.8, 37.7; G: 346.4, 73.4, 38.1
- eye 6932: D: 438.3, 208.9, 0.0; A: 433.2, 193.0, 96.6; G: 440.7, 194.3, 97.2

### Holes, 6 mm at the fovea; eyes [6802, 6804, 6929, 6930, 6931, 6932]

| eye | state | largest circle, square, um (x, y) | ring 1.5 to 3 mm | within 1.5 mm | corners | A's ring circle: the others about the same centre, um; mm of their bed in it | slab, own mask: spaces > 0.03 mm2 (within 1 mm; ring; corners) | slab, 21 um mask | slab10, own mask | superficial alone, own mask |
|---|---|---|---|---|---|---|---|---|---|---|
| 6802 | D | 245.9 (-2.912, 1.514) | 235.2 (-0.746, 2.833) | 236.5 | 245.9 |  | 12 (2; 5; 5) | 12 (2; 5; 5) | 46 | 95 |
| 6802 | A | 335.4 (-0.318, -2.161) | 335.4 (-0.318, -2.161) | 280.9 | 245.9 | D: 42.2, 1.366; G: 42.2, 1.366 | 19 (2; 11; 5) | 19 (2; 11; 5) | 56 | 96 |
| 6802 | G | 288.2 (-0.567, -2.515) | 288.2 (-0.567, -2.515) | 280.9 | 245.9 |  | 17 (2; 10; 4) | 17 (2; 10; 4) | 51 | 94 |
| 6804 | D | 235.1 (-2.369, -1.202) | 235.1 (-2.369, -1.202) | 167.6 | 232.2 |  | 11 (1; 5; 4) | 12 (1; 5; 5) | 23 | 65 |
| 6804 | A | 311.3 (2.903, -0.773) | 305.4 (2.899, -0.772) | 167.6 | 311.3 | D: 30.8, 0.242; G: 30.8, 0.982 | 13 (1; 6; 5) | 13 (1; 6; 5) | 21 | 64 |
| 6804 | G | 252.9 (-1.415, 1.995) | 252.9 (-1.415, 1.995) | 167.6 | 232.2 |  | 10 (1; 4; 4) | 10 (1; 4; 4) | 19 | 66 |
| 6929 | D | 235.2 (-2.531, -1.816) | 206.0 (-1.067, 1.394) | 193.9 | 235.2 |  | 4 (0; 1; 3) | 5 (0; 1; 4) | 23 | 74 |
| 6929 | A | 282.8 (2.126, -0.824) | 282.8 (2.126, -0.824) | 193.9 | 235.2 | D: 4.8, 0.881; G: 4.8, 0.881 | 12 (0; 7; 5) | 14 (1; 7; 6) | 26 | 75 |
| 6929 | G | 235.2 (-2.531, -1.816) | 204.8 (1.275, 2.477) | 188.2 | 235.2 |  | 9 (0; 5; 4) | 11 (1; 5; 5) | 23 | 73 |
| 6930 | D | 252.0 (-1.823, -2.476) | 238.8 (-2.274, 1.037) | 164.7 | 252.0 |  | 8 (0; 3; 5) | 8 (0; 3; 5) | 18 | 61 |
| 6930 | A | 276.4 (1.809, -1.894) | 276.4 (1.809, -1.894) | 164.7 | 252.0 | D: 13.7, 1.008; G: 13.7, 1.008 | 14 (1; 7; 6) | 14 (1; 7; 6) | 21 | 65 |
| 6930 | G | 238.8 (-2.274, 1.037) | 238.8 (-2.274, 1.037) | 164.7 | 204.4 |  | 8 (1; 3; 4) | 8 (1; 3; 4) | 16 | 62 |
| 6931 | D | 255.8 (-1.421, -1.435) | 255.8 (-1.421, -1.435) | 216.0 | 243.3 |  | 9 (0; 4; 4) | 10 (0; 4; 4) | 44 | 89 |
| 6931 | A | 352.5 (-2.726, -1.838) | 281.0 (-0.071, 1.871) | 244.1 | 352.5 | D: 7.1, 0.896; G: 281.0, 0.0 | 20 (0; 12; 5) | 21 (0; 13; 5) | 57 | 91 |
| 6931 | G | 352.5 (-2.726, -1.838) | 281.0 (-0.071, 1.871) | 244.1 | 352.5 |  | 18 (0; 11; 4) | 19 (0; 12; 4) | 55 | 90 |
| 6932 | D | 213.9 (-2.751, -2.432) | 213.2 (1.27, -2.151) | 154.8 | 213.9 |  | 2 (0; 0; 2) | 3 (0; 0; 3) | 8 | 54 |
| 6932 | A | 255.0 (2.14, 1.32) | 255.0 (2.14, 1.32) | 164.1 | 213.9 | D: 7.5, 1.269; G: 7.5, 1.269 | 7 (0; 5; 2) | 8 (0; 5; 3) | 13 | 57 |
| 6932 | G | 213.9 (-2.751, -2.432) | 213.2 (1.27, -2.151) | 154.8 | 213.9 |  | 3 (0; 1; 2) | 4 (0; 1; 3) | 11 | 54 |
| mean (least to most), 6 eyes | D | 239.7 (213.9 to 255.8) | 230.7 (206.0 to 255.8) | 188.9 (154.8 to 236.5) | 237.1 (213.9 to 252.0) | | 7.7 (2.0 to 12.0) (0.50 (0.00 to 2.00); 3.0 (0.0 to 5.0); 3.8 (2.0 to 5.0)) | 8.3 (3.0 to 12.0) (0.50 (0.00 to 2.00); 3.0 (0.0 to 5.0)) | 27.0 (8.0 to 46.0) | 73.0 (54.0 to 95.0) |
| mean (least to most), 6 eyes | A | 302.2 (255.0 to 352.5) | 289.3 (255.0 to 335.4) | 202.5 (164.1 to 280.9) | 268.5 (213.9 to 352.5) | | 14.2 (7.0 to 20.0) (0.67 (0.00 to 2.00); 8.0 (5.0 to 12.0); 4.7 (2.0 to 6.0)) | 14.8 (8.0 to 21.0) (0.83 (0.00 to 2.00); 8.2 (5.0 to 13.0)) | 32.3 (13.0 to 57.0) | 74.7 (57.0 to 96.0) |
| mean (least to most), 6 eyes | G | 263.6 (213.9 to 352.5) | 246.5 (204.8 to 288.2) | 200.0 (154.8 to 280.9) | 247.3 (204.4 to 352.5) | | 10.8 (3.0 to 18.0) (0.67 (0.00 to 2.00); 5.7 (1.0 to 11.0); 3.7 (2.0 to 4.0)) | 11.5 (4.0 to 19.0) (0.83 (0.00 to 2.00); 5.8 (1.0 to 12.0)) | 29.2 (11.0 to 55.0) | 73.2 (54.0 to 94.0) |

share of each bed above the IPL/INL boundary (slab) and above 10 um over it (slab10), state A:
- eye 6802: slab {'nerve fibre layer': 1.0, 'superficial': 0.9915, 'intermediate': 0.4571, 'deep': 0.0, 'between beds': 0.6507}; slab10 {'nerve fibre layer': 1.0, 'superficial': 0.9856, 'intermediate': 0.0502, 'deep': 0.0, 'between beds': 0.603}
- eye 6804: slab {'nerve fibre layer': 1.0, 'superficial': 0.9681, 'intermediate': 0.4485, 'deep': 0.0, 'between beds': 0.6723}; slab10 {'nerve fibre layer': 1.0, 'superficial': 0.9613, 'intermediate': 0.0376, 'deep': 0.0, 'between beds': 0.6295}
- eye 6929: slab {'nerve fibre layer': 1.0, 'superficial': 0.9904, 'intermediate': 0.4551, 'deep': 0.0, 'between beds': 0.7124}; slab10 {'nerve fibre layer': 1.0, 'superficial': 0.9865, 'intermediate': 0.0454, 'deep': 0.0, 'between beds': 0.6716}
- eye 6930: slab {'nerve fibre layer': 1.0, 'superficial': 0.9944, 'intermediate': 0.4596, 'deep': 0.0, 'between beds': 0.7039}; slab10 {'nerve fibre layer': 1.0, 'superficial': 0.9917, 'intermediate': 0.0501, 'deep': 0.0, 'between beds': 0.6636}
- eye 6931: slab {'nerve fibre layer': 1.0, 'superficial': 0.9832, 'intermediate': 0.4457, 'deep': 0.0, 'between beds': 0.6293}; slab10 {'nerve fibre layer': 1.0, 'superficial': 0.9727, 'intermediate': 0.0161, 'deep': 0.0, 'between beds': 0.5823}
- eye 6932: slab {'nerve fibre layer': 1.0, 'superficial': 0.9758, 'intermediate': 0.4537, 'deep': 0.0, 'between beds': 0.7542}; slab10 {'nerve fibre layer': 1.0, 'superficial': 0.9712, 'intermediate': 0.0365, 'deep': 0.0, 'between beds': 0.7211}

### Blood under G (what only order first keeps, superficial), my solve

| eye | field | treatment | bed mean mm/s | bed: share below a tenth | bed, ring 1.5 to 3 mm | kept mm (not solved) | kept: mean over bed mean | kept: below a tenth, piece by piece | below a quarter | below a hundredth | parts | with a link | on links and nothing else: parts (share of length) | length in parts with mean below a tenth | 0.1 to 0.5 | above 0.5 | blood through links |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6802 | 6 mm at (0.0, 0.0) | T1 | 1.28 | 0.1555 | 0.1566 | 8.055 (0.0) | 0.4376 | 0.481 | 0.6791 | 0.1413 | 21 | 21 | 1 (0.1689) | 0.4346 | 0.3851 | 0.1803 | 0.3102 |
| 6802 | 6 mm at (0.0, 0.0) | T2 | 0.9009 | 0.1459 | 0.1518 | 8.055 (0.0) | 0.2399 | 0.5529 | 0.7265 | 0.1789 | 21 | 21 | 1 (0.1689) | 0.5043 | 0.3524 | 0.1433 | 0.3729 |
| 6802 | 3 mm, its own solve | T1 | 1.4054 | 0.1288 | 0.0902 | 0.542 (0.0) | 0.2247 | 0.5566 | 0.6067 | 0.5566 | 3 | 3 | 2 (0.5566) | 0.5566 | 0.0 | 0.4434 | 1.0 |
| 6802 | 3 mm, its own solve | T2 | 0.9532 | 0.1263 | 0.1169 | 0.542 (0.0) | 0.2547 | 0.5566 | 0.577 | 0.5566 | 3 | 3 | 2 (0.5566) | 0.5566 | 0.0 | 0.4434 | 1.0 |
| 6802 | 3 mm, read from the large solve (T3) | T1 | 1.3834 | 0.1316 | 0.0971 | 0.542 (0.0) | 0.8868 | 0.0 | 0.0 | 0.0 |  | | | | | |  |
| 6802 | 3 mm, read from the large solve (T3) | T2 | 0.953 | 0.1267 | 0.1183 | 0.542 (0.0) | 0.8524 | 0.0 | 0.0 | 0.0 |  | | | | | |  |
| 6803 | 4 mm at (0.5, 0.0) | T1 | 1.4114 | 0.1566 | 0.1615 | 16.57 (0.147) | 0.5064 | 0.5198 | 0.7051 | 0.1564 | 26 | 25 | 5 (0.1843) | 0.2166 | 0.7299 | 0.0446 | 0.6517 |
| 6803 | 4 mm at (0.5, 0.0) | T2 | 1.1521 | 0.1507 | 0.149 | 16.57 (0.147) | 0.1973 | 0.5362 | 0.762 | 0.1906 | 26 | 25 | 5 (0.1843) | 0.2166 | 0.7316 | 0.0429 | 0.4483 |
| 6804 | 6 mm at (0.0, 0.0) | T1 | 1.4835 | 0.1796 | 0.1919 | 16.067 (0.0) | 0.2473 | 0.492 | 0.7271 | 0.1186 | 37 | 37 | 3 (0.0693) | 0.3617 | 0.55 | 0.0883 | 0.4651 |
| 6804 | 6 mm at (0.0, 0.0) | T2 | 1.0501 | 0.1731 | 0.1768 | 16.067 (0.0) | 0.2237 | 0.5324 | 0.7456 | 0.0933 | 37 | 37 | 3 (0.0693) | 0.2698 | 0.6843 | 0.046 | 0.4232 |
| 6804 | 3 mm, its own solve | T1 | 1.6426 | 0.1637 | 0.1888 | 2.681 (0.526) | 0.2036 | 0.4636 | 0.7554 | 0.1424 | 11 | 10 | 0 (0.0) | 0.2881 | 0.5478 | 0.0 | 0.131 |
| 6804 | 3 mm, its own solve | T2 | 1.0152 | 0.1528 | 0.1416 | 3.087 (0.12) | 0.1418 | 0.6293 | 0.8371 | 0.2446 | 11 | 10 | 0 (0.0) | 0.3027 | 0.6599 | 0.0 | 0.1337 |
| 6804 | 3 mm, read from the large solve (T3) | T1 | 1.6149 | 0.1635 | 0.1888 | 3.207 (0.0) | 0.4724 | 0.2572 | 0.5219 | 0.0139 |  | | | | | |  |
| 6804 | 3 mm, read from the large solve (T3) | T2 | 1.0147 | 0.1527 | 0.1405 | 3.207 (0.0) | 0.3642 | 0.5414 | 0.6981 | 0.0107 |  | | | | | |  |
| 6929 | 6 mm at (0.0, 0.0) | T1 | 1.0128 | 0.1445 | 0.1485 | 10.881 (0.0) | 0.7256 | 0.455 | 0.6548 | 0.1058 | 25 | 25 | 2 (0.1743) | 0.3769 | 0.3219 | 0.3013 | 0.5222 |
| 6929 | 6 mm at (0.0, 0.0) | T2 | 1.2958 | 0.1594 | 0.159 | 10.881 (0.0) | 0.2621 | 0.4818 | 0.7057 | 0.0803 | 25 | 25 | 2 (0.1743) | 0.3903 | 0.3084 | 0.3013 | 0.2586 |
| 6929 | 3 mm, its own solve | T1 | 1.0924 | 0.136 | 0.1255 | 4.021 (0.355) | 1.5672 | 0.2865 | 0.4161 | 0.1083 | 10 | 10 | 2 (0.167) | 0.2751 | 0.0323 | 0.6116 | 0.6622 |
| 6929 | 3 mm, its own solve | T2 | 1.2944 | 0.1579 | 0.1762 | 4.021 (0.355) | 0.4285 | 0.2931 | 0.5056 | 0.0986 | 10 | 10 | 2 (0.167) | 0.1972 | 0.1102 | 0.6116 | 0.7436 |
| 6929 | 3 mm, read from the large solve (T3) | T1 | 1.0775 | 0.1368 | 0.128 | 4.376 (0.0) | 1.4836 | 0.2561 | 0.4415 | 0.0046 |  | | | | | |  |
| 6929 | 3 mm, read from the large solve (T3) | T2 | 1.2962 | 0.1574 | 0.1731 | 4.376 (0.0) | 0.3954 | 0.3424 | 0.5419 | 0.007 |  | | | | | |  |
| 6930 | 6 mm at (0.0, 0.0) | T1 | 1.5074 | 0.1646 | 0.1747 | 13.958 (0.0) | 0.7363 | 0.59 | 0.7142 | 0.1741 | 32 | 32 | 2 (0.0323) | 0.4882 | 0.2585 | 0.2533 | 0.578 |
| 6930 | 6 mm at (0.0, 0.0) | T2 | 0.5586 | 0.1693 | 0.1705 | 13.958 (0.0) | 0.3081 | 0.5986 | 0.7582 | 0.1763 | 32 | 32 | 2 (0.0323) | 0.4618 | 0.3657 | 0.1725 | 0.5005 |
| 6930 | 3 mm, its own solve | T1 | 1.8437 | 0.1484 | 0.1565 | 5.011 (1.072) | 0.9479 | 0.4202 | 0.5127 | 0.1343 | 15 | 13 | 2 (0.212) | 0.2911 | 0.142 | 0.3905 | 0.6925 |
| 6930 | 3 mm, its own solve | T2 | 0.4715 | 0.1557 | 0.1562 | 5.011 (1.072) | 0.2706 | 0.6127 | 0.7991 | 0.1498 | 15 | 13 | 2 (0.212) | 0.3447 | 0.3393 | 0.1397 | 0.4678 |
| 6930 | 3 mm, read from the large solve (T3) | T1 | 1.8294 | 0.1519 | 0.1637 | 6.083 (0.0) | 0.7682 | 0.5315 | 0.6241 | 0.1868 |  | | | | | |  |
| 6930 | 3 mm, read from the large solve (T3) | T2 | 0.472 | 0.1562 | 0.1562 | 6.083 (0.0) | 0.2492 | 0.6132 | 0.796 | 0.1093 |  | | | | | |  |
| 6931 | 6 mm at (0.0, 0.0) | T1 | 1.0408 | 0.1725 | 0.1782 | 8.733 (0.0) | 0.5261 | 0.3939 | 0.65 | 0.0403 | 25 | 25 | 0 (0.0) | 0.3607 | 0.3977 | 0.2416 | 0.3475 |
| 6931 | 6 mm at (0.0, 0.0) | T2 | 1.0292 | 0.1597 | 0.1589 | 8.733 (0.0) | 0.3455 | 0.4067 | 0.6723 | 0.0737 | 25 | 25 | 0 (0.0) | 0.3915 | 0.3662 | 0.2423 | 0.358 |
| 6931 | 3 mm, its own solve | T1 | 1.2002 | 0.1513 | 0.0929 | 2.145 (0.0) | 1.0028 | 0.2454 | 0.4872 | 0.1638 | 9 | 7 | 0 (0.0) | 0.265 | 0.3597 | 0.3754 | 0.3342 |
| 6931 | 3 mm, its own solve | T2 | 1.0611 | 0.1465 | 0.1197 | 2.145 (0.0) | 0.4535 | 0.3117 | 0.5216 | 0.1638 | 9 | 7 | 0 (0.0) | 0.265 | 0.4703 | 0.2647 | 0.2651 |
| 6931 | 3 mm, read from the large solve (T3) | T1 | 1.1766 | 0.1497 | 0.0901 | 2.145 (0.0) | 0.9428 | 0.2399 | 0.4959 | 0.0 |  | | | | | |  |
| 6931 | 3 mm, read from the large solve (T3) | T2 | 1.0616 | 0.1459 | 0.1176 | 2.145 (0.0) | 0.4617 | 0.2807 | 0.5216 | 0.0175 |  | | | | | |  |
| 6932 | 6 mm at (0.0, 0.0) | T1 | 0.9895 | 0.172 | 0.1798 | 16.814 (0.0) | 0.7783 | 0.4889 | 0.6185 | 0.1365 | 39 | 39 | 1 (0.0037) | 0.4107 | 0.2392 | 0.3502 | 0.6069 |
| 6932 | 6 mm at (0.0, 0.0) | T2 | 0.9968 | 0.1646 | 0.1708 | 16.814 (0.0) | 0.2717 | 0.5874 | 0.7602 | 0.1505 | 39 | 39 | 1 (0.0037) | 0.5912 | 0.212 | 0.1968 | 0.4434 |
| 6932 | 3 mm, its own solve | T1 | 1.2453 | 0.1542 | 0.1345 | 7.619 (0.0) | 1.3822 | 0.413 | 0.4703 | 0.3405 | 17 | 16 | 1 (0.0666) | 0.3474 | 0.1433 | 0.5093 | 0.7428 |
| 6932 | 3 mm, its own solve | T2 | 1.0241 | 0.1612 | 0.1963 | 7.619 (0.0) | 0.1611 | 0.7091 | 0.8417 | 0.3725 | 17 | 16 | 1 (0.0666) | 0.6129 | 0.29 | 0.0971 | 0.5266 |
| 6932 | 3 mm, read from the large solve (T3) | T1 | 1.2282 | 0.154 | 0.1381 | 7.619 (0.0) | 1.1878 | 0.3924 | 0.4744 | 0.1025 |  | | | | | |  |
| 6932 | 3 mm, read from the large solve (T3) | T2 | 1.0238 | 0.162 | 0.1974 | 7.619 (0.0) | 0.1729 | 0.6809 | 0.8387 | 0.1719 |  | | | | | |  |

