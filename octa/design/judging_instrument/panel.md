# The blind panel on the instrument, scored

Scored on 3 December 2026 from `key/key.json` and `ratings/rater_1.json`, `rater_2.json`, `rater_3.json` with
`spec_work/scripts/score_panel.py` (all tables: `spec_work/panel_scores.json`) and
`spec_work/scripts/panel_reasons.py` (counts of the reasons: `spec_work/panel_reasons.json`). I also looked at
twelve tiles myself on two contact sheets (`spec_work/panel_sheet_superficial.png`, `panel_sheet_deep.png`;
OCTAGON and AROMA pictures and renderings only, no ROSE picture). "Thin volume" is the prototype in
`design/physics`, "export" the one in `design/export`.

## 1. What the panel was

- 72 tiles of 608 x 608 px, the central 2.85 mm of a 3 x 3 mm scan. 48 rendered: 6 networks (the two foveal
  3 mm fields, eyes 2001 and 57, of each capillary design: mesh, units, growth) x 2 prototypes x 2 presets
  (Topcon Triton 3 mm, Zeiss PLEX Elite 3 mm) x 2 slabs (superficial, deep). 24 real: 6 right eyes of OCTAGON
  (Triton) and 6 right eyes of AROMA (PLEX Elite, graded Good, no artifact grade), superficial and deep each.
- The networks were held fixed and the instrument varied: every network was rendered by both prototypes with
  the same slab surfaces (the device's rule laid on the layer model of the design that made the network; for
  Zeiss with 0.6 in place of the 0.7 that both prototypes state, because with 0.7 the deep bed of five of the
  six networks lies in the superficial slab). Nominal acquisition of each prototype, one noise seed per tile;
  renderings with a blink or a strong line were rendered again.
- Three raters, all AI vision models, none an ophthalmologist or trained grader. Each saw the tiles folder
  only and gave every tile a probability of being a real export (`p_real`, 0 to 100), a score for the
  anatomy and a score for the instrument (1 to 10 each; the scores used run from 2 to 9), and one line of
  reasons.

## 2. Result in short

1. No rendered tile passes. Every one of the 144 ratings of a rendered tile is at or below 24, every one of
   the 72 ratings of a real tile at or above 78. Each rater separates the two groups completely (lowest
   real against highest rendered: 80 against 24, 78 against 18, 88 against 12).
2. The panel does not choose between the two instruments. Mean `p_real` 6.4 (thin volume) against 4.9
   (export); the instrument score is 3.43 against 3.40 of 10. The difference in `p_real` comes from one
   rater.
3. The two prototypes fail in opposite directions, as the measuring judge found: the bed is "too dim,
   sparse or missing" in 23 of the 24 thin-volume tiles and "too bright, too dense" in 12 of the 24 export
   tiles (all 12 superficial).
4. The capillary beds give every rendered tile away before the instrument does: closed cells of one size,
   trunks of one calibre that cross and loop, a zone outlined by one line. These are faults of the
   networks; they are listed apart from the faults of the picture in section 4.
5. Renderings with the Triton presets are scored higher than those with the PLEX presets in both
   prototypes (8.7 against 4.2, and 7.1 against 2.8).

## 3. Scores

Each cell: number of ratings; mean `p_real` (lowest to highest); ratings above 50; mean anatomy score; mean
instrument score.

### 3.1 By source and slab

| source | slab | ratings (tiles) | mean p_real (range) | above 50 | anatomy | instrument |
|---|---|---|---|---|---|---|
| real | both | 72 (24) | 90.2 (78 to 96) | 72 of 72 | 8.62 | 8.58 |
| real | superficial | 36 (12) | 92.0 (85 to 96) | 36 of 36 | 8.97 | 8.81 |
| real | deep | 36 (12) | 88.4 (78 to 95) | 36 of 36 | 8.28 | 8.36 |
| thin volume | both | 72 (24) | 6.4 (3 to 24) | 0 of 72 | 2.76 | 3.43 |
| thin volume | superficial | 36 (12) | 7.8 (3 to 24) | 0 of 36 | 3.06 | 3.67 |
| thin volume | deep | 36 (12) | 5.1 (3 to 10) | 0 of 36 | 2.47 | 3.19 |
| export | both | 72 (24) | 4.9 (1 to 18) | 0 of 72 | 3.03 | 3.40 |
| export | superficial | 36 (12) | 5.5 (2 to 18) | 0 of 36 | 3.33 | 3.50 |
| export | deep | 36 (12) | 4.4 (1 to 12) | 0 of 36 | 2.72 | 3.31 |

### 3.2 By device preset and slab

Real tiles of the same device stand beside the renderings of its preset: OCTAGON is the Triton, AROMA the
PLEX Elite. 18 ratings (6 tiles) per cell.

| device | slab | real: p_real, anatomy, instrument | thin volume: p_real (range), anatomy, instrument | export: p_real (range), anatomy, instrument |
|---|---|---|---|---|
| Triton 3 mm | superficial | 93.4, 9.00, 9.00 | 11.3 (6 to 24), 3.61, 4.56 | 8.0 (3 to 18), 3.61, 4.67 |
| Triton 3 mm | deep | 92.2, 8.78, 9.00 | 6.1 (3 to 10), 2.94, 3.72 | 6.2 (1 to 12), 3.11, 4.06 |
| PLEX Elite 3 mm | superficial | 90.5, 8.94, 8.61 | 4.2 (3 to 6), 2.50, 2.78 | 2.9 (2 to 5), 3.06, 2.33 |
| PLEX Elite 3 mm | deep | 84.7, 7.78, 7.72 | 4.2 (3 to 7), 2.00, 2.67 | 2.7 (1 to 4), 2.33, 2.56 |
| Triton 3 mm | both | 92.8, 8.89, 9.00 | 8.7, 3.28, 4.14 | 7.1, 3.36, 4.36 |
| PLEX Elite 3 mm | both | 87.6, 8.36, 8.17 | 4.2, 2.25, 2.72 | 2.8, 2.69, 2.44 |

No tile of any cell was scored above 50 by any rater, and no real tile below.

### 3.3 By capillary design

24 ratings (8 tiles) per cell; by slab 12 ratings (4 tiles).

| design | thin volume: p_real, anatomy, instrument | export: p_real, anatomy, instrument | thin volume, superficial / deep p_real | export, superficial / deep p_real |
|---|---|---|---|---|
| mesh | 7.1, 2.92, 3.54 | 5.4, 3.29, 3.54 | 9.0 / 5.2 | 5.8 / 5.1 |
| units | 6.8, 2.75, 3.46 | 5.9, 3.12, 3.50 | 7.1 / 6.4 | 6.2 / 5.6 |
| growth | 5.4, 2.62, 3.29 | 3.5, 2.67, 3.17 | 7.2 / 3.7 | 4.5 / 2.6 |

By eye: 6.2 and 6.6 (thin volume, eyes 2001 and 57), 4.8 and 5.1 (export).

### 3.4 By rater

24 ratings per cell.

| rater | real: p_real (range), anatomy, instrument | thin volume: p_real (range), anatomy, instrument | export: p_real (range), anatomy, instrument |
|---|---|---|---|
| 1 | 91.6 (80 to 96), 8.62, 8.75 | 7.1 (3 to 24), 2.92, 3.29 | 6.1 (3 to 11), 3.33, 4.17 |
| 2 | 86.9 (78 to 93), 8.50, 8.25 | 6.6 (3 to 15), 2.62, 3.42 | 6.2 (2 to 18), 2.96, 3.50 |
| 3 | 92.1 (88 to 96), 8.75, 8.75 | 5.6 (3 to 12), 2.75, 3.58 | 2.5 (1 to 5), 2.79, 2.54 |

By rater and preset (12 ratings each; p_real / instrument score): rater 1 rates the export Triton tiles
8.4 / 5.33 and the thin-volume Triton tiles 10.7 / 4.58; rater 2 9.5 / 4.67 and 8.0 / 3.83; rater 3 3.3 /
3.08 and 7.3 / 4.00. For the PLEX presets: rater 1 3.8 / 3.00 (export) and 3.5 / 2.00 (thin volume); rater 2
2.9 / 2.33 and 5.2 / 3.00; rater 3 1.8 / 2.00 and 3.9 / 3.17.

Agreement between raters (rank correlation over tiles): `p_real` over all 72 tiles 0.86 to 0.91, which is
the separation of real from rendered; over the 48 rendered tiles 0.56 to 0.71; the instrument score over
the rendered tiles 0.35 (raters 1 and 3), 0.57 (2 and 3), 0.78 (1 and 2).

### 3.5 The two instruments on the same network, preset and slab

24 pairs of tiles that differ in the prototype only; the mean of the three raters is compared.

| pairs | thin volume minus export, p_real (SD) | thin volume higher / export higher / tie | the same for the instrument score |
|---|---|---|---|
| all 24 | +1.5 (1.9) | 19 / 2 / 3 | +0.03; 10 / 9 / 5 |
| superficial, 12 | +2.3 (2.2) | 11 / 0 / 1 | +0.17; 8 / 4 / 0 |
| deep, 12 | +0.7 (1.1) | 8 / 2 / 2 | -0.11; 2 / 5 / 5 |
| Triton superficial, 6 | +3.3 (2.8) | 5 / 0 / 1 | -0.12; 2 / 4 / 0 |
| Triton deep, 6 | -0.1 (0.9) | 2 / 2 / 2 | -0.33; 0 / 5 / 1 |
| PLEX superficial, 6 | +1.3 (0.4) | 6 / 0 / 0 | +0.45; 6 / 0 / 0 |
| PLEX deep, 6 | +1.5 (0.7) | 6 / 0 / 0 | +0.11; 2 / 0 / 4 |

By rater, over the 24 pairs: rater 1 +1.0 (thin volume higher in 8, lower in 10, tie in 6); rater 2 +0.4
(12, 7, 5); rater 3 +3.1 (24, 0, 0). The anatomy score is 0.26 lower for the thin volume on the same networks
(higher in 5 pairs, lower in 13): a bed that the instrument hides is scored as a bed that is missing.

### 3.6 The best rendered tiles

| tile | prototype | preset, slab | network | p_real of raters 1, 2, 3 | mean |
|---|---|---|---|---|---|
| 013 | thin volume | Triton, superficial | mesh, eye 57 | 24, 12, 12 | 16.0 |
| 072 | thin volume | Triton, superficial | growth, eye 2001 | 22, 7, 8 | 12.3 |
| 035 | thin volume | Triton, superficial | mesh, eye 2001 | 15, 10, 8 | 11.0 |
| 011 | thin volume | Triton, superficial | units, eye 57 | 10, 15, 7 | 10.7 |
| 023 | export | Triton, superficial | units, eye 57 | 10, 18, 3 | 10.3 |
| 016 | export | Triton, deep | units, eye 57 | 10, 12, 5 | 9.0 |

The lowest real tile is 020 (AROMA deep, pick 1): 80, 78, 88. All 48 rendered and all 24 real tiles are in
the appendix.

## 4. The reasons, sorted

The counts are of ratings whose one-line reason names the fault (of 18 per cell: 6 tiles x 3 raters) and,
in brackets, of tiles where at least one rater names it (of 6). Cells: thin volume Triton, export Triton,
thin volume PLEX, export PLEX. The patterns were written after reading all 216 reasons and are in
`panel_reasons.json`; they are a tally of words, so a count of 3 against 5 means nothing and a count of 0
against 17 does. Quoted numbers are the raters' own measurements on the tiles.

### 4.1 Faults of the vessels (the network, the same under both instruments)

| fault | superficial: TV-T, EX-T, TV-P, EX-P | deep: TV-T, EX-T, TV-P, EX-P | what the raters say real tiles show |
|---|---|---|---|
| The bed is closed cells of one size: honeycomb, foam, polygons, a net | 5 (4), 17 (6), 1 (1), 13 (5) | 16 (6), 18 (6), 4 (3), 18 (6) | superficial: elongated loops in arcs about the fovea, ladders between arteriole and venule, free ends; deep: short strokes in fans and lobules that converge on venules, no closed cells. Share of the dark ground inside closed cells 75 to 83 % (rendered, bright looks) against 0.1 to 4 % (rater 2) |
| Trunks: too many for 3 mm (about 20 radial spokes in one eye), one calibre along the course, no taper, they cross and close into loops, end blind before the zone | 15 (6), 12 (5), 7 (5), 4 (3) | 2 (2), 4 (2), 3 (3), 3 (3) | five to ten trunks that taper, fork and keep apart |
| The border of the zone is drawn: one unbroken line, two concentric rings, a clean polygon | 7 (5), 11 (5), 8 (5), 15 (6) | 1 (1), 7 (4), 4 (3), 10 (6) | a ragged, broken ring of capillary segments with spurs (superficial); a mesh that thins out without an edge (deep) |
| Stars of six to eight straight spokes at nodes of the deep bed (growth design) | - | 8 (3), 6 (2), 9 (3), 6 (2) | curved capillaries that gather into a short stem |
| Capillaries as loose hairs or long strands that cross without joining (units design) | 11 (5), 5 (3), 3 (3), 5 (2) | 4 (4), 6 (6), 0, 1 (1) | capillaries meet at junctions within a slab |
| No order: nothing between trunk and capillary in calibre, no capillary-free band beside arterioles, no lobules | named in the raters' lists for every look; 7 ratings by the tally | | arteriole, then a capillary-free margin, then the bed |

Further, from the lists: the cells of the deep bed are two to four times too wide (120 to 300 um against
gaps of 40 to 100 um, rater 3), while its amount of line is about right (bright runs per mm 8.2 to 10.5
against 9.0 to 10.7, rater 2); every line runs from junction to junction with one width.

### 4.2 Faults of the picture (the instrument)

| fault | superficial: TV-T, EX-T, TV-P, EX-P | deep: TV-T, EX-T, TV-P, EX-P | detail |
|---|---|---|---|
| P1. The bed is too dim, too sparse or missing | 14 (5), 0, 17 (6), 0 | 16 (6), 0, 15 (6), 1 (1) | thin volume only. Triton superficial: capillaries several times dimmer than the trunks, a jump in brightness from trunk to capillary, the centre empty over 1.0 to 1.3 mm (real 0.4 to 0.75 mm) because the bed fades out. PLEX superficial: trunks alone. Triton deep: mean grey 22 to 29 against 77 to 85, half the strokes. PLEX deep: "no plexus", fragments in noise |
| P2. The bed is too bright and too dense; thin vessels as bright as trunks | 0, 12 (5), 0, 9 (5) | 0, 0, 0, 2 (2) | export only. 45 to 61 % of the field as bright as vessel against 20 to 32 %; mean grey 94 to 108 against 52 to 78; thin vessels at 0.60 to 0.78 of the trunks against 0.46 to 0.62 (rater 1); capillary lines 44 to 73 um wide against 27 to 31 um (rater 2) |
| P3. Lines are smooth, of one width and one brightness, with clean edges; the grain is not on the vessels | 16 (6), 5 (4), 1 (1), 14 (6) | 6 (5), 10 (5), 1 (1), 6 (4) | both. Spread of brightness along ridges 0.25 to 0.32 against 0.37 to 0.45; 50 to 99 % of all ridge pixels hang together in one piece against 1 to 25 % (rater 1). Real capillaries are short strokes that break and vary in brightness; real trunks are mottled with ragged edges |
| P4. Grain or dots beside the lines: single-pixel salt in the zone, a woven or striped fill of the zone, noise only in a disc or pad at the centre | 2 (1), 6 (6), 1 (1), 9 (6) | 17 (6), 4 (4), 2 (1), 15 (6) | export Triton: salt in the zone; export PLEX: regular dashes in the zone, and in the deep slab dots in an inner disc with a noise-free ring round it; thin volume Triton deep: dots only in the centre, the zone a flat pad lighter than its surroundings |
| P5. Stripe or row noise of one period over the whole field | 0, 0, 17 (6), 5 (4) | 0, 0, 18 (6), 0 | the thin volume's PLEX preset: banding 2.0 to 3.3 against 0.41 to 0.46 in real tiles (tile maker); two to three times stronger than in any real tile (rater 3) |
| P6. Line faults are hairlines: one row brightened by a constant across the full width, the vessels on both sides unchanged and aligned | 8 (4), 0, 3 (3), 0 | 6 (2), 11 (5), 2 (2), 0 | both Triton presets. Real line faults are bands of rows whose content changed, short dashes, ragged rows |
| P7. Bright beads at a regular spacing along wide vessels (pearls) | 5 (3), 0, 17 (6), 10 (6) | - | thin volume, strongest with the PLEX preset; the export PLEX tiles have "pearled" or "banded" trunks too. Real trunks vary along their course without a period |
| P8. Superficial trunks in the deep slab as smooth, translucent grey bands with the net drawn across them unchanged | 1 (1), 0, 0, 2 (2) | 8 (3), 12 (6), 0, 8 (4) | both; all six export Triton deep tiles. Real: a ragged trace made of the same grain as the plexus (Triton), or a band where the capillaries are washed out (PLEX); as sharp as the vessel that casts it |
| P9. The zone: clean black, or too wide and empty, or (deep) ending abruptly at full density | 6 (4), 0, 4 (4), 1 (1) | 6 (6), 1 (1), 1 (1), 10 (5) | export PLEX deep: the net starts at full density at a ragged edge (0.95 to 1.37 of the field's density in the first 0.2 mm against 0.53 to 0.86), vessel-free zone 1.2 to 1.4 mm; this hard edge is the cut of vessel axes at a flat depth |

Further faults of the picture from the lists, not in the tally:
- Tone and format of the devices are missing. The Triton look (a 320 px export seen enlarged: grain in soft
  blobs of 2 to 5 px that sits on the vessels) and the PLEX look (contrast-enhanced: dark fringes beside
  vessels, 11 to 17 % of the pixels exactly black where rendered tiles have 3 to 9 %, a grey textured zone
  lighter than the gaps between capillaries, smoother along rows than along columns by 1.09 to 1.25) are in
  no rendered tile.
- Too little fine detail in the thin volume (mean step between neighbouring pixels 0.33 to 0.68 of real, tile
  maker); the export tiles have 1.12 to 1.27 of real.
- Vessels pile up translucent where they overlap; nothing hides or displaces anything (export).
- No rendered tile has a local shadow, a patch of lost signal or uneven exposure. This is the panel's
  setting, not a fault of either prototype: both were rendered at their nominal acquisition.

What the raters found right in a rendering:
- The grain of the export Triton superficial tiles: "instrument-like" (rater 1, all six tiles; instrument
  score 6), "plausible" (rater 2). Rater 3 disagrees for the same tiles: "the amount of grain is about right
  but it sits as dots between the lines, not on the vessels" (instrument score 3).
- The export PLEX deep tiles match the real ones in ground level, contrast and ridge density (7.5 against 6;
  13 against 11; 15.1 against 15.4 ridge pixels per 100; rater 1) and still look drawn.
- Thin volume, Triton deep: "brightness varies along the lines (good)" (tile 054), "soft spiders" (071).

## 5. What the panel supports, and what it does not

Supports:
1. Neither prototype's pictures can be taken for exports, on either device, in either slab.
2. The direction of each prototype's failure, and that it shows in the look and not only in a statistic: the
   thin volume hides the bed, the export prototype over-draws it. This agrees with the measuring judge
   (median grey of the superficial slab, real / thin volume / export: Triton 63 / 38 to 44 / 72 to 76).
3. A list of faults of the picture that a rater sees at once and that no statistic of the designers had:
   smooth lines without grain on them, hairline line faults, noise confined to the zone, smooth ghosts of
   trunks in the deep slab, pearls on wide vessels, stripe noise. Each is taken up in the specification
   (`design/instrument_spec.md`, section 3 and section 8).
4. That the PLEX presets of both prototypes are further from their device than the Triton presets.
5. That the networks have to be repaired before any instrument can be judged by eye: all three raters say
   that the bed gives a tile away first.

Does not support:
1. A choice between the two instruments. The thin volume is ahead by 1.5 points of 100, inside a range in
   which every rendered tile lies below 25; rater 3 puts it ahead in all 24 pairs, raters 1 and 2 are split
   (8 against 10, 12 against 7), and the instrument score is the same (3.43 and 3.40). Raters 1 and 3 give
   the same export Triton tiles instrument scores of 6 and 3.
2. Any statement about how real either instrument would look on a good network. The scores are at the
   floor, and the anatomy score moved with the instrument (2.76 against 3.03 on identical networks), so the
   two scores are not independent readings of network and picture.
3. A ranking of the capillary designs. Mesh and units lie within 0.5 points of each other and growth 1.5 to
   2 below, all at the floor; that panel was not made for it.
4. A margin. Three things let a rater sort the set without judging a picture, and all three raters report
   the first: the 48 rendered tiles show two eyes, 24 times each, while every real eye appears twice;
   the two real tiles of an eye come from one acquisition and can be checked against each other; and the
   groups do not overlap in mean grey level (Triton superficial, real / thin volume / export: 73 / 56 / 106).
   The raters say that they scored each tile on its own, and two of them say that they could not unsee the
   repeats.
5. Anything about AngioVue, 6 mm fields, randomised acquisitions, or the Zeiss rule as the prototypes state
   it: none of these was in the panel.
6. Expert judgement. Three raters, all AI vision models; agreement between them on the rendered tiles is
   moderate (0.56 to 0.71 for `p_real`, 0.35 to 0.78 for the instrument score).

For a next panel (the raters' and the tile maker's proposals, which I take over): one simulated eye per
tile; the deep slab cut by depth from the network's own layer file; real and rendered tiles matched in
mean grey level or the raters told to ignore it; an acquisition drawn by the randomiser, not the nominal one;
and at least one device whose real exports are not restricted beside AngioVue-like tiles for raters who may
see ROSE.

## Appendix: every tile

Rendered (p_real of raters 1 / 2 / 3; mean; mean anatomy score; mean instrument score):

| tile | prototype | preset | slab | design | eye | p_real | mean | anatomy | instrument |
|---|---|---|---|---|---|---|---|---|---|
| 040 | export | plex | superficial | growth | 2001 | 5 / 2 / 2 | 3.0 | 3.0 | 2.3 |
| 065 | export | plex | superficial | growth | 57 | 4 / 2 / 2 | 2.7 | 3.0 | 2.3 |
| 025 | export | plex | superficial | mesh | 2001 | 4 / 3 / 2 | 3.0 | 3.0 | 2.3 |
| 018 | export | plex | superficial | mesh | 57 | 5 / 3 / 2 | 3.3 | 3.3 | 2.3 |
| 068 | export | plex | superficial | units | 2001 | 3 / 3 / 2 | 2.7 | 3.0 | 2.3 |
| 004 | export | plex | superficial | units | 57 | 4 / 3 / 2 | 3.0 | 3.0 | 2.3 |
| 029 | thin volume | plex | superficial | growth | 2001 | 3 / 5 / 3 | 3.7 | 2.0 | 2.7 |
| 070 | thin volume | plex | superficial | growth | 57 | 3 / 4 / 4 | 3.7 | 2.3 | 2.7 |
| 041 | thin volume | plex | superficial | mesh | 2001 | 4 / 5 / 4 | 4.3 | 2.3 | 2.7 |
| 005 | thin volume | plex | superficial | mesh | 57 | 4 / 5 / 5 | 4.7 | 3.0 | 3.0 |
| 066 | thin volume | plex | superficial | units | 2001 | 4 / 4 / 4 | 4.0 | 2.3 | 2.7 |
| 015 | thin volume | plex | superficial | units | 57 | 4 / 6 / 5 | 5.0 | 3.0 | 3.0 |
| 061 | export | triton | superficial | growth | 2001 | 9 / 7 / 3 | 6.3 | 3.3 | 4.7 |
| 057 | export | triton | superficial | growth | 57 | 8 / 7 / 3 | 6.0 | 3.3 | 4.7 |
| 007 | export | triton | superficial | mesh | 2001 | 10 / 10 / 3 | 7.7 | 3.7 | 4.7 |
| 058 | export | triton | superficial | mesh | 57 | 11 / 12 / 4 | 9.0 | 4.0 | 4.7 |
| 026 | export | triton | superficial | units | 2001 | 8 / 15 / 3 | 8.7 | 3.3 | 4.7 |
| 023 | export | triton | superficial | units | 57 | 10 / 18 / 3 | 10.3 | 4.0 | 4.7 |
| 072 | thin volume | triton | superficial | growth | 2001 | 22 / 7 / 8 | 12.3 | 3.7 | 5.0 |
| 001 | thin volume | triton | superficial | growth | 57 | 12 / 6 / 9 | 9.0 | 3.7 | 4.3 |
| 035 | thin volume | triton | superficial | mesh | 2001 | 15 / 10 / 8 | 11.0 | 3.3 | 4.3 |
| 013 | thin volume | triton | superficial | mesh | 57 | 24 / 12 / 12 | 16.0 | 4.3 | 5.0 |
| 044 | thin volume | triton | superficial | units | 2001 | 9 / 10 / 7 | 8.7 | 3.3 | 4.3 |
| 011 | thin volume | triton | superficial | units | 57 | 10 / 15 / 7 | 10.7 | 3.3 | 4.3 |
| 055 | export | plex | deep | growth | 2001 | 3 / 2 / 1 | 2.0 | 2.0 | 2.3 |
| 056 | export | plex | deep | growth | 57 | 3 / 2 / 1 | 2.0 | 2.0 | 2.3 |
| 059 | export | plex | deep | mesh | 2001 | 4 / 4 / 2 | 3.3 | 3.0 | 2.7 |
| 002 | export | plex | deep | mesh | 57 | 4 / 4 / 1 | 3.0 | 2.7 | 2.7 |
| 049 | export | plex | deep | units | 2001 | 3 / 4 / 2 | 3.0 | 2.0 | 2.7 |
| 069 | export | plex | deep | units | 57 | 3 / 3 / 2 | 2.7 | 2.3 | 2.7 |
| 051 | thin volume | plex | deep | growth | 2001 | 3 / 4 / 3 | 3.3 | 2.0 | 2.7 |
| 021 | thin volume | plex | deep | growth | 57 | 3 / 4 / 3 | 3.3 | 2.0 | 2.7 |
| 022 | thin volume | plex | deep | mesh | 2001 | 3 / 6 / 4 | 4.3 | 2.0 | 2.7 |
| 009 | thin volume | plex | deep | mesh | 57 | 3 / 5 / 3 | 3.7 | 2.0 | 2.7 |
| 050 | thin volume | plex | deep | units | 2001 | 4 / 7 / 5 | 5.3 | 2.0 | 2.7 |
| 006 | thin volume | plex | deep | units | 57 | 4 / 7 / 4 | 5.0 | 2.0 | 2.7 |
| 043 | export | triton | deep | growth | 2001 | 5 / 3 / 2 | 3.3 | 2.3 | 3.3 |
| 036 | export | triton | deep | growth | 57 | 5 / 3 / 1 | 3.0 | 2.3 | 3.3 |
| 042 | export | triton | deep | mesh | 2001 | 8 / 8 / 5 | 7.0 | 3.3 | 4.3 |
| 038 | export | triton | deep | mesh | 57 | 8 / 9 / 4 | 7.0 | 3.3 | 4.7 |
| 045 | export | triton | deep | units | 2001 | 9 / 10 / 4 | 7.7 | 3.7 | 4.3 |
| 016 | export | triton | deep | units | 57 | 10 / 12 / 5 | 9.0 | 3.7 | 4.3 |
| 048 | thin volume | triton | deep | growth | 2001 | 5 / 3 / 5 | 4.3 | 2.7 | 3.3 |
| 019 | thin volume | triton | deep | growth | 57 | 4 / 3 / 4 | 3.7 | 2.7 | 3.0 |
| 003 | thin volume | triton | deep | mesh | 2001 | 6 / 6 / 6 | 6.0 | 3.0 | 4.0 |
| 071 | thin volume | triton | deep | mesh | 57 | 7 / 6 / 8 | 7.0 | 3.3 | 4.0 |
| 054 | thin volume | triton | deep | units | 2001 | 7 / 8 / 8 | 7.7 | 3.0 | 4.0 |
| 024 | thin volume | triton | deep | units | 57 | 7 / 10 / 6 | 7.7 | 3.0 | 4.0 |

Real:

| tile | device (set) | slab | eye | p_real | mean | anatomy | instrument |
|---|---|---|---|---|---|---|---|
| 037 | PLEX Elite (AROMA) | superficial | pick 1 | 94 / 85 / 92 | 90.3 | 9.0 | 8.7 |
| 028 | PLEX Elite (AROMA) | superficial | pick 2 | 93 / 86 / 92 | 90.3 | 9.0 | 8.7 |
| 034 | PLEX Elite (AROMA) | superficial | pick 3 | 94 / 87 / 93 | 91.3 | 9.0 | 8.7 |
| 030 | PLEX Elite (AROMA) | superficial | pick 4 | 93 / 86 / 92 | 90.3 | 9.0 | 8.7 |
| 067 | PLEX Elite (AROMA) | superficial | pick 5 | 91 / 87 / 90 | 89.3 | 8.7 | 8.3 |
| 062 | PLEX Elite (AROMA) | superficial | pick 6 | 94 / 88 / 92 | 91.3 | 9.0 | 8.7 |
| 047 | Triton (OCTAGON) | superficial | 10-19/2/right | 94 / 92 / 95 | 93.7 | 9.0 | 9.0 |
| 032 | Triton (OCTAGON) | superficial | 20-29/3/right | 95 / 90 / 95 | 93.3 | 9.0 | 9.0 |
| 010 | Triton (OCTAGON) | superficial | 30-39/1/right | 95 / 92 / 90 | 92.3 | 9.0 | 9.0 |
| 063 | Triton (OCTAGON) | superficial | 40-49/3/right | 96 / 93 / 96 | 95.0 | 9.0 | 9.0 |
| 039 | Triton (OCTAGON) | superficial | 50-59/2/right | 95 / 90 / 94 | 93.0 | 9.0 | 9.0 |
| 052 | Triton (OCTAGON) | superficial | 60-69/1/right | 95 / 90 / 95 | 93.3 | 9.0 | 9.0 |
| 020 | PLEX Elite (AROMA) | deep | pick 1 | 80 / 78 / 88 | 82.0 | 7.3 | 7.7 |
| 014 | PLEX Elite (AROMA) | deep | pick 2 | 86 / 80 / 88 | 84.7 | 8.0 | 7.7 |
| 033 | PLEX Elite (AROMA) | deep | pick 3 | 88 / 82 / 91 | 87.0 | 8.0 | 8.0 |
| 060 | PLEX Elite (AROMA) | deep | pick 4 | 82 / 80 / 88 | 83.3 | 7.3 | 7.7 |
| 017 | PLEX Elite (AROMA) | deep | pick 5 | 87 / 83 / 88 | 86.0 | 8.0 | 7.7 |
| 064 | PLEX Elite (AROMA) | deep | pick 6 | 85 / 82 / 88 | 85.0 | 8.0 | 7.7 |
| 012 | Triton (OCTAGON) | deep | 10-19/2/right | 93 / 88 / 94 | 91.7 | 8.7 | 9.0 |
| 027 | Triton (OCTAGON) | deep | 20-29/3/right | 93 / 88 / 94 | 91.7 | 8.7 | 9.0 |
| 031 | Triton (OCTAGON) | deep | 30-39/1/right | 93 / 90 / 94 | 92.3 | 9.0 | 9.0 |
| 053 | Triton (OCTAGON) | deep | 40-49/3/right | 95 / 90 / 95 | 93.3 | 8.7 | 9.0 |
| 046 | Triton (OCTAGON) | deep | 50-59/2/right | 93 / 88 / 93 | 91.3 | 8.7 | 9.0 |
| 008 | Triton (OCTAGON) | deep | 60-69/1/right | 94 / 90 / 94 | 92.7 | 9.0 | 9.0 |
