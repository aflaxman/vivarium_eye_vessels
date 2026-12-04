## 7. What an independent check should look at first

I am the second agent of the stage that made the probe; nobody outside the stage has read the probe or its measuring
scripts. In this order:

1. **The probe's own lines** (`diff -r judge/proto` against `dead/build/proto` and `nfl2/build/proto`: 14 lines of
   `field.py`, about 45 of `wire.py`, 11 of `beds.py`, 2 of `grow.py`). Three places can be wrong without any hold against
   the earlier stages showing it, because they act only in order first: (a) `net.bed0_made` is set after `nfl.lay` by
   counting the pieces that were appended (it relies on `nfl.lay` appending and never reordering); (b) the two lines
   `stays = ...` in `wire.prune_dead` and `wire.prune_dead_as_delivered`; (c) `wire._bed0_record`.
2. **What rules F out**, with a counter that is not the second judge's rows: the bare tip of eye 6701 at 6 mm
   ((0.079, -1.233) mm; `code/jc_baretip.py`) and the islands of the bed in eyes 6803 and 6928.
3. **The blood.** "37 to 46 % of what only order first keeps all but stands" rests on the second judge's solve
   (`code_b/flow_solve.py`: its inflows and its pressures at the edge of a field) and on `code/jb_flowstat.py` (the parts,
   what joins them). One part to do by hand: eye 6803, the patch about (1.5, 2.0) mm, 0.78 mm across, 39 links.
4. **The slab.** The views by depth read the layer file (`below_ipl`); the counts are taken on a raster of 4 um and, for
   the drawn mask, with every vessel 15 um wider than its lumen. One eye with a rasteriser of one's own.
5. **Rule A1 under G near a part that the bed carries**: my cuts are of one eye (section 5).
6. **Rule A1 under A near a part that is dead only because the built box ends**, now that the bound is as wide as the
   halo: nobody has constructed such a field (section 2, A3).
