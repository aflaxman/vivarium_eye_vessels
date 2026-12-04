## 9. Pictures

**What was rendered.** Eyes 6001 to 6004, 3 mm at the fovea, three networks each: round 1's bed (the delivered refined
prototype, `round3/combined/networks`), the first rebuild (`round3/nfl/build/networks`) and the mended bed (the delivered
networks of this stage, whose bytes my own builds have). The fixed renderer of the round (`round3/render_v1`, unchanged),
devices `triton_3mm` and `plex_3mm`, form "all", two acquisitions (noise seeds 1 and 2): 24 scenes, 48 pictures of the
superficial slab (`pictures/renders`, with the deep slab beside). My renders of round 1's bed and of the first rebuild
have the md5 of the first judge's pictures (5 of 5 looked at). Measured with judge B's `pic_measure.py` (a byte copy);
the real side is judge B's own files of 36 healthy OCTAGON scans on the Triton and 37 AROMA scans graded Good on the PLEX
Elite (numbers only). A row "at equal length of line" is taken at the cut that leaves 15 (or 14) mm/mm2 of crest line in
every picture, never at a fixed share of white. "Two acquisitions differ by" is the mean over all networks of the
difference between the two noise seeds of one network: a difference between two beds that is smaller says nothing.

@@include pictures/jp_table.md@@

**Read:** on the Triton all ten differences between the mended bed and the first rebuild are inside what two acquisitions
of one network differ by. On the PLEX Elite nine of ten are; the tenth, the largest connected piece at 15 mm/mm2, goes
from 0.175 to 0.151 where two acquisitions differ by 0.023 and the real scans have 0.128: nearer, by a thousandth more
than the noise, in three eyes of four. The closed share of the dark ground, the row the round is about, stays where it
was (Triton 0.385 -> 0.379, real 0.158; PLEX Elite 0.285 -> 0.282, real 0.088). So the first judge's fault 4 stands as
the builder declares it: **no picture row is moved by the mended bed, in either direction.** The builder's own picture
numbers are mine to the last digit given.

**The AngioVue harness of the macula study** (its `measure.py --quick`, the same four networks, two acquisitions; the real
values are numbers of the ROSE-1 training folders, which the harness holds; no ROSE image was opened or drawn here):

@@include work/harness_rows.md@@

### The look (an AI vision model's: mine; weak evidence)

I looked at enlarged crops where the bed is dense (the nasal edge and the two nasal corners of the 3 mm field), the three
beds side by side and beside real crops of the same place of the picture, and at drawings of the graph itself.

- **Rendered, Triton** (`sheets/with_real_triton_3mm_nasal_edge_enlarged.png`, `..._nasal_superior_corner_enlarged.png`,
  `sheets/simulated_triton_3mm_eye6001_nasal_edge_three_beds.png`, `sheets/simulated_triton_3mm_eye6002_nasal_superior_
  corner_three_beds.png`): the first rebuild's ladder is plain to me in eye 6001 right of the fork of the wide vessels
  and in eye 6002 inside their loop: straight horizontal bars with short square rungs, a grid. In the mended bed the same
  places show no bars and no square rungs. Eye 6001 shows a fine mesh there. Eye 6002's corner shows a dense, even brush
  of near-parallel fine lines that run with the fibres and that the Triton's resolution melts into a grey grain. None of
  the eight real crops of these places shows such an even dense brush; their mesh is coarser and irregular.
- **Rendered, PLEX Elite** (`sheets/with_real_plex_3mm_nasal_superior_corner_enlarged.png`): the bed is faint in all three
  designs; I cannot tell the first rebuild from the mended bed with confidence.
- **The graph, drawn from the tables at the width of the lumens, no renderer** (`sheets/graph_eye6001_3mm_nasal_edge_
  three_beds.png`, `sheets/graph_eye6002_3mm_nasal_superior_corner_three_beds.png`, `sheets/graph_eye6001_6mm_window_2mm_
  nasal_three_beds.png`): round 1's bed is a tangle of wavy lines that cross each other and run through drawn vessels;
  the first rebuild is brickwork; the mended bed is a net of gently waving lines along the fibres, neighbours waving
  together in S-bends, rungs at mixed angles, some still square.
- **Does it still read as a ladder? No.** What it reads as where it is dense is an even, combed texture. That is the
  half of fault 3 that the mending did not touch (the pitch: section 6.2), and at 2 mm nasal the S-bends that
  neighbours make together are a pattern of their own that I have not seen in a real scan; I have no measured target for
  it.
- **The nerve head** (`sheets/graph_eye6001_nerve_head_superior_margin_two_beds.png`, `sheets/graph_eye6002_nerve_head_
  temporal_margin_mended.png`; drawings of the graph, because nothing in the round renders a nerve head): the mended bed
  has waving capillaries in bundles, and between them and the drawn vessels MANY straight ties, several in a fan from
  one point, others hanging on the wide trunks, drawn wider than the capillaries. Section 7 has their numbers. This is
  what I would expect to give a rendered head away.

**What I would want a person to look at.** (1) The three drawings of the graph named above, for a minute each: is the
mended bed's waving-together what the radial peripapillary capillaries of a real eye do, or should they be straighter
and less in step? (2) `sheets/simulated_triton_3mm_eye6002_nasal_superior_corner_three_beds.png` beside a real 6 mm
Triton or PLEX Elite scan at its nasal edge, where a real eye has this bed dense (a real 3 mm scan has little of it, so
my real crops cannot settle whether the brush is right). (3) The two drawings of the head: are fans of straight ties
from single points of thin vessels, and ties from the central trunks, acceptable in a data set that is to train
methods? (4) A rendered nerve head does not exist; before any field that holds one is released, someone has to render
one and look.

Sheets that hold a real scan are named `with_real_...` and are for judges only; none is named for the owner. No ROSE
image is in any sheet.
