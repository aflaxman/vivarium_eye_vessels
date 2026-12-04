
### 1.C Benchmarks: public labelled OCTA data sets

Pixel sizes are field divided by image size. "Healthy" counts eyes or subjects stated as healthy.

| Data set (source, how read) | Device, field, slab, image size | Images; healthy | What is labelled, by whom | Agreement between graders | Access and licence |
|---|---|---|---|---|---|
| OCTA-500 (Li et al. 2024, Med Image Anal, article 103092, [doi:10.1016/j.media.2024.103092](https://doi.org/10.1016/j.media.2024.103092); arXiv:2012.07261, PART) | Optovue RTVue-XR, 70 kHz, 840 nm, SSADA; 3x3x2 mm at 304x304x640 (9.9 um/px) and 6x6x2 mm at 400x400x640 (15 um/px); OCT and OCTA volumes and six projections; labels on the maximum projection ILM-OPL (superficial and deep together) | 500 subjects, one eye each: 3 mm 200 (20% diseased, so about 160 normal, age 33 +- 16 y); 6 mm 300 (69.7% diseased, about 91 normal, age 49 +- 17 y) | LARGE VESSELS by hand in Photoshop, coarse then boundary correction; ARTERY / VEIN from fundus photographs where available, crossing and branching rules, and for subjects without a photograph the mean of three networks trained on 100 private subjects; small unidentifiable vessels left out; CAPILLARIES by a network trained on 100 hand-labelled 76x76 patches plus the Giarratano ROIs, cleaned by a second network: not manual; FAZ by hand, "reviewed by multiple experts", then adjusted to the capillary label; 3D FAZ; six layer surfaces | none reported | IEEE DataPort, CC BY 4.0; free account; the archives need a password that the authors send on e-mail request (page read). The projection images and large-vessel labels are also inside the public repository github.com/nhjydywd/OCTA-FRNet (OWN) |
| ROSE-1 (Ma et al. 2021, IEEE TMI 40:928, [doi:10.1109/TMI.2020.3042802](https://doi.org/10.1109/TMI.2020.3042802); arXiv:2007.05201, PART) | Optovue RTVue XR Avanti, AngioVue (projection-artefact removal of the device applied); 3x3 mm; 304x304; three en face images per subject: SVC, DVC, SVC+DVC | 117 images of 39 subjects; 13 healthy controls, 26 Alzheimer's disease | centre lines traced in ImageJ on all three; pixel-level label on SVC and SVC+DVC by one image expert, with the small capillaries near the fovea as centre lines "since it is difficult for a human expert to perceive the diameters"; DVC centre lines only; "consensus" of experts and clinicians | none reported | project page: "academic research use only"; Zenodo 10.5281/zenodo.12775880, licence field CC BY 4.0, access "restricted" (request) |
| ROSE-2 (same paper) | Heidelberg OCT2 / Spectralis; 3x3 mm SVC; 512x512 A-scans resized to 840x840 (3.6 um/px) | 112 images of 112 eyes, "various macula diseases"; healthy not stated | one-pixel centre lines of "all the visible retinal vessels" by one ophthalmologist | none | as ROSE-1 |
| ROSE-O, ROSE-Z, ROSE-H (Hao et al. 2022, arXiv:2208.10745, PART) | O: the ROSE-1 images; Z: Zeiss Cirrus 5000 AngioPlex, 3x3 mm, 512x512; H: Heidelberg Spectralis OCT2, 3x3 mm | O 117 (13 healthy subjects); Z 126 images of 42 subjects (25 healthy); H 60 images of 20 eyes (12 healthy), test only | on the SVC+DVC image: vessels (pixels "with significantly higher pixel values than the FAZ area", isolated points removed), FAZ ("largest closed loop surrounded by capillaries"), junctions typed as bifurcation or crossing; three trained experts, reviewed by two ophthalmologists | none | imed.nimte.ac.cn/ROSE-O.html (terms not read) |
| Giarratano et al. 2020 (TVST 9(13):5, [doi:10.1167/tvst.9.13.5](https://doi.org/10.1167/tvst.9.13.5); FT) | Optovue RTVue-XR Avanti; 3x3 mm; superficial layer (ILM to IPL); 91x91 px ROIs (9.9 um/px), five per image (four parafoveal, one foveal) | 55 ROIs of 11 healthy participants aged 44-59 | every pixel "enclosed in the vasculature", capillaries included, in ITK-SNAP by one rater; ROIs with major artefacts excluded | Cohen's kappa: same rater twice 0.80, two raters 0.77 (20 ROIs each) | Edinburgh DataShare doi 10.7488/ds/2729, CC BY 4.0, direct download of 0.44 MB, no login (downloaded) |
| ROSSA (Ning et al. 2024, arXiv:2309.09483, PART; repository inspected) | not stated; 320x320 px; wide field with arcade vessels (one image viewed) | 918 images; health not stated | larger vessels down to small twigs, no capillaries; 300 by hand, 618 by a fine-tuned Segment-Anything model with light correction | none; OWN: the model-assisted labels mark 12.2% of the pixels, the manual ones 10.5-10.9% | inside github.com/nhjydywd/OCTA-FRNet (code MIT; no data licence) |
| OCTAGON (Diaz et al. 2019, PLoS One, doi:10.1371/journal.pone.0212364; arXiv:1811.10374, PART) | Topcon DRI OCT Triton; superficial and deep; 3x3 and 6x6 mm; 320x320 | 144 images of 36 healthy eyes (18 subjects, ages 10-69) and 24 of diabetic eyes | FAZ outline by two expert clinicians (diabetic: one) | FAZ overlap, Jaccard: 0.83 (3 mm superficial), 0.72 (3 mm deep), 0.72 (6 mm superficial), 0.68 (6 mm deep); FAZ area, Pearson r: 0.93, 0.54, 0.68, 0.74 | public (page not opened) |
| OCTA-25K-IQA-SEG with "sFAZ" (Wang et al. 2021, arXiv:2107.10476, PART) | Topcon Triton swept source, 1050 nm, 100 kHz; images scaled to 320x320 | 10,480 + 14,042 quality-graded images; 1,101 superficial 3x3 mm and 1,143 deep images with FAZ masks; healthy and diseased mixed, numbers not given | FAZ masks and three quality classes "by professional ophthalmologists" | none | Zenodo 10.5281/zenodo.5111975 and .5111972, access "restricted", no licence in the metadata |
| Soul (Xue et al. 2024, Sci Data, [doi:10.1038/s41597-024-03665-7](https://doi.org/10.1038/s41597-024-03665-7); PART) | Optovue RTVue XR; 6x6 mm | 178 samples in six subsets; branch retinal vein occlusion only, no healthy eyes | vessel masks from networks pre-trained on ROSE-1, fused, corrected by hand | none | Figshare |
| DRAC 2022 (Qian et al., arXiv:2304.02389, PART) | ultra-wide OCTA, 1024x1024 | 1,103 images of diabetic patients | lesions (IRMA, non-perfusion, neovascularisation), image quality, DR grade; no vessel, artery/vein or FAZ label | - | challenge site, registration |
| FAZID (Agarwal et al. 2020) | SEC, from a search result only: 6x6 mm, 420x420 px | 304 images: 88 normal, 109 myopic, 107 diabetic | FAZ by one clinical expert | - | openICPSR project 117543 (page refused the request) |

Not public but useful as reference: Lo et al. 2020 (Zeiss PlexElite 6x6 mm, superficial and deep,
labels made on averaged scans; [doi:10.1167/tvst.9.2.38](https://doi.org/10.1167/tvst.9.2.38));
Gao et al. 2022, CAVnet (artery/vein on montaged 6x17 mm; [doi:10.1016/j.xops.2022.100149](https://doi.org/10.1016/j.xops.2022.100149));
Manjaly et al. 2026 (artery/vein in 3x3 mm, 17 healthy eyes; [doi:10.1016/j.xops.2026.101416](https://doi.org/10.1016/j.xops.2026.101416));
Alfauri et al. 2026 (artery/vein grading rules, 20 healthy eyes; [doi:10.1117/1.JMI.13.2.025501](https://doi.org/10.1117/1.JMI.13.2.025501));
Brown et al. 2024 (19 traced PLEX Elite images). REVIO, a wide-field vessel set (Li et al. 2025,
[doi:10.1002/jbio.202400420](https://doi.org/10.1002/jbio.202400420); ABS): size, device and access
not read. A public retinal OCTA set with manual 3D vessel
labels is announced by Luo et al. 2026 ([doi:10.1016/j.media.2026.103988](https://doi.org/10.1016/j.media.2026.103988);
ABS); nothing about it was verified.

Best published numbers per task

| Task and data | Supervised | No real label: classical filters | No real label: synthetic training | Source |
|---|---|---|---|---|
| OCTA-500 3 mm, large vessels, Dice | 0.912 (nnU-Net, 5-fold; clDice 0.940; accuracy 0.984); 0.9204 (U-Net), 0.9232 (IPN-V2) on the authors' split; 0.9274 (IPN-V2+, SEC); 0.9115 with 0.12 M parameters | Frangi 0.807 (clDice 0.848); OOF 0.734; Segment Anything untuned 0.537 | 0.866 (Kreitner + GAN; clDice 0.916); 0.841 (hand-made noise model); 0.765 (Menten) | Kreitner Table IV; OCTA-500 Table S4; SAM-OCTA Table 8; Ning Table 1 |
| OCTA-500 6 mm, large vessels | 0.8911-0.8931 (U-Net family), 0.8972 (Joint-Seg, SEC) | Segment Anything untuned 0.310 | 0.808 (Kreitner's set re-used by others, clDice 0.869) | OCTA-500 Table S4; SAM-OCTA Table 8; UniVG Table 1 |
| OCTA-500, capillary label (machine-made) | 0.9555 (3 mm), 0.9482 (6 mm), IPN-V2 on volumes; 0.9063 / 0.8848 U-Net on projections | - | - | OCTA-500 Table S5 |
| OCTA-500, artery / vein | 3 mm: 0.9078 / 0.8971; 6 mm: 0.8727 / 0.8730 (IPN-V2) | - | none published | OCTA-500 Tables S6-S7 |
| OCTA-500, FAZ | 3 mm: 0.9843 (Joint-Seg, SEC), 0.9768 (IPN-V2); 6 mm: 0.9084 (SEC), 0.9012 | Segment Anything untuned 0.922 (3 mm), 0.780 (6 mm) | none published | SAM-OCTA Table 8; OCTA-500 Table S8 |
| ROSE-1 SVC | 0.7903 (70 k-parameter cascade; AUC 0.9495, accuracy 0.9228); 0.7697 (OCTA-Net); 0.7116 (U-Net); 0.717 (nnU-Net, 5-fold) | COSFIRE 0.7517; Frangi 0.670; OOF 0.594 | 0.670 (Kreitner + GAN; clDice 0.666); 0.54-0.59 (Menten); 0.71 after fine-tuning | Galdran Table 6; ROSE Table I; Kreitner Table IV; Menten Tables 1-2 |
| ROSE-1 DVC (centre lines, 3-px tolerance) | 0.7082; 0.7074 (OCTA-Net); 0.6605 (U-Net) | COSFIRE 0.2405 | none published | Galdran Table 7; ROSE Table II |
| ROSE-1 SVC+DVC | 0.7847; 0.7576 (OCTA-Net) | COSFIRE 0.6671 | none | Galdran Table 6; ROSE Table III |
| ROSE-2 | 0.7077 (OCTA-Net); 0.6970 | COSFIRE 0.6142 | none | ROSE Table IV; Galdran Table 7 |
| ROSE-O: vessels / FAZ / junctions | 0.7658 / 0.9519 / detection F1 0.754, type F1 0.724 | - | none | Hao Table I |
| Giarratano, all vessels | 0.907 (nnU-Net, 5-fold; clDice 0.954); 0.89 (U-Net, CS-Net; 30 / 25 split) | OOF 0.86 and adaptive threshold 0.86 (30 / 25 split); OOF 0.812, Frangi 0.769 (5-fold) | 0.845 (Kreitner, noise model; clDice 0.936); 0.842 (GAN); 0.638 (Menten) | Giarratano Table 1; Kreitner Table IV |
| ROSSA | 0.9252 (0.19 M parameters); 0.8953 (U-Net) | - | none | Gao 2025 Table 2 |
| FAZ, Topcon ("sFAZ" / deep) | 0.95 / 0.89 | - | none | Wang Table 7 |
| Artery / vein, 3 mm, private | end to end 0.873 / 0.841; class given the vessel 0.963 / 0.961 | - | none | Manjaly Table 1 |

Agreement between human graders, where reported: vessels at capillary level, pixel kappa 0.77
(Giarratano); Dice 0.67 (superficial) and 0.74 (deep) (Lo 2020, Tables 3-4); FAZ outline Jaccard 0.83
(Dice 0.91) on 3 mm superficial images and 0.68-0.72 elsewhere (OCTAGON, Table 5); artery or vein of a
vessel in a 3 mm field: accuracy 92-95% against fundus photographs, kappa 0.84 (Alfauri 2026). The
supervised Dice on capillary-level labels (0.81-0.91) is at or above the agreement of two humans.

### 1.D What "useful for pre-training" means in numbers

Synthetic pre-training, then fine-tuning on real labels

| Study (how read) | Setting | From scratch | Pre-trained, then fine-tuned | Gain |
|---|---|---|---|---|
| Menten 2022, Table 2 (FT) | ROSE-1, U-Net; 320 synthetic images, then the real training images (32) | Dice 0.69 +- 0.02, clDice 0.60 +- 0.02 | 0.71 +- 0.01, 0.62 +- 0.02 | +2 Dice, +2 clDice; within about one SD |
| Tetteh 2020, Table II (PART; brain MRA, 3D) | DeepVesselNet-FCN | Dice 86.39 | 86.68 | +0.3 Dice; converges in about two thirds of the iterations |
| vesselFM 2025, Table 2 (PART; mouse-brain OCTA, 3D) | one labelled 128^3 patch | Dice 65.6, clDice 73.8 | 72.1, 83.7 | +6.5 Dice, +9.9 clDice |
| | three labelled patches | 67.4, 75.8 | 75.7, 84.0 | +8.3, +8.2 |
| vesselFM, human brain MRA | one labelled patch | 38.0, 45.7 | 76.4, 78.4 | +38, +33 |
| Lo 2020, Tables 3-4 (PART; pre-training on REAL images of other devices) | 6x6 mm superficial / deep | Dice 0.8586 / 0.8065 | 0.8618 / 0.8139 | +0.3 / +0.7 |
| VAMAE 2026, Tables 1-2 (PART; self-supervised on 500 real OCTA images; low trust) | OCTA-500 large vessels, 50% / 100% of labels | U-Net 56.8 / 69.2 | 78.4 / 82.4 | not comparable with other papers |

Few real labels without synthetic pre-training (the bar to beat)

- OCTA-500 6 mm, large vessels, five labelled images (UniVG Table 1, PART): U-Net 77.7 +- 5.5 Dice (clDice
  85.0), nnU-Net 80.9 +- 5.0 (86.9); all labels: U-Net 83.0 +- 4.2, nnU-Net 85.8 +- 2.9. Kreitner's synthetic
  set with the same U-Net: 80.8 +- 4.6 (86.9); MedSAM tuned on five images 80.7; the best method of that
  paper 81.7 +- 4.5.
- OCTA-500 (Li 2024, Sec. 5.2, Fig. 13): the joint capillary / artery / vein / FAZ score rises quickly up
  to 120 training subjects; "the number of samples required for capillary segmentation using U-Net is
  very small"; FAZ needs the most. No table of values.
- Giarratano: 30 training ROIs of 91x91 px (together the area of 2.7 images of 304x304 px) suffice for
  Dice 0.89 (Giarratano Table 1).

Results without any real label: section 1.C, third column. In short: 0.866 against 0.912 supervised on
OCTA-500 large vessels, 0.670 against 0.717 on ROSE-1, 0.845 against 0.907 on Giarratano; 74.8 against
79.5 in mouse-brain 3D OCTA; 81.5 against 86.7 in brain MRA. The synthetic-only network is typically 5
to 6 Dice points below the supervised one and above every classical filter.

Failure modes of synthetic OCTA that the literature notes

1. No capillaries, empty background: Menten, own statement; costs 14 Dice points on capillary-level
   labels (Kreitner Table VI).
2. Missing image artefacts: without any artefact model a network trained on clean vessel maps gives
   clDice 30 (Wittmann Table 1) or falls below a Frangi filter (0.734 against 0.807, Kreitner Table IV).
3. Artefacts that were not simulated are segmented as vessels: motion and shear lines (Kreitner Fig.
   12).
4. Label policy mismatch: the synthetic label holds all vessels, the human label does not; Dice falls
   although the prediction may be right (Menten Sec. 4; Brown: Dice 0.35 with sensitivity 87%).
5. Geometry without the large vessels of the organ: simulated arterial trees instead of measured
   graphs lose 29 Dice points on large vessels (Wittmann Table 1 f).
6. Learned image translation moves or invents vessels: NICE-GAN 0.34 Dice; scores fall with longer GAN
   training (Kreitner Table VII); 0.67% hallucinated vessels (Brown); fabricated capillaries in OCT-to-
   OCTA translation (arXiv:2608.15626); a generator trained without randomised data gives 14 Dice when
   used alone (vesselFM Table 3).
7. Too narrow a distribution: SynthSeg, FreeCOS, Chollet (1.B).
8. Trees only: every simulator read here grows forests of binary trees; none has a closed capillary
   mesh, a capillary ring around the avascular zone, three or four plexuses at defined depths, or
   arterioles and venules that alternate around the fovea. Depth is given up explicitly by Kreitner
   and is planar in Brown. OWN, Kreitner's public set: the stems enter at random border points (one
   sample viewed) and reach 108 um in diameter in a 3 mm field (maximum over the 500 graphs).
9. Things that did not transfer across devices even with real labels: FAZ segmentation, Dice 93.8 on
   the training device and 74.3 +- 23.4 on another (Hao Table I); a 3D U-Net trained on another
   set-up's labels, 54.1 against 79.5 (Wittmann Table 1 a).

### 1.E Design lessons, each with its evidence

1. Model the capillaries as vessels with labels, not as background texture. Evidence: +13.9 Dice on
   capillary-level labels from simulating small vessels (Kreitner Table VI); the simulated capillary
   background was the largest step of the noise model (+7.1, Table V); Menten's own limitation.
2. The image model matters as much as the geometry. Evidence: 0.734 -> 0.841 by a hand-made noise model
   (Kreitner Table V); 50.9 -> 74.8 Dice and 30.0 -> 80.9 clDice by three artefacts (Wittmann Table 1);
   AUC 0.83 -> 0.70 without augmentations (Menten Table 3).
3. A hand-made, randomised image model gets nearly all of the benefit; a GAN is optional and risky.
   Evidence: noise model 0.841 / 0.650 / 0.845 against GAN 0.866 / 0.670 / 0.842 on the three sets (Kreitner
   Table IV): +2.5, +2.0 and -0.3 points; label damage by generators (1.D, item 6). A GAN also ties the
   data to one real data set and needs a GPU.
4. Randomise beyond realism and keep the ranges wide. Evidence: SynthSeg (-1.4 to -2.6 Dice for domain-
   specific realism, -2.1 for tighter priors); FreeCOS (Dice 0.615 -> 0.354 without width variation);
   Chollet (wide beats narrow); vesselFM (+3.9 Dice, +8.6 clDice from 500,000 randomised pairs). The
   realistic simulator should supply the geometry and the structure of the artefacts; their strengths,
   contrast, blur and noise level should be drawn at random per image.
5. Write the label definition down and make it a parameter. Evidence: label fractions of 6.6%, 9.2%,
   10.5-12.2%, 35% and 40% for five labelling policies (OWN); the radius cuts of Kreitner (9.9 um, 4.5
   um, 0); inflated manual capillaries (Wittmann); centre lines where width cannot be seen (ROSE);
   machine-made capillary labels (OCTA-500). A simulator should export per vessel the lumen, the centre
   line, the calibre, the type and the plexus, and derive from them, for any pixel size, (a) the exact
   lumen mask at high resolution, (b) centre lines, (c) a mask of vessels above a calibre, (d) the
   footprint that a grader sees (lumen blurred by the instrument and thresholded).
6. Do not judge by Dice against human labels alone. Evidence: human-human Dice 0.67-0.74 and kappa 0.77
   at capillary level; methods with equal Dice differ by up to 11% in vessel density and the density
   error ranges to 25% (Giarratano); Dice 0.35 at sensitivity 87% (Brown). Use clDice, a centre-line
   score with tolerance (three pixels in ROSE), connectivity or Betti-number errors, and the error of
   derived measures (FAZ area, density).
7. Geometry earns its keep where the task depends on it. Evidence: -29 Dice on large vessels without
   them in the graphs (Wittmann); -3 Dice without the SVC/DVC structure (Menten Table 3); but for plain
   segmentation unrealistic splines equal simulated trees (Chollet). Artery/vein type in a 3 mm field
   is carried by the capillary-free zone around arteries, by alternation and by crossings, not by width
   or brightness (Alfauri: no diameter difference, p = 0.26; intensity difference 1.5%); no published
   simulator reproduces these cues, and no synthetic-data result exists for artery/vein, FAZ or plexus
   labels (1.C, last column).
8. Depth is open ground. Evidence: Kreitner "relax the realism in depth"; Menten shows 3D results only
   as pictures; Brown is planar; manual 3D labels are "difficult" (Li 2024) and "scarce" (Luo 2026);
   plexuses "do not always obey the retinal laminations" (Shaffer 2025). Real data to test depth
   against without 3D labels: the SVC, DVC and SVC+DVC images of the same eyes in ROSE-1 and the
   volumes with layer surfaces in OCTA-500.
9. Projection artefacts must be in the model once slabs below the superficial one are rendered.
   Evidence: present in every eye below the superficial layer (Enders 2019); +17.7 Dice from tails
   (Wittmann); Menten adds them for radius >= 10 um with weight 0.5; device software removes part of
   them (ROSE Sec. VI-C), so their strength must be a random parameter down to zero.
10. Include line artefacts from eye motion. Evidence: Kreitner Fig. 12; motion artefacts in 49% of
    (mostly diseased) eyes (Enders); Menten's ranges (2-5 cuts, shifts up to 5 px) as a start.
11. Small, full-resolution networks are a fair test bed, and few synthetic eyes are needed. Evidence:
    0.12 M parameters at Dice 91.2 (Ning); 70 k parameters at the state of the art on ROSE (Galdran);
    Menten 32 -> 3,200 images: Dice 0.54 -> 0.57; FreeCOS 15 -> 150: 0.629 -> 0.661; Kreitner used 500.
12. Measure usefulness on the task, not by image similarity. Evidence: PSNR 31 dB with capillary Dice
    0.635 (arXiv:2608.15626); FID 3.06 with Dice 0.35 (Brown).
13. Choose test tasks with headroom. Evidence: with five labelled images a U-Net is within 5 Dice
    points of full supervision on OCTA-500 large vessels and all pre-training methods lie within 2
    points of each other (UniVG Table 1). Capillary-level labels, the deep slab, the FAZ on a second
    device and artery/vein labels are harder and less explored.

### 1.F Proposed experiments (four CPU cores, no GPU, small networks)

Common set-up. Network: a full-resolution residual network of about 0.1 M parameters (the published
FRNet-base layout: six blocks of 32 channels, no down-sampling) or a 34 k-parameter U-Net; images of
304x304 px or smaller; Dice + cross-entropy loss; five seeds; report Dice, clDice, and the fraction of
pixels predicted as vessel next to the fraction labelled. Real data that need no login: Giarratano (55
ROIs, CC BY); the OCTA-500 projections with large-vessel labels and ROSSA from the FRNet repository;
the 500 synthetic images, labels and graphs of Kreitner (MIT). Label variants from the simulator:
all vessels at 2.5 um per pixel (Giarratano policy) and vessels of radius above 10 um (OCTA-500
policy); check that the latter marks 6.6 +- 0.9% of a 3 mm field before training.

Experiment 1: no real label. Train on simulated 3x3 mm inner-retina en face images only; test on (a)
OCTA-500 3 mm large vessels, test IDs 10451-10500 (and 5-fold over the 200 for comparison with
Kreitner), (b) Giarratano, the 25 test ROIs and 5-fold. Baselines run on the same machine: Frangi, OOF
and adaptive threshold; the same network trained on Kreitner's 500 public synthetic images; the same
network trained on the real training labels. Published numbers to compare with: OCTA-500 Frangi 0.807,
OOF 0.734, Kreitner 0.841 (noise model) and 0.866 (GAN), supervised 0.912 (5-fold) and 0.9115 (0.12 M
parameters, authors' split); Giarratano adaptive threshold 0.86, OOF 0.86 / 0.812, Kreitner 0.845
(clDice 0.936), supervised 0.89 / 0.907. Ablations of the new simulator: capillary mesh off; depth and
projection artefacts off; each noise term off; label variants (c) and (d) of lesson 5. A simulator is
useful if it beats the filters on both sets and reaches Kreitner's level on Giarratano with the same
small network; the ablations say which part earns it.

Experiment 2: label efficiency. Pre-train on synthetic images, fine-tune on k real labelled images,
against training from scratch on the same k and against pre-training on Kreitner's set. (a) OCTA-500
3 mm large vessels, k = 0, 1, 2, 5, 10, 20, 50, 140 from the training IDs 10301-10440, test on
10451-10500; (b) Giarratano, k = 0, 2, 5, 10, 30 ROIs; (c) ROSSA manual labels, k up to 100, test 100.
Because the spread at k = 5 is about +-5 Dice (UniVG), use at least five draws of the k images.
Published anchors: five labels 77.7 (U-Net) and 80.9 (nnU-Net) against 83.0 and 85.8 with all labels
on OCTA-500 6 mm; Menten's +2 Dice on ROSE-1; vesselFM's +6.5 to +8.3 Dice in 3D. Report the curves,
the k at which training from scratch catches up, and clDice separately, since connectivity is where
pre-training helped most in vesselFM (+8 to +10 clDice).

Experiment 3: tasks that need anatomy (needs data behind a registration). With the full OCTA-500 labels
(password by e-mail) and ROSE (request on Zenodo): (a) FAZ: train on synthetic FAZ masks only, test on
OCTA-500 3 mm and 6 mm; compare with supervised 0.975-0.984 / 0.88-0.91, with Segment Anything untuned
0.922 / 0.780, with the human-human Jaccard of 0.83, and report the FAZ area error (5% for a U-Net in
Giarratano Table 2); (b) artery/vein: synthetic-only and k-shot against supervised Dice 0.87-0.91 and the
graders' 92-95% accuracy; (c) depth: train one network per slab on simulated SVC and DVC images, test on
the SVC and DVC images of ROSE-1 (DVC with the 3-px centre-line score; supervised 0.66-0.71, COSFIRE
0.24), and check that a network trained on the wrong slab does worse. No synthetic-data result is
published for any of the three, so each number is new; the reference is the supervised value.
