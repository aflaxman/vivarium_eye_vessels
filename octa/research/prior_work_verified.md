# Check of "Synthetic OCTA and pre-training: what has been done and what made it work"

Independent check of `prior_work.md`, made on 2 December 2026. Only what was opened in this checking
session counts: every paper was fetched again (arXiv, PubMed Central through the PubMed tools, the
publishers' or repositories' pages), every "own measurement" of the report was made again with new
scripts, and the two cloned repositories were compared with files fetched fresh from GitHub (36 files
of the OCTA-seg data set and 9 of the FRNet copy of OCTA-500: byte-identical; both clones are at the
commit that GitHub serves as HEAD).

Articles reached through PubMed are cited with their DOI. According to PubMed, their bibliographic data
and abstracts are as quoted here: Giarratano 2020 ([10.1167/tvst.9.13.5](https://doi.org/10.1167/tvst.9.13.5)),
Lo 2020 ([10.1167/tvst.9.2.38](https://doi.org/10.1167/tvst.9.2.38)),
Galdran 2022 ([10.1038/s41598-022-09675-y](https://doi.org/10.1038/s41598-022-09675-y)),
Brown 2024 ([10.1038/s41467-024-50911-y](https://doi.org/10.1038/s41467-024-50911-y)),
Alfauri 2026 ([10.1117/1.JMI.13.2.025501](https://doi.org/10.1117/1.JMI.13.2.025501)),
Manjaly 2026 ([10.1016/j.xops.2026.101416](https://doi.org/10.1016/j.xops.2026.101416)),
Luo 2026 ([10.1016/j.media.2026.103988](https://doi.org/10.1016/j.media.2026.103988)),
Enders 2019 ([10.1371/journal.pone.0210505](https://doi.org/10.1371/journal.pone.0210505)),
Holmen 2020 ([10.1001/jamaophthalmol.2019.4971](https://doi.org/10.1001/jamaophthalmol.2019.4971)),
Wang 2024 ([10.1080/02713683.2023.2296362](https://doi.org/10.1080/02713683.2023.2296362)),
Prentasic 2016 ([10.1117/1.JBO.21.7.075008](https://doi.org/10.1117/1.JBO.21.7.075008)),
Chen 2022 ([10.1364/BOE.458004](https://doi.org/10.1364/BOE.458004)).

## Verdict in short

- The report copies its sources accurately. Of 42 claims checked (the 30 that matter most and 12
  more), 35 are confirmed as written and 7 needed a correction of a value, an n, a provenance or the
  conclusion attached to them; eight further statements of the report's reasoning are corrected in
  section (b), which lists 15 corrections in all. No value was found that is absent from its
  source, none comes from an animal and is presented as human, and no device-specific image measure is
  presented as anatomy. The tables of Kreitner 2024, Menten 2022, OCTA-500, ROSE, Giarratano, OCTAGON,
  Galdran, FRNet, UniVG, SAM-OCTA, Hao, Wittmann, vesselFM, DeepVesselNet, SynthSeg and FreeCOS on
  which the report's targets and lessons rest were read again and agree digit for digit.
- The errors are in what the report concludes from the numbers, and in three of its own measurements'
  descriptions. The ones that change a design decision or a test:
  1. "Synthetic training beats the classical filters on all three sets" is false. On ROSE-1 the
     hand-made noise model scores 0.650 against Frangi 0.670 (the GAN ties at 0.670), and on the
     Giarratano labels a plain adaptive threshold and the OOF filter reach 0.86 in the data set's own
     paper, above every synthetic-data result (0.845).
  2. The human ceiling on capillary-level labels is not "Dice 0.67-0.74". Those two values come from
     three images of one study with unclear provenance; the kappa of 0.77 measured on the Giarratano
     ROIs corresponds to a Dice of about 0.86 (0.88 for the same grader twice). Kreitner's
     synthetic-only 0.845 is therefore already at the level of a second human grader.
  3. A label fraction (6.6% of pixels) cannot fix a calibre cut. The OCTA-500 labels are strokes about
     2.3 pixels wide at both samplings (22 um in the 3 mm set, 34 um in the 6 mm set) along about
     2.6-2.8 mm of centre line per mm^2. The simulator should match the labelled length and draw it
     with that stroke width; with Kreitner's own cut (radius > 9.9 um) their graphs have the right length
     (3.1 mm/mm^2) but 9.4% of lumen area.
  4. "Five labels are within 5 Dice points of full supervision" holds only inside UniVG's own
     re-implementations, which are 3-6 points below the published supervised values on the same
     labels (other test images, though); and its "+-5" is not shown to be a spread between draws of
     the five images.
  5. Kreitner's "FAZ radius" acts as a diameter in the public code (the sink-free circle has a
     diameter of 0.44 +- 0.04 mm), and "16 root stumps" against "N_trees: 8" is no disagreement (eight
     arterial and eight venous trees). Of the vessel length in Kreitner's public graphs 49.5% has the terminal
     radius, not 69.3% (69.3% is below 4 um).
- Missed sources that matter: results without any OCTA label obtained by adapting networks trained on
  fundus labels (AdaptDiff: ROSE 0.76, OCTA-500 6 mm 0.82, 3 mm 0.73; a fundus-trained network with no
  adaptation already gives 0.66-0.73); a 2026 comparison with the official splits (LSENet) that puts
  ROSE-1 SVC at 0.87-0.88, incompatible with the 0.71-0.79 of the papers the report uses; WOIVES, an
  open CC BY 4.0 wide-field OCTA vessel data set with inner-retina and outer-retina slabs and, for a
  subset, fundus photographs; LIFE, a label-free 3D retinal OCTA segmentation with manual 3D labels
  on one human volume; Holmen 2020 on
  artefact frequency (movement artefacts in 16% of 406 images, against 49% of 75 eyes in the report's
  source).

Section (a) repeats the report's table of targets with the corrections; (b) lists every correction with
before and after; (c) gives contrary evidence and missed sources; (d) says what remains uncertain and
how much it matters; (e) lists the 42 checked claims; (f) documents the measurements made here.

## (a) The table of targets, corrected

"Checked" is one of: confirmed, corrected, not checked, not accessible. A row can carry two verdicts
when part of it was corrected. Rows 24-28 were added by this check. "(checker)" marks a value measured or
derived in this session; the method is in section (f).

| # | Quantity | Value | Spread | n | Where in the retina | Method | Source and place | On the simulated graph | On the simulated image | Checked |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Fraction of pixels in the "large vessel" label, 3 mm | 0.066 | SD 0.009; range 0.044-0.094 | 200 eyes (about 160 normal) | 3x3 mm, fovea centred; maximum projection ILM-OPL | manual label, Optovue RTVue-XR, 304x304 px | OWN of the report, re-measured (0.0660 +- 0.0091); the ACC, SE and SP of OCTA-500 Table S4 imply 0.068 | NOT a lumen fraction and not enough to fix a calibre cut: see row 24. Choose the cut by labelled length (2.8-3.0 mm/mm^2) | draw the selected centre lines about 2.3 px wide (the label follows the bright footprint), then check that 6.6% results | value confirmed; recipe corrected |
| 2 | Same, 6 mm | 0.092 | SD 0.014; range 0.046-0.131 | 300 eyes (about 91 normal) | 6x6 mm, same projection | as row 1, 400x400 px | re-measured (0.0922 +- 0.0140); Table S4 implies 0.094 | as row 1; labelled length 2.6-2.7 mm/mm^2 | as row 1; the stroke is again about 2.3 px, that is 34 um: the higher fraction than in row 1 is an effect of the pixel size, not of anatomy | value confirmed; recipe corrected |
| 3 | Fraction of pixels labelled when every visible vessel is marked | 0.403 | SD 0.107 (n-1; the report's 0.106 divides by n); range 0.148-0.525 | 55 ROIs, 11 healthy participants aged 44-59 | 0.9x0.9 mm ROIs of the 3x3 mm field, superficial slab (ILM-IPL) | manual pixel label in ITK-SNAP by one rater | re-measured on a fresh download of doi 10.7488/ds/2729; policy in Giarratano 2020, Methods | superficial vessels only; labelled centre-line length 23-26 mm/mm^2 (row 24) | strokes of 1.6-1.7 px (15-17 um) | confirmed |
| 4 | Manual against model-assisted labels of one data set (ROSSA) | 0.105-0.109 against 0.122 | SD 0.017-0.019 (manual), 0.016 (assisted) | 3 x 100 manual; 618 assisted | field and slab not stated | manual; Segment-Anything-assisted | re-measured (0.1094, 0.1082, 0.1053; 0.1217) | - | the assisted labels are wider strokes (2 x area / perimeter 2.26 px against 2.07 px), which accounts for most of the 12% | confirmed |
| 5 | Agreement of two human graders on vessel pixels | Giarratano: kappa 0.77 between raters, 0.80 same rater twice. Lo: Dice 0.67 with accuracy 0.83 ("SCP"), Dice 0.74 with accuracy 0.69 (DVC) | Giarratano: every pair kappa > 0.7 | Giarratano: 20 ROIs for each comparison. Lo: THREE images by a second rater | Giarratano: superficial slab, 3x3 mm Optovue. Lo: DVC on averaged 6x6 mm PlexElite images; the "SCP" pair is the same as the one given for the 2x2 and 3x3 mm set of other instruments (its Table 5), and the 6x6 mm SCP ground truth was automated | pixel-wise | Giarratano 2020, Results; Lo 2020, Methods and Tables 3-5 | - | ceiling for a score against the Giarratano labels: kappa 0.77 at 40% prevalence is a Dice of about 0.86 (0.84-0.89 for prevalence 0.3-0.5), 0.88 for the same rater twice (checker). Lo's pairs correspond to kappa of about 0.56 and 0.35 (checker); they are weak evidence | Giarratano confirmed; Lo corrected |
| 6 | Agreement of two experts on the FAZ outline | Jaccard 0.83 (3 mm superficial), 0.72 (3 mm deep), 0.72 (6 mm superficial), 0.68 (6 mm deep); area r 0.93, 0.54, 0.68, 0.74 | - | 36 images per configuration (18 healthy subjects, both eyes) | fovea; superficial and deep slabs | manual outlines, Topcon Triton, 320x320 | Diaz 2019, Tables 3 and 5 | as in the report | as in the report | confirmed |
| 7 | Projected vessel length per area in Kreitner's public set | 57.6 mm/mm^2 | SD 1.0; range 50.6-60.8 | 500 graphs | 3x3 mm, both phases projected | sum of projected edge lengths / 9 mm^2 | re-measured (57.58 +- 0.98); 61.8 in 3D | as in the report. For scale: the labelled centre line of real superficial ROIs is 23-26 mm/mm^2 (row 24), 2.2 to 2.5 times less | - | confirmed |
| 8 | Share of that length by radius | < 4 um 69.3%; 4-6 um 16.4%; 6-10 um 9.0%; >= 10 um 5.3%; exactly the terminal radius 2.5 um: 49.5% | SD 0.3-0.4 points | 500 graphs | 3x3 mm | edge table | re-measured | as in the report | - | table confirmed; the report's sentence "69.3% has the terminal radius" corrected |
| 9 | Vessel-free centre of that set's labels | flood fill 0.366 mm^2, equivalent diameter 0.68 mm; 0.30 mm^2 (0.62 mm) when gaps up to 30 um are closed; largest vessel-free disc 0.52 mm in diameter; centre to nearest vessel 0.24 mm | SD 0.065 mm^2, 0.06 mm; disc SD 0.05 mm (range 0.40-0.63) | 100 labels | fovea, all vessels projected | flood fill; disc search (checker) | re-measured. The public code places no sinks inside a circle whose DIAMETER is N(0.44, SD 0.04) mm: it halves the configured "FAZ radius" (simulation_space.py) | as in the report | as in the report | value confirmed; parameter reading corrected |
| 10 | Supervised segmentation of large vessels, 3 mm | Dice 0.912 (clDice 0.940, accuracy 0.984), 5-fold nnU-Net; 0.9115 with 0.12 M parameters; official split: U-Net 0.9204, IPN-V2 0.9232 (OCTA-500 Table S4); U-Net 0.9102, FRNet 0.9080, best 0.9203 (LSENet Table 1, 2026) | standard error 0.001-0.002; SD 0.13 points | 200 images, 5-fold; 140 / 10 / 50 | as row 1 | - | Kreitner Table IV; Ning Table 1; added: OCTA-500 Table S4, LSENet Table 1 | - | upper reference | confirmed |
| 11 | Training without real labels, large vessels, 3 mm | Dice 0.841 (simulation and hand-made noise model only); 0.866 with a GAN that is trained on the unlabelled real images of the test domain; clDice 0.880, 0.916 | standard error 0.001-0.003 | 5 models | as row 1 | Kreitner's simulator, nnU-Net | Kreitner Table IV | - | the number to reach; 0.841 is the one that needs no real image | confirmed |
| 12 | Classical filters, large vessels, 3 mm | Frangi 0.807 (clDice 0.848); OOF 0.734 (0.785) | standard error 0.003-0.004 | 5-fold | as row 1 | threshold and minimal object size tuned per fold | Kreitner Table IV | - | the floor for this label | confirmed |
| 13 | Capillary-level labels: supervised / synthetic-only / filters | 5-fold (Kreitner): 0.907 / 0.845 (GAN 0.842) / OOF 0.812, Frangi 0.769; clDice 0.954 / 0.936 / 0.848. 30 / 25 split (Giarratano): U-Net and CS-Net 0.89 / - / OOF 0.86 and plain adaptive threshold 0.86 | standard error 0.002-0.006 | 55 ROIs | as row 3 | nnU-Net; U-Net, CS-Net | Kreitner Table IV; Giarratano Table 1 | - | the floor for this label is 0.86 (threshold or OOF as tuned by the data set's authors), which no synthetic-data result has reached | values confirmed; reading corrected |
| 14 | ROSE-1 superficial slab: supervised / synthetic-only | 0.7903 (68 k parameters), 0.7697 (OCTA-Net), 0.7116 (U-Net), 0.717 (nnU-Net, 5-fold) / 0.670 with GAN, 0.650 without; Frangi 0.670; COSFIRE 0.7517. A 2026 comparison reports 0.8675 (U-Net) to 0.8822 on "ROSE-1 SVC, official split" (LSENet Table 1) | - | 9 test images (30 / 9 subjects; 27 test images counts the three slabs together) | 3x3 mm SVC, Optovue | see (c) | Galdran Table 6; ROSE Table I; Kreitner Table IV; LSENet Table 1 | - | fix the label file and the split before comparing; the two groups of values cannot both refer to the same label | values confirmed; n corrected; best value disputed |
| 15 | Deep slab, centre-line labels, 3-px tolerance | supervised 0.6605 (U-Net), 0.7074 (OCTA-Net), 0.7082 (68 k parameters); COSFIRE 0.2405 | - | 9 test images | 3x3 mm DVC, Optovue | see (c) | ROSE Table II; Galdran Table 7 | as in the report | as in the report | values confirmed; n corrected |
| 16 | Five real labels, large vessels, 6 mm | U-Net 77.7 (clDice 85.0); nnU-Net 80.9 (86.9); "all labels" in the same code 83.0 / 85.8; Kreitner's set 80.8. Published U-Net with all labels on the official split: 89.11 (OCTA-500 Table S4), 88.13 (LSENet Table 1) | "+-" 5.5, 5.0, 4.2, 2.9: not defined in the paper; the same size for the fully supervised runs, so most likely between test images | 295 test images (the published values: 50) | as row 2 | 5-shot protocol, one draw as far as the paper says | UniVG Table 1, Table 8 (preprint) | - | anchor for a label-efficiency curve; five labels are 7-11 points below published full supervision (on other test images), not 5 | values confirmed; reading corrected |
| 17 | Gain from synthetic pre-training with a small real set | +2 Dice, +2 clDice (0.69 -> 0.71, 0.60 -> 0.62) | SD 0.01-0.02 | 5 splits; 32 real training images | ROSE-1 | U-Net | Menten Table 2 | - | still the only value of this kind for OCTA segmentation | confirmed |
| 18 | FAZ segmentation | supervised 0.951-0.984 (3 mm; 0.975-0.984 without the oldest network), 0.877-0.908 (6 mm) (SAM-OCTA Table 8); 0.940-0.978 and 0.814-0.901 over the eight baselines of OCTA-500 Table S8 (IPN-V2 0.9768, 0.9012); untuned Segment Anything 0.922, 0.780; unseen device 0.743 (U-Net), 0.811 (best) | SD 23 and 11 points on the unseen device | 50 and 50 test eyes in the OCTA-500 paper (not 100); 60 images of 20 eyes | fovea, inner-retina projection | see (c) | SAM-OCTA Table 8; OCTA-500 Table S8; Hao Table I | as in the report | as in the report | confirmed; n corrected |
| 19 | Artery / vein segmentation | Dice 0.908 / 0.897 (3 mm), 0.873 / 0.873 (6 mm) (IPN-V2); private 3 mm set 0.873 / 0.841 end to end, 0.963 / 0.961 given the vessel | the confidence interval of the report was not looked up again | 50 / 50 test eyes; 5 eyes | large vessels of the inner-retina projection | see (c) | OCTA-500 Tables S6-S7; Manjaly 2026, abstract | as in the report | as in the report | confirmed (interval not checked) |
| 20 | Human accuracy for artery / vein in a 3 mm field | 95.1% and 92.3%; kappa 0.84 (the abstract says "intra/inter-rater"); 97.15% for pseudo-third-order vessels | - | 465 vessels, 20 healthy eyes | 10 x 10 degrees, about 2.9 mm, Spectralis | two masked readers against fundus and NIR images | Alfauri 2026, abstract | - | as in the report | confirmed |
| 21 | Cues for artery / vein | no diameter difference (p = 0.261; OCTA-500 p = 0.442); intensity difference 1.45% (p = 0.277) and 1.63% in OCTA-500 (veins brighter, p < 0.0001) | - | 20 eyes; OCTA-500 | 3 mm field | labelled vessels | Alfauri 2026, abstract (the list of criteria was not opened again) | as in the report | - | confirmed |
| 22 | Vessel-density error caused by the segmentation method | 6% to 25% of the manual value; up to 11% between methods of equal Dice; FAZ area error 5% (U-Net) to 24% (OOF) | - | 25 test ROIs | as row 3 | density = vessel pixels / all pixels | Giarratano Tables 1-2, Discussion | as in the report | as in the report | confirmed |
| 23 | Image-model parameters used before (starting ranges) | Menten: projection for radius >= 10 um, scale 0.5; cuts U(2,5), shift U(0,5) px, whiteout U(0.5,1); background rate 0.01, one dilation, scale 0.33; floaters U(10,20) segments, opacity U(0.5,1), blur SD 10 px. Kreitner: 9x9 control grid, Beta parameters 10^(2b-1) with b ~ Beta(2,2), speckle weight 0.7, contrast exponent 0.7-1.3, down-sampling factor U(0.25,1) | - | - | - | - | Menten supplement, Algorithms 1-4 (page 13, read as image); Kreitner Sec. II-C1, III-C4; models/noise_model.py and configs at commit 9cdc313 | - | as in the report | confirmed |
| 24 | Labelled centre-line length per area and stroke width (added) | OCTA-500 3 mm: 2.98 mm/mm^2, stroke 22 um = 2.25 px; 6 mm: 2.72 mm/mm^2, 34 um = 2.26 px; Giarratano: 26.0 mm/mm^2, 15.5 um = 1.57 px. The estimator reads 6% (wide strokes) to 11% (thin strokes) too long on drawn lines, so about 2.8, 2.6 and 23 mm/mm^2 | SD 0.36, 0.35, 6.8 mm/mm^2; ranges 2.1-4.1, 1.7-4.2, 9.6-32.7 | 200, 300, 55 | as rows 1-3 | thinning of the label, chain-code length; width = area / length (checker) | public label files | length of the centre lines of the vessels that the label policy keeps | skeleton of the rendered label, same script | new; label-policy measures, not anatomy |
| 25 | Kreitner's graphs at their OCTA-500 cut (added) | radius > 9.9 um: 3.08 mm/mm^2 of length (5.3% of all), lumen area 9.4% of the image, mean lumen width 30 um; a cut of about 13 um would give 6.6% of area | area SD 0.5 points | 500 graphs (length), 40 (area) | 3x3 mm | union of lumens rasterised at 2.5 um (checker) | public graphs | - | their cut matches the real labels in length, not in area: their wide vessels are wider than the labelled strokes | new |
| 26 | No OCTA label at all, by adaptation from fundus labels (added) | Dice, AdaptDiff: OCTA-500 3 mm 72.7, 6 mm 81.9, ROSE 76.2 (target-trained "oracle" 87.6, 84.8, 78.7); fundus-trained network without adaptation 66.0, 73.2, 67.4; CycleGAN and CUT translation 15-40. Another method: OCTA-500 78.3, ROSE 75.3 | SD 2.6-7.6 | 200, 300, 30 images | large-vessel labels; ROSE subset of 30 | diffusion model conditioned on pseudo-labels; source DRIVE, STARE, HRF | arXiv:2410.04648, Table 2; arXiv:2604.01553, Table 1 | - | a baseline of the "no real OCTA label" kind that needs fundus labels, which this project can simulate | new |
| 27 | Frequency of artefacts, larger sample (added) | at least one artefact in 97.3% of images, severe in 53.5%; shadow 26.9%, defocus 20.9%, movement 16.0% | - | 406 images, 234 eyes, clinical-trial patients, several devices, 3 and 6 mm | macula | reading-centre grading | Holmen 2020, abstract | - | draw artefacts with wide priors; movement lines in something like 15-50% of images, not a fixed 49% | new |
| 28 | Usefulness of synthetic pre-training for classification (added; disease) | balanced accuracy for diabetic retinopathy on OCTA-500: 0.53 fine-tuned on real data alone (collapsed), 0.897 synthetic only, 0.913 synthetic then real; by number of synthetic pairs: 0.48 (1 k), 0.51 (10 k), 0.61 (25 k), 0.78 (50 k), 0.897 (75 k), 0.826 (100 k) | SD 0.02-0.06 where given | 189 test scans | en face OCTA | vision-language model on images from Kreitner's simulator and GAN | arXiv:2512.11060, Tables 1-2 (preprint) | - | for this task tens of thousands of synthetic images were needed, and more was not always better | new |

## (b) Corrections, before and after

1. Share of vessel length at the terminal radius (section 1.A and the summary).
   Before: "69.3% of the length has the terminal radius (2.5 um)".
   After: 49.5% (SD 0.3) of the projected length has radius 2.5 um; 69.3% has a radius below 4 um
   (parents of two terminals have 3.2-3.3 um under the exponents 2.9 and 2.55). Re-measured on all 500
   graphs. The report's own target table (row 8) had it right.

2. Root stumps (table of 1.A; section 3, item 4; summary).
   Before: "16 root stumps (paper); `N_trees: 8` in the config" listed as a disagreement.
   After: no disagreement. `generate_vessel_graph.py` builds an arterial and a venous forest, each with
   `N_trees` = 8 stumps: 16 in all.

3. Avascular zone of Kreitner's simulator (table of 1.A; target row 9; section 3, item 4).
   Before: "no oxygen sinks inside a circle of radius r_FAZ ~ N(0.45, 0.021) mm (Table I; config
   N(0.44, 0.04))", with the text's "0.35 mm in diameter" and the measured 0.68 mm left unexplained.
   After: Table I and the config do say "radius". But the public code multiplies the drawn value by
   0.5 when it builds the mask from which sinks are sampled (`simulation_space.py`), so the sink-free
   circle has a diameter of N(0.44, 0.04) mm, the second number being a standard deviation
   (`numpy.random.normal`). The labels agree with that reading: the largest vessel-free disc is
   0.52 +- 0.05 mm in diameter and the nearest vessel is 0.24 +- 0.03 mm from the centre. The flood-fill
   area of the report (0.366 mm^2, equivalent diameter 0.68 mm) is confirmed; it is larger because the
   zone is ragged, and it shrinks to 0.30 mm^2 when gaps of up to 30 um between twig ends are closed.
   Bifurcations are made less likely within twice the configured value (0.88 mm) of the centre, the
   more so the nearer the centre.

4. Slab thickness and what Table I's lengths mean (table of 1.A; summary: "3 x 3 x 0.039 mm slab").
   Before: "3 x 3 x 1/76 mm slab; repository config 1 x 1 x 0.0131 units of 3 mm (= 39 um)".
   After: the paper prints 3 x 3 x 1/76 mm^3, which read literally is 13 um; the repository's README
   and config give 1/76 of the 3 mm side, 39 um. The nodes of the published graphs span 91 +- 6 um in
   depth (-25 to +66 um), more than either. Also: the lengths of Table I are starting values. Every
   distance parameter is divided by 1 + 0.02 t as the growth proceeds (Sec. II-A4; the terminal segment
   length is held at 0.04 mm), so, if the factor starts again with each phase as it does in the public
   code, the sink spacing at the end of the dense phase is about 0.015 mm (paper) or 0.017 mm
   (config), not 0.045 or 0.0675 mm. Do not read them as capillary spacings.

5. Synthetic training against classical filters (section 1.A after the results table; 1.D; summary).
   Before: "Synthetic training beats the classical filters on all three sets once a noise model is
   used"; "above every classical filter".
   After: true on OCTA-500 (0.841 against Frangi 0.807). On ROSE-1 the hand-made noise model gives
   0.650 and the adversarial one 0.644, below Frangi 0.670; only the GAN ties (0.670 +- 0.005 against
   0.670 +- 0.003); in clDice the synthetic networks are ahead (0.656-0.666 against 0.601). On the
   Giarratano labels the synthetic network (0.845) is above Kreitner's own OOF (0.812) but below the
   OOF and the plain adaptive threshold of the data set's paper (both 0.86 on the 25 test ROIs).
   On ROSE-1 SVC a COSFIRE filter scores 0.7517 in the data set's paper (other split).

6. Distance to supervised training (1.A; 1.D).
   Before: "5 points of Dice (OCTA-500, ROSE-1) to 6 points (Giarratano) below supervised".
   After: that is the GAN variant (4.6, 4.7, 6.5), which needs unlabelled real images of the test
   domain. Simulation with the hand-made noise model alone is 7.1, 6.7 and 6.2 points below.

7. Agreement between human graders in Lo 2020 (1.C; target row 5; lesson 6; summary).
   Before: "Dice 0.67 (superficial) and 0.74 (deep) on 6x6 mm PlexElite images"; "Lo: n not stated".
   After: "A second trained rater segmented three images to obtain inter-rater metrics" (Methods):
   n = 3. That sentence stands in the paragraph on the deep-complex labels, which were made on
   averaged images by thresholding (Otsu) and manual correction. The superficial pair (accuracy 0.8300,
   Dice 0.6700) is printed identically for the 6x6 mm set (Table 3) and for the older 2x2 and 3x3 mm
   set of other instruments (Table 5), while the 6x6 mm superficial ground truth was automated
   (Table 2); so it is not shown that it was measured on 6x6 mm PlexElite images. The paper calls the
   inter-rater values "a representative number".

8. The ceiling for scores against capillary-level labels (1.C last paragraph; lesson 6; summary).
   Before: "human-human Dice 0.67-0.74 and kappa 0.77 at capillary level" used as one ceiling.
   After: these are two different levels. With equal label fractions p for both graders,
   Dice = 1 - (1 - kappa)(1 - p). For the Giarratano ROIs (p = 0.40) kappa 0.77 is a Dice of about 0.86
   and the same grader twice (0.80) about 0.88; Lo's two pairs correspond to kappa of about 0.56 and
   0.35. (Derived here; the second grader's masks are not published.) For labels of the Giarratano
   kind the ceiling is about 0.86-0.88: supervised networks (0.89-0.91) fit one grader's style, and
   Kreitner's 0.845 without any label is within 2 points of a second human.

9. Five labelled images (1.D; lesson 13; Experiment 2; summary).
   Before: "with five labelled images a U-Net is within 5 Dice points of full supervision"; "the
   spread at k = 5 is about +-5 Dice (UniVG), use at least five draws".
   After: the values are confirmed (77.70 +- 5.45; 80.88 +- 4.99; all labels 83.01 +- 4.21 and
   85.77 +- 2.89). But "all labels" in that code is 3 to 6 points below the published supervised
   values on the same labels (89.11-89.31 in OCTA-500 Table S4; 88.13 for a U-Net in LSENet Table 1;
   those are scored on the 50 official test images, UniVG on 295), so five labels are 7 to 11 points
   short of published full supervision. The paper does not say what "+-" is;
   the fully supervised rows carry the same size of spread, so it is most likely the spread between
   test images. Repeated draws of the k images are still good practice, but UniVG is no evidence for
   their spread.

10. ROSE-1: test-set size and best value (1.C; target rows 14-15; "remembered" list).
    Before: "27 test images (9 subjects)" for the superficial and for the deep slab; best supervised
    value 0.7903; remembered: "recent networks report about 0.77-0.80 on ROSE-1 SVC".
    After: 27 test images are the three slabs together; each slab has 9. A 2026 comparison that states
    the official split (27 / 3 / 9 images) reports 0.8675 for a plain U-Net and 0.8822 for the best
    network on ROSE-1 SVC (LSENet Table 1), against 0.7116 for a U-Net in the data set's own paper and
    0.717 for Kreitner's nnU-Net. A U-Net cannot be 15 points apart on the same labels: the two groups
    must use different label files or scoring. It cannot be settled without the (restricted) data.

11. The recipe of target rows 1-3 (also Experiment "Common set-up" and the summary's lesson on labels).
    Before: "area of the union of the lumens of vessels above a calibre cut ...; find the cut that
    gives 0.066".
    After: the label is a set of strokes, not lumens. In OCTA-500 the strokes are about 2.3 px wide at
    both samplings (22 um at 9.9 um per pixel, 34 um at 15 um per pixel) and the labelled centre line
    is about as long per area in both sets (2.6-3.0 mm/mm^2); the higher fraction of the 6 mm set
    (9.2% against 6.6%) is the pixel size. Fix the cut by the labelled length and the stroke by the
    width in pixels; the pixel fraction then follows and serves as a check. Kreitner's cut of 9.9 um
    reproduces the length in Kreitner's graphs (3.1 mm/mm^2) while their lumen area is 9.4%.

12. The 6 mm test set of the FAZ and artery/vein rows (target rows 18-19).
    Before: "50 / 100 test eyes".
    After: 50 and 50 in the OCTA-500 paper (IDs 10251-10300 and 10451-10500). 100 is the test set of
    the FRNet repository's 180 / 20 / 100 split, which those tables do not use.

13. The disease preprint (1.B).
    Before: "a vision-language model trained on 100,000 synthetic pairs reaches 89.67% balanced
    accuracy on real OCTA".
    After: 89.67% is the row for 75,000 pairs (Table 2; it is the model of Table 1); with all 100,000
    it is 82.62%. Below 25,000 pairs the model is at chance.

14. "Few synthetic eyes are needed" (lesson 11; summary).
    Before: stated as general.
    After: supported for segmentation by two studies (Menten: 32 to 3,200 images, Dice 0.54 to 0.57;
    FreeCOS: 15 to 150, 0.629 to 0.661). Not general: the classification study above needed tens of
    thousands, and vesselFM used 500,000 randomised pairs.

15. "No synthetic-data result exists for FAZ, artery/vein, plexus or depth labels" (1.E, 3; summary).
    After: still true for simulation-based training as far as the searches of both passes go. But
    label-free results of other kinds exist and were missed: adaptation from fundus labels (row 26)
    and a self-supervised 3D segmentation of foveal OCTA volumes (LIFE; section (c)).

Small things: the Giarratano SD is 0.107 with n - 1 (0.106 with n); the "68 k" parameters of the
cascade of Galdran 2022 are given as "about 70,000" (fine); Menten's fine-tuning row is "Synthetic +
finetuning, 352" in the paper, the split into 320 + 32 is the report's reading (plausible).

## (c) Contrary evidence and missed sources

Results without OCTA labels that the report does not have

- AdaptDiff (Hu et al., arXiv:2410.04648, October 2024; Table 2 read). A network trained on fundus
  labels (DRIVE, STARE, HRF; green channel, contrast-equalised and inverted) is applied to OCTA to
  make pseudo-labels; a diffusion model conditioned on those learns to draw OCTA images from vessel
  masks; the network is fine-tuned on the drawn pairs. Dice in %: OCTA-500 3 mm 72.73 +- 5.34, 6 mm
  81.94 +- 2.76, ROSE (30 images) 76.15 +- 2.55; trained on the target labels 87.61, 84.78, 78.74; the
  fundus-trained network with no adaptation 65.97, 73.16, 67.41; CycleGAN 31.97, 37.47, 16.05 and CUT
  28.44, 39.82, 14.87 (their generated images "are not well correlated with the label"; hallucinated
  vessels are shown). What it means here: (i) the large-vessel task transfers from fundus labels to
  two thirds of the way without any OCTA knowledge, so a fundus-trained network is a baseline that
  any OCTA simulator must beat; (ii) on OCTA-500 3 mm Kreitner's simulation (0.841) is far ahead of
  this route (0.727), on ROSE the route is ahead (0.76 against 0.65-0.67; other split); (iii) a second
  study in which unconstrained GAN translation destroys the labels.
- arXiv:2604.01553 (April 2026; Table 1 read), fundus (FIVES) to OCTA without target labels: Dice
  78.33% on OCTA-500 (450 images, 3 and 6 mm together) and 75.28% on ROSE (30); its "baseline" without
  adaptation is 6.56% and 11.89%, in contradiction with AdaptDiff's 66-73% for the same idea, so the
  no-adaptation number depends strongly on preprocessing.
- LIFE (Hu et al., MICCAI 2021, arXiv:2107.04282; method and results read). Self-supervised 3D vessel
  segmentation of human foveal OCTA volumes (depth slices from the ganglion cell layer to the inner
  plexiform layer), no manual label in training; tested against three manually labelled vessel trees
  in one human volume: Dice 0.7736, more than 0.20 above Otsu, k-means, Frangi and OOF. It shows that
  manual 3D labels of retinal OCTA exist only at this scale (one region of one eye).
- BioVessel-Net and RetinaMix (arXiv:2509.23617, September 2025; parts read), from the group of
  X-GAN: again Dice above 99% on OCTA-500 and ROSE for an "unsupervised" method; not usable as a
  benchmark for the reason the report gives for X-GAN. It announces a data set "RetinaMix" (550 images,
  2D and 3D, 250 subjects, Intalight device); access was not checked.

Supervised reference values that contradict or sharpen the report's

- LSENet (arXiv:2605.20651, May 2026; Table 1 and the experimental section read), official splits,
  mean +- SD over runs, Dice in %: OCTA-500 3 mm U-Net 91.02, FRNet 90.80, DGNet 91.26, LSENet 92.03;
  6 mm 88.13, 87.59, 88.17, 89.14; ROSE-1 SVC (27 / 3 / 9) U-Net 86.75, OCT2Former 87.78, FRNet 85.86,
  LSENet 88.22; ROSSA (240 / 10 / 50 of the manual labels) 90.60 to 91.59. It confirms the report's
  OCTA-500 references and contradicts its ROSE-1 ones (correction 10). It also shows how much a
  "U-Net" varies between papers on the same labels: 3 mm 92.04 (OCTA-500 paper, whose U-Net is fed
  several projection maps), 91.02 (LSENet), 90.68 (SAM-OCTA Table 8), 88.35 (Ning); 6 mm 89.11,
  88.13, 88.76, 85.03, and 83.01 in UniVG (other test images). Compare only numbers produced by the
  same code.
- SAM-OCTA Table 7 (in a source the report has): on "ROSE" (subset not stated in the parts read) Dice
  0.8305-0.8435 for vessels and 0.9495-0.9717 for the FAZ after fine-tuning. Another ROSE value far
  above 0.79.
- The ACC, SE and SP columns of OCTA-500 Table S4 imply a label prevalence of 6.8% (3 mm test set)
  and 9.4% (6 mm test set): an independent confirmation of the report's label fractions.

Data sets that the report does not list

- WOIVES (arXiv:2609.12574, September 2026; Zenodo record 10.5281/zenodo.21904672, open, CC BY 4.0,
  2.4 GB; README read). TowardPi swept source, 400 kHz, axial resolution 3.8 um, lateral 10 um,
  24x20 mm in one scan, images of 1536x1280 px (15.6 um per pixel); 206 eyes of 152 participants,
  emmetropic to highly myopic, severe retinal disease excluded; vessel labels on the superficial image
  only, as soft maps (five junior ophthalmologists working with a Segment-Anything model, averaged,
  corrected by two seniors); also 160 "deep retina" and 160 "full retina" OCTA images, choroidal
  images, 63 colour photographs, 128 SLO images, biometry. Mind the names: its "superficial retina" is
  the whole inner retina (ILM to OPL, both plexus complexes) and its "deep retina" is the slab from
  the OPL to Bruch's membrane, the outer retina, where a healthy eye has no vessels and the image
  shows projection artefacts. Supervised Dice about 89.8%, clDice 92.0%. Why it matters: it is the
  second vessel-labelled OCTA set after Giarratano that may be redistributed; its outer-retina images
  of the same eyes are real examples of projection artefacts without anything else; for a subset the
  fundus photograph is there, from which artery and vein can be decided; its soft labels carry the
  disagreement of five annotators. Limits: wide field (15.6 um per pixel, not a 3 mm scan),
  model-assisted labels, larger vessels only, many myopic eyes, no separate superficial and deep
  plexus images.
- The OCTA-500 paper's Table 1 (opened here) describes FAZID as 304 subjects, three groups including
  healthy, 6x6 mm, 420x420 px; that confirms the search-result description that the report kept in
  its "remembered" list.
- Freqformer (arXiv:2411.11189, IEEE TBME 2025; abstract read): 3D reconstruction of human retinal
  vasculature from single OCTA scans, trained with volumetrically merged scans as ground truth; a
  possible source of clean 3D reference volumes. Not examined further.

Artefacts

- Holmen et al. 2020 (abstract): 406 images of 234 eyes from multicentre trials, read at a reading
  centre, 3 and 6 mm scans of several commercial systems: at least one artefact in 97.3%, severe in
  53.5%; shadow 26.9%, defocus 20.9%, movement 16.0%; the prevalence did not differ between systems.
  The report's source (Enders 2019, 75 eyes, one device, confirmed here) has motion artefacts in 49%.
  Neither is a healthy cohort. Use both as the ends of a prior.
- Wang et al. 2024 (abstract): ultra-wide swept-source scans, 70 eyes, 98.6% with at least one
  artefact, loss of signal in 90%. Wide field; of little use for a 3 mm simulator.

Agreement between graders

- No further two-grader Dice or kappa for OCTA vessel labels was found (PubMed and web searches).
  Prentasic et al. 2016 (abstract only): 80 foveal images of 12 healthy eyes on a prototype
  instrument; the network's accuracy of 0.83 against manual labels is called "comparable" to the
  inter- and intra-rater accuracies. Lo 2020 comes from the same laboratory and its "inter-rater
  accuracy 0.8300" for the superficial plexus may be this older measurement; that is a guess.
- No two-grader Dice for the FAZ beyond OCTAGON was found.

Artery and vein

- AV-Net (Alam et al., arXiv:2006.03742; results read): 6x6 mm OCT and OCTA, 50 subjects (20
  controls, 30 with diabetic retinopathy), accuracy 86.75%, mean IoU 70.72%, F1 82.81%. Lower than
  the OCTA-500 baselines the report lists; it fits the picture.

Pre-training

- arXiv:2512.11060 (Tables 1-2 read; the report had the abstract): see row 28 and correction 13. It
  is the second OCTA result on pre-training with simulated images, for classification, with disease.
- DCSS-Net (Chen 2022): PubMed Central returns no full text; its numbers stay unknown.

## (d) What remains uncertain, and how much it matters for a simulation

1. Which label and which scoring the ROSE-1 numbers refer to (0.71-0.79 or 0.86-0.88). Matters only
   if ROSE is used (the deep-slab test of Experiment 3). Until the files are in hand, compare a
   simulated-data result on ROSE only with a network trained on the real labels in the same code.
2. The human ceiling on capillary-level labels. Two measurements exist: kappa 0.77 on 20 ROIs
   (Dice about 0.86, derived) and Dice 0.67-0.74 on three images of unclear provenance. It matters for
   reading Experiment 1 b: a synthetic-only network at 0.84-0.86 on the Giarratano ROIs is as good as
   that label can tell, and further gains should be looked for in clDice, in the density error and in
   the FAZ area, not in Dice. The second grader's masks are not public, so this cannot be improved
   here.
3. What the labelled centre line is, anatomically. The lengths of row 24 (2.6-3.0 mm/mm^2 for "large
   vessels", 23-26 mm/mm^2 for "all visible vessels" of the superficial slab) are properties of
   graders and of an instrument with 10 um pixels; how they relate to the true length of arterioles,
   venules and capillaries must come from the anatomy pass. It matters much: it decides the calibre
   cut and how many of the simulated capillaries a "capillary-level" label should keep. The skeleton
   estimator used here reads 6-11% long on drawn lines; in a dense mesh its bias was not measured.
4. Healthy against diseased in the label statistics. The 3 mm set of OCTA-500 has 20% diseased eyes
   and the 6 mm set 69.7%; the per-eye diagnosis is not in the files that are public without the
   password. The fractions and lengths of rows 1, 2 and 24 are for the mixed sets. Probably a small
   effect at 3 mm, unknown at 6 mm.
5. How much synthetic pre-training helps when a few real labels exist: still one value for 2D OCTA
   segmentation (+2 Dice, 32 real images, within one SD). The five-label anchor is weaker than the
   report says (correction 9), so there is more room than "2 points", but nobody has measured it.
   This is what Experiment 2 would establish; it remains the most informative experiment.
6. Whether a randomised hand-made image model is enough. Kreitner: the GAN adds 2.5, 2.0 and -0.3
   points. AdaptDiff and Kreitner's Table VII agree that unconstrained translation ruins labels.
   Nothing new; a CPU project loses at most 2.5 points on large-vessel labels.
7. Frequency and strength of artefacts in healthy eyes: 16% to 49% for movement artefacts in patient
   cohorts, nothing for healthy cooperative subjects. It matters little if the strengths are drawn at
   random down to zero, as the report recommends.
8. Depth. No public retinal OCTA set with verified manual 3D vessel labels was found by either pass
   (Luo 2026 announces one; only its abstract was read). Tests of depth stay indirect: superficial and
   deep slabs of the same eyes (ROSE-1, on request), the layer surfaces of OCTA-500 (password), three
   vessel trees in LIFE's one volume; for projection artefacts alone, the outer-retina images of
   WOIVES (open).
9. Baselines must be run locally. Thresholding and OOF reach 0.86 on the Giarratano ROIs when tuned by
   that data set's authors and 0.81 when tuned by Kreitner; a fundus-trained network reaches 0.07 to
   0.73 on OCTA-500 depending on preprocessing. Published filter and transfer numbers are not floors
   one can rely on.
10. Not opened in this check, so neither confirmed nor refuted: the list of artery/vein criteria in
    Alfauri 2026 and Table 1 with confidence intervals in Manjaly 2026 (only the abstracts were read;
    all numbers the report uses are in them), the data-set sections of OCTA-25K-IQA-SEG, DRAC and
    Soul, the numbers of VAMAE and X-GAN (which the report sets aside), TransPro, Badhon 2025, Shaffer
    2025, Zhang 2020, Li 2024 (Opt Express), Coronado 2023, Schneider 2012, Todorov 2020, the
    block-and-channel layout of FRNet-base, and Rauch and Harders 2021.

## (e) The claims checked

The 30 chosen as most consequential (numbers that become parameters, targets or references):

| # | Claim | Opened | Verdict |
|---|---|---|---|
| 1 | Kreitner Table IV, OCTA-500: supervised 0.912 / 0.940 (accuracy 0.984); Frangi 0.807 / 0.848; OOF 0.734 / 0.785; Menten's data 0.765 / 0.779; no noise model 0.734 / 0.731; noise model 0.841 / 0.880; adversarial 0.842 / 0.883; GAN 0.866 / 0.916 | arXiv:2306.10941v2, HTML | confirmed |
| 2 | Kreitner Table IV, Giarratano: 0.907 / 0.954; Frangi 0.769 / 0.833; OOF 0.812 / 0.848; Menten 0.638 / 0.791; 0.781 / 0.808; 0.845 / 0.936; 0.841 / 0.932; 0.842 / 0.929 | same | confirmed |
| 3 | Kreitner Table IV, ROSE-1: 0.717 / 0.700; Frangi 0.670 / 0.601; OOF 0.594 / 0.559; Menten 0.591 / 0.615; 0.613 / 0.546; 0.650 / 0.656; 0.644 / 0.654; 0.670 / 0.666; and the conclusion that synthetic training beats the filters on all three sets | same; Giarratano Table 1 | values confirmed; conclusion corrected (b5) |
| 4 | Kreitner Table V: 0.734, 0.805, 0.819, 0.836, 0.841 | same | confirmed |
| 5 | Kreitner Table VI: 0.765 / 0.591 / 0.638; 0.792 / 0.593 / 0.777; 0.776 / 0.603 / 0.578; 0.866 / 0.670 / 0.842 (+13.9 and +2.7 from the new simulation) | same | confirmed |
| 6 | Kreitner Table VII: CycleGAN 0.852 / 0.818 / 0.826; NICE-GAN 0.336 / 0.358 / 0.391; CUT 0.845 / 0.833 / 0.820; own 0.836 / 0.866 / 0.826 | same | confirmed |
| 7 | Kreitner Table I and Sec. II-A: terminal radius 2.5 um; exponents 2.55 / 2.9; 16 stumps; iterations 100 / 100; sinks 1000 / 2000; segment 0.1 / 0.04 mm; spacing 0.135 / 0.045; perception 0.2925 / 0.0975 mm, 50 / 90 degrees; r_FAZ ~ N(0.45, 0.021); "about 0.35 mm in diameter"; more than 10,000 nodes in under a minute; 8 hours for Menten | same | confirmed as printed; reading corrected (b2, b3, b4) |
| 8 | Repository config: FAZ_radius_bound 0.44 / 0.04; N_trees 8; I 100 / 150; N 2000 / 2000; eps_s 0.135 / 0.0675; delta 0.2925 / 0.14625; slab 1 x 1 x 0.0131; param_scale 3; MIT licence; 500 images, labels, graphs | raw files at commit 9cdc313, fetched fresh | confirmed |
| 9 | Label definition: label at 1216x1216 for a 304x304 image; r > 10 um for OCTA-500; config min_radius [0, 0.0033], [0, 0.0015], [0, 0] (image keeps all vessels) | paper Sec. II-B, III-B; configs | confirmed |
| 10 | Kreitner image model and training: 9x9 control points, Beta parameters 10^(2b-1), weights 1 / 0.7 / 0.3, exponent 0.7-1.3, factor U(0.25,1); 3 ascent steps, lr 1e-3; ResNet generator with 9 blocks, 70x70 PatchGAN, 50 epochs, dropout U(0, 0.02); 500 images, 30 epochs, batch 4, lr 1e-4, Dice + BCE, objects under 160 px removed, rotation +-10 degrees | paper Sec. II-C, III-C; noise_model.py; config | confirmed |
| 11 | Menten Tables 1-2: real 0.69 / 0.60; synthetic 0.54, 0.56, 0.57 (clDice 0.47, 0.48, 0.49) for 32, 320, 3,200 images; fine-tuned 0.71 / 0.62; CE-Net 0.59 / 0.51 | arXiv:2207.11102v1, PDF | confirmed |
| 12 | Menten Table 3: 0.56 / 0.48 / AUC 0.83; without vessel simulation 0.53 / 0.45 / 0.80; without augmentations 0.52 / 0.47 / 0.70 | same | confirmed |
| 13 | Menten supplement Table 4: r_min 2.25 / 1.5 um; r_prune 1.5 / 1.0; r_initial 22.5; volume 3200 x 3200 x 64 um; theta_c 1.025; theta_p 0.90; m_b 16 / 12; lambda_g 1.00 / 0.25; exponent 3.0 / 2.5 | same | confirmed |
| 14 | Menten Algorithms 1-4 (values of row 23) | page 13 rendered and read | confirmed |
| 15 | OWN: OCTA-500 label fractions 0.066 +- 0.009 (n = 200) and 0.092 +- 0.014 (n = 300) with ranges | label files, new script | confirmed |
| 16 | OWN: Giarratano fraction 0.403 +- 0.106, range 0.148-0.525 (n = 55) | fresh download from DataShare | confirmed |
| 17 | OWN: ROSSA 0.105-0.109 manual, 0.122 model-assisted | label files | confirmed |
| 18 | Giarratano 2020: 55 ROIs, 11 participants aged 44-59, ILM-IPL, 30 / 25; kappa 0.80 and 0.77 on 20 ROIs each; Table 1 (0.86, 0.83, 0.77, 0.86, 0.83, 0.89, 0.89; density error 6-25%); Table 2 (FAZ error 5% and 24%) | PubMed Central full text | confirmed |
| 19 | Lo 2020: inter-rater Dice 0.67 and 0.74 on 6x6 mm PlexElite images; networks 0.8060 / 0.8586 / 0.8618 and 0.6469 / 0.8065 / 0.8139 | PubMed Central full text | values confirmed; n and provenance corrected (b7) |
| 20 | Diaz 2019: Jaccard 0.83, 0.72, 0.72, 0.68; r 0.93, 0.54, 0.68, 0.74; 144 healthy and 24 diabetic images; Triton; 320x320 | arXiv:1811.10374 | confirmed |
| 21 | OWN: Kreitner graphs: 13,619 +- 226 edges; 57.6 +- 1.0 mm/mm^2; shares by radius; maximum radius 54 um; depth extent 91 +- 6 um; label fraction 35.1 +- 0.5%; "69.3% at the terminal radius" | 500 graphs, 100 labels, new scripts | confirmed except the last item, corrected (b1) |
| 22 | OWN: vessel-free centre 0.366 +- 0.064 mm^2, equivalent diameter 0.68 +- 0.06 mm (n = 100) | 100 labels, new script | confirmed; qualified (b3) |
| 23 | OCTA-500: 500 subjects, one eye each; 3 mm 200 (20% diseased, 33.12 +- 16.17 y), 6 mm 300 (69.7%, 49.18 +- 17.28 y); 304x304x640 and 400x400x640; RTVue-XR 70 kHz 840 nm, SSADA; labels on the ILM-OPL maximum projection; large vessels by hand; capillary label by two networks; artery/vein with networks where no photograph; FAZ; splits 240 / 10 / 50 and 140 / 10 / 50; no grader agreement | arXiv:2012.07261, PDF | confirmed |
| 24 | OCTA-500 Tables S4-S8 (large vessel, capillary, artery, vein, FAZ baselines) | same | confirmed |
| 25 | ROSE: 117 images of 39 subjects (26 Alzheimer's, 13 controls); labels; ROSE-2; splits; 3-px tolerance; Tables I-IV; AngioVue projection-artefact removal | arXiv:2007.05201 | confirmed |
| 26 | Galdran 2022, Tables 6-7: 79.03, 78.47, 70.82, 69.70; about 34 k and 70 k parameters | PubMed Central full text | confirmed |
| 27 | Ning 2024, Table 1: 0.12 M parameters, 91.15 +- 0.13, 88.85 +- 0.09, U-Net 88.35 / 85.03; ROSSA description and split | arXiv:2309.09483; repository README | confirmed |
| 28 | UniVG Table 1 and Table 8, and what the report concludes from them | arXiv:2604.10737 | values confirmed; reading corrected (b9) |
| 29 | SAM-OCTA Table 8 and Hao 2022 Table I (FAZ and vessel references; unseen device) | arXiv:2310.07183; arXiv:2208.10745 | confirmed |
| 30 | Alfauri 2026 and Manjaly 2026 (accuracy 95.1% and 92.3%, kappa 0.84, 465 vessels, 20 eyes; p = 0.261; 1.45%; Dice 87.3 / 84.1 and 96.3 / 96.1) | PubMed abstracts | confirmed |

Twelve more that were checked: Wittmann 2024 Table 1 (confirmed); vesselFM Tables 2-4 (confirmed);
Tetteh 2020 Tables I-III (confirmed); SynthSeg Sec. 5.2 (confirmed); FreeCOS Tables 1, 5, 6
(confirmed); Brown 2024 (Dice 0.35, SD 0.12; sensitivity 87.1%; 0.67%; FID 3.06; 43 images; exponent
2.4 +- 0.11; confirmed; the paper itself calls 135 and 151 um "radii" in one place and "diameters" in
another); Enders 2019 abstract (confirmed); arXiv:2608.15626 (confirmed); Chollet 2024 and clDice
(confirmed); licences and access of OCTA-seg, FRNet, Giarratano, OCTA-500, ROSE, OCTA-25K (confirmed);
arXiv:2512.11060 (corrected, b13); the 6 mm test-set size in rows 18-19 (corrected, b12).

Counts: 42 checked; 35 confirmed as written; 7 corrected (claims 3, 7, 19, 21 and 28 of the thirty,
and two of the further twelve). Section (b) holds 15 corrections because several concern the report's
reasoning or its target table and not one quoted claim (b6, b8, b10, b11, b14, b15). Not in the
source: nothing as a number; as a reading, that UniVG's "+-" is a spread between draws of five
training images. Not accessible: the full text of DCSS-Net (PubMed Central returns none); the ROSE
label files and the full OCTA-500 labels (restricted), so the label variants behind the ROSE-1
numbers and the capillary, artery/vein and FAZ label statistics could not be examined.

## (f) Measurements made in this check

Scripts are in `verify_prior_work/scripts/` next to this file, downloads in `verify_prior_work/dl/`,
outputs in `verify_prior_work/out/`; all were run with `python3 -I` on files treated as data.

- `kreitner_graphs.py`: the 500 graph files (coordinates in units of 3 mm). Edges 13,619 +- 227;
  projected length 57.58 +- 0.98 mm/mm^2 (50.58-60.84); in 3D 61.81; shares of length below 4 um
  0.6925, 4-6 um 0.1645, 6-10 um 0.0904, from 10 um 0.0526, at 2.5 um 0.4951, above 9.9 um 0.0535,
  above 4.5 um 0.2353; radius median 2.5 um, 95th percentile 8.87, 99th 16.28, maximum 54.3 (mean of
  the maxima 37.9); depth of the nodes -25.4 to +65.6 um on average, extent 91.0 +- 6.4 um.
- `kreitner_labels.py`: the first 100 labels (1216x1216, two grey levels). Vessel fraction
  0.3514 +- 0.0045. Background component at the image centre 0.3663 +- 0.0648 mm^2 (0.2035-0.5535),
  equivalent diameter 0.680 +- 0.060 mm; restricted to background farther than 2, 4 and 6 px from any
  vessel and grown back: 0.329, 0.311, 0.304 mm^2. Largest vessel-free disc with its centre within
  0.3 mm of the image centre: diameter 0.519 +- 0.049 mm (0.398-0.628). Centre to nearest vessel
  0.241 +- 0.025 mm.
- `kreitner_label_at_cut.py`: union of the lumens above a radius cut at 1216 px, first 40 graphs:
  9.9 um 0.0939 +- 0.0054; 12 um 0.0738; 14 um 0.0595; 16 um 0.0491; 4.5 um 0.2072 +- 0.0048.
- `label_fraction.py`: OCTA-500 3 mm 0.0657 +- 0.0086 (train, 140), 0.0623 (val, 10), 0.0675 +- 0.0101
  (test, 50), all 0.0660 +- 0.0091 (0.0440-0.0942); 6 mm 0.0925, 0.0897, 0.0921, all 0.0922 +- 0.0140
  (0.0460-0.1309); ROSSA 0.1094, 0.1082, 0.1053 (manual), 0.1217 +- 0.0159 (assisted); Giarratano
  0.4030 +- 0.1069 (0.1479-0.5247). Twice the area over the perimeter (4-neighbour edges), a proxy of
  stroke width: 2.0 px (OCTA-500), 2.07 (ROSSA manual), 2.26 (ROSSA assisted), 1.70 (Giarratano).
- `label_length.py`: thinning (Zhang-Suen) and chain-code length. OCTA-500 3 mm 2.98 +- 0.36 mm/mm^2
  (2.10-4.05), stroke 22.2 +- 1.6 um; 6 mm 2.72 +- 0.35 (1.67-4.18), 33.9 +- 2.7 um; Giarratano
  25.97 +- 6.82 (9.56-32.71), 15.5 +- 0.8 um, with 0.898 mm for 91 px. On randomly drawn straight
  strokes the script returns 1.06 (width 2.25 px), 1.06 (3.5 px) and 1.11 (1.6 px) times the true
  length.
- Code reading for corrections 2-4 (no code copied): `vessel_graph_generation/greenhouse.py`,
  `simulation_space.py`, `forest.py`, `generate_vessel_graph.py`, `models/noise_model.py` of
  github.com/TUM-AIMED/OCTA-seg at commit 9cdc3137.
- Derived: Dice from kappa with equal label fractions, Dice = 1 - (1 - kappa)(1 - p); label
  prevalence from accuracy, sensitivity and specificity, p = (SP - ACC) / (SP - SE).
