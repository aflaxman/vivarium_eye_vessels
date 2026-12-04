"""5.4: the stems are solved with the beds (the macula judge's consequence for 5.4)."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "parts" / "g_connections.md"
text = path.read_text()
a = text.index("1. *The trees.* The flow of a row of the drawn table is the flow of the plan")
b = text.index("**What the solve gives** (eight eyes; in brackets four eyes that no builder tuned on):")
new = """1. *The trees of the solve are the kept segments* (role 0; with every row drawn: every drawn
   piece). The flow of a kept row is the flow of the plan (section 4, "What the plan makes of
   the drawn table", item 3), in mm3/s: the `flow` of its row of the node table times
   *blood_flow* over the sum of that flow at the arterial roots, which is how the measurers
   computed it (a kept segment keeps the flow of the node table, and a stem leaves it with
   the whole flow of the row with which it begins; the sum of the demands of all sites is
   the flow of the node table at the arterial roots: 570.1635 for both in eye 6001). The
   pressure of the arterial tree falls from `artery_pressure` = 62 mmHg at its root, that of
   the venous tree rises from `vein_pressure` = 18 mmHg at its root, kept row by kept row by
   flow over conductance (`hemo.conductance` of the radius of the row, the length of its
   segment in the plane and not less than 1e-5 mm, and the haematocrit 0.42, times
   `hemo.MMHG`; summed towards the root with `hemo.path_sum`). Along a segment the pressure
   goes by the share of the length.
   *The stems* (role 1) *are solved with the beds.* The blood that the rule of section 4 lets
   a stem keep along its course decides its lumen and the flow of its pathways and is not
   written as its flow. This is how the drawn table was measured (7.3), on the snapshot of
   the generator; with every row drawn there is no stem, and the solve is the one that both
   measurers ran on the pattern.
2. *Roots.* A node of a kept segment on which a piece that is no kept segment stands (the foot
   of a stem, or a vessel that is not drawn) is a root: venous when it is a node of a kept
   vein, arterial when it is a node of a kept artery and of no kept vein. (On the snapshot,
   with the drawn table: 5.1 arterial roots per mm2 of what is saved, where every row drawn
   gives 34.7.)
3. *Demand.* The demands of the tissue sites (`plexus.site_demand` at `state["pts"]`) are
   spread with a quartic kernel of `demand_kernel` = 0.35 mm (weight (1 - (d / 0.35)^2)^2,
   normalised to 1 over the plane: times 3 / (pi 0.35^2)) and scaled so that their sum over
   the eye is *blood_flow*. **The reading added:** every arterial root receives the demand
   of the tissue that is nearer to it, in the plane, than to any other arterial root, summed
   over the points of a grid of 20 um over what is saved: the centres of cells of 20 um
   counted from the corner of the least x and y of what is saved, each with the demand per
   area at its centre times 0.0004 mm2.
4. *The solve.* The graph is every piece of what is saved that is no kept segment: the stems
   and every vessel that is not drawn; a vessel that leaves what is saved ends there. One
   unknown pressure per node; the inflow of item 3 at every arterial root; the pressure of
   the venous tree at every venous root; conductance `hemo.conductance(radius, length, 0.36)`
   x `hemo.MMHG` per piece (mm3/s per mmHg; the length in space and not less than 1e-6 mm;
   the haematocrit of the beds also in a stem, as it was measured); one call of
   `hemo.solve`. A part that touches no venous root is not solved and is listed.
5. *What is written.* `flow` and `speed` of every piece, `pressure` of every node. A kept
   piece has the flow of its row, with the sign of the format (positive on an artery, whose
   blood runs from a to b; negative on a vein, whose blood runs from b to a), and its nodes
   the pressure of the tree; a piece of a stem and every vessel that is not drawn have what
   the solve gives. `meta["flow"]` (its keys: 1.3): the blood flow of the eye, the
   haematocrits, the rule for red cells (1.3), for every root its inflow and both pressures
   (the tree's and the solve's), the share of arterial roots whose tree pressure lies below
   the solved one, the share of venous roots that give blood, the largest imbalance (the
   largest, over the nodes of the solve that are no venous roots and carry blood, of |what
   leaves the node less what enters it less its inflow| over the sum of the |flows| of its
   pieces), and what was not solved. Because of item 4 the flow of a piece near the edge of
   what is saved depends on the cut; flows are to be read in the field proper, as both
   measurers did (within 0.75 mm of the fovea and in the ring of 0.5 to 1.4 mm of a 3 mm
   field). How far in from the edge the cut is felt has not been measured.

In the rows below a *capillary* is a strand of pieces of the solve whose two ends are
junctions (a node at which three or more pieces meet, or a node of a drawn vessel), whose
lumen, averaged over its length, is under 10 um, and that is solved over its whole length:
this is the measurers' reading, by lumen, and it is what the numbers of this table were
measured by. In the package a capillary of the targets F3 to F6 is a piece of a capillary
role (roles 7 to 11; section 7), which is not the same set: an arm of a pathway (7.9 or 9.2
um in the mean eye) and a grown piece that was widened count by lumen and not by role, and
so does the thin end of a stem (on the snapshot, with the drawn table, the reading by lumen
gives 1.74 for the unevenness of the superficial bed where the capillaries by role have
1.35). The report of work package I prints both. The speed of red cells is that of 1.3,
|flow| over pi (radius - 0.9 um)^2 (the measurers' code holds the column at not less than a
quarter of the radius, which no lumen of the pattern reaches), as a mean over the length of
the strand.

"""
text = text[:a] + new + text[b:]
path.write_text(text)
print("5.4 rewritten")
