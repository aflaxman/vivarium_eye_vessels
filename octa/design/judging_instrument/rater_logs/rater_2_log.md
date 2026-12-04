# Rater 2: running log (blind OCTA panel, judging_instrument)

Kept because the user asked for a running log of what is being tried and what is suspected.
Written as the work goes; later entries may correct earlier ones.

## Rules I am working under

- I read only the tiles directory (72 PNG files and manifest.json). No key, no other folder.
- I judge pictures, not files: I do not look at file dates, file sizes or PNG metadata. Those
  would be a key by another name.
- Scripts and enlarged crops of the tiles are written to my own folder (rater_2_work), never
  into the tiles directory.

## Entry 1: what is in the directory

- 72 tiles, all 608 x 608 pixels, 8-bit grey. Manifest: 36 superficial, 36 deep, all "3 x 3 mm".
- So size and bit depth say nothing about the source. 3 mm over 608 px is about 4.9 um per pixel.
- Interpreter: /usr/bin/python3 (numpy and PIL; no scipy, no matplotlib).

## Plan

1. View every tile at full size, in file order, and note a first impression per tile
   (before any measurement), so that the first look is not coloured by numbers.
2. Sort the tiles into "looks" (families of similar appearance); a real export should belong
   to one of at most two instrument looks, each with its own grain and sharpness.
3. Enlarge crops (fovea, a wide vessel, a capillary bed, a corner) where the first look is unsure.
4. Simple measurements only to check what the eye suspects (grain fineness, histogram, edges).
5. Scores, then the list of what gives rendered images away.

## Hypotheses before looking (to be tested, not assumed)

- H1 (instrument): rendered images have grain that is too even over the field and independent
  from pixel to pixel; real exports have speckle that follows the tissue signal, line (motion)
  artifacts along the fast scan axis, and areas of lower signal.
- H2 (instrument): rendered vessels have the same edge sharpness everywhere; real ones are
  sharper or softer depending on focus and on the instrument's own filtering.
- H3 (anatomy, superficial): rendered capillary meshes are too regular or too tree-like;
  real ones show a perifoveal ring, capillary-free zones along arterioles, vortex-free
  superficial plexus and many closed loops.
- H4 (anatomy, deep): real deep slabs show a dense lobular mesh with vortices converging on
  venules and (on some instruments) projection shadows or ghosts of the superficial vessels;
  rendered ones may lack lobules or show the superficial tree too literally.

## Entry 2: first look, tiles 023 to 052 (notes taken while the pictures were in front of me)

Process note: I first viewed 001 to 022 without writing anything down, and the viewer then
dropped them from my working memory. Nothing was concluded from that pass. They are viewed
again below, four at a time, with notes after every four. Tiles 023 to 052 are noted here.

"Looks" that I can tell apart so far (my own labels):

- LOOK R1 "soft, grainy, bright" (as if a 304 px export enlarged twice): coarse speckle that
  sits on the vessels, soft edges, short horizontal streaks (line artifacts), uneven signal.
  Superficial 032, 039, 047, 052. Deep 027, 031, 046. Reads as a real export to me.
- LOOK R2 "crisp, dark, fine": thin sharp vessels, fine texture, black gaps between
  capillaries but a grey avascular zone (as after the sharpening of an instrument), capillary-free
  margins along arterioles, concentric arcs round the fovea. Superficial 028, 030, 034, 037.
  Deep 033 (curly low-contrast loops, signal dropouts, a dark straight line low in the frame).
  Reads as a real export to me, a little less sure than R1 because of the grey zone.
- LOOK X1 "white tangle with salt": 023, 026. Everything equally white, long sweeping
  capillaries, single white pixels in the avascular zone.
- LOOK X2 "foam cartoon": 025, 040. Smooth tubes of one width forming rounded cells, pure black
  gaps, beads of brightness along the trunks, hatched avascular zone.
- LOOK X3 "trunks only": 029, 041. Strong beaded trunks, capillaries nearly gone, no avascular
  zone to be seen, fine horizontal banding everywhere.
- LOOK X4 "trunks plus faint tangle": 035, 044. As X3 with a dark avascular zone; 044 has one
  full-width horizontal line.
- LOOK Y1 (deep) "honeycomb with stars": 036, 043, and darker 048, 051. Regular polygon cells,
  bright asterisk nodes, a clean-edged avascular blob.
- LOOK Y2 (deep) "white wire net with grey ghosts": 038, 042, 045, 049. Thin lines of one
  brightness closing into cells everywhere, smooth grey bands where superficial trunks pass.
- LOOK Y3 (deep) "noise with fragments": 050, and 024 (soft, sparse crackle on black).

OBSERVATION (a leak of the panel, not of a picture): the same trunk layout (a trunk rising
from bottom centre, a diagonal from the upper right to the centre, an arc upper left) is in
025, 026, 029, 035, 040, 041, 044, and as grey ghosts in the deep tile 042. One eye in seven
or eight looks cannot be a set of exports from two instruments. The task says to judge every
image on its own, so I do NOT use this for the scores; I report it as a leak.

Preliminary scores (p_real / anatomy / instrument), to be revisited after enlarged views:

| tile | slab | look | p | an | in | what I saw |
|---|---|---|---|---|---|---|
| 023 | sup | X1 | 25 | 5 | 4 | capillaries as white as trunks, long sweeping tangles, salt dots in the zone |
| 024 | deep | Y3 | 18 | 3 | 4 | sparse angular crackle on black, soft, no dense grainy bed |
| 025 | sup | X2 | 3 | 3 | 2 | foam cells of smooth tubes, beaded trunks, hatched zone |
| 026 | sup | X1 | 20 | 4 | 4 | as 023, denser |
| 027 | deep | R1 | 85 | 8 | 9 | coarse speckle, lobules and spokes, soft-edged zone |
| 028 | sup | R2 | 80 | 9 | 7 | arterioles with clear margins, arcs round the fovea; grey zone is odd |
| 029 | sup | X3 | 5 | 3 | 3 | trunks with periodic beads, capillaries almost absent, no zone |
| 030 | sup | R2 | 82 | 9 | 8 | fine dense bed, small zone, wide vessels top and bottom right |
| 031 | deep | R1 | 88 | 8 | 9 | fans converging on venules, a line artifact at the left, uneven signal |
| 032 | sup | R1 | 88 | 9 | 9 | soft speckle, horizontal streak texture in the bed |
| 033 | deep | R2 | 75 | 7 | 7 | curly loops, dropouts, dark straight line low in the frame |
| 034 | sup | R2 | 82 | 9 | 8 | crisp, wide vessel along the bottom, arcs round a small zone |
| 035 | sup | X4 | 12 | 4 | 4 | grainy beaded trunks over a faint tangle |
| 036 | deep | Y1 | 2 | 2 | 3 | honeycomb and asterisks |
| 037 | sup | R2 | 80 | 9 | 8 | crisp, irregular grey zone |
| 038 | deep | Y2 | 10 | 4 | 4 | uniform white net, hard-edged zone, one thin full-width line |
| 039 | sup | R1 | 88 | 9 | 9 | soft, arcs round the fovea, short dashes right of centre |
| 040 | sup | X2 | 3 | 3 | 2 | foam cartoon |
| 041 | sup | X3 | 5 | 3 | 3 | trunks only |
| 042 | deep | Y2 | 8 | 4 | 4 | white net, smooth ghosts of trunks |
| 043 | deep | Y1 | 2 | 2 | 3 | honeycomb and asterisks, one drawn line |
| 044 | sup | X4 | 12 | 4 | 4 | trunks plus tangle, one full-width line |
| 045 | deep | Y2 | 10 | 4 | 4 | kinked white net with ghosts and bright clumps |
| 046 | deep | R1 | 88 | 8 | 9 | grainy dense lobular bed |
| 047 | sup | R1 | 90 | 9 | 9 | soft, streaks low left, banded background |
| 048 | deep | Y1 | 3 | 2 | 3 | dark, asterisks, partial cells |
| 049 | deep | Y2 | 5 | 3 | 3 | net with a huge dim zone, grey rings inside it, dotted centre |
| 050 | deep | Y3 | 10 | 2 | 4 | noise with regular horizontal banding and fragments of cells |
| 051 | deep | Y1 | 4 | 2 | 3 | noise with asterisk fragments |
| 052 | sup | R1 | 90 | 9 | 9 | soft speckle, perifoveal bed, trunks of varying width |
| 053 | deep | R1 | 88 | 8 | 9 | grainy dense fans, soft-edged zone, one dark blotch upper right (dropout) |
| 054 | deep | Y2 | 8 | 3 | 4 | dim kinked crackle, dark smooth ghosts of the repeated trunk layout, salt in the zone |
| 055 | deep | Y1 | 2 | 2 | 2 | honeycomb and asterisks, huge dark zone with ghost bands and a dotted patch in the middle |
| 056 | deep | Y1 | 2 | 2 | 2 | honeycomb and asterisks, zone with radial hairs on its rim and a dotted middle |
| 057 | sup | X5 | 8 | 3 | 4 | white honeycomb of equal small cells, about twenty thin spokes radiating from the fovea, double ring round the zone, salt in it |
| 058 | sup | X1 | 12 | 4 | 4 | as 057 with a denser, tangled bed and a scalloped rim; all one brightness |
| 059 | deep | Y2 | 4 | 3 | 3 | white wire net of puzzle-piece cells, dotted patch in the zone |
| 060 | deep | R2 | 72 | 7 | 7 | dark, fine curly loops, large soft-edged zone, sharpened grain; sibling of 033 |

Second repeated eye: 023, 057 and 058 share a trunk on the left edge (running down from about
y = 430) and the same spokes. Again reported as a leak, not used for scores.
| 061 | sup | X5 | 6 | 3 | 4 | white honeycomb on the repeated trunk layout, thin ring round the zone, salt in it |
| 062 | sup | R2 | 82 | 9 | 8 | crisp, wide vessel across the top and one low left, grey polygonal zone, wormy fine bed |
| 063 | sup | R1 | 92 | 9 | 9 | soft speckle, thick trunks, a dark blotch on a vessel at about (410,125) |
| 064 | deep | R2 | 75 | 7 | 7 | dark curly fans, large zone, dark band low left where 062 has its wide vessel |

Pairs seen (same eye, two slabs), which is how instruments export: 063 (sup) and 053 (deep)
share a dark blotch at the same place (a shadow, e.g. of a floater, goes through all slabs);
062 (sup) and 064 (deep): the wide vessel of 062 is a dark band in 064; 034 (sup) and 033 (deep):
the wide vessel along the bottom of 034 is the straight line low in 033.
A shadow at the same place in both slabs is something I would expect of a real acquisition;
a renderer would have to model it on purpose.
| 065 | sup | X2 | 3 | 3 | 2 | foam cartoon on the spoke eye; double ring round a hatched zone; beads on trunks |
| 066 | sup | X3 | 4 | 3 | 3 | trunks only (repeated layout), beads, fine banding, capillaries nearly absent |
| 067 | sup | R2 | 82 | 9 | 8 | crisp, thick diagonal vessel upper right, capillary ring round a grey zone |
| 068 | sup | X2 | 3 | 3 | 2 | tangled smooth tubes (repeated layout), hatched grey zone, pure black gaps |
| 069 | deep | Y2 | 3 | 2 | 3 | crumpled white wire net round a huge dark zone with a dotted patch at its centre |
| 070 | sup | X3 | 4 | 2 | 3 | spokes only: beaded trunks radiating from the centre, no capillary bed, no zone edge |
| 071 | deep | Y1 | 6 | 3 | 4 | dim grey net with asterisk nodes at the right, salt in the zone |
| 072 | sup | X4 | 8 | 4 | 3 | smooth beaded trunks (repeated layout) over a faint grey foam, dark zone |

## Entry 3: second viewing of 001 to 022 (four at a time, notes after each four)

| tile | slab | look | p | an | in | what I saw |
|---|---|---|---|---|---|---|
| 001 | sup | X4 | 6 | 3 | 4 | spoke trunks over a very faint bed, huge blurred dark centre, two full-width horizontal lines (y about 228 and 397) |
| 002 | deep | Y2 | 4 | 3 | 3 | white wire net of puzzle cells, hard polygonal zone with ghost rings and a dotted middle |
| 003 | deep | Y1 | 5 | 3 | 4 | dim net with bright node dots, grey ghosts of the repeated trunk layout, a thin full-width line at y about 345 |
| 004 | sup | X2 | 2 | 2 | 2 | over-dense white tangle of smooth tubes (spoke eye), pure black gaps, hatched zone with a drawn rim |
| 005 | sup | X3 | 5 | 2 | 3 | spoke trunks with beads, faint wisps instead of a bed, no zone edge, fine banding |
| 006 | deep | Y3 | 8 | 2 | 4 | noise with regular fine horizontal banding and a few angular fragments |
| 007 | sup | X5 | 8 | 4 | 4 | white honeycomb on the repeated trunk layout; all one brightness; small zone with salt |
| 008 | deep | R1 | 88 | 8 | 9 | grainy dense lobular bed with vortex branches converging on bright venules, soft zone |
| 009 | deep | Y1 | 5 | 2 | 4 | noise with fine horizontal banding and scattered asterisk fragments, no zone |
| 010 | sup | R1 | 92 | 9 | 9 | soft speckle, parallel capillaries running into the zone, clear margins along arterioles, a blotch at the right edge |
| 011 | sup | X1 | 15 | 4 | 5 | spoke eye; trunks plus a wispy, hairy bed that thins out toward the fovea; salt in the zone; soft |
| 012 | deep | R1 | 88 | 8 | 9 | fine grainy dense bed, soft zone, darker patches upper right (uneven signal) |

Third pair: 047 (sup) and 012 (deep)? Not checked. Not needed for the scores.
The spoke eye (trunks radiating from the fovea like a star) is in 001, 004, 005, 011, 023,
057, 058, 065, 070: nine superficial looks of one eye. Trunks that all point at the fovea
are also wrong as anatomy: real arterioles and venules alternate and curve round the
fovea, they do not aim at it in twenty straight spokes.
| 013 | sup | X4 | 12 | 4 | 5 | spoke eye; beaded trunks over a hairy bed of thin worms; blurred dark centre without a rim |
| 014 | deep | R2 | 72 | 7 | 7 | dark curly fans, large zone, sharpened grain; sibling of 033, 060, 064 |
| 015 | sup | X3 | 6 | 2 | 3 | spoke eye; beaded trunks, wisps and clumps instead of a bed, row of dashes at y about 440 |
| 016 | deep | Y2 | 12 | 4 | 5 | kinked white net over a grey textured ground, noisy zone, one full-width line at y about 340 |
| 017 | deep | R2 | 75 | 7 | 7 | dark curly fans converging on points, large zone with a soft rim, sharpened grain |
| 018 | sup | X2 | 3 | 3 | 2 | white foam of smooth tubes on the spoke eye, hatched zone, beads on trunks |
| 019 | deep | Y1 | 3 | 2 | 3 | dark honeycomb with asterisks, one full-width white line at y about 93, salt in the zone |
| 020 | deep | R2 | 72 | 7 | 7 | dark curly worms, large zone; sibling of 014, 017, 033, 060, 064 |
| 021 | deep | Y1 | 4 | 2 | 3 | noise with fine horizontal banding and asterisk fragments, no zone |
| 022 | deep | Y3 | 6 | 2 | 4 | noise with fine horizontal banding and short kinked fragments of a net, no zone |

## Entry 4: where the first look stands (all 72 seen once with notes)

Tally of my first-look classes (a result of looking, not an assumption):

- Superficial: 6 tiles of look R1 (010 032 039 047 052 063), 6 of look R2 (028 030 034 037 062 067),
  24 that look rendered.
- Deep: 6 of R1 (008 012 027 031 046 053), 6 of R2 (014 017 020 033 060 064), 24 that look rendered.
- The 24 rendered-looking superficial tiles are two eyes, twelve looks each:
  spoke eye 001 004 005 011 013 015 018 023 057 058 065 070;
  layout eye 007 025 026 029 035 040 041 044 061 066 068 072.
  Looks roughly four families of three: foam (004 018 065 / 025 040 068), white honeycomb or
  tangle (023 057 058 / 007 026 061), trunks only (005 015 070 / 029 041 066), trunks over a
  faint bed (001 011 013 / 035 044 072).

The round numbers (6, 6, 24) fit "two instruments and one renderer with twelve settings on two
eyes". I will not push scores toward that tally; each score has to stand on what the tile shows.

What I am NOT sure of yet, and will check on enlarged crops:

1. Are any of the 24 "real-looking" tiles renderings of a better kind? Check grain and edges
   of R1 and R2 at pixel level, and whether R2's grey avascular zone is an instrument's doing.
2. Are any of the dim deep tiles (003, 016, 024, 054, 071) real exports of poor quality?
   A poor real deep scan is dim and noisy too.
3. Are the soft superficial tiles 011 and 013 real exports with a sparse bed (disease)?
4. For the list of give-aways I need the pixel-level reasons: what exactly is wrong with the
   grain, with vessel edges, with the avascular zone, with line artifacts.

## Entry 5: enlarged crops, superficial (3x, no smoothing; files in rater_2_work/crops)

Compared at the same enlargement: 052, 010, 063 (look R1), 062, 028, 067 (look R2) against
057, 025, 029, 013, 026, 068.

What the real-looking ones have in common, different as the two looks are:

- A capillary is not a line of one brightness. It is brighter and dimmer along its length,
  breaks off, and its neighbours differ. In R1 the speckle sits ON the vessels (trunks are
  mottled, with ragged edges); in R2 the picture is denoised but capillaries still differ a
  lot in brightness and width.
- Order in the bed: parallel capillaries between an arteriole and a venule, arcs round the
  fovea, a clear margin along arterioles, short side branches leaving trunks at right angles.
- The zone has a ragged rim of capillary ends and loops, not a drawn ring.
- Trunks taper and have unequal widths (010: 6 px to 2 px along one vessel).

What the others show:

- 057: closed polygon cells of nearly one size (8 to 12 px) everywhere, lines of one width
  and one brightness; the zone is enclosed by a continuous ring and a second ring round it;
  single white pixels in the zone (salt); trunks are thin straight spokes.
- 025, 068: tubes blurred with the same soft profile everywhere, lacunae of pure black with
  rounded outlines, trunks blurred wider than capillaries by the same kernel, beads on trunks.
- 029: trunks with smooth cross-profile, bright beads at near-regular spacing along them,
  bed reduced to disconnected wisps.
- 013: trunks plus a bed of hair-thin faint lines of constant thinness; the lines cross
  trunks and each other as if drawn on top, not joined.
- 026: a tangle of long smooth curves that cross one another at any angle (overlap, not a
  network); capillaries as bright as trunks.

Verdict on question 1 (are R1 and R2 real?): yes as far as I can see. Nothing in the
enlarged views of R1 or R2 looks constructed. R2's grey zone with black gaps elsewhere is
what local contrast processing of an instrument does, and the zone still has structure-free
fine texture, not hatching.

Measurements (measure.py, whole table in rater_2_work/measures.txt) agree with the looks and
add nothing I could not see:

- R1: no clipping at black, hf (share of spectral power in the upper half of the frequency
  range) 0.011 to 0.030: the highest in the set. Mottle with fine detail.
- R2: 11 to 17 % of pixels exactly black, band 0.04 to 0.18 (texture runs up and down more
  than across: an instrument filter or scan direction), row means very even (rowsd about 1).
- Foam (X2): 3 to 5 % black, hf 0.004: smoothest of all. Trunks-only (X3): band about 2, rowsd
  over 5: regular horizontal banding over the whole frame.
- Dim deep noise tiles (006 009 021 022 050 051): band 5 to 8: strongly periodic horizontal
  banding, far above any real-looking tile (R1 deep 1.2 to 2.0).

EXPERIMENT IDEA, rejected: classify by hf and black share alone. It would work on this set
(the families separate cleanly), but it would only reproduce the look classes, and a number
that separates families is not evidence that a family is real. The scores stay visual.

## Entry 6: enlarged crops, deep, and the families side by side

Deep, 3x (E_deep_real, F_deep_rend, G_deep_dim, J_noise):

- Real-looking R1 (008, 027): capillaries are chains of bright blobs on a mid-grey grainy
  ground (never black), spacing about 8 to 10 px, tortuous, many loose ends; several
  capillaries converge on a bright hub (vortex round a venule), unequal in brightness.
- Real-looking R2 (017, 033): smooth dark worms with gaps, fans converging on a hub,
  brightness changing along every worm.
- 002: lines of constant width and brightness closing into cells of 15 to 30 px, pure black
  inside. 036: closed polygons, hubs drawn as stars of straight spokes. 019: same, dim, with
  a straight line of constant brightness across the frame. 016: kinked net, bright junctions.
- Question 2 answered: the dim tiles 003, 024, 054, 071 are NOT poor real scans. Enlarged,
  they are the same thin continuous lines closing into polygons, only dimmer, with dots of
  brightness on the junctions and smooth blurred grey bands where superficial trunks pass.
  A poor real deep scan loses continuity and turns blotchy; it does not keep hair-thin
  unbroken lines.
- Noise tiles (006, 009, 022, 050): the ground is smooth blobs of 3 to 4 px lined up in
  rows; the few vessel pieces are thin smooth lines with bright junctions.

Superficial families at 2x round the fovea (K, L, M, N, O, P, Q):

- CORRECTION to entry 2: "single white pixels in the avascular zone" is not a give-away. The
  real-looking R1 tiles have the same fine salt in the zone (L_R1_sup). Dropped from the list.
- CORRECTION: "hatched grey zone" in the foam tiles is an imitation of R2, whose zone is grey
  with a faint streaky texture too (M_R2_sup). At 4x (N_faz_R2_vs_foam) the foam's zone
  texture is coarser and more contrasty (little worms) than R2's faint mottle. A weak tell,
  not a strong one.
- Real rims (L, M): the zone is bounded by a few longer capillary segments, a polygon with
  gaps and stubs; next to it capillaries run in parallel rows or arcs, and the meshes are
  long and open. Rendered rims (K, O): a continuous loop of constant brightness with closed
  round cells attached all the way round; in 057, 065, 040, 061 a second concentric ring.
- Line artifacts (I_lines): in 047 and 039 there is no single line; rows are shifted by a
  pixel here and there, so vertical vessel edges are serrated, and short dashes sit in the
  bed. In 001, 044, 072 the "artifact" is a hair-thin faint line of constant brightness right
  across the frame, and every vessel passes through it unbroken and unshifted.

Structure of the rendered-looking set as I read it (found by looking, then confirmed by the
measurement table): four picture styles times three capillary patterns times two eyes,
in each slab.

Superficial picture styles: bright (007 023 026 057 058 061), foam (004 018 025 040 065 068),
faint (001 011 013 035 044 072), trunks-only (005 015 029 041 066 070).
Superficial capillary patterns: tangle (023 004 | 026 068 ...), polygons (058 018 | 007 025 ...),
honeycomb with a ring (057 065 | 061 040 ...).
Deep picture styles: grey honeycomb (016 036 038 042 043 045), wire net (002 049 055 056 059 069),
dim (003 019 024 048 054 071), noise (006 009 021 022 050 051).

Next: the deep families side by side, to rank the capillary patterns within each style.

## Entry 7: deep families side by side, and what real exports do with superficial trunks

Views R (grey deep family), S (R1 deep), T (wire net), U (R2 deep), V (dim), and two same-eye
pairs at full size: W (063 superficial next to 053 deep) and X (062 next to 064).

- Real-looking deep, both looks: dense wavy capillaries about 8 to 10 px apart that run side
  by side into hubs (fans, vortices); they are dotted or dashed, end freely, and almost never
  close into cells that the eye can count.
- Every rendered-looking deep tile is a NET: lines that close into cells 15 to 30 px across,
  two to three times the real spacing. Three patterns, each in all four picture styles:
  wavy cells (038 042 | 002 059 | 003 071), honeycomb with star hubs (036 043 | 055 056 | 019 048),
  kinked tangle with bright clumps (016 045 | 049 069 | 024 054).
- Superficial trunks in the deep slab. Rendered: a smooth, blurred grey band, lighter than
  the ground, of even brightness, under the net (042, 003, 054, 045). Real pair 062/064: the
  wide vessels of 062 are DARK bands in 064, where the capillary texture is interrupted.
  Real pair 063/053: the trunks of 063 are simply absent from 053. Neither shows a grey glow.
- The dark blotch at about (410,125) is in both 063 and 053: a shadow that passes through
  all layers. No rendered-looking tile has a local loss of signal of any kind; their signal
  is even from corner to corner.
- Zone in deep slabs. Real: larger than in the superficial slab, with a soft rim, and the
  same grain inside as outside, only darker. Rendered: a clean rim, and in the middle of
  the zone a patch of regular fine dots with its own boundary (049, 054, 003, 002, 055, 056,
  059, 069), sometimes faint grey bands and rings across the zone (049, 055).
- CORRECTION: I had listed the huge zone of 049, 055, 069 as wrong by size. The real 064 has
  a deep zone about as wide (roughly 1.4 mm of darker ground), so size alone is not a tell.

Next experiment: put numbers on the three strongest visual tells so that the feedback can
be acted on (not to set scores): (a) how much of the background is shut into small closed
cells, (b) brightness of capillaries against trunks, (c) the dominant spacing of the mesh.

## Entry 8: numbers on the visual tells (measure2.py to measure5.py; tables in rater_2_work)

Purpose: make the feedback usable. The scores are not set by these numbers.
Ranges are over the six tiles of a family. "Real-looking" means my look classes R1 and R2.

(a) Closed cells. Dark ground = pixels below 0.4 of the tile's 99th percentile; "closed" =
share of that ground lying in cells of 12 to 3000 px that do not touch the frame.

| family | closed share | cells | median cell diameter |
|---|---|---|---|
| superficial R1, R2 (real-looking) | 0.001 to 0.037 | 5 to 72 | - |
| superficial bright, foam | 0.75 to 0.83 | 1106 to 1830 | 37 to 44 um |
| superficial faint, trunks-only | 0.00 to 0.09 | 1 to 62 | (bed too faint to count) |
| deep R1 (real-looking, soft) | 0.14 to 0.31 | 229 to 443 | 32 to 45 um (grain holes) |
| deep R2 (real-looking, crisp) | 0.000 to 0.002 | 3 to 14 | - |
| deep grey net | 0.49 to 0.78 | 374 to 768 | 71 to 85 um |
| deep wire net | 0.42 to 0.73 | 362 to 694 | 74 to 96 um |

HYPOTHESIS CONFIRMED: in the rendered-looking tiles the capillaries close into cells; in
the real-looking ones they almost never do (superficial: 20 to 800 times less closed ground).

(b) Bed against trunks, superficial. FIRST VERSION WAS WRONG: it picked the bed with a
blurred picture, which left out the brightest parts of dense beds and gave every family
nearly the same number. Second version finds trunks by width (grey opening, 5 x 5).
"cover" = share of bed pixels above half the trunk level; p90/t = bright end of the bed over
trunk level.

| family | cover | p90/t | bright runs per mm | mean bright run | mean dark gap |
|---|---|---|---|---|---|
| R1 (real-looking) | 0.15 to 0.27 | 0.56 to 0.67 | 8.7 to 11.9 | 28 to 31 um | 54 to 85 um |
| R2 (real-looking) | 0.19 to 0.26 | 0.61 to 0.69 | 8.7 to 10.3 | 27 to 31 um | 69 to 85 um |
| bright | 0.40 to 0.51 | 0.77 to 0.85 | 11.5 to 13.2 | 44 to 52 um | 32 to 38 um |
| foam | 0.36 to 0.54 | 0.80 to 0.87 | 9.4 to 10.9 | 61 to 73 um | 30 to 36 um |
| faint | 0.08 to 0.13 | 0.46 to 0.55 | 4.5 to 6.3 | 36 to 44 um | 121 to 183 um |
| trunks-only | 0.06 to 0.09 | 0.38 to 0.48 | 3.8 to 5.1 | 34 to 38 um | 161 to 225 um |

Reading: two styles have about twice the real cover (their lines are 1.5 to 2.4 times as
wide as real capillaries appear, more than they are too many), two have a third of it.
None sits where the real-looking tiles sit. The two instruments agree with each other
closely on all five numbers, different as they look.

(c) Deep, bright runs per mm: R1 13.4 to 15.0, R2 9.0 to 10.7; grey net 10.0 to 12.2,
wire net 8.2 to 10.5, dim 5.6 to 7.7.
CORRECTION to entry 7: I wrote that the rendered deep cells are "two to three times the real
spacing". The count of lines met per mm does not bear that out: the wire net equals R2, the
grey net is a quarter below R1. What is wrong is the pattern, not the density: the same
length of capillary is drawn as unbroken lines that close (closed share 0.4 to 0.8) where
the real one is dashes and fans that do not (0.00 to 0.31, and the 0.14 to 0.31 of R1 is
grain holes of 32 to 45 um, half the diameter of the rendered cells).

(d) Pixel grid (measure5.py): differences between horizontal neighbours inside aligned
pixel pairs over differences across pair boundaries. 1.00 = native grid; well below 1 =
enlarged twice from a grid of half the size by interpolation.
R1 0.63 to 0.73 (so R1 is a 304 px export enlarged twice, as it looked); R2 1.00.
bright 0.72 to 0.74, faint 0.78 to 0.80, deep grey net 0.69 to 0.71, deep dim 0.73 to 0.76:
enlarged twice like R1. foam, trunks-only, wire net, noise: 1.00, like R2.
So the rendered-looking set reads as: for each of the two instruments, two picture styles
(R1-like grid: bright and faint, grey net and dim; R2-like grid: foam and trunks-only, wire
net and noise), each with three capillary patterns on two eyes. This is my reading of the
pictures, not something I was told, and it does not enter the scores.

(e) Rows and columns (measure.py). R2 has row means that are almost perfectly even (spread
0.66 to 1.36 grey levels after detrending, against 3.2 to 4.9 in R1): its lines look
equalised by the instrument. foam and wire net share that (1.2 to 1.9); trunks-only (4.5 to
5.5) and noise (3.5 to 3.9, with band 5 to 8) carry strong horizontal banding that the
R2-like grid they sit on does not have in the real-looking tiles.

(f) Dominant wavelength of the texture (measure2.py, "lam"): did not separate anything.
Dropped.

## Entry 9: last checks before scoring

- Full-size side by side, the two rendered-looking superficial tiles that I rated highest
  against a real-looking one each (AA: 023 next to 052; AB: 011 next to 010).
  023: everything is equally white; next to 052, whose bed is a dim dotted texture under
  bright trunks, it cannot be taken for the same kind of picture. Lowered from 25 to 18.
  011: the most natural of the rendered-looking superficial tiles as a whole picture
  (trunks dominate, bed faint), but its trunks are smooth arcs without wiggle or mottle and
  its bed looks like fibres. Kept at 15.
  New from this view: real trunks wiggle at a small scale (010, 052); rendered trunks are
  smooth arcs.
- EXPERIMENT (measure6.py): is the signal of the rendered-looking tiles more even over the
  field? Block means on an 8 x 8 grid outside the zone. RESULT: NEGATIVE. Spread over mean:
  real-looking 0.07 to 0.15, bright and foam 0.07 to 0.13, grey net 0.07 to 0.09, faint and
  dim 0.14 to 0.29 (their patchy beds). The measure is swamped by anatomy and does not
  separate the families. What I saw stands only as an absence: no rendered-looking tile has
  a local shadow or blotch like 063/053, 010, 012 or 033. Listed as a weak tell.

## Entry 10: scores written

File: ratings/rater_2.json (72 rows, checked against the manifest).

- p_real 78 to 93 for 24 tiles: superficial 010 032 039 047 052 063 (soft look, 90 to 93),
  028 030 034 037 062 067 (crisp look, 85 to 88); deep 008 012 027 031 046 053 (soft, 88 to
  90), 014 017 020 033 060 064 (crisp, 78 to 83). Lower for the crisp look because heavy
  processing leaves less of the instrument to recognise, and lowest for its deep slabs,
  which are dark and sparse.
- p_real 2 to 18 for 48 tiles. Highest among them: 023 (18), 011 and 026 (15), 013, 058 and
  016 (12). Lowest: foam with rings (040, 065) and honeycomb with stars on black (055, 056).
- Ranking of the rendered-looking styles as pictures, best first.
  Superficial: bright (grain right, balance wrong), faint (balance of trunk over bed nearer,
  ground too clean), trunks-only, foam.
  Deep: grey net (ground right, lines wrong), dim, noise, wire net.
- Ranking of capillary patterns as anatomy, best first: tangle, polygons, honeycomb with a
  ring (superficial); kinked tangle, puzzle cells, honeycomb with stars (deep). None reads as
  a capillary bed.

Corrections I made to my own first impressions on the way (all above):
1. Salt in the zone is not a tell (the soft real look has it).
2. A grey textured zone is not a tell (the crisp real look has it).
3. A wide deep zone is not a tell (064).
4. Deep rendered cells are not "two to three times the real spacing"; the density is about
   right and the closing of the lines is what is wrong.
5. My first brightness measurement was censored by its own mask and was replaced.
6. Evenness of signal over the field does not separate the families by measurement.

Honest limits of this rating:
- I could not unsee that the rendered-looking tiles are two eyes shown twelve times each per
  slab. Every score is argued from the tile itself, but my certainty about those 48 is higher
  than it would be with a different eye in every tile.
- "Real-looking" is my judgement. If one of the two looks that I take for an instrument is in
  fact a renderer of another kind, twelve or twenty-four of my high scores are wrong.
- I am an AI vision model, not an ophthalmologist or a trained grader.

Two more corrections of wording in earlier entries:

7. Entry 2, tile 054: "dark smooth ghosts" should read "dim grey bands, lighter than the
   ground" (entry 7 has it right).
8. Entry 3, after tile 012: I wrote that trunks pointing at the fovea are wrong as anatomy.
   That goes too far. Vessels do approach the fovea from all sides. What is wrong in the
   spoke eye is the number (about twenty, against five to ten in the real-looking tiles),
   their near-equal calibre and their straightness.

## Entry 11: what I hand back

- ratings/rater_2.json: 72 rows of tile, p_real, anatomy, instrument, why.
- The list of give-aways, in four groups (superficial and deep, vessels and picture), most
  telling first, with the numbers of entry 8 where I measured them; one item on what I first
  took for tells and took back; two items on leaks of the panel itself (the same two eyes in
  every rendered-looking tile; same-eye pairs of slabs among the real-looking ones).
- Files of this rater, for anyone who wants to look at what I looked at:
  rater_2_work/crops/ (enlarged views A to Z, AA, AB), rater_2_work/measures*.txt and the
  scripts measure.py to measure6.py, zoom.py, montage.py, write_ratings.py, all under
  /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/rater_2_work

Process note, for the record of a blind panel: when I listed my own working folder
(rater_2_work) at the end, it held two entries that I did not create, named "scripts" and
"zoom". I saw those two names in the listing and opened neither. Everything I used is listed
in entry 11; the folder was made with "mkdir -p", so an earlier folder of the same name was
reused without my knowing.
