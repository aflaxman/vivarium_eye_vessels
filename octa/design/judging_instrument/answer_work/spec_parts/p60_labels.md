## 6. Labels

{{V1 1032 1037}}

### 6.1 Geometry: how a label follows displaced B-scans

A label is first a map on the fine grid of the field (3.1: 4 `a_scans` a side, counted from the first fine
pixel of the field) in the coordinates of the eye. It is then taken through the scan, as the picture was:
fine row R belongs to the picture row floor(R / 4) and fine column C to the picture column floor(C / 4);
in volume 0 the map is read at the place shifted by the offset of the B-scan floor(R / 4) and by the
strips of row floor(R / 4) and column floor(C / 4), in volume 1 by the offset of the B-scan floor(C / 4)
and the same strips. Then:

- a soft label (a share between 0 and 1) of a device with two volumes is the mean of the two displaced
  maps;
- a line or a stroke is drawn in the geometry of volume 0 alone (lines do not average), and `doubling_um`
  says where the two volumes disagree (it is 0 inside a strip, which displaces both alike);
- reduction to the picture grid: the mean of each block of 4 x 4 fine pixels, bilinear resampling if
  `export_pixels` differs from `a_scans`; a boolean label is that mean at or above one half; a line is
  drawn on the picture grid directly (6.3).

The picture and a label are reduced differently on purpose, and both are centred on the A-scan: the
picture reads the beam-blurred signal at the centre of the A-scan (the mean of the four fine pixels
round it, 3.1); a soft label is the share of the whole pixel, the mean of its 16 fine pixels. Neither
is offset against the other (the export prototype's 1/8 pixel came from reading the third fine pixel).

Requirement (engineering judge's registration tool: correlation of the noise-free picture with a label at
shifts of -6 to 6 pixels, peak refined by a parabola): every label lies within 0.2 pixel of the picture, in
displaced B-scans as elsewhere. The export prototype reaches 0.14, the thin volume is 3.9 pixels off in
displaced rows and 0.5 off for every line.

### 6.2 Exact labels

{{V1 1060 1070}}

`lumen_<slab>` is geometry, not what the picture shows: the lower part of a wide vessel that lies in a
deeper slab is in the lumen label of that slab, although an A-scan does not see it there (3.7).
`visible_<slab>` and the policy labels follow the picture.

### 6.3 Lines

A centre line is drawn piece by piece. Both ends of a piece (at most 15 um, so at most two pixels) are
taken to the picture through the offset of the B-scan and the strips each falls in; the pixels are those
that hold the points of the straight line between them at steps of a quarter pixel. When all pieces are
drawn, the mask is thinned to lines one pixel wide with `skimage.morphology.skeletonize` (the routine the
package's `vnv/structure.py`, the measures and the harness use; version 1 had a thinning written by hand
on the false premise that scikit-image is no requirement of the package); the values are kept on the
pixels that remain. A stroke of width w is the set of pixels whose centre lies within w / 2 of such a line
before thinning.

The **length** of a line label is counted as the engineering judge's `line_length_px` counts it: a step
between 4-neighbours is 1 pixel, a diagonal step sqrt(2); the length of a pixel label is that of its
skeleton; a stroke width is area over length. Public and rendered labels are measured by this one
function (`vnv/octa_measures.py`).

### 6.4 What a grader of the picture would draw

For slab S, on the fine grid of the field, in the acquired geometry, with the beam of the shot (defocus
included), from the two fine maps per slab and volume that the scene keeps (1.2):

    c_v,S   = largest s[k] over the cells of the slab that the A-scan sees (n[k] > 0, 3.7)
    n_v,S   = min(`looks_max`, sum of n[k] over those cells)                 the looks seen in the slab
    e_S     = mean over the volumes of c_v,S x looks_gain(c, n_v,S) / plateau gain of the acquisition,
              each volume read through its offsets and the strips, then smoothed with a Gaussian of
              4 `smooth_px` fine pixels (edges repeated)
    a_S     = the same for the cells above the top of the slab (slabs that do not begin at the ILM)
    theta_S = largest over the zones of (`offset` + `scale` Q(0.975^(1 / (psi K_Z)))) x g x background setting,
              not below (b + (white - b) / 255) / display_gain setting       (one grey level above black)
    ridge   = e_S at the nearest fine pixel of a centre line of the slab (the lines of `centreline_<slab>`,
              drawn on the fine grid in the acquired geometry, before thinning); tail = a_S at that same pixel
    seen    = gain_S x ridge >= theta_S;  in a slab with removal also ridge > rho x `tail_weight` x tails x tail
    visible_<slab> = seen and gain_S x e_S >= max(theta_S, 0.5 x gain_S x ridge)

e_S is the picture value that the flow of the slab is expected to have without noise, in units of V: the
noise-free signal times the gain of the largest of the looks that the A-scan sees there (c is the speckle
of the acquisition, `speckle_cv` x speckle setting; `looks_gain` of 3.7), before the flow gain gain_S of
the slab (3.9). theta_S is the level that the static noise of the slab stays below in 97.5 % of the draws
at that place, for the reflectance of this scan (the noise threshold of Gao 2016, as the export prototype
uses it, here per place instead of one number per slab); white is the white of the shot. A vessel is
drawn if its ridge is expected to stand above that level and, where the device removes projections, above
what removal compares it with; and it is drawn as wide as its expected cross-section is at half height,
but nowhere below the noise level.

Version 1 compared the noise-free signal itself, without the gain of the looks, with a noise level given
in units of the plateau, and drew a vessel at half height also where the noise stands above half the ridge
(the attack's fault 3). Measured against a threshold detector over 20 noise seeds (a pixel is above the
noise when it exceeds the 97.5th percentile of the same slab rendered without vessels in at least half of
the scans; A3, final chain with zone noise, tails and removal; A5):

| | Version 1's rule: Dice; centre-line pixels above the noise and not labelled | This rule |
|---|---|---|
| superficial: `mesh_2001_3` / `units_2001_3` / `mesh_2001_3` with the flow response on the design's slow speeds | 0.947 / 0.950 / 0.941; 0.1 / 0.1 / 2.1 % | 0.946 / 0.949 / 0.947; 0.0 / 0.0 / 0.0 % |
| deep: the same three | 0.887 / 0.885 / 0.821; 14.9 / 15.3 / 24.2 % | 0.946 / 0.945 / 0.931; 2.3 / 2.6 / 2.6 % |

The engineering judge had the export prototype's rule at Dice 0.94 in both slabs and the thin volume's
single number of 0.08 V at 0.86 and 0.49. The width clause is worth 0.01 to 0.02 in the deep slab (0.936 /
0.934 / 0.913 without it). The label is made on the fine grid and reduced as 6.1 says; A5 made it on the
picture grid, with the thickness of the zones from a profile about the fovea (its networks have no layer
file) and with nominal settings.

What the rule does not follow: the two subtractions of the display (the row offsets and the local
background of PLEX Elite, 3.11), which lower the picture under and beside a vessel after the composition.
A5 ran A3, which has neither. On P3 the label is expected to be a little wider than what the picture
shows; that is not run (R11), and T-L3 is to be repeated on `plex_3mm` when work package 8 has the labels.

| Name | Type | Definition |
|---|---|---|
| `visible_<slab>` | bool | as above |
| `visible_kind_<slab>` | uint8 | at a visible pixel the `kind` of the piece whose centre line is nearest (the wider piece between equals); 0 elsewhere. Arteries and veins come from the pieces themselves, not from a guess by the nearer lumen (the export prototype labels 13 % of vein pixels as artery) |
| `zone_visible_<slab>` | bool | the rule of `zone_<slab>` on the pixels that are not visible, with an erosion of 30 um (on a picture an opening narrower than the meshes are wide is closed by eye) |

### 6.5 Labels by the policies of the public data sets

Four folders of the harness (section 7) and the numbers each has to meet. The harness requires that
whatever in such a rule is fitted to real labels is fitted on the **training parts only** (Giarratano
files 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440), and that a rule changed after
it has been scored on real pictures gets a new tag. The fractions below are of the training parts
(protocol, section 6); lengths, strokes and the ring were measured by the engineering judge on all
pictures of each set and have to be measured again on the training parts before a rule is frozen
(`vnv_octa_fit --labels`, which refuses a file of a validation or test part: 4.3). A vessel is kept or
dropped whole: for roles 0 and 1 the pieces of one `tree_segment`, for the others the pieces of one
`strand`; its **level** is the mean, over its pieces in the field, of gain_S x ridge / theta_S (6.4): how
far the vessel is expected to stand above the noise of this picture.

| Label | Slab | Rule | Fitted numbers | Public numbers to meet |
|---|---|---|---|---|
| `policy_all` | superficial | every visible vessel as pixels: seen and gain_S x e_S >= max(theta_S, `all_level` x gain_S x ridge) | `all_level` (start 0.7) so that the stroke (area over length) is 1.6 px | Giarratano: fraction 0.434; 28.0 mm/mm2; stroke 1.64 px |
| `policy_large` | all | vessels of role 0 (kept vessels of the node table) with a median lumen diameter of at least `large_um`; their centre lines drawn 2.3 px wide | `large_um` (start 19.8, the cut of Kreitner et al.) so that the length is 2.8 mm/mm2 | OCTA-500 3 mm: fraction 0.066; 2.82 mm/mm2; stroke 2.35 px |
| `policy_thick` | superficial | vessels of kinds 1 and 2 that are seen in the slab, with a median diameter of at least `thick_um`: seen and e_S >= `thick_level` x ridge | `thick_um` so that the length is 5.8 mm/mm2; `thick_level` so that the stroke is 2.55 px | ROSE-1 thick: fraction 0.156; 5.80 mm/mm2 (length of its skeleton); stroke 2.55 px |
| `policy_thin` | superficial | one-pixel centre lines of (a) the thick vessels and (b) every other seen vessel of the slab whose level is at least `thin_level` | `thin_level` (start 2.0) so that the mean length of part (b) over the fit eyes is the public mean length of the thin label outside the thick label | ROSE-1 thin: fraction 0.082; 9.36 mm/mm2 (quartiles 7.65 to 12.3); 48 to 50 % of its pixels inside the thick label, so about 4.7 mm/mm2 inside and 4.7 outside |
| `policy_deep` | deep | one-pixel centre lines of the seen vessels of the deep slab that lie within `deep_ring_um` outside `zone_visible_deep` and whose level is at least `deep_level` | `deep_ring_um` (start 250), `deep_level` (start 1.5) so that the mean length over the fit eyes is the public mean and the three percentiles of the distance are met | ROSE-1 deep: fraction 0.009; 1.10 mm/mm2; 225 to 1,582 labelled pixels per picture (mean 828); 5th, 50th, 95th percentile of the distance from the picture centre 25, 47, 63 px |

`policy_rose` is `policy_thick` or `policy_thin`. Pathway vessels (role 1: the drawn twigs below the cut of
the capillary specification) are not large vessels; in `policy_thick` they count by their lumen like any
other.

**A level, not a quota.** Version 1 took vessels for the thin and the deep label "until the length is" a
fixed number, so every picture had the same length of label whatever it showed: in a dim scan the rule
reached down to capillaries that it left out of a bright one (the attack's fault 4). A grader has a level.
With one level per rule the length of the label differs from picture to picture as the pictures do, and
the fit sets the level so that the mean over the fit eyes is the public mean. Target V4 holds the
spread: the public thin label has quartiles of 7.65 and 12.3 mm/mm2, the deep label 225 to 1,582 pixels.

**The thick vessels in the thin label.** The public thin label has half of its pixels inside the thick
label. If the skeleton length of the public thick label (5.80 mm/mm2) were all centre line, part (a) alone
would be 5.8 of 9.4 mm/mm2, a share of 0.62; but a skeleton of a pixel mask carries spurs and staircases
(up to 8 % by the judge's note), so the true centre-line length of those vessels is shorter, by how much
is not known. The rule keeps all thick vessels in the thin label, fits part (b) on what lies outside, and
the share inside is a target that is measured, not set: T-L10, 0.4 to 0.6. If the fit of work package 9
finds it above 0.6, the rule is wrong for the wide vessels and is changed there, with a new tag (risk
R11); nothing is tuned to hide it. The start value of `deep_ring_um` was 400 in version 1, which reaches
0.7 to 0.8 mm from the centre where the public 95th percentile is 0.62 mm.

Where this comes from and what is new. The engineering judge measured both prototypes' policy labels: the
lengths are near, the strokes a pixel too wide (every pixel fraction 34 to 65 % above the public one in the
export prototype), the thin label lacks the centre lines of the wide vessels, the deep label of the export
prototype is the widest deep vessels anywhere and not a ring (distances 60, 121, 179 px), the thin volume
has no deep label. The levels, the choice of capillaries by how far they stand above the noise instead of
by lumen "whatever the picture shows", the wide vessels' lines in the thin label and the ring are the
remedies; **none of the policy rules has run**, in either version. The numbers of the ROSE-1 policies are
measured on restricted labels and carry the citation of 4.4.

### 6.6 Where each artifact acted

On the picture grid, from the record of the shot: `replica_<slab>`, `replica_left_<slab>`,
`removed_flow_<slab>` (bool), `bright_lines` (float32: the rise of 3.10), `dark_lines` (float32: the gain of
3.8, 1 where none), `blink` (bool), `displacement_um` (float32: the largest displacement over the volumes,
strips included), `doubling_um` (float32) and `reflectance_log10` (float32).
