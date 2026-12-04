
**The floor between the vessels, and `scale_per_um`.** In the family above a zone has one scale: more
tissue means more K, which raises the level of the noise and leaves its grain where it is. Three
experiments bear on whether that is enough, and they do not close.

- The renderer update (unchecked) could not meet the floor of real pictures in the ring between the
  capillaries with the family (cost 42.1 and 34.1 on AngioVue and Triton against 3.1 and 3.3) and added a
  number per zone, the scale of the noise growing with the tissue: scale x (1 + `scale_per_um` x
  thickness), with 0.016 and 0.008 per um. It was fitted on networks, with some of their vessels left out,
  to the measure of the whole ring.
- The raw volume, checked: in static tissue alone the grain of the largest value over a slab does not
  grow with its thickness (it falls by a fifth from 20 to 150 um); with a mask on weak signal it can
  (with the voxels under 10 dB set to zero 1.3 times from 20 to 80 um with four bands and 1.9 times from 20
  to 150 um with the full spectrum; a mask at 6 dB does not do it with four bands). The check's wording:
  "static tissue alone does not give it; a cut does, the device's mask on weak signal or the display's
  black point".
- Real layouts through the chain (forms fit, held by its check; six scans a device, one seed: a finding,
  not a fit): 25 um from every line of a real layout a rendering without noise is black, so all of the
  real level between the lines is the floor's model or vessels that no layout holds. **In the family of
  this section a mask on weak signal and a black point are the same operation and neither makes the
  growth of grain** (SD of the ring over that of the pit's core 1.1 to 1.2 on the AngioVue and 1.8 to 1.9
  on the Triton, whatever the cut and the number of cells; real 2.1 and 2.5); a scale that grows makes it
  and overshoots (2.9 and 3.4). On the AngioVue the family is too smooth already on vessel-free tissue
  (the slope inside the zone: SD over the core's 1.2 for a real 1.65): something does have to grow with
  the tissue there, and 0.016 does it too strongly. On the Triton the family with one scale is right on
  vessel-free tissue; what the ring holds more between the lines (0.144 +- 0.098 W for 0.129 +- 0.070) is
  not identified (vessels that no layout holds is a hypothesis; the tails of the blur and of deeper beds
  were not excluded). And on networks that do hold thin vessels between the lines the growth is counted
  twice: with the renderer update's floor the floor level of round 3's networks is +3.6 to +4.1 SD
  (Triton) and +3.1 to +4.3 SD (AngioVue) too high, where the renderer's first version, which has the
  family of this section, has +0.5 and +0.6.

So: **`scale_per_um` is no law of the instrument.** It is a declared option of a zone (`Noise.scale_per_um`,
package C), 0 in both zones of every preset, which is the family that the noise numbers were fitted in:

    N_S,Z = max(0, (`offset` + `scale` x (1 + `scale_per_um` x t) x x) x plateau gain x g x background setting)
            t: the thickness of Z that lies in S at the A-scan, um

It stands for whatever in an export makes the grain of the floor grow with the tissue, and it must not be
set from the floor of the ring of pictures of networks, where noise of the instrument and dim line that
the slab holds cannot be told apart. What the fit of the floor has to be done on (fit step 5, 4.3): the
places of real pictures where there is tissue and no vessel, which are the core of the pit and the slope
inside the avascular zone from 0.7 of its radius; the places between the lines of the ring (25 um and more
from every line) are reported beside them and are not in the cost. The saturating law of K (above) and a
`scale_per_um` above 0 are the two things to try, in that order, if core and slope cannot be met
together; a third, a law of a cell with a wider tail than the exponential one, is named by the fit and
was not tried.

**Floor and density of the bed** (unchecked: the content experiment; a question, 11). How much vessel a
real superficial slab holds is not decided by pictures: by that experiment the regions beside the fovea
allow 25 to about 40 mm/mm2 of projected length for everything in the slab, and which end is right hangs
on the floor (with a floor that grows with the tissue the pattern of the capillary model has to be
thinned to meet the pictures; with the family of this section it meets them as built). A denser network
asks for a weaker floor and the other way round. If that holds, the floor of a preset and the density of
the bed cannot be fitted one after the other on pictures of networks; a floor measured on vessel-free
tissue, as above, is what would break the circle.
