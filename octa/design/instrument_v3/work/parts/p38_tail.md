
**The weight by calibre** (a declared option; D8). On the raw volume the tail of a vessel on the bright
static band 150 um and more under it is, as a share of the lumen's excess, 0.47, 0.48, 0.61 and 0.71 over
the whole vessel for calibres of 19.4, 28.9, 37.5 and 47.0 um (0.43 to 0.89 on the axis), the tail is as
wide as the vessel and no wider, and it has a grain of its own (the change from one pair of repeats to
another in the lumen and the same change under it correlate with 0.03 or less); all three were derived
again by the check. Right under a wide lumen the tail is about as strong as the lumen, and under a
capillary at most a quarter of its excess: these two are the answer's and were not derived again. One
eye, one research system at 1040 nm; the present 0.61 is what its vessels of 30 to 40 um do, and it was
fitted on AngioVue pictures of wide vessels. So:

    w_v,S = `tail_weight`                                                    where `tail_by_calibre_um` = 0
          = `tail_weight` x min(1, (1 - exp(-d / h0)) / (1 - exp(-35 / h0)))   otherwise, h0 = `tail_by_calibre_um`
    d: the lumen diameter (um) of the widest vessel that has lumen above top_S under the A-scan: the largest,
       over the four fine pixels round the centre of the A-scan, of the calibre map of the pieces with lumen
       above the top of the slab (`raster.strokes` with the lumen diameter as width and as rank, kept by the
       scene for each slab), read through the displacement of the B-scan as every map is
    T_v,S = w_v,S x tails setting x max over the cells k above top_S with n[k] > 0 of S_v[k] xi'_v[k]

35 um is the calibre at which the function has `tail_weight`, the middle of the vessels on which 0.61
was fitted. With h0 = 37.5 um (the check: a weight that is laid on the whole footprint needs an h0 of
about 35 to 40 um) the weights are 0.41, 0.54, 0.64 and 0.72 at the four calibres above and 0.16 under a
capillary of 6.5 um. **Every preset holds 0**, one weight for every vessel, with which its tail weight and
its removal residue were set; 37.5 um is the start value of the option, an R number (raw volume) that no
picture has fitted: the forms fit did not render a deep slab, and fit step 6 (4.3) is where it is held
against one weight on real deep pictures.
