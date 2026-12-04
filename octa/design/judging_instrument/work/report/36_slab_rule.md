
### 3.3 What the slab rule does (Triton and PLEX Elite, 3 mm)

The thin-volume prototype puts the intermediate bed into the superficial slab of Triton and PLEX Elite and the
deep bed alone into the deep slab; the export prototype cuts every device as AngioVue (superficial: nerve-fibre
and superficial beds; deep: intermediate and deep beds). I rendered each with the other's rule (designs'
networks, seed 2001, one noise seed; `slabrule_*.json`). Median grey and vessel density, ranges over the three
designs:

| device, slab | real | thin volume, its own rule | thin volume, AngioVue's rule | export, its own rule | export, the other rule |
|---|---|---|---|---|---|
| Triton, superficial | 63; 0.34 | 38 to 44; 0.21 to 0.26 | 28 to 30; 0.18 to 0.21 | 72 to 76; 0.46 to 0.48 | 105 to 107; 0.63 |
| Triton, deep | 68; 0.40 | 17 to 19; 0.01 to 0.03 | 30 to 33; 0.05 to 0.09 | 70 to 74; 0.43 to 0.47 | 48 to 50; 0.22 to 0.25 |
| PLEX Elite, superficial | 43; 0.28 | 26 to 27; 0.16 to 0.19 | 20 to 21; 0.15 to 0.17 | 70 to 76; 0.52 to 0.54 | 105 to 106; 0.69 to 0.70 |
| PLEX Elite, deep | 19; 0.07 | 18 to 19; 0.01 to 0.03 | 23 to 24; 0.04 to 0.07 | 66 to 74; 0.50 to 0.54 | 20 to 21; 0.26 to 0.29 |

- The slab rule moves a slab by as much as the instrument does (the export superficial slab gains 30 grey levels
  with the intermediate bed), so which beds a device's slab holds cannot be read off the pictures before the
  brightness of a capillary is settled: with bright capillaries the real Triton and PLEX superficial slabs look
  like two beds, with dim ones like three and more.
- The real PLEX deep export is nearly empty by the fixed rule (density 0.07, median 19) and the real Triton deep
  export is full (0.40, 68). No rule of either prototype gives both; this is again a matter of how each device
  shows its deep slab (section 4.5).
