### 6.5 Labels by the policies of the public data sets

Four folders of the harness (section 7) and the numbers each has to meet. The harness requires that
whatever in such a rule is fitted to real labels is fitted on the **training parts only** (Giarratano
files 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440), and that a rule changed after
it has been scored on real pictures gets a new tag. A vessel is kept or dropped whole: for the pieces of
the roles `interchange.TREE_ROLES` the pieces of one `tree_segment`, for the others the pieces of one
`strand`; its **level** is the mean, over its pieces in the field, of gain_S x ridge / theta_S (6.4): how
far the vessel is expected to stand above the noise of this picture.

**A policy is a record, and the code that draws reads nothing else** (new in version 3; D21).

    @dataclass(frozen=True)
    class Policy:
        slab: str                    # the slab whose picture the label is for
        kinds: tuple[int, ...]       # the kinds of vessel that may be marked (1 artery, 2 vein, 3 capillary)
        drawn_only: bool = False     # only pieces of the roles interchange.TREE_ROLES
        whole: bool = True           # the cut and the level are of a whole vessel (the median lumen of its
                                     # pieces in the field, its level); False: of each piece by itself
        seen: bool = True            # only vessels that the slab is expected to show (below)
        lumen_um: float = 0.0        # only from this lumen diameter on; 0: no cut
        level: float = 0.0           # only from this level on; 0: no test
        level_unit: str = "noise"    # "noise": the level above; "sd": the grey that the display of the shot
                                     # gives the expected ridge (gain_S x ridge), in SDs of the grey of the
                                     # shot's picture of the slab above its mean
        ring_um: float = 0.0         # only the pixels outside `zone_visible_<slab>` and within this distance
                                     # of its edge; 0: everywhere
        draw: str = "line"           # "line", "stroke" or "expected"
        stroke: tuple[float, float, float] = (0.0, 0.0, 0.0)
                                     # draw "stroke": w0 (um), a, margin (px); a piece of lumen d is drawn
                                     # max(1, sqrt(w0^2 + (a d)^2) / pixel - margin) px wide
        expected_level: float = 0.5  # draw "expected": a pixel is marked where it is seen (6.4) and
                                     # gain_S x e_S >= max(theta_S, expected_level x gain_S x ridge)
        grey: float | None = None    # draw "expected": instead of expected_level, the grey level of the
                                     # display of gain_S x e_S from which a pixel is marked
        add: tuple[str, ...] = ()    # policies whose chosen vessels are drawn too, as this policy draws
        tag: str = "start"

`labels(..., policies=...)` takes `True` (the table `POLICIES`), `False` (no policy label) or a mapping of
names to records; `POLICY_EVIDENCE[name][field]` says of every number where it comes from (kind, data set
and part, citation, count of pictures, and for a calibrated number the state of the renderer it was
calibrated on: 6.7). The record checks itself as a preset does. How the code reads it:

1. *Candidates*: the pieces of the kinds named whose lumen reaches the slab (the membership of
   `lumen_<slab>`), with `drawn_only` those of the drawn roles.
2. *Vessels*: with `whole` the candidates are grouped by `tree_segment` or `strand` as above; a network
   without those names has no policy labels (2.3).
3. *Choice*: `lumen_um`; then `seen`: the level of the vessel in units of the noise is at least 1, and in
   a slab with removal the removal clause of 6.4 holds on more than half of the pixels of its centre
   line; then `level` in its unit. With `whole` false the three are asked of each piece.
4. *Drawing*, in the acquired geometry (6.1, 6.3): `line` the thinned centre lines of the chosen vessels;
   `stroke` their pieces as strokes; `expected` the pixels of the rule of the record whose nearest centre
   line of the slab belongs to a chosen vessel. `ring_um` then keeps the pixels of the ring.
5. *Added policies*: the vessels that the policies of `add` choose are drawn with the others.

The start values (`POLICIES`), and the real labels of the training parts that each has to meet. The real
numbers are the round 2 set maker's, on the training parts, by that measure
(`round2/judging/sets/README.md`, section 3); version 2 had the engineering judge's on all pictures of
each set (Giarratano 28.0 mm/mm2 and 1.64 px; thick 5.80 mm/mm2 and 2.55 px; thin 9.36 mm/mm2; deep 1.10
mm/mm2), which are superseded as means. What a set's pictures differ by is still known from that
measurement alone: the length of the thin label has quartiles of 7.65 and 12.3 mm/mm2, the deep label
has 225 to 1,582 labelled pixels a picture (mean 828), and its pixels lie 25, 47 and 63 px from the
centre of the picture at their 5th, 50th and 95th percentile. Before a number of a rule is frozen,
package 9 measures the training parts once more, spread included, with `label_measures` of the package
(6.3: a label that reads w was drawn about 4 % wider).

| Label | Record | Numbers to be set, and on what | Real labels of the training part |
|---|---|---|---|
| `policy_all` | slab `superficial`; kinds 1, 2, 3; `whole` false; `draw` "expected" with `expected_level` 0.7 | `expected_level` (version 2's `all_level`) so that the stroke (area over length) is that of the tracings | Giarratano regions 1 to 21: fraction 0.434 (SD 0.086); skeleton 26.06 mm/mm2; stroke 1.69 px |
| `policy_large` | slab `all`; kinds 1, 2; `whole` false; `seen` false; `lumen_um` 18.2; `draw` "stroke" with (18.89, 0.904, 0.51) | **cut and width curve by the calibration of 6.7**, which has to be run for this chain: 18.2 um and (18.89 um, 0.904) are the round 2 renderer's, for its form with dimmed capillaries. The margin 0.51 px is the graders' | OCTA-500 3 mm, eyes 10301 to 10440: fraction 0.0657 (SD 0.0085); skeleton 2.81 mm/mm2; stroke 2.37 px; shares of the skeleton 1 to 2, 3 to 4, 5 and more px wide 0.71, 0.26, 0.03 |
| `policy_thick` | slab `superficial`; kinds 1, 2; `lumen_um` 9.0; `draw` "expected" with `expected_level` 0.5 | `lumen_um` (`thick_um`; 9 um is the cut of Kreitner et al. for ROSE-1, with which the round 2 sets held 7.2 to 8.5 mm/mm2) so that the length is the real one; `expected_level` (`thick_level`) so that the stroke is | ROSE-1 `thick_gt`, train 01 to 25: fraction 0.157 (SD 0.019); skeleton 6.21 mm/mm2; stroke 2.57 px |
| `policy_thin` | slab `superficial`; kinds 1, 2, 3; `level` 2.0; `draw` "line"; `add` (`policy_thick`) | `level` (`thin_level`) so that the mean amount of line off the thick label over the fit eyes is the real one | ROSE-1 `thin_gt`, train 01 to 25: fraction 0.0825; lines 10.0 mm/mm2, of which 4.5 off the thick label; 0.51 of the line pixels on the thick label; thick or thin 0.198 (SD 0.027) |
| `policy_deep` | slab `deep`; kinds 1, 2, 3; `level` 1.5; `ring_um` 250; `draw` "line" | `ring_um` and `level` so that the mean amount over the fit eyes is the real one and the fall with the distance from the zone is met (6.8) | ROSE-1 deep, train 01 to 25: line pixels 0.0094; grown by a pixel 0.036 (SD 0.012); 1.12 mm/mm2; marked share of the centre lines that a picture shows 0.89 within 3 px of the zone, 0.46 at 20 to 25 px, 0.06 at 30 to 40 px |

`policy_rose` is `policy_thick` or `policy_thin`. A stem (the second drawn role of the port) is a drawn
vessel like any other here: every rule above goes by kind, lumen and level, none by role. The numbers of
the ROSE-1 policies are measured on restricted labels and carry the citation of 4.4.

**The large-vessel label is cut by lumen (D22).** Version 2 had the vessels of role 0 from a median lumen
of 19.8 um (the cut of Kreitner et al.), drawn 2.3 px wide. The round 2 set maker replaced both numbers by
what the graders of OCTA-500 do (6.7): they mark a vessel where its ridge stands 1.61 SDs of the picture
above the mean of the picture, and they draw it as wide as it looks at half height less 0.51 px. Carried
to the lumen through the renderer's pictures, that is a cut by lumen and a width by lumen. On the same
picture files the label by this rule is ahead of the label by version 2's by +9.6 (+9.0 to +10.2) points
of Dice in the rows of OCTA-500 and by +3.7 (+3.3 to +4.1) at the graders' fraction, in units and in
sprouts and on the ten validation eyes that the rule was not set on (+9.6, +4.0) (transfer check). Its
limits, in the checks' wording: the rule changes the cut and the strokes at once, and which of the two
carries the gain was not separated; 24 % of the +9.6 is which pixels are marked and the rest how many (the
label asks on its training pictures for 29 % more than the graders mark); the two numbers and the form of
the rule were read off the labels of 140 of the 150 pictures that the development part scores, so the
gain is one of knowing how these graders label and says nothing about another data set's graders.

**A level, not a quota.** Version 1 took vessels for the thin and the deep label "until the length is" a
fixed number, so every picture had the same length of label whatever it showed: in a dim scan the rule
reached down to capillaries that it left out of a bright one (the attack's fault 4). A grader has a level.
With one level per rule the amount of label differs from picture to picture as the pictures do, and the
fit sets the level so that the mean over the fit eyes is the real mean. Target V4 holds the spread. (The
round 2 sets had a quota for the thin lines, 9.9 mm/mm2, chosen piece by piece with the widest first;
their excess is below.)

**The thick vessels in the thin label.** The real thin label has half of its line pixels on the thick
label (0.51). The rule keeps all thick vessels in the thin label (`add`), fits the rest on what lies off
the thick label, and the share on it is a target that is measured, not set: T-L10, 0.4 to 0.6. If the fit
of work package 9 finds it above 0.6, the rule is wrong for the wide vessels and is changed there, with a
new tag (R11); nothing is tuned to hide it.

**What has run, and what has not.** **None of the policy rules of this section has run**, in any version
of this chain. What has run are other rules on another renderer, and their results shape the start
values only as far as said:

- *The round 2 sets* (24 eyes of each of four patterns, rendered by the round 2 renderer; labels drawn
  from the network by the set maker's rules: `all` every vessel whose expected ridge stands above the
  noise as a stroke of 1.60 px or its lumen; `thick` every artery and vein from 9 um as a stroke of 2.6 px
  joined with its footprint at half the plateau; `thin` the lines of those and of the widest capillaries
  up to 9.9 mm/mm2; deep lines within 245 um beyond the innermost deep vessel of each direction). Against
  the real training labels they hold: `all` 0.449 to 0.537 of a picture for 0.434; `thick` 0.211 to 0.251
  for 0.157 at strokes of 2.95 to 3.08 px for 2.57; thin lines 16.6 to 18.2 mm/mm2 for 10.0; deep lines
  2.65 to 3.49 mm/mm2 for 1.12. They are the labels that every training of the transfer and of the grader
  experiment calls "the label before", and on ROSE-1 superficial they are what no label read from the
  picture has beaten (D21).
- *Labels read from the picture* (the grader experiment): 6.8. They are not labels of a data set.
- *The large-vessel label by lumen*: above.

So `policy_large` enters with its evidence, and the four others stay start values: rules that are drawn
from the truth as the principle asks, with numbers that nobody has fitted and no training has used. 6.10
says what would settle each.
