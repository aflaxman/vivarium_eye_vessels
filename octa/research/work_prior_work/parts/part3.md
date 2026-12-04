
## 2. Targets

Each row gives a number that the new simulator or its evaluation can be held against. "On the graph"
means computed exactly from vessel geometry; "on the image" means computed on a simulated image or
label treated like the real one. Rows 1-6 are properties of labelling policies and of instruments'
images, not anatomy. Rows 7-9 describe an earlier simulator, for comparison only.

| # | Quantity | Value | Spread | n | Where in the retina | Method | Source and place | On the simulated graph | On the simulated image |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Fraction of pixels in the "large vessel" label | 0.066 | SD 0.009; range 0.044-0.094 | 200 eyes (about 160 normal) | 3x3 mm centred on the fovea; inner retina (ILM-OPL maximum projection) | manual label on Optovue RTVue-XR images, 304x304 px; mean of the binary label | OWN on the OCTA-500 label files (FRNet repository copy); policy in Li 2024 Sec. 3.5.1 | area of the union of the lumens of vessels above a calibre cut, divided by the field; find the cut that gives 0.066 (Kreitner used radius > 9.9 um) | render the label at 304x304 with that cut and take its mean; also after blurring to the instrument's resolution |
| 2 | Same, 6x6 mm | 0.092 | SD 0.014; range 0.046-0.131 | 300 eyes (about 91 normal) | 6x6 mm, inner retina | as row 1, 400x400 px | OWN; same sources | as row 1 over 6x6 mm | as row 1 at 400x400 |
| 3 | Fraction of pixels labelled vessel when every visible vessel is marked | 0.403 | SD 0.106; range 0.148-0.525 (low values: foveal ROIs) | 55 ROIs, 11 healthy subjects aged 44-59 | 0.9x0.9 mm ROIs inside the 3x3 mm field, superficial slab (ILM-IPL) | manual pixel label in ITK-SNAP, 9.9 um pixels | OWN on the DataShare masks; policy in Giarratano 2020, Methods | not a lumen fraction: capillaries are drawn 1-2 px (10-20 um) wide. Compute the area of the superficial vessels dilated to the grader's footprint | render the superficial slab, blur with the instrument's point spread, threshold so that isolated capillaries are one to two pixels wide, take the mean |
| 4 | Fraction of pixels labelled, manual against model-assisted labels of one data set | 0.105-0.109 against 0.122 | SD 0.016-0.019 | 300 and 618 images | wide macular field, slab not stated | manual; Segment-Anything-assisted | OWN on the ROSSA files | - | a check that two label variants of the simulator differ by a similar amount (12% relative) when the footprint is widened by a fraction of a pixel |
| 5 | Agreement of two human graders on vessel pixels | kappa 0.77 (same grader twice 0.80); Dice 0.67 (superficial), 0.74 (deep) | every pair kappa > 0.7 | 20 ROIs; Lo: n not stated | superficial slab 3x3 mm (Giarratano); 6x6 mm superficial and deep (Lo, Zeiss PlexElite) | pixel-wise | Giarratano 2020, Results; Lo 2020, Tables 3-4 | - | the ceiling for any score against manual capillary labels; a network scoring above it is fitting one grader |
| 6 | Agreement of two experts on the FAZ outline | Jaccard 0.83 (3 mm superficial), 0.72 (3 mm deep), 0.72 (6 mm superficial), 0.68 (6 mm deep); area r 0.93, 0.54, 0.68, 0.74 | - | 36 images per configuration | fovea; superficial and deep slabs | manual outlines on Topcon Triton images, 320x320 | Diaz 2019, Tables 3 and 5 | FAZ = the region enclosed by the innermost capillary ring of the slab; exact polygon and area from the graph | largest closed vessel-free region at the centre of the rendered slab; compare with the exact polygon |
| 7 | Projected vessel length per area in the public synthetic set of Kreitner | 57.6 mm/mm^2 | SD 1.0; range 50.6-60.8 | 500 graphs | 3x3 mm, all "plexuses" projected | sum of projected edge lengths / 9 mm^2 | OWN on the repository's graphs | the same sum on the new graph, per plexus and in total; to be compared with anatomical values from the anatomy pass, not tuned to this number | skeleton length of the exact label divided by the area |
| 8 | Share of vessel length by radius in that set | < 4 um 69.3%; 4-6 um 16.4%; 6-10 um 9.0%; >= 10 um 5.3% | SD 0.3-0.4 points | 500 graphs | 3x3 mm | from the edge table | OWN | the same histogram | - |
| 9 | Vessel-free centre of that set's labels | area 0.366 mm^2; equivalent diameter 0.68 mm | SD 0.064 mm^2; range 0.204-0.553 | 100 labels | fovea, all plexuses projected | flood fill from the centre of the binary label | OWN; the paper sets r_FAZ ~ N(0.45, 0.021) mm (Table I) | exact FAZ area of the new graph, per plexus and projected | the same flood fill on the rendered label |
| 10 | Supervised segmentation of large vessels, 3 mm | Dice 0.912 (clDice 0.940, accuracy 0.984); 0.9115 with 0.12 M parameters | standard error 0.001; SD 0.13 points | 200 images, 5-fold; 140 / 10 / 50 split | as row 1 | nnU-Net; FRNet-base | Kreitner Table IV; Ning Table 1 | - | upper reference for Experiments 1-2 |
| 11 | Synthetic-only training, large vessels, 3 mm | Dice 0.866 (GAN), 0.841 (noise model); clDice 0.916, 0.880 | standard error 0.001-0.003 | 5 models | as row 1 | Kreitner's simulator, nnU-Net | Kreitner Table IV | - | the number to reach or beat with no real label |
| 12 | Classical filters, large vessels, 3 mm | Frangi 0.807 (clDice 0.848); OOF 0.734 | standard error 0.003-0.004 | 5-fold | as row 1 | thresholds tuned per fold | Kreitner Table IV | - | the floor |
| 13 | Capillary-level labels: supervised / synthetic-only / filters | 0.907 / 0.845 / OOF 0.812 (5-fold); 0.89 / - / OOF 0.86, adaptive threshold 0.86 (30 / 25 split); clDice 0.954 / 0.936 / 0.848 | standard error 0.002-0.006 | 55 ROIs | as row 3 | nnU-Net; U-Net, CS-Net | Kreitner Table IV; Giarratano Table 1 | - | references for Experiment 1 b |
| 14 | ROSE-1 superficial slab: supervised / synthetic-only | 0.7903 (70 k parameters), 0.7697, 0.717 (5-fold) / 0.670 | - | 27 test images (9 subjects); 5-fold | 3x3 mm SVC, Optovue | see 1.C | Galdran Table 6; ROSE Table I; Kreitner Table IV | - | references if ROSE is obtained |
| 15 | Deep slab, centre-line labels, 3-px tolerance | supervised Dice 0.66-0.71; COSFIRE filter 0.24 | - | 27 test images | 3x3 mm DVC, Optovue | see 1.C | ROSE Table II; Galdran Table 7 | centre lines of the deep-plexus vessels | render the deep slab with projection artefacts; score a prediction within 3 px of the exact centre line as hit |
| 16 | Five real labels, large vessels, 6 mm | U-Net 77.7 (clDice 85.0); nnU-Net 80.9 (86.9); all labels 83.0 / 85.8 | SD 5.5, 5.0, 4.2, 2.9 | 295 test images | as row 2 | 5-shot protocol | UniVG Table 1 (preprint) | - | anchor for the label-efficiency curve |
| 17 | Gain from synthetic pre-training with a small real set | +2 Dice, +2 clDice (0.69 -> 0.71, 0.60 -> 0.62) | SD 0.01-0.02 | 5 splits | ROSE-1 | U-Net | Menten Table 2 | - | the only published OCTA value of this kind |
| 18 | FAZ segmentation | supervised Dice 0.975-0.984 (3 mm), 0.88-0.91 (6 mm); untuned Segment Anything 0.922, 0.780; unseen device 0.743 | SD 23 points on the unseen device | 50 / 100 test eyes; 60 images | fovea, inner-retina projection | see 1.C | SAM-OCTA Table 8; OCTA-500 Table S8; Hao Table I | exact FAZ mask (row 6) | references for Experiment 3 a |
| 19 | Artery / vein segmentation | Dice 0.908 / 0.897 (3 mm), 0.873 / 0.873 (6 mm); private 3 mm set: 0.873 / 0.841 end to end, 0.963 / 0.961 given the vessel | 95% CI about +-1.5 points (private set) | 50 / 100 test eyes; 5 eyes | large vessels of the inner-retina projection | see 1.C | OCTA-500 Tables S6-S7; Manjaly Table 1 | type of every vessel is known from the tree it belongs to | exact artery and vein masks above the calibre cut, with an overlap class at crossings |
| 20 | Human accuracy for artery / vein in a 3 mm field | 95.1% and 92.3%; kappa 0.84; 97.2% for third-order branches | - | 465 vessels, 20 healthy eyes | 2.9x2.9 mm, Spectralis | two masked readers against fundus and NIR images | Alfauri 2026, abstract | - | what a label "by an expert" is worth; the simulated label is exact |
| 21 | Cues for artery / vein | no diameter difference (p = 0.261; OCTA-500 p = 0.442); intensity difference 1.5% (n.s.) and 1.6% | - | 20 eyes; OCTA-500 | 3 mm field | measured on labelled vessels | Alfauri 2026, abstract | check that simulated arterioles and venules of the macula do not differ much in calibre, and that arterioles have a capillary-free zone | - |
| 22 | Vessel-density error caused by the segmentation method | 6% to 25% of the manual value; up to 11% between methods of equal Dice | - | 25 test ROIs | as row 3 | density = vessel pixels / all pixels | Giarratano Table 1, Discussion | exact density of the label | report density error next to Dice |
| 23 | Image-model parameters used before (starting ranges, not targets) | flow projection for radius >= 10 um, weight 0.5; 2-5 motion cuts, shift 0-5 px; speckle weight 0.7; contrast exponent 0.7-1.3; blur by down-sampling to 25-100% | - | - | - | - | Menten supplement Algorithms 1-4; Kreitner Sec. II-C1 and repository defaults | - | draw each at random per image within wider ranges (lesson 4) |

## 3. Unknown or disputed, and how much it matters

1. Does a learned image translation (GAN) add anything over a randomised hand-made model? Kreitner:
   +2.5 and +2.0 Dice on two sets, -0.3 on the capillary-level set; Brown uses a GAN alone and reports
   no comparable number. Matters little for a CPU project: the hand-made model is within 2.5 points.
2. Does geometric realism matter for segmentation? Yes in Wittmann (-15 Dice with simulated trees, but
   those lacked the large vessels altogether) and Kreitner (+14 on capillary labels, where the earlier
   simulation had no capillaries); no in Chollet (wide random splines equal simulated trees; one test
   volume). Read together: what matters is that every class of structure in the real image exists in
   the training data with enough variation; exact physiology has not been shown to matter for
   segmentation. Whether it matters for artery/vein, FAZ and plexus labels is untested. This decides
   where a developmental simulator can show an advantage, so Experiment 3 matters most.
3. Are the synthetic-trained networks "better than the labels"? Menten, Kreitner, Brown, Wittmann and
   Chollet all say that their networks find real small vessels missing from the manual labels; none
   tests it against an independent reference (averaged scans, adaptive optics, histology). Lo 2020
   shows one way: labels made on registered averages of several scans. Unresolved; it limits what any
   Dice below about 0.9 on capillary labels can mean.
4. Parameters of Kreitner's simulator differ between the paper (Table I) and the repository's
   configuration (FAZ radius N(0.45, 0.021) against N(0.44, 0.04) mm; DVC iterations 100 against 150;
   sink spacing 0.045 against 0.0675 mm; 16 root stumps against `N_trees: 8`), and the text gives a FAZ
   "of about 0.35 mm in diameter". The public labels have a vessel-free centre of 0.68 +- 0.06 mm
   equivalent diameter (OWN). Matters only if their set is used as a baseline: use the files, not the
   table.
5. Counts that disagree between sources: ROSE-1 has 117 images of 39 subjects (Ma 2021) but "40"
   samples in Kreitner's Table III; OCTAGON has 168 images in its paper and 213 in the table of the
   OCTA-500 paper; the deep FAZ subset of OCTA-25K is given as 6x6 mm and as 3x3 mm in the same paper;
   the 6 mm split of OCTA-500 is 240 / 10 / 50 in its paper and 180 / 20 / 100 in the FRNet repository
   and later papers. Matters for comparing numbers: state the split used.
6. Label policies are mostly undocumented: no data set states down to which calibre vessels were
   drawn; ROSE-1 mixes pixel and centre-line labels; the OCTA-500 capillary label is the output of two
   networks; its artery/vein label is partly decided by networks; ROSSA does not name its instrument;
   Soul inherits the ROSE-1 policy through pre-trained networks. Matters a great deal: the label
   fraction ranges from 6.6% to 40% for the same kind of image, so every comparison must fix the
   policy first (lesson 5).
7. Preprints with numbers that cannot be reconciled: VAMAE's U-Net baseline (69.2 Dice) is 23 points
   below the data set's own U-Net; X-GAN's Dice values near 99% are far above all others. Neither is
   used as a reference. UniVG is a preprint with its own re-implementations; its 5-shot values are
   used as an anchor only.
8. How much does synthetic pre-training help when a few real labels exist? One OCTA value (+2 Dice,
   Menten), +0.3 in brain MRA (Tetteh), +6 to +38 in the 3D foundation-model study (vesselFM, which
   also pre-trains on real data). For 2D retinal OCTA the answer is not known; UniVG suggests little
   room on large vessels. This is exactly what Experiment 2 measures.
9. No synthetic-data result exists for FAZ, artery/vein, junction, plexus or depth labels in OCTA, and
   no simulator read here models closed capillary meshes or plexus depths. Whether these transfer is
   unknown; it is the main open question for the design.
10. Access and licences: OCTA-500 is CC BY 4.0 but password-gated; ROSE is "academic research use
    only" on its page and CC BY 4.0 / restricted on Zenodo; OCTA-25K is restricted without a stated
    licence; ROSSA has no data licence; the FRNet repository redistributes OCTA-500 images and labels.
11. Three-dimensional ground truth: a public retinal OCTA set with manual 3D vessel labels is announced
    (Luo 2026) but was not examined; until it is, depth can only be tested through slab images of the
    same eyes (ROSE-1) and through the layer surfaces of OCTA-500.
12. The health status of the eyes in ROSSA, ROSE-2, and the FAZ subsets of OCTA-25K is not given, so
    "healthy-eye" statistics can only come from OCTA-500 3 mm (about 160 normal of 200; the per-subject
    disease label is in the data set), Giarratano (11), OCTAGON (36 eyes), ROSE-1 (13), ROSE-Z (25) and
    ROSE-H (12).

## 4. Remembered, not verified

Nothing in this list was opened in this session; none of it is used above as evidence.

- That later papers call the Giarratano data set "OCTA-SS". A search for the name found no source.
- FAZID details beyond the search-result description (device Zeiss Cirrus 5000; 6x6 mm; 420x420 px;
  88 normal, 109 myopic, 107 diabetic eyes); the repository page refused the request.
- Lee et al. 2019 (Sci Rep) as the first deep-learning generation of OCTA-like flow maps from
  structural OCT.
- Paetzold et al. 2019 (MIDL abstract) on synthetic pre-training for brain vessels and neurons; the
  abstract itself was not found.
- Sweeney et al. (photoacoustic images; CycleGAN from simulated vessels) and Gerl et al. 2020
  (optoacoustic skin vessels) as further uses of the Schneider-type simulator.
- That the recent OCTA-specific networks (for example OCT2Former, DGNet, OCTAMamba) report Dice of
  about 0.77-0.80 on ROSE-1 SVC and 0.91-0.93 on OCTA-500 3 mm large vessels.
- RETFound, MIRAGE, VisionFM and similar retinal foundation models: pre-trained on colour fundus
  photographs, structural OCT or scanning-laser images, not on OCTA en face images.
- The numbers of DCSS-Net (Chen 2022) for 5-20% of the labels on ROSE and OCTA-500.
- Anatomical values (capillary diameters, intercapillary distances, vessel length per area by plexus,
  FAZ area in healthy eyes) and instrument values (optical resolution, decorrelation algorithms): they
  belong to the other research passes; none is asserted here.
- That the VesSAP paper reports human inter-annotator F1 of about 0.8 in its final version; the
  preprint read here says only that annotators "disagreed substantially".
- That AngioVue's 3x3 mm scan has an optical lateral resolution of about 15-20 um, coarser than its
  9.9 um sampling.

