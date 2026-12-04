# Rater 3: running log (blind OCTA panel, 64 tiles)

Rules I hold myself to: only the tiles directory and its manifest are read; no key is looked for;
file dates, sizes and metadata are not used as evidence, only what is in the pixels.

## Entry 0: setup
- 64 tiles, all "3 x 3 mm", superficial and deep mixed (manifest.json).
- Plan: view all, note first impressions, form hypotheses on what separates exports from simulations,
  test the hypotheses on pixel content, then rate.

## Entry 1: process note
- The viewer keeps only the latest images, so the first pass over tiles 001-022 left no notes.
  They are re-viewed at the end (entry further down). Notes are written after every batch from now on.

## Entry 2: first impressions, tiles 023-056 (by eye, before any measurement)

Families I think I see (working names):
- S-A "grainy export" (superficial): saturated wide vessels, natural trees with taper, dense capillary bed with
  radial order at the fovea, black irregular avascular zone, white full-width horizontal lines, coarse pixels.
  Tiles 025, 034, 039, 052.
- S-B "smooth export" (superficial): same natural anatomy, smoother rendering, avascular zone uniformly dark grey,
  clear perifoveal ring. Tiles 031, 032, 055.
- S-C "tubes with foam": smooth uniform white tubes, polygonal (Voronoi-like) capillary foam of even brightness,
  avascular zone a soft round blob. Tiles 026, 037, 044.
- S-D "beaded tubes": uniform-caliber tubes with regular bright/dark beads along them, grey streaky background,
  capillary bed absent or in scraps, no perifoveal ring. Tiles 028, 033, 046, 047, 048, 056.
- D-A "grainy export" (deep): dotted grainy capillaries, vortex (stellate) units, dark zone with a gradual edge.
  Tiles 036, 043, 049.
- D-B "dim wormy" (deep): dim vermicular texture, large dark zone, a posterized look. Tiles 024, 030, 054.
- D-C "glowing net": bright smooth capillary loops with glow, salt noise, round disc of speckle in the middle of the
  avascular zone, one thin horizontal line, blurred grey ghost bands of large vessels. Tiles 023, 027, 029, 038, 053.
- D-D "dim net with weave": thin dim closed-cell net, a regular weave in the noise, zone only a soft darkening.
  Tiles 035, 040, 041, 045, 050, 051.
- D-E "foam": perfectly even polygon foam, zone a sharp circle filled with speckle. Tile 042.

Observation that matters for the panel itself: the same large-vessel tree appears in several tiles in different
renderings (028 = 033 = 046 = 037 = 044; 047 = 048 = 056). To be confirmed by measurement (entry 4).

Per tile (first guess p_real):
- 023 deep D-C: glow net, speckle disc in zone, grey line through centre, ghost bands. sim. ~12
- 024 deep D-B: dim wormy, irregular dark zone, no big vessels. real-like. ~70
- 025 sup S-A: thick arcade vessel on top, two white motion lines, natural bed. real. ~95
- 026 sup S-C: tubes + foam, round soft zone with dot lattice. sim. ~2
- 027 deep D-C: spider nodes, zone with circular edge and speckle disc, line, ghost bands. sim. ~10
- 028 sup S-D: beaded tubes, big trunks pass close to the centre, no zone ring. sim. ~8
- 029 deep D-C: dense glow loops, white line full width, speckle disc. sim. ~12
- 030 deep D-B: dim wormy with stellate units, wide dark zone. real-like. ~72
- 031 sup S-B: natural trees and bed, grey zone, ring. real. ~85
- 032 sup S-B: as 031. real. ~85
- 033 sup S-D: same tree as 028, beaded. sim. ~8
- 034 sup S-A: natural, black zone, radial capillaries. real. ~93
- 035 deep D-D: even closed cells, weave, zone without border. sim. ~15
- 036 deep D-A: grainy, vortices. real. ~88
- 037 sup S-C: same tree as 028, tubes + foam. sim. ~2
- 038 deep D-C: many asterisk nodes, white line, speckle disc, ghost bands. sim. ~8
- 039 sup S-A: natural, larger black zone. real. ~93
- 040 deep D-D: dark weave, sparse star clusters, no zone border. sim. ~10
- 041 deep D-D: fine even polygon mesh, weave, small soft zone. sim. ~8
- 042 deep D-E: even foam, sharp circular zone with speckle. sim. ~2
- 043 deep D-A: grainy, vortices, black irregular zone. real. ~88
- 044 sup S-C: same tree as 028, foam only in patches. sim. ~3
- 045 deep D-D: sparse thin lines with bright blobs, weave. sim. ~12
- 046 sup S-D: same tree as 028, faint capillary scraps. sim. ~8
- 047 sup S-D: radial tree, beaded, twig scraps, grey ill-defined centre. sim. ~10
- 048 sup S-D: same tree as 047, cleaner. sim. ~8
- 049 deep D-A: grainy, vortices, big round dark zone. real. ~88
- 050 deep D-D: dim wiggly closed cells, weave. sim. ~12
- 051 deep D-D: dim net, brighter scraps, weave. sim. ~12
- 052 sup S-A: natural, two white motion lines. real. ~95
- 053 deep D-C: dense glow net, speckle disc, line at mid height, ghost band. sim. ~12
- 054 deep D-B: dim wormy, large dark zone. real-like. ~70
- 055 sup S-B: natural tree, thick vessel top right, grey zone with double ring. real. ~88
- 056 sup S-D: same tree as 047/048, beaded, no capillaries, small soft central blob. sim. ~7

Open doubts to test:
- H1: the beads on the tubes of S-D are a resampling or line-gain artifact with a fixed period, not flow texture.
  A real second instrument could also show banded vessels and streaky noise, so S-D must be checked closely.
- H2: D-B (dim wormy) is a real export of the second instrument and not a filtered noise field.
- H3: the speckle disc and the thin line of D-C are drawn, not acquired (disc exactly round, line exactly one row).
- H4: repeated trees across tiles (same eye rendered several ways).

## Entry 3: first impressions, tiles 057-064
- 057 deep D-C: dense glow loops, round speckle disc in the zone, grey line near mid height, ghost bands lower middle
  (an inverted Y; it looks like the ghost layout of 023 and 027: same eye?). sim. ~10
- 058 sup S-A: natural trees, black irregular zone, radial capillaries, thick vessel bottom right, faint lines at the
  bottom edge. real. ~93
- 059 deep D-A: grainy dotted capillaries, vortices, small dark zone with gradual edge, dark blob at the top edge. real. ~88
- 060 deep D-E: even polygon foam, zone a sharp circle with speckle; ghost bands and line as in 057 (same eye?). sim. ~2
- 061 deep D-A: grainy, vortices, wide oval black zone. real. ~88
- 062 sup S-C variant: same tree as 028/037/044; smooth tubes; faint wiggly capillary net in patches; faint line
  through the centre; no ring. sim. ~4
- 063 deep D-B: dim wormy, large dark zone with soft edge. real-like. ~70
- 064 sup S-B: natural trees, thick tortuous vessel upper right, crisp grey zone with ring, smeared capillary bed. real. ~85

Reading of the two "export" looks so far: S-A/D-A = a grainy instrument (coarse pixels, hard contrast, white motion
lines); S-B/D-B = a second, smoother look with a grey noise floor and dark halos beside bright vessels (sharpening),
which would explain the grey avascular zone of S-B. S-D and D-D look like attempts at the second look (weave noise,
beads from a sharp resampling kernel); S-C, D-C, D-E do not resemble either export closely.

## Entry 4: second pass over tiles 001-022 (notes per batch)
- 001 sup S-D: same tree as 028/033/046; beaded tubes, grey streaky ground, twig scraps. sim. ~8
- 002 deep D-A: grainy dotted bed with vortices; a wide BLACK curved band across the top = shadow of a large
  superficial vessel; white full-width line at about row 213. Tile 025 (superficial) has a thick arcade vessel on
  the same curve and a white line at the same row: 002 and 025 look like the two slabs of one acquisition.
  Shadow that matches a superficial vessel + shared motion line = very strong for a real export. ~95
- 003 sup: radial tree like 047/048/056 in another rendering: smooth white tubes on black with salt noise, dim
  capillary scraps, thin partial line near row 315, centre dark and ill-defined, bright dots at junctions. sim. ~5
- 004 deep D-B: dim wormy, large polygonal dark zone, one bright dot, stellate units left and right. real-like. ~70
- 005 deep D-D: fine even polygon mesh over the whole field, weave in the noise, zone a small soft round blob,
  faint line near the bottom. sim. ~8
- 006 deep D-A: grainy dotted bed, strong stellate vortices with bright stems, black zone with gradual edge. real. ~90
- 007 sup S-B: natural trees, thick vessel crossing bottom left, small zone with capillaries reaching into it. real. ~85
- 008 deep D-A: grainy, vortices; white dashed full-width lines near rows 303 and 497, the rows of the two motion
  lines of tile 052 (superficial): second pair of slabs from one acquisition. real. ~95
- 009 deep D-B: dim wormy, large round dark zone; a DARK curved band along the bottom (lower left to right edge).
  Tile 012 (superficial S-B) has a thick vessel on that very curve: shadow of a superficial vessel in the deep slab,
  so 009/012 look like one eye, two slabs. This supports H2 (D-B is a real export of the second instrument). ~85
- 010 deep D-B: dim wormy with leaf-like vortex units, large polygonal dark zone, darker band upper right
  (could be the shadow of the thick vessel of 055). real-like. ~80
- 011 sup S-B: natural trees with taper, crisp grey zone, concentric capillaries around it, dark halos beside
  vessels. real. ~88
- 012 sup S-B: natural trees, thick vessel along the bottom, small zone with a double ring. real. ~90
- 013 deep D-B: dim wormy, very large dark zone with ragged edge, more noise than its family. real-like. ~70
- 014 sup S-D: a third tree (radial, trunks from the top middle); lightly beaded smooth tubes, fine grey speckle
  ground, capillary scraps, zone only a soft darkening. sim. ~8
- 015 sup S-A: natural; saturated blob cut by the top edge at right (wall of a big vessel), thick vessel in the
  bottom left corner, small black zone with radial capillaries. Tile 059 (deep) has a dark blob at the same place
  on its top edge: again one eye, two slabs. real. ~95
- 016 deep D-D: dim net with asterisk (spider) nodes, weave, zone a soft darkening without border. sim. ~10
- 017 sup S-B: natural trees, large star-shaped grey zone with crisp border, smeared capillary bed, dark halos. real. ~88
- 018 sup S-A: natural trees, wide vessels at the edges, black zone with irregular border, radial bed. real. ~93
- 019 sup S-C: radial tree of 047/048/056/003; smooth tubes, even polygon foam in patches, centre dark without
  border, thin line near row 315. sim. ~4
- 020 sup S-A: natural trees, small black zone, radial bed, thick vessel lower left. real. ~93
- 021 sup: tree of the 028 group in yet another rendering: smooth white tubes on black, salt noise, a tangle of
  thin twigs that cross each other and the trunks at random, faint line near row 258, centre dark without ring. sim. ~4
- 022 sup: radial tree of the 047 group: smooth tubes, dim fine polygon mesh, salt noise, thin full-width line near
  row 315, centre dark without border. sim. ~4

All 64 tiles have now been viewed with notes (001-022 twice).

## Entry 5: experiments planned (pixel content only)
- E1 format: size, grey levels, sign of 2x enlargement (native grid) per tile.
- E2 horizontal lines: thickness, extent and brightness profile of the lines (H3).
- E3 beads on tubes: period along the tube and relation to the pixel grid (H1).
- E4 noise: radial and directional power spectrum of each tile; does the "weave" of S-D/D-D exist in S-B/D-B? (H1, H2)
- E5 repeated trees: correlation of smoothed large-vessel maps between tiles (H4).
- E6 avascular zone: shape of the dark zone and of the speckle disc (H3).

## Entry 6: E1 format (script e1_format.py)
- All tiles are 608 x 608, 8 bit, one channel. Almost no energy above a quarter of the sampling frequency in any
  tile: all have been enlarged or smoothed to this size, so sharpness at the pixel level says nothing.
- Share of pure black pixels splits the tiles into the looks I had by eye:
  below 1 %: grainy look (S-A, D-A) and S-C, D-C, D-E;  4 to 9 %: S-D, D-D;  8 to 17 %: smooth look (S-B, D-B).
- Deep tiles of the smooth look use only about 190 to 220 grey levels and stop below white (dim export); D-D copies that.
- Reading: the simulated tiles come in two styles, one after each instrument. S-C, D-C, D-E are after the grainy
  instrument, S-D and D-D after the smooth one.

## Entry 7: E5 repeated eyes (scripts e5_repeats.py, e5b_pairs.py, e5c_peaks.py). H4 confirmed.
- Superficial, tubes families: three trees only.
  T1: 001, 028, 033, 046 (S-D) and 021, 037, 044, 062 (S-C); the two sets agree after a shift of (35, -16) px, r about 0.8.
  T2: 047, 048, 056 (S-D) and 003, 019, 022 (S-C look); shift (21, -6).
  T3: 014 (S-D) and 026 (S-C); shift (-28, 33).
- Deep, net families: the same capillary net twice, once per style, with the same three shifts:
  T1: 016/027, 045/023, 035/057, 041/060.  T2: 050/029, 040/038, 051/053.  T3: 005/042.  (r 0.6 to 0.7 at capillary scale)
  The grey ghost bands of 060, 057, 027 follow tree T1; those of 029 and 038 follow T2.
- At zero shift the D-D tiles correlate weakly with each other (0.12 to 0.16) whatever the eye: they share one fixed
  noise pattern (the weave).
- Grainy look: every deep tile has a superficial partner at zero shift (006/018, 008/052, 059/015, 061/020, 043/034,
  036/058, 049/039; 002/025 by shadow and a common white line). No eye occurs twice within a slab.
- Smooth look: no partner found by correlation between D-B and S-B.
- Consequence for the panel: a rater who compares tiles can sort the tubes and net families into three eyes and call
  them simulated without looking at realism. I do NOT use this for the scores (the task says to judge each image on
  its own); it is reported as a leak of the design. Tally by my own reading, not used for scoring: 32 tiles I take
  for exports, 32 for simulations.

## Entry 8: E2 horizontal lines (e2_lines.py). H3 only partly holds.
- Exports of the grainy look: bright rows two pixels thick with half-bright flanks, saturated, dashed, at the same
  rows in the superficial and the deep slab of an eye (002/025 rows 211-213; 008/052 rows 301-304 and 498-502).
- Tubes and glow-net tiles: one line each, also two pixels with flanks, so the thickness is copied well. What differs:
  it is grey and faint (+50 to +75 grey levels against +110 to +120), there is exactly one per image, and it runs
  through the middle of the avascular zone (row 253/254 in every T1 tile, row 314/315 in every T2 tile).
  By itself a line is weak evidence either way; a faint grey line through the fovea in an otherwise clean smooth
  picture looks placed.
- Column outliers in 021/037/044/062 (columns 349-351) are a vessel that runs exactly vertical for a long stretch.

## Entry 9: E3 beads and E6 avascular zone, by enlarged crops (zoom.py)
- H1 answered: the beads of S-D are NOT row bands. Each tube carries its own saturated lumps every 15 to 25 px, at
  other places in another rendering of the same tree (001 against 028). Exports of the smooth look (011, 055) have
  evenly bright vessels with fine grain and a capillary-free strip beside the wide ones. Beads = simulated.
- Capillaries at 6x: exports of the smooth look: thick blunt "worms" 6 to 8 px wide, broken, rounded ends, black
  between. D-D: lines 3 to 4 px wide, unbroken, closing into polygons, dim and even; 016 has star nodes with straight
  spokes. Exports of the grainy look: chains of grains on a grey haze, cells hardly resolved, mesh about 8 to 10 px.
  D-C/D-E: brush-like even lines closing into loops, clean black holes, glow (bloom) around bright loops, mesh 15 to
  40 px (D-C) or a regular 10 to 15 px foam (D-E).
- Avascular zone, superficial: exports end in a ring of terminal capillary arcades with an irregular outline (grainy:
  black inside; smooth: uniform dark grey with a crisp edge). Tubes families have no ring: the bed just fades towards
  a dark middle, and wide tubes pass within 60 px (0.3 mm) of the centre.
- Avascular zone, deep: exports have a ragged, gradual edge and a faint irregular haze. D-C/D-E have a border drawn by
  one closed capillary loop and, inside, a round disc of brighter speckle with a darker annulus around it (H3: the
  disc is too round and too distinct; real haze is faint and shapeless). D-D has no border at all.

## Entry 10: E4 noise (e4_noise.py, e4b_spectrum.py, zoom_gain.py)
- Correction of entry 7: the weak zero-shift correlation among D-D tiles exists only between tiles of the same eye
  (0.13 to 0.20), not across eyes. So there is no fixed pattern common to all; renderings of one eye share part of
  their fine structure or their noise field. Not visible in a single image.
- Exports never correlate with each other at zero shift (all |r| < 0.02): 32 independent acquisitions.
- Direction: exports of the smooth look are smoother along rows than along columns (power at 96 to 200 cycles per
  image: columns 3 to 5 times rows); their noise in dark areas is low-contrast and streaked horizontally.
  S-D and D-D are the same in both directions, and their noise is blobs with bright round dots. H2 supported:
  D-B is a scanned picture, D-D is not.
- Grain: exports of the grainy look have 4 to 5 times more power at 128 to 200 cycles than S-C/D-C/D-E: the
  simulated pictures of that style are too smooth.
- The smooth-look exports have a small spectral peak at 284 cycles (a resampling trace) that S-D/D-D lack. Forensic
  detail, not used for scores.

## Entry 11: third look at tiles 023-044 (they were noted from memory in entry 2; each note is checked here)
- 023 confirmed, with one correction: the net is denser than noted, a tangle of wiggly glowing wires with saturated
  stretches, no lobules. Speckle disc at the centre, grey line near row 255 across the zone, grey ghost bands
  (inverted Y, lower middle). sim.
- 024 confirmed: dim wormy, hooked and curly capillary pieces, swirl upper right, large ragged dark zone. real-like.
- 025 confirmed: thick arcade-size vessel across the top (about 22 px = 0.1 mm), two white full-width lines (rows
  78 and 212), natural tree, radial bed, small black zone, streaks in the bed. real.
  Note: a vessel that wide 1.3 mm from the fovea is unusual in a healthy eye, but the deep partner (002) shows its
  shadow, which a drawing would not get right by chance.
- 026 confirmed: uniform tubes, even polygon foam over the whole field (no capillary-free strips), zone a soft round
  blob with a dot lattice in it, a trunk passes 60 px above the centre. sim.
- 027 confirmed: spider nodes (stars of 6 to 8 straight spokes with a saturated hub) every 100 px or so; zone bounded
  by a near-circular capillary loop with a round speckle disc inside; grey line near row 255; grey ghost bands. sim.
- 028 confirmed: beaded tubes of even width, grey ground with horizontal streaks, capillaries only as short twigs,
  no ring, trunks close to the centre. sim.
- 029 confirmed: even field of glowing wiggly loops, edge to edge, no lobules, round speckle disc, bright thin line
  across the full width at row 315 through the zone, grey ghost band lower left. sim.
- 030 confirmed, and stronger than noted: leaf-like units with a stem and side ribs (drainage towards a venule)
  all around a wide dark zone with a ragged edge. This is how the deep plexus looks in a smoothed export. real.
- 031 confirmed: natural trees with taper and capillary-free strips, thick vessel upper right corner, uniform grey
  zone with a crisp scalloped edge and terminal loops, dense smeared bed. real.
- 032 confirmed: natural trees, long parallel arteriole/venule pairs, grey zone, fine radial bed; a bright band along
  the bottom edge (edge of the scan). real.
- 033 confirmed: beaded tubes (same tree as 028), grey streaky ground, twig scraps, no ring. sim.
- 034 confirmed: natural trees, black zone with irregular polygonal outline and terminal arcades, radial bed. real.
- 035 confirmed: dim net of wiggly closed cells, even from edge to edge, bright blobs on the lines, a weave in the
  noise, zone only a soft darkening without any border loop. sim.
- 036 confirmed: grainy dotted bed with stems and side ribs (vortex units), wide dark zone with a gradual edge. real.
- 037 confirmed: uniform tubes, twigs that end blind in the bed, even foam over the whole field, zone a soft oval
  blob crossed by a faint line. sim.
- 038 confirmed: asterisk nodes every 80 to 120 px, round speckle disc, bright thin line across the full width at
  row 315, grey ghost band at the left edge. sim.
- 039 confirmed: natural trees, long paired vessels on the left, round black zone with terminal arcades, radial bed,
  thick vessel in the bottom right corner. real.
- 040 confirmed: dark; capillaries only in scattered clusters with star nodes, most of the field speckle and weave,
  no zone border. A deep slab with so little flow signal away from the fovea, in clusters, has no real counterpart
  short of disease, and the clusters do not follow any dropout pattern. sim.
- 041 confirmed: even fine polygon mesh from edge to edge, weave, small soft central darkening. sim.
- 042 confirmed: perfectly even polygon foam (cells 10 to 15 px) of constant brightness, zone a small sharp
  near-circle filled with speckle, grey band top right. sim.
- 043 confirmed: grainy dotted bed, stems with side ribs, black zone with a gradual ragged edge. real.
- 044 confirmed: tubes of the T1 tree, foam only in patches, twigs ending blind, no ring. sim.
- 045 confirmed: sparse thin lines with bright blobs, weave, zone without a border. sim.
- 046 confirmed: beaded tubes of the T1 tree, twig scraps, grey streaky ground. sim.
- 047-064 keep the notes of entries 2 and 3, which were written directly after viewing them.

## Entry 12: scoring rule
- Each tile is scored on what it shows by itself. The repeated trees (entry 7) are not used.
- Export looks: grainy 90-95, smooth superficial 85-90, dim wormy deep 70-85 (higher where a shadow of a
  superficial vessel is seen: 009, 010, 030 for its leaf units).
- Simulated looks: foam 2-5, tubes 3-10, glow net 8-10, dim net 8-12.

## Entry 13: result
- Ratings written: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/ratings/rater_3.json (64 tiles).
- By my reading 16 superficial and 16 deep tiles are exports, 16 and 16 simulated. No tile is near 50: the two
  groups do not overlap in my eyes.
- Viewing: every tile was opened and viewed; 001-046 at least twice, 047-064 once with notes taken at once.
- Hypotheses: H1 (beads are an artifact of rows) rejected, they are lumps on each tube; H2 (dim wormy deep tiles are
  exports) supported by shadows of superficial vessels and by row-wise streaked noise; H3 (speckle disc and line are
  drawn) supported for the disc, only partly for the line, whose thickness is right and whose brightness, number and
  place are not; H4 (repeated eyes) confirmed and reported as a leak of the design, not used for scores.
- What I could not judge: sharpness at pixel level (all tiles enlarged to 608 px), and which instrument is which.
