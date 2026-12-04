## 4. The thinnest drawn twigs

**Decision.** A segment of the node table whose `flow` is below `twig_cut` = 0.205 mm2 of
tissue is a *pathway vessel* (role 1); the others are *kept vessels* (role 0). 0.205 mm2 is six
tissue sites and 15 um of lumen in an eye of average calibre. The cut is on flow so that it
means the same vessels in an eye of thin and of wide calibres (a cut in um would move a large
number of twigs across it with the calibre trait, the effect that made fundus drawings of thin
eyes sparse). A pathway vessel keeps its course, its lumen, its type and its flow label. It
differs from a kept vessel in three ways: it has no capillary-free zone; it does not count as
a drawn arteriole or venule in the labels of large vessels, crossings and bifurcations that the
instrument model makes; and its tip is what the cells of the lattice take first (5.2).
Nothing is replaced and no row of the node table is left out. The cut is made once per eye,
in `fields.BedFields` (`kept`). A tip of a kept vessel (rare: a vessel of six sites that ends)
is treated as any tip.

**Why a cut, and why there.** Counted on eight eyes of average calibre in a 3 x 3 mm field (E5):

| Cut (um) | Artery-vein crossings among kept vessels | Kept arterioles and venules across the 1.2 mm circle | Kept length (mm/mm2) | Twigs below the cut where they leave a kept vessel, per mm2 (arterial, venous) |
|---|---|---|---|---|
| none | 76.4 ± 10.3 | 25.6 and 23.2 | 7.3 | - |
| 12 | 45.9 ± 7.6 | 20.0 and 19.1 | 5.9 | 6.7, 6.4 |
| **15** | **20.5 ± 3.8** | **14.4 and 14.0** | **4.2** | **8.4, 8.5** |
| 18 | 7.9 ± 3.4 | 10.4 and 10.1 | 3.0 | 7.7, 7.9 |
| 20 | 3.9 ± 1.2 | 9.0 and 8.9 | 2.5 | 6.9, 6.9 |
| measured | 17.2 ± 8.4 marked (ROSE-O, 39 images) | about 9 pairs (histology), 7 (OCTA) | 4.4 in labelled vessels drawn 3 pixels or wider (ROSE-O) | 9 to 11.6, 10 to 11 (An 2020, Cabral 2022) |

At 15 um three of the four numbers are met and the number of pathways is the highest of any cut;
the 9 pairs across the 1.2 mm circle would need 20 um, at which 4 crossings and 2.5 mm/mm2 are
left. The vessels below 15 um are single unbranched twigs (1.1 tips each, 0.2 mm long) that
carry half of the tissue of the field: they are what histology calls the arterioles and venules
of the second order (10.9 and 12.1 um), part of the bed.

**Why not the two other things the task allows.**
- *Joined to every capillary that crosses them* (the twig as a line of supply): tested in E8 on
  the real trees of three eyes. SD over mean of capillary speed stays 1.27 to 1.34 (points:
  1.33 to 1.42) and the way from artery to vein is cut short (pressure over the bed falls from
  19 to 6 mmHg, flow per capillary to a half), because arterial and venous twigs of the node
  table lie at any distance from each other.
- *Replaced by the model's own pathways*: no prototype has a generator of arterioles, and the
  engineering judge found that each prototype makes a whole network from a node table without
  the twigs under 12 um; so the twigs are not needed for a whole network, but nothing shows
  what would be gained by drawing others. The simpler option is taken.

**What the rig added.** On the plan of four eyes (W1) the twigs below the cut are what makes
the wiring work: 58 to 66 % of the feeding cells end on the tip of one, 98 to 99.5 % of the
arterial and 99 % of the venous pathways of the node table get something attached, and the
pathways per mm2 by the judge's definition (E6) come to 7.6 feeding and 8.5 draining on
average, inside the tolerance of 7 to 13 that no prototype met.

