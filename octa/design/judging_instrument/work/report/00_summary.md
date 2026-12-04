# Both OCTA instrument prototypes measured against real exports

One measurement code, written from definitions and tested on synthetic pictures (74 checks), was applied to real
exports of six devices and slabs and to renderings of both prototypes on the same twelve networks: the three
stand-ins and the nine networks of the capillary designs "mesh", "units" and "growth". "Thin volume" is the
prototype in `design/physics`, "export" the one in `design/export`. Counts of what was rendered and measured are
at the end of this summary; every number below is in `measure.json`, every step in `measure_log.md`.

## Summary

1. Real superficial slabs lie between the two prototypes on every device at 3 mm. Median grey level, real against
   thin volume against export, on the designs' networks: AngioVue 46 / 24 to 27 / 74 to 78; Triton 63 / 38 to 44
   / 72 to 76; PLEX Elite 43 / 26 to 27 / 70 to 76. Capillary ridges over the plateau of wide vessels: 0.556 /
   0.38 to 0.46 / 0.68 to 0.74 (AngioVue). Skeleton length by one fixed rule: 13.8 / 7.5 to 8.8 / 23.6 to 26.5
   mm/mm2. At 6 mm (same order): AngioVue HD 45 / 33 to 35 / 86 to 95; Triton 65 / 45 to 47 / 83 to 91; PLEX Elite 79 / 46 / 74 to 80. There the thin
   volume is near the sparse, dark AngioVue HD pictures of the Edmond controls (density 0.26 against 0.29) and the
   export prototype near the bright, dense PLEX pictures (0.71 against 0.68); neither is near the other's.
2. The darkness is not the stand-in's. The designs' networks render as dark as the stand-in in the thin-volume
   prototype and too bright in the export prototype. The thin-volume prototype is dark because a capillary fills
   a third of its 18 um axial gate: a lone 6 um capillary reads 0.23 of the plateau, against 0.52 in the export
   prototype; in a rendered eye 0.27 against 0.64 V; real ridges stand at 0.556 V. It reaches the superficial
   slab of ROSE-1 only with saturated capillaries of 8 to 9 um, and then its slab of both complexes is 25 to 40 %
   too bright. With a gate of 10 um (or B 0.15) capillaries of 6 um would do.
3. The export prototype's law (bench beam 8.6 um, B 0.32) agrees with Su's chip, comes within 0.5 um of Mo's
   mean widening on phantoms (+6.2 um) and gives the real ridge brightness for lumens of 4.5 to 6.5 um. What it lacks is any loss of capillaries:
   it reads no speeds at nominal, draws an unperfused capillary at full brightness, and shows every capillary of
   a slab (24 to 26 mm/mm2 where ROSE-1 shows 13.8). In a rendered eye it widens vessels by 6 to 10 um over Mo's
   lumens in the superficial slab and by 11.3 um in Mo's slab of both complexes, where Mo found 5.7, because its
   slabs are too full.
4. The network matters less than the instrument for everything that was asked of the pair: vessel density,
   skeleton length, distance to the nearest vessel and zone area move by 3 to 20 real SDs with the instrument
   and by 0.4 to 2 with the choice among the three designs. The network's own share of the darkness is its
   speeds, four to seven times slower than adaptive optics measures, which cost the thin-volume prototype 5 to
   10 grey levels.
5. The real target is a range. Two real AngioVue 3 mm sets, both called superficial, differ by a factor of 1.6
   in skeleton length (ROSE-1 13.8, Edinburgh regions 22.3 mm/mm2); the Edinburgh regions have the numbers of
   ROSE-1's slab of both complexes. Real deep exports are shown about 1.25 times brighter than the same structures
   in the combined slab, and the combined slab is not the plain maximum of the two. Neither prototype has these
   display scales, and neither can have the superficial and the combined slab right at once.
6. On the quantities that the instrument alone decides the two are close: over the 16 device slabs the thin
   volume is near on 332 of 428 such quantities and the export prototype on 324 (per superficial 3 mm slab, of
   30: 24, 20, 25 against 26, 24, 25 on AngioVue, Triton, PLEX). On the quantities that also depend on the
   network the export prototype is near more often (249 against 169 of 493). The thin volume has the real
   beading of capillaries on AngioVue and on PLEX Elite at 3 mm (CV along the course near in 4 of 7 real sets,
   the export prototype in 2; on Triton both are too smooth) and Mo's widening in the eye; the export prototype
   has the real grain of wide vessels at 3 mm (at 6 mm both are too grainy) and the real size of the zone at
   3 mm (0.29 to 0.30 mm2 against 0.28 to 0.51 real; thin volume 0.85 to 0.89).
7. Bench: both hold Su's law for wide channels and are 4 to 8 % low for thin ones; neither has Mo's independence
   of the lumen (slopes of -0.15 to -0.7 um per um); Mo's "smallest width of 11 um" is the pixel of the export
   grid and no miss of either; Yao's Otsu widths are missed by both; Gao's rise of the mean background is there
   in both, the published fall of its relative spread in neither.
8. Line events: real pictures hold 0.3 to 1.3 per picture. The thin volume is within two standard errors of the
   real rate in 9 of 12 cases (three times too many along AngioVue 3 mm columns, a third of the real rate on
   Triton); the export prototype in 8 of 12 (1.7 times too many on Triton, too few on PLEX Elite). The detector
   finds every planted bright line from a share of 0.2 to 0.4 on and 8 or 9 of 10 breaks of 2 px and more.
9. Flow: the thin volume reads speeds (a 6 um capillary at 0.1 mm/s reads 0.56 of saturated, at 0 nothing); the
   export prototype reads none at nominal and draws an unperfused capillary at full brightness.

### Verdict

Neither prototype can be taken as it is, and they fail in opposite directions on the one thing that decides how a
capillary bed looks: how bright a capillary is against a wide vessel and how many capillaries a slab shows.

- Thin volume: shows too little. Axial fill of capillaries (gate 18 um), a flow response fed with slow speeds, a
  black superficial zone on AngioVue 3 mm, a nearly empty deep Triton slab, wide vessels 30 to 100 % too grainy
  on AngioVue and PLEX Elite. Nearer where real pictures are sparse (ROSE-1 slab of both complexes, AngioVue HD
  6 mm, the deep slab of PLEX Elite 3 mm); has the real beading of capillaries on AngioVue and on PLEX Elite at
  3 mm and Mo's widening inside a rendered eye; the only one that can render a capillary without flow.
- Export: shows too much. No loss of capillaries at all, capillaries too smooth and too alike, a slab of both
  complexes that is far too full. Nearer where real pictures are full (Edinburgh regions, PLEX Elite 6 mm, Triton
  deep slabs) and on more of the quantities that depend on the network (249 against 169 of 493 near); a fifth of
  the time and under half the memory; its capillary law agrees with Su, comes within 0.5 um of Mo's mean on
  phantoms and gives the real ridge brightness for lumens of 4.5 to 6.5 um.
- The stand-in networks are the cause of neither failure, and no capillary design can be judged on density,
  skeleton length or zone area before the instrument is settled.

What has to be measured and built before either is used:

1. The brightness of a round capillary against its lumen: the two differ by a factor of 1.4 to 2.4 and no bench
   paper gives it.
2. A loss of capillaries that spans the real range (skeleton 13.8 mm/mm2 in ROSE-1, 22.3 in the Edinburgh
   regions, anatomy 21 to 27), with speeds from the network at the published level.
3. The display scale of each slab and the real way slabs combine.
4. Texture: beading in the export prototype (on Triton in both); grain of wide vessels in the thin volume (at
   6 mm in both); the black zone and the row offsets of the thin volume.

### What was run

- Renderings: 268 acquisitions of the thin-volume prototype and 366 of the export prototype (an acquisition is
  one scan with all its slabs), one process at a time: nominal on all twelve networks with seeds 1 to 3 for each of
  six presets, six (thin volume) and nine (export) more seeds on the 3 mm stand-ins, and the experiments of sections 3 to 7 (lumen series, flow,
  signal strength, defocus, B, beam, gate, tail, slab rules, no motion).
- Real exports measured: 1,318 pictures (39 ROSE-1 scans with three slabs, 55 Edinburgh regions, 159 Edmond
  pictures, 36 OCTAGON eyes at each size with two slabs, 137 and 144 AROMA scans with three slabs) and 183
  cut-outs of ROSE-1.
- Phantoms: seven tests per prototype (`work/bench_physics.json`, `work/bench_export.json`).
- Time per acquisition on the designs' networks (median): thin volume 24 s at 3 mm and 53 s at 6 mm, peak 1.2 and
  2.1 GB; export 5 s and 9 s, 0.5 and 0.9 GB in a single run.

Sheets: `sheets/compare_<device>_<slab>.png` (three real pictures above the renderings of both prototypes on the
four networks), `sheets/crops_*.png` (1 mm x 1 mm), `sheets/regions_angiovue_3mm_superficial.png` (Edinburgh
regions beside cut-outs of the renderings), `sheets/lumen_series_angiovue_3mm_<design>.png`, and four charts
(`sheets/chart_*.png`). Every sheet that shows a ROSE-1 picture is in the restricted folder
`restricted/_sheets/judging_instrument/` and nowhere else; `sheets/rendered_angiovue_3mm_*.png` hold the
renderings of that device alone. No UT-FSOCTA picture was read.
