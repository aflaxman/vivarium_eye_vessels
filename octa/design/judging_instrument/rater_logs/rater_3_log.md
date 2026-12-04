# Rater 3: running log (blind panel, OCTA tiles, 3 x 3 mm)

Kept because the user asked for a running log of experiments and hypotheses.
Rules I hold myself to: I open only the tiles directory (72 PNG files and manifest.json)
and enlargements that I cut from those tiles myself (private temporary folder, deleted at the end).
I do not look for a key, I do not read file metadata for hints, and I judge each tile on its own.

## Entry 1: what is in the directory
- 72 tiles, tile_001.png to tile_072.png, and manifest.json (slab and field per file; no other hint).
- Manifest: 35 superficial, 37 deep (counted below), all "3 x 3 mm".
- All 72 files have the same size on disk (370455 bytes), so the file size says nothing. Good blinding.

## Hypotheses before looking (priors from experience with instrument exports)
- H1 (instrument): a real export has grain that is correlated over a few pixels (speckle and interpolation),
  not white pixel noise; the avascular zone is dark grey with grain, not black.
- H2 (instrument): in a real angiogram thin capillaries are nearly as bright as wide vessels (the decorrelation
  signal saturates), wide vessels are mottled inside, and capillaries are beaded, not smooth lines.
- H3 (instrument): real exports have line artifacts (motion stripes, residual banding, slight shear) and
  uneven brightness over the field; a rendering tends to be too even.
- H4 (anatomy, superficial): arterioles and venules alternate and point at the fovea, arterioles have a
  capillary-free border, the capillary ring around the avascular zone is irregular, meshes get finer toward
  the ring; a rendering may show too regular a mesh, wrong junction angles, or vessels ending blind.
- H5 (anatomy, deep): a real deep slab is a dense, even mesh with lobular/vortex arrangement, small bright
  dots where vessels dive, and ghost shadows or projections of the superficial vessels; no long wide vessels.
- H6: two real instruments means two "looks" among the real ones; a third look that is internally very
  uniform would be the rendering. I must not lean on that alone: each tile is judged on its own.

## Entry 2: correction and basic facts
- Correction of entry 1: the manifest has 36 superficial and 36 deep tiles (not 35/37).
- All tiles are 608 x 608 px, 8-bit grey. 608 = 2 x 304, so a 304-px export would have been enlarged twofold.

## Entry 3: pass 1 (native size), tiles 001 to 014, first impressions
- 001 sup: smooth bright trunks, dim capillaries, big dark avascular zone, faint horizontal lines.
- 002 deep: thin clean white polygons on black, grain only in a disc in the middle of the avascular zone. Looks drawn.
- 003 deep: dim sparse mesh, bright dots at junctions, soft grey bands like projections of wide vessels, one horizontal line.
- 004 sup: tangle of bright lines with black holes, polygon ring around the zone, zone filled with even streaky grain. Looks drawn.
- 005 sup: SAME VESSEL LAYOUT AS 001, grainier, thinner trunks, broken capillaries.
- 006 deep: very dark, row noise, only fragments of capillaries at the rim of the field.
- 007 sup: dense honeycomb mesh, crisp, salt dots in the zone.
- 008 deep: grainy mesh with spider-like convergence points, soft zone border, coarse grain. Looks like an enlarged 304-px deep slab.
- 009 deep: row noise, sparse fragments, small bright "asterisks". Same look as 006.
- 010 sup: parallel trunks from the top, dotted capillaries, salt dots in the zone.
- 011 sup: SAME LAYOUT AS 001 and 005, third look (wispy bright capillaries, salt dots in the zone).
- 012 deep: dense grainy wormy mesh, shadow patch above the zone, coarse grain. Looks like an enlarged 304-px deep slab.
- 013 sup: SAME LAYOUT AS 001, 005, 011, fourth look (smooth, dense dim capillaries).
- 014 deep: dim curly fragments with fringes beside the lines (as after sharpening), radiating bundle lower right.

### New hypothesis H7 (panel design, not a property of a picture)
The same vessel layout appears in 001, 005, 011 and 013 with four different "looks". An eye can have been
exported only once per instrument, so at most one of the four can be a real export; more likely the panel
shows one drawn eye through several versions of an image model. I am told to judge each tile on its own, so
I will NOT lower a score because its layout repeats. I use the repeats only to learn what the image model
does (what changes between looks is the picture, what stays is the anatomy), and I will report the repeats.

## Entry 4: pass 1, tiles 023 to 056 (015 to 022 must be looked at again: I viewed them but
## they dropped out of my working memory before I had written anything down)
Looks that keep coming back (my own labels):
- Look R1 ("grainy 304"): white on black, grain in 2-px blocks as after a twofold enlargement, beaded
  capillaries, soft dark avascular zone with speckle, streaks along rows. Radial trunks that taper.
- Look R2 ("sharpened grey"): darker, thin sharp lines with dark fringes beside them, avascular zone a flat
  mid-grey pad that is LIGHTER than the black gaps between capillaries (what a strong high-pass filter does),
  concentric capillaries round a small zone.
- Look F ("foam"): closed round cells of even size and even line width, trunks as smooth tubes with
  cross-banding. Look T ("tangle"): bright crisp strands that cross each other like wool, salt dots.
- Look H ("honeycomb deep"): thin clean polygons, bright starbursts at some nodes, big polygonal zone.
- Look N ("noise disc"): honeycomb, grain only in a disc in the middle of the avascular zone.
- Look E ("empty deep"): row noise, capillary fragments only near the rim.

Per tile (sup = superficial):
- 023 sup: look T. Wool of crossing strands, polygon ring, salt dots. Drawn.
- 024 deep: dim broken polygons, zone is a flat lighter pad of even noise. Drawn (imitates R2).
- 025 sup: look F, layout "L2" (big looping trunks, one trunk from bottom centre, one diagonal from top right). Drawn.
- 026 sup: look T, layout L2, scalloped zone border. Drawn.
- 027 deep: look R1. Spoke-like capillary groups, soft zone, uneven brightness. Real.
- 028 sup: look R2. Tapering radial trunks, elliptical zone, combed capillaries, arc in the lower left corner. Real.
- 029 sup: layout L2, trunks only with bead bands, few dim fragments. Drawn.
- 030 sup: look R2. Wide vessel along the top, small zone with ring. Real.
- 031 deep: look R1. Real.
- 032 sup: look R1. Real.
- 033 deep: look R2. Curly loops, dark annulus round the zone, and along the bottom a grey curved line
  that has the shape of the wide vessel at the bottom of 034: the two are one eye, deep and superficial. Real.
- 034 sup: look R2. Small round zone, concentric rings. Real.
- 035 sup: layout L2, bright grainy trunks, wispy hair-like capillaries. Drawn, picture model better than F.
- 036 deep: look H. Drawn.
- 037 sup: look R2. Real.
- 038 deep: look H without stars, one row artifact. Drawn.
- 039 sup: look R1. Small round zone with rings, short dashes at the right. Real.
- 040 sup: look F, layout L2. Drawn.
- 041 sup: layout L2, trunks only, row noise. Drawn.
- 042 deep: crackle polygons, grey ghost bands that follow layout L2, row artifacts. Drawn.
- 043 deep: look H with stars and ghost bands. Drawn.
- 044 sup: layout L2, like 035 with more contrast and a row artifact. Drawn.
- 045 deep: crumpled broken polygons, ghost bands of L2. Drawn.
- 046 deep: look R1. Real.
- 047 sup: look R1, motion streaks left. Real.
- 048 deep: sparse dim polygons, stars, ghost bands, salt. Drawn.
- 049 deep: look N. Drawn.
- 050 deep: look E. Drawn (or an unusable real scan; I think drawn: the row noise is too regular).
- 051 deep: look E with stars. Drawn.
- 052 sup: look R1. Real.
- 053 deep: look R1, dark blot upper right (shadow of a floater), one wide vessel. Real.
- 054 deep: dim broken mesh, ghost bands of L2, flat noise pad in the zone. Drawn.
- 055, 056 deep: look N with stars. Drawn.

### Hypotheses after 34 tiles
- H6 confirmed so far: two real looks (R1, R2), each with superficial and deep slabs; several drawn looks.
- H8: the drawn tiles come from very few eyes (layouts L1 = 001/005/011/013 and L2 = 025/026/029/035/040/
  041/044, deep ghosts of L2 in 042/045/054) shown through many versions of the picture model. So this panel
  mostly ranks picture models; the instrument score is where my ratings should discriminate among drawn tiles.
- H9: the deep ghost bands are a modelled projection artifact: real deep slabs show them too (033 from 034).
- To check with enlargements: is the grain of the best drawn looks (035, 044, 042, 045, 054, 024) like R1/R2?

## Entry 5: pass 1, tiles 057 to 062
- 057 sup: bright foam of closed cells, radial trunks (layout "L3": trunk at lower left going up, vessels
  radiating from all sides; I think 023 has it too), double-line ring round the zone, salt. Drawn.
- 058 sup: layout L3, tangle look, salt in the zone, polygon ring. Drawn.
- 059 deep: crumpled polygons of even thin lines, noise disc in the centre (look N), faint ghosts. Drawn.
- 060 deep: look R2 deep: dim curly fragments with dark fringes, big soft dark zone. Real.
- 061 sup: layout L2, bright foam with thick lines, zone with clean polygon outline and salt. Drawn.
- 062 sup: look R2. Thin tapering trunks, grey zone with ring, a bright line at the very bottom edge. Real.

## Entry 6: pass 1, tiles 063 to 067
- 063 sup: look R1. Natural branching, dark blot upper right at the same place as the blot in deep tile 053:
  one eye, two slabs, one floater shadow. Real.
- 064 deep: look R2 deep, dim curly fragments, big soft dark zone, faint straight ghost line lower left. Real.
- 065 sup: layout L3, look F (foam, banded grey trunks, double ring, streaky zone). Drawn.
- 066 sup: layout L2, trunks only with bead bands, row noise. Drawn.
- 067 sup: look R2. Wide vessel upper right, arcade vessel along the bottom, large grey zone with ring. Real.

## Entry 7: pass 1, tiles 068 to 072
- 068 sup: layout L2, soft grey wool of strands, banded trunks, streaky zone with scalloped border. Drawn.
- 069 deep: crumpled polygons, big dark zone with ghost net and central noise disc (look N). Drawn.
- 070 sup: layout L3, trunks only with bead bands, capillaries nearly absent, huge empty centre, row noise. Drawn.
- 071 deep: thin dim mesh whose brightness varies along the lines, soft "spiders" at nodes, zone a dim pad with
  salt, one faint ghost band. Drawn, but the best drawn deep look so far.
- 072 sup: layout L2, smooth bright trunks, dense dim mesh of small round cells, soft dark zone. Drawn.

Next: look again at 015 to 022, then enlargements.

## Entry 8: second look at tiles 015 to 018
- 015 sup: layout L3, trunks with sparse dim fragments, row noise, large empty centre (sister of 070). Drawn.
- 016 deep: bright wiry crackle polygons over grey ghost bands, zone a flat noise pad with a bright row. Drawn.
- 017 deep: look R2 deep: dim curly fragments with dark fringes, spoke groups, big soft dark zone. Real.
- 018 sup: layout L3, look F (foam of closed cells, banded trunks, streaky zone, polygon ring). Drawn.

## Entry 9: second look at tiles 019 to 022, and tentative scores for the 36 tiles I still have in view
- 019 deep: dim polygons with stars, ghost bands, zone a lighter pad of salt, a bright row across the full width. Drawn.
- 020 deep: look R2 deep (dim curly worms with dark fringes, big soft dark zone). Real.
- 021 deep: look E with stars (row noise everywhere, no zone to be seen). Drawn.
- 022 deep: look E (row noise, sparse crackle fragments and bright dots). Drawn.

Tentative scores (p_real / anatomy / instrument), to be revised after the enlargements:
| tile | slab | look | p | anat | instr | note |
|---|---|---|---|---|---|---|
| 015 | sup | L3 trunks only | 5 | 3 | 4 | capillaries nearly absent, empty centre without border |
| 016 | deep | crackle on ghosts | 6 | 3 | 4 | wiry closed polygons, cells 3 to 4 times too large |
| 017 | deep | R2 | 88 | 8 | 8 | |
| 018 | sup | L3 foam | 2 | 4 | 2 | closed cells, even thick lines, banded trunks |
| 019 | deep | dim stars | 4 | 3 | 3 | |
| 020 | deep | R2 | 88 | 8 | 8 | |
| 021 | deep | E + stars | 3 | 2 | 3 | |
| 022 | deep | E | 4 | 2 | 3 | |
| 045 | deep | crackle on L2 ghosts | 4 | 3 | 4 | |
| 046 | deep | R1 | 93 | 9 | 9 | |
| 047 | sup | R1 | 95 | 9 | 9 | motion streaks |
| 048 | deep | sparse stars | 5 | 3 | 3 | |
| 049 | deep | N | 2 | 3 | 2 | zone 1.5 mm wide, noise disc |
| 050 | deep | E | 5 | 2 | 3 | |
| 051 | deep | E + stars | 3 | 2 | 3 | |
| 052 | sup | R1 | 95 | 9 | 9 | |
| 053 | deep | R1 | 94 | 9 | 9 | floater shadow shared with 063 |
| 054 | deep | dim broken on L2 ghosts | 8 | 3 | 4 | |
| 055 | deep | N + stars | 1 | 2 | 2 | |
| 056 | deep | N + stars | 1 | 2 | 2 | |
| 057 | sup | L3 bright foam | 3 | 4 | 3 | double outline round the zone |
| 058 | sup | L3 tangle | 5 | 4 | 4 | |
| 059 | deep | N crumpled | 2 | 3 | 2 | |
| 060 | deep | R2 | 88 | 8 | 8 | |
| 061 | sup | L2 bright foam | 3 | 4 | 3 | |
| 062 | sup | R2 | 92 | 9 | 9 | |
| 063 | sup | R1 | 95 | 9 | 9 | |
| 064 | deep | R2 | 88 | 8 | 8 | |
| 065 | sup | L3 foam | 2 | 4 | 2 | |
| 066 | sup | L2 trunks only | 4 | 3 | 3 | looping trunks, bead bands |
| 067 | sup | R2 | 90 | 9 | 8 | |
| 068 | sup | L2 wool | 2 | 3 | 2 | |
| 069 | deep | N crumpled | 2 | 3 | 2 | |
| 070 | sup | L3 trunks only | 4 | 3 | 3 | |
| 071 | deep | thin dim mesh | 8 | 4 | 4 | best drawn deep look |
| 072 | sup | L2 smooth trunks, dim foam | 5 | 4 | 4 | |

### Open question H10
Three layouts (L1, L2, L3) carry all superficial tiles that I took for drawn. If the drawn tiles were made from the
labels of real eyes, one tile of a layout could be the real export itself. I must look at 001/005/011/013 again and
ask of each, on its own: does it have the look of an instrument (R1 or R2)?

Next experiment: sheets of four tiles at native size for 001 to 014 and 023 to 044 (second look), then enlargements.

## Entry 10: second look at 001 to 012 (sheets of four at native size, cut by me from the tiles)
- Correction: what I called layout L1 (001/005/011/013) and layout L3 (015/018/057/058/065/070) is ONE layout
  (thick trunk coming up at the lower left, an inverted U at the top centre, trunks radiating to the centre).
  I call it LA from here on; the other one (big looping trunks, a trunk from the bottom centre, a diagonal from
  the top right) stays L2. So the superficial tiles that look drawn show two eyes only.
- 001 sup LA: smooth clean trunks, capillaries far too dim against them, no ring, zone about 1.2 mm without a
  border, about 20 trunks point at the centre and end blind; two thin clean row lines. 8 / 4 / 4.
- 002 deep: thin clean even polygons, zone 1.1 mm with a polygonal outline, grain only in a central disc. 1 / 2 / 2.
- 003 deep: dim crumpled mesh, bright dots at junctions, ghost bands of layout L2, two faint row lines. 6 / 3 / 4.
- 004 sup LA: every vessel equally bright, wool with black holes, clean polygon ring, streaky zone. 2 / 3 / 2.
- 005 sup LA: even row-noise weave, trunks with regular bead bands, capillaries nearly gone. 5 / 3 / 4.
- 006 deep: look E (row noise, fragments only at the rim, centre half empty). 4 / 2 / 3.
- 007 sup L2: bright foam of closed cells, thick looping trunks, small round zone with salt. 3 / 4 / 3.
- 008 deep: R1 (spiders, beads, blocky grain, soft zone). Real. 94 / 9 / 9.
- 009 deep: look E with asterisks. 3 / 2 / 3.
- 010 sup: NOT layout LA or L2. Parallel trunks from top and bottom, beaded capillaries in comb-like rows, round
  zone with sparse salt, grain close to R1. Two arch-shaped (inverted U) thick trunks at the bottom bother me.
  Undecided: needs an enlargement beside 047 and 052 (experiment Z1).
- 011 sup LA: long hair-like strands that cross each other, smooth trunks, clean background. 6 / 4 / 4.
- 012 deep: R1 (dense beaded mesh, shadow patch upper right of the zone). Real. 94 / 9 / 9.

## Entry 11: second look at 013, 014 and 023 to 044 (native size), tentative scores p / anatomy / instrument
- 013 sup LA: smooth trunks, dense but dim capillary bed, soft irregular zone, no ring. Best LA look so far. 10 / 4 / 5.
- 014 deep: R2 deep (curly fragments with dark fringes, radiating bundle lower right, big soft zone). Real. 88 / 8 / 8.
- 023 sup LA: crisp wool, all vessels equally bright, scalloped polygon ring, dense salt in the zone. 3 / 3 / 3.
- 024 deep: dim broken crumpled polygons, zone a lighter flat pad of even noise with a polygonal outline. 6 / 3 / 4.
- 025 sup L2: foam, grey banded trunks, clean double outline, zone filled with regular dashes. 2 / 3 / 2.
- 026 sup L2: crisp bright tangle, scalloped zone with salt. 3 / 3 / 3.
- 027 deep: R1. Real. 94 / 9 / 9.
- 028 sup: R2 (tapering trunks, Y confluences, elliptical zone, arc in the lower left corner). Real. 92 / 9 / 9.
- 029 sup L2: trunks only, strings of pearls along them, row noise. 3 / 3 / 3.
- 030 sup: R2 (wide vessel along the top, small zone with ring). Real. 92 / 9 / 9.
- 031 deep: R1 (spiders, soft zone, thin dark motion lines). Real. 94 / 9 / 9.
- 032 sup: R1 (natural trunks, beads, streak dashes at the right). Real. 95 / 9 / 9.
- 033 deep: R2, with the ghost of the wide bottom vessel of 034. Real. 90 / 8 / 9.
- 034 sup: R2 (small round zone, concentric rings, wide vessel along the bottom). Real. 93 / 9 / 9.
- 035 sup L2: grainy bright trunks, hair-like capillaries that cross, soft zone. 8 / 3 / 5.
- 036 deep: look H (honeycomb, crisp asterisks, zone a noise pad). 1 / 2 / 2.
- 037 sup: R2. Real. 92 / 9 / 9.
- 038 deep: thin crumpled polygons on a grey ground with ghosts, big polygonal zone, one row line. 4 / 3 / 4.
- 039 sup: R1 (small round zone, concentric beaded rings, ladders of parallel capillaries). Real. 94 / 9 / 9.
  Note: the ladder of parallel capillaries beside the zone also occurs in 010, so it is a real feature.
- 040 sup L2: foam. 2 / 3 / 2.
- 041 sup L2: trunks with bead bands, dim fragments, row noise. 4 / 3 / 3.
- 042 deep: crackle polygons, ghost bands of L2, row lines, flat grey zone pad. 5 / 3 / 4.
- 043 deep: look H (honeycomb, stars, round zone pad with clean outline). 2 / 2 / 2.
- 044 sup L2: like 035 with more contrast, blotchy gaps in the capillary bed, one row band. 7 / 3 / 5.

Count so far of what I take for real: R1 sup 032, 039, 047, 052, 063 (+ 010 undecided); R1 deep 008, 012, 027, 031,
046, 053; R2 sup 028, 030, 034, 037, 062, 067; R2 deep 014, 017, 020, 033, 060, 064.

## Entry 12: plan of the enlargements (3x, nearest neighbour, so the pixel grain is kept)
- Z1: 010 against R1 superficial (047, 052): grain, trunk texture, the arches at the bottom of 010.
- Z2: best drawn superficial (013, 035, 044, 011) against R1 and R2 superficial: what is missing in the picture.
- Z3: drawn deep imitations (003, 024, 042, 054, 071, 016) against R1 deep (046) and R2 deep (060).
- Z4: are the R2 tiles really exports? Fringes, the grey zone, the edge of the field.

## Entry 13: experiment Z1 (010 against 047 and 052, 3x)
- Result: at 3x the grain, the blur and the beaded capillaries of 010 cannot be told from those of 047 and 052:
  soft blobs of 2 to 4 px (an enlarged 304-px export), zone dark with soft speckle, trunks that taper, a dense
  mesh everywhere between the trunks. The "arches" are vessels that curve and give off branches at the top of the
  curve; nothing ends blind. H10 does not apply to 010: its layout occurs once.
- Verdict 010: real, look R1. 90 / 9 / 9.

## Entry 14: experiment Z2 (best drawn superficial looks 013, 035, 044, 011 against R2 superficial 062, 034, 3x)
What the enlargement shows in the drawn tiles:
- Capillaries are thin smooth pen strokes (2 to 3 px) of constant width and brightness, continuous over long
  runs. In 011, 035, 044 they are long strands that cross over each other instead of joining; in 013 they close
  into rounded cells. They are several times dimmer than the trunks.
- Trunks are smooth tubes; they lie over the capillary bed like a second layer, with few side branches into it.
  Several trunks run side by side, and trunks cross each other in an X.
- The zone is clean black with a few single-pixel white dots (salt) or nothing; in 011 and 044 its border is one
  continuous wiggly line. The row artifact of 044 is a 1-px line of constant brightness drawn across the zone.
What the real R2 tiles show at the same enlargement:
- Capillaries are short thick worms (4 to 6 px) whose width and brightness change along the way, nearly as bright
  as the trunks, with clipped black gaps between and dark fringes beside them; the zone is a dark grey pad with soft
  texture, lighter than the gaps. No single-pixel noise anywhere: everything is smooth over 4 to 6 px, as an
  export that was enlarged from fewer samples and then contrast-enhanced. The ring round the zone is a chain of
  blobs with a second partial ring; trunks taper and feed the bed through ever smaller branches.
- Verdicts unchanged: R2 real; 013 10/4/5, 035 8/3/4, 044 6/3/4, 011 6/3/4.

Updated hypothesis H1/H2 (both confirmed): the two strongest picture tells are (a) no correlated grain and no
"enlargement softness" in the drawn tiles, single-pixel salt instead, and (b) capillaries drawn as thin even lines.

## Entry 15: experiment Z3 (deep slabs at 3x: real 046 and 060 against drawn 071, 054, 042, 024, 003, 016, 038, 036, 055, 050, 048)
Real deep slabs:
- 046 (R1): the mesh is made of beads: every capillary is a chain of blobs 3 to 5 px wide whose brightness jumps
  from blob to blob, the gaps between capillaries are filled with grey grain of the same blob size, the mesh is
  dense (gaps 8 to 15 px, about 40 to 75 um), lines often run in parallel groups toward a centre. The zone is
  dark grey, soft, with the same grain, and the mesh fades into it without an outline.
- 060 (R2): short curved worm segments 4 to 5 px wide, in parallel groups and fans, black clipped gaps, the zone
  a grey textured pad. No closed polygons.
Drawn deep slabs:
- All of them draw the deep plexus as a net of CLOSED polygons (a crackle or soap-foam pattern) with a smooth
  line of constant width (3 to 4 px) and nearly constant brightness, cells 25 to 60 px wide (120 to 300 um),
  two to four times too wide. Lines meet in clean Y junctions with a bright dot. Real deep slabs do not show
  closed cells at this resolution, they show beaded parallel runs and vortex-like fans.
- 042, 038, 036, 016: under the net lies a second, blurred grey net (a ghost of the superficial capillaries) and
  wide grey bands (ghosts of the trunks), plus fine horizontal hatching. In a real deep slab a projection is as
  sharp as the vessel that casts it and the wide vessels show as shadows or bright copies, not as a soft blur.
- 036, 048, 043, 019, 021, 051, 055, 056: "stars": 6 to 8 straight spokes from one bright point. Real diving
  venules give a soft bright blob with curved converging capillaries (the "spiders" of 008 and 031).
- 071, 003, 024, 054: dimmer and softer, brightness varies along the line (better), but still closed polygons of
  even width and a zone that is a flat pad with single-pixel salt.
- 050 (look E): fragments are smooth sausages on a field of blurred grain; no mesh.
- 055: the zone holds a blurred dark-grey ghost net and a ghost trunk, and a disc of regular dashes in the middle.
- Verdicts unchanged. Best drawn deep: 071 (8), 054 (7), 024 (6), 003 (6).

## Entry 16: plan
- Third look at 045 to 064 on sheets (I saw them only once at native size).
- Check C1 (measurement, as a control of my eyes, not as a basis of a score): for every tile the share of the
  image power at fine scales (above a quarter of a cycle per pixel), the share of pure black pixels, and the
  strength of row noise. If my grouping by eye is right, R1 and R2 tiles should sit apart from the drawn ones,
  or at least no tile should sit in the wrong camp without my having seen why.

## Entry 17: third look at 045 to 064 (native sheets)
- No verdict changed. Added observations:
  - 047 and 010 share a sub-look of R1 (thick saturated trunks that come in parallel from top and bottom, ladders
    of beaded capillaries). Parallel trunks from above and below are what a 3 mm field at the fovea shows (branches
    of the upper and lower arcades), and each of these layouts occurs once. Real.
  - 053 (deep) and 063 (superficial) are one eye: the same dark blot at the upper right and, in 053, a bright
    projection of the vertical trunk that 063 has at the lower left. A pair like that is strong evidence of an
    instrument: shadow and projection sit at the same pixels in both slabs.
  - 049, 055, 056, 059, 069, 002 (look N): the zone is 1.1 to 1.5 mm wide with a clean polygonal outline, holds a
    blurred dark ghost of a net, and has grain only in a central disc. Nothing an instrument does looks like this.
  - 054, 045, 042: ghost bands follow layout L2 (trunk from the bottom centre, diagonal from the top right).

## Entry 18: check C1 (measurement as a control of my eyes)
Measured per tile: share of image power above 0.25 cycles per pixel ("fine"), ratio of row-to-row over
column-to-column change of the mean ("rowN", above 1 = streaks along rows), share of pure black pixels, mean grey.
Grouping was fixed by eye before the measurement.

| group (by eye) | tiles | fine % | rowN | black % | mean grey |
|---|---|---|---|---|---|
| R1 superficial | 010 032 039 047 052 063 | 1.1 to 1.6 | 1.2 to 1.7 | 0.5 to 0.7 | 68 to 78 |
| R1 deep | 008 012 027 031 046 053 | 2.3 to 3.0 | 1.2 to 1.5 | 0.0 | 77 to 85 |
| R2 superficial | 028 030 034 037 062 067 | 0.6 to 0.8 | 0.3 to 0.5 | 11 to 14 | 52 to 58 |
| R2 deep | 014 017 020 033 060 064 | 0.9 to 1.0 | 0.4 to 0.5 | 11 to 17 | 27 to 31 |
| drawn sup, "smooth" | 001 011 013 035 044 072 | 0.3 to 0.4 | 1.1 to 1.4 | 0.5 to 1.0 | 48 to 59 |
| drawn sup, "trunks only" | 005 015 029 041 066 070 | 0.3 to 0.4 | 1.9 to 2.5 | 5.6 to 8.3 | 36 to 42 |
| drawn sup, "foam" | 004 018 025 040 065 068 | 0.4 to 0.5 | 0.4 to 0.5 | 3.0 to 5.3 | 94 to 101 |
| drawn sup, "crisp tangle" | 007 023 026 057 058 061 | 0.9 to 1.1 | 1.3 to 1.6 | 0.4 to 0.7 | 102 to 108 |
| drawn deep, "row noise" | 006 009 021 022 050 051 | 0.6 to 1.0 | 2.8 to 3.5 | 2.1 to 3.4 | 24 to 25 |
| drawn deep, "noise disc" | 002 049 055 056 059 069 | 0.5 to 0.6 | 0.5 | 6.9 to 9.1 | 38 to 43 |
| drawn deep, "crackle on ghosts" | 016 036 038 042 043 045 | 1.3 to 1.8 | 1.8 to 2.4 | 0.0 | 58 to 63 |
| drawn deep, "dim" | 003 019 024 048 054 071 | 0.5 to 0.8 | 1.2 to 2.0 | 1.2 to 1.5 | 22 to 29 |

Result of C1:
- My grouping by eye holds: the two looks I took for instruments are two tight clusters (R1: no clipped black,
  grain with streaks along rows, mean near 75; R2: 11 to 17 % of the pixels clipped to black, smoother from row to
  row than from column to column, as after contrast enhancement of a scan with fewer lines than columns).
  No tile that I took for drawn falls into either cluster, and none that I took for real falls outside.
- The drawn tiles fall into eight families of six tiles each (three variants times two eyes). So the panel is
  24 real tiles (two instruments, two slabs, six eyes each) and 48 drawn tiles. I did not assume a share;
  this is what the tiles show. NO SCORE WAS CHANGED BY THE MEASUREMENT.
- What the numbers add about the picture models: "crisp tangle" has the fine-scale power of R1 superficial and
  "crackle on ghosts" comes near R1 deep, yet both look wrong, so the amount of grain is not the problem, its
  form is (single pixels and hatching instead of soft blobs on the vessels). "Foam" and "noise disc" copy the
  clipping and the row smoothness of R2 but not its vessels. The mean grey of "crisp tangle" and "foam" is 100
  where the instruments have 55 to 75: far too much of the field is vessel. The deep "row noise" family has
  rowN 3: its streaks are two to three times stronger than in any real tile.

Note on fairness: the layouts of the drawn superficial tiles repeat (two eyes, twelve tiles each). That alone
unmasks them. I score each tile by what it shows by itself, so the best drawn tiles get the p that I would give
them if I had met their layout only once.

## Entry 19: experiment Z5/Z6 (3x, same spot, one eye through the drawn families, beside real tiles)
Same spot (upper left of the zone, 150 px, 3x) in one drawn eye through the families, and in three real tiles:
- "crisp tangle" 057, 023: the bed is a foam of closed round cells, lines 3 px wide of even width, grey dots inside
  the cells, the zone border one clean arc (doubled in 057), single bright dots in the zone.
- "foam" 018, 004: the same cells with clipped black insides and a smooth grey zone; no grain on the lines at all.
- "trunks only" 005, 015: a dim blurred net on soft grain; the capillaries are there but 5 to 10 times too dim.
- "smooth" 001, 011, 013: 001 a net too dim to see (that is why its zone looks 1.2 mm wide); 011 closed cells with
  smooth lines and one continuous wiggly zone border; 013 a soft dim net of closed cells.
- real R1 047, 032: capillaries are chains of beads at 70 to 80 % of the brightness of the trunks, they converge
  on the vessels in combs, grain everywhere, ragged zone edge. Real R2 028: thick worms combed in parallel groups,
  clipped black between, grey zone pad.
- Conclusion: in every drawn family the capillary bed is the same drawing (closed cells from one smooth line);
  the families differ only in brightness, blur and added noise. So the first thing to repair is the capillary
  bed itself (anatomy), the second is how signal and grain are combined (picture).

## Entry 20: last second looks (065, 066, 067, 070), then the ratings file
- 065 (foam): even grey foam, doubled clean outline with a black moat round the zone. Drawn, unchanged.
- 067 (R2): wide branch across the upper right, long arching vessel below, tapering radial trunks, grey zone
  with a thin ring. Real, unchanged.
- 066, 070 (trunks only): pearls on the trunks, row noise, empty centre. Drawn, unchanged.
Every tile has now been looked at at least twice at native size; 31 tiles also at 3x.

## Entry 21: ratings written
File: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/ratings/rater_3.json
(72 entries, checked against the manifest).

Scores by group (p_real / anatomy / instrument):
| group | tiles | p_real | anatomy | instrument |
|---|---|---|---|---|
| real look R1, superficial | 010 032 039 047 052 063 | 90 to 96 | 9 | 9 |
| real look R1, deep | 008 012 027 031 046 053 | 93 to 95 | 9 | 9 |
| real look R2, superficial | 028 030 034 037 062 067 | 90 to 93 | 9 | 8 to 9 |
| real look R2, deep | 014 017 020 033 060 064 | 88 to 91 | 8 | 8 to 9 |
| drawn sup "smooth" | 001 011 013 035 044 072 | 7 to 12 | 3 to 4 | 4 to 5 |
| drawn sup "trunks only" | 005 015 029 041 066 070 | 3 to 5 | 2 to 3 | 3 to 4 |
| drawn sup "crisp tangle" | 007 023 026 057 058 061 | 3 to 4 | 3 to 4 | 3 |
| drawn sup "foam" | 004 018 025 040 065 068 | 2 | 3 | 2 |
| drawn deep "dim" | 003 019 024 048 054 071 | 4 to 8 | 3 to 4 | 3 to 4 |
| drawn deep "crackle on ghosts" | 016 036 038 042 043 045 | 1 to 5 | 2 to 3 | 2 to 4 |
| drawn deep "row noise" | 006 009 021 022 050 051 | 3 to 5 | 2 | 3 |
| drawn deep "noise disc" | 002 049 055 056 059 069 | 1 to 2 | 2 to 3 | 2 |

Ranking of the drawn looks, best first. Superficial: smooth (013 best, then 001, 035, 072), trunks only,
crisp tangle, foam. Deep: dim (071 and 054 best), crackle on ghosts (042, 016), row noise, noise disc.
No drawn tile came near a real one: the highest drawn p is 12, the lowest real p is 88.

How sure am I? R1 is certain (it is the familiar look of a 304-px export enlarged twofold, and 053/063 share a
floater shadow and a projection). R2 a little less (heavily processed look), but its eyes are all different, its
vessels are natural down to the ring of the zone, and 033 carries the ghost of a vessel of 034.

## Entry 22: what gives the drawn tiles away (most telling first)
Superficial, vessels:
1. The capillary bed is a foam of closed rounded cells drawn with one smooth line; real beds are beaded runs in
   combed parallel groups and ladders, finer toward the zone.
2. Long strands cross over each other like hair instead of joining at junctions.
3. The zone has a drawn outline (a clean polygon or scalloped line, sometimes doubled) or no ring at all, and is
   1.0 to 1.3 mm wide in the dim looks.
4. Trunks: about 20 of one caliber aim at the centre and stop (one eye); they loop, run in pairs and cross in an X
   (the other eye). No tapering hierarchy from trunk to capillary; trunks lie on the bed like a second layer.
5. Capillaries missing altogether in the "trunks only" look; far too much vessel in "foam" and "crisp tangle".
Superficial, picture:
1. Grain is added to a finished drawing (single-pixel salt, an even weave) instead of sitting on the vessels as
   soft blobs; capillaries are not beaded, trunks are not mottled.
2. Thin against wide: three to four times too dim in "smooth", exactly equal in "foam" and "crisp tangle".
3. Lines of constant width with clean edges over long runs.
4. The zone: clean black with salt, or filled with regular streaks; never the soft speckle or grey pad of a scan.
5. Trunks as smooth tubes with regular bead bands.
6. Artifacts drawn with a ruler (1-px rows of constant brightness, even row weave); no shadows, no uneven signal.
Deep, vessels:
1. Closed polygons (crackle, honeycomb) with cells 120 to 300 um wide; real deep slabs are two to four times
   denser and show beaded runs in fans and vortex-like lobules, no closed cells.
2. Stars of six to eight straight spokes instead of soft "spiders" of curved converging capillaries.
3. Zone 1.1 to 1.5 mm wide with a clean polygonal outline.
4. One line width and brightness everywhere, clean Y junctions with a dot.
5. No mesh at all in the "row noise" look.
Deep, picture:
1. Ghost of the superficial layer drawn as a blurred grey net and soft bands; real projections are sharp.
2. Grain confined to a disc in the middle of the zone, or salt on a flat pad that is lighter than its surroundings.
3. Row noise two to three times stronger than in any real tile and even over the whole field; full-width bright rows.
4. Too crisp and too uniform ("crackle"), or too dark with thin lines ("dim"); no real deep slab looks like either.
Panel design: the drawn superficial tiles show two eyes only, twelve times each, and the drawn deep tiles carry
ghosts of the same two eyes. A rater who notices this needs nothing else. A next panel should use a new eye per tile.

## Entry 23: clean-up
The enlargements and sheets that I cut from the tiles are deleted (some held parts of real exports). The three small
scripts that made them stay in
/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/rater_3_private_tmp/code
(sheet.py, measure.py, write_ratings.py); they hold no image data.

## Entry 24: a correction before handing in (zone size in deep slabs)
I had written the size of the avascular zone in the drawn deep tiles (0.9 to 1.7 mm) down as a fault. Checking the
widths in my notes against the real tiles: the deep slabs of instrument 2 (014, 017, 020, 033, 060, 064) have a
dark centre 1.3 to 1.4 mm wide themselves, those of instrument 1 0.6 to 0.85 mm. So in a deep slab the size of
the zone tells nothing. What tells is its edge: drawn = a clean polygonal outline made by the innermost cells,
real = the mesh thins out and fades without an edge. I reworded the reasons of 055 and 059 accordingly (scores
unchanged) and item 3 of "deep, vessels" in entry 22 should be read this way.
For superficial slabs the size does tell: the real tiles have 0.4 to 0.75 mm, the dim drawn looks 1.0 to 1.3 mm.
