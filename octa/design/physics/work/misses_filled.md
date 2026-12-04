The instrument itself misses here, whatever the network:

1. **Zone of the superficial AngioVue slab.** The model's slab has no thickness in the pit, so the zone is black;
   real zones hold scattered noise voxels (grey 3.3, half of the pixels black).
2. **Noise voxels are a fit, not physics.** The exponent comes out 3, 0.5 and 0 for the three devices without a
   physical account; the spread of the deep Triton zone is twice the real one; the rise with signal strength is
   measured for AngioVue only.
3. **Bench.** The loss of plateau at coarser sampling (Su 2016) is absent. Thin vessels widen more (+11 um at 3.6 um)
   than wide ones (+3 um), where Mo 2016 found no dependence, so the smallest apparent width is 15 um against 11 um
   (13 um with the smoothing of the export off). Otsu widening on PLEX is 6.0 um against 4.7 um.
4. **Replicas and their removal.** l = 50 um and a = 1 are fitted together on one number; blood scatters within some
   10 to 15 um (general optics, not from the verified notes) and shadows what lies below, so copies of capillaries
   are probably too weak. Removal is a residual share, not an algorithm: Triton leaves dark traces under its largest
   vessels where the model leaves a faint copy, and the residual fitted at 3 mm misses at 6 mm (Triton 0.18 against 0.03,
   PLEX -0.01 against 0.1).
5. **Grain of vessels.** One speckle field with one correlation length: autocorrelation at 1 px is too high on Triton
   (0.81 against 0.62) and PLEX (0.8 against 0.73).
6. **Device texture.** Quilting of merged AngioVue volumes, banding beyond one gain per B-scan and the anisotropy of
   PLEX exports (rows against columns 1.53 against 2.95) are not modelled. PLEX is fitted on the ARI export; its 6 mm export
   needed a fit of its own, and edges of wide vessels there are 13 against 18 um.
7. **Lines.** Of the planted lines the detector finds 0.65 on Triton, 0.29 on AngioVue (merging halves them) and
   none on PLEX, whose events are breaks between lines; rendered scans hold more events than real ones (1.0 to 1.5 against 0.6 to 0.9 per
   picture; the 16 seeds held more planted events than the rate of the presets).
8. a and d_p describe one loss of light with two numbers; thin Triton vessels are 12 to 18 % too bright.

What cannot be judged until better networks exist:

- What follows the capillary pattern: medians and dark quantiles of grey (rendered medians are 30 to 40 % low; with
  lumens of 7.6 um instead of the stand-in's 5.6 um the superficial median rises from 27 to 37,
  real 46), the brightness of deep slabs (median of the deep Triton slab 20 against 68), the correlation between
  slabs, vessel density, the lengths of the policy
  labels (ROSE thin lines 7.2 against 9.4 mm/mm2, thick 3.9 against 5.8).
- The backgrounds of the zone, which depend on the pit of the layer model as much as on the noise.
- Which beds a device's slab holds: the superficial slabs of Triton and Zeiss contain the intermediate plexus.
- The flow response: the stand-in carries no speeds, so every lumen is saturated.

Needed from the vessel model: inner lumen diameters (capillaries of 7 to 8 um); node depths consistent with layer
boundaries as functions of position, including the pit; a reflectance per layer; a speed per segment; vessels 0.1 mm
beyond the field; large vessels at their real depth, connecting vessels as segments in depth.
