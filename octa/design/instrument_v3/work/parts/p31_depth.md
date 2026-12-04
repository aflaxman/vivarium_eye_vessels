- Depth axis: cells of `DZ_UM` = 5 um; cell k covers the depths [5 k, 5 k + 5) um below the ILM of the layer
  model and has its centre at z_k = 5 k + 2.5; k may be negative. The scene holds the cells k_top to
  k_bottom - 1 with

      k_top    = min(floor((least `ILM` - 10) / 5),
                     floor((least depth - radius - 10^-6) / 5))
      k_bottom = max(ceil(max(greatest `OPL_ONL` + 20, deepest slab bottom) / 5),
                     floor((greatest depth + radius + 10^-6) / 5) + 1)

  (um), the surfaces over the A-scans of field and margin, depth and radius over the pieces that can
  reach the fine grid (those whose box, grown by the drawn radius and one fine pixel, meets it), with the
  radius of the network. So every lumen lies inside the axis and none is dropped (the thin volume
  keeps 45 um above and 205 um below the ILM and silently loses what lies deeper, 15 to 21 % of the deep bed
  of a disc field by the capillary specification; the export prototype loses segments below its deep slab).
  **As built**, and other than version 2 in two things (D25). Version 2 ended the axis at
  ceil(greatest depth + radius) / 5: a lumen that ends exactly on the border of two cells (a vessel at
  400 um with a radius of 10 um ends at 410 = 82 x 5) has its lowest point in cell 82 by the rule of 3.2,
  and the ceil leaves that cell out, against the sentence before; the axis ends by a floor, with 10^-6 um
  of room at both ends (`test_every_lumen_lies_inside_the_depth_axis`). And version 2 took the axis over
  the segments of the whole network; the scene of a field takes it over the pieces that can reach its
  grid, so that it does not depend on what the network holds elsewhere: 44 and 45 cells on the 6 mm
  network for which the table of 3.14 has 55. More than `MOST_CELLS` = 200 cells raise, with what puts
  each end of the axis where it is (a table in the wrong unit). 5 um is a constant of the model, not a
  setting: the speckle of step 7 is calibrated for it.
