# Synthetic OCTA and pre-training: what has been done and what made it work

Status: WORKING NOTES (pass 1). This file is extended as sources are read; the final structure is
(1) answers to the questions, (2) targets table, (3) unknown or disputed, (4) remembered, not verified.

Conventions: "FT" = full text read in this session; "ABS" = abstract only; "SEC" = taken from a
secondary source that was opened. Every number is followed by its place in the source.

## Working notes

### Menten et al. 2022 (MICCAI; arXiv:2207.11102v1) -- FT (arXiv PDF incl. supplement, 13 pages)

- Vessel generation: adapts Schneider et al. 2012 (tissue-metabolism-driven arterial tree generation):
  forest of rooted tree graphs, nodes are cylinders, at most two children; oxygen and VEGF maps are
  recomputed each step; sprouting, elongation, bifurcation (Sec. 3.1).
- Two complexes simulated in sequence: SVC first (initialised with large vessel stumps distributed
  radially along the edges of the volume), then DVC seeded from vertical sprouts of SVC nodes (Sec. 3.1).
- FAZ and unperfused outer retina: VEGF secretion reduced by binary masks; mask sizes from Samara 2015
  (Sec. 3.1). No number for the FAZ size is given in the paper.
- Depth: both complexes are simulated in thin rectangular volumes and then deformed to the retinal layer
  relief from IOWA reference algorithm layer segmentations of OCTA-500 OCT volumes (SVC sheared to the
  ganglion cell layer, DVC to the inner nuclear layer), then one more remodelling pass (Sec. 3.1).
- Supplement Table 4 (original Schneider | SVC | DVC): volume 936x864x1600 um | 3200x3200x64 um |
  3200x3200x64 um; theta_c 1.050 | 1.025 | 1.025; theta_p 0.95 | 0.90 | 0.90; r_initial 15.0 | 22.5 um | -;
  r_min 3.0 | 2.25 | 1.5 um; r_degen 5.00 | 3.75 | 2.50 um; r_prune 2.00 | 1.5 | 1.00 um;
  m_b 14 | 16 | 12; lambda_g 1.00 | 1.00 | 0.25; gamma (bifurcation exponent) 3.0 | 3.0 | 2.5.
- Image formation (Sec. 3.2 and supplement Algorithms 1-4, sizes in pixels unless said otherwise):
  1. vitreous floaters: number of segments U(10,20), length N(30,10), thickness N(10,5), opacity
     U(0.5,1.0), Gaussian blur SD 10; image multiplied down along the projection;
  2. flow projection artifacts: vessels of radius >= 10 um are projected in beam direction and added
     with scale 0.5, then clipped;
  3. motion artifacts along random horizontal/vertical cuts: number of cuts U(2,5), shift U(0,5);
     types shear, stretch, buckle, whiteout (whiteout = uniform noise U(0.5,1.0) along the cut);
  4. capillary background: binomial noise rate p = 0.01, 1 binary dilation step, mixed in with
     scale s = 0.33 (I <- (1-s) I + s N). (The text of Sec. 3.2 says "binomial noise, which is blurred
     by a Gaussian filter"; the pseudo-code says binary dilation.)
- The paper says outright that capillaries are not simulated: "It is computationally infeasible to
  simulate the entire capillary vasculature, so that the background of our synthetic images appears
  unrealistically empty" (Sec. 3.2).
- Experiments: ROSE-1 (SVC en face), networks and preprocessing of Ma et al. (OCTA-Net repository), an
  extra validation split, 5 cross-validation splits (Sec. 4).
- Table 1 (ROSE-1; real vs synthetic; ACC / AUC / DICE / clDICE, mean +- SD over 5 splits):
  U-Net real 0.89/0.91/0.69/0.60, synthetic 0.80/0.81/0.54/0.47; ResU-Net real 0.88/0.90/0.68/0.59,
  synthetic 0.84/0.82/0.56/0.48; CS-Net real 0.89/0.90/0.69/0.59, synthetic 0.77/0.81/0.55/0.48;
  CE-Net real 0.88/0.88/0.67/0.58, synthetic 0.85/0.84/0.59/0.51.
- Table 2 (U-Net): synthetic n=32: DICE 0.54+-0.02; n=320: 0.56+-0.01; n=3200: 0.57+-0.01;
  synthetic + fine-tuning (352 = 320 synthetic + 32 real): ACC 0.91, AUC 0.91, DICE 0.71+-0.01,
  clDICE 0.62+-0.02; real only n=32: DICE 0.69+-0.02, clDICE 0.60+-0.02.
- Table 3 ablation (U-Net; DICE / clDICE): proposed 0.56/0.48; without the vessel simulation
  ("vessel trees without the typical structure of the SVC and DVC") 0.53/0.45; without the
  physics-based augmentations 0.52/0.47 (AUC falls from 0.83 to 0.70).
- Stated limitations: scores lower than same-domain training; authors attribute it to the ROSE-1 labels
  not containing the smallest capillaries while the synthetic labels do; "our synthetic OCTA images are
  still distinguishable from real images"; no 3D labelled OCTA to benchmark the 3D U-Net.

### Kreitner et al. 2024 (IEEE TMI; arXiv:2306.10941v2, 15 Dec 2023, CC BY 4.0) -- FT (arXiv HTML)

- Vessel generation: space colonisation after Rauch and Harders 2021; forest of 3D rooted binary trees;
  node types leaf / inter / bounded. Simulation space 3 x 3 x 1/76 mm^3 for a 3x3 mm macular crop;
  16 root stumps placed at random on the lateral faces (the nerve head is outside the field)
  (Sec. II-A). Arterial trees grow towards "oxygen sinks", which turn into CO2 sources that attract
  venous trees (Sec. II-A1).
- Table I (SVC | DVC): r_FAZ ~ N(0.45, 0.021) mm [the text of Sec. II-A says the FAZ is "about 0.35 mm
  in diameter"; the two statements disagree]; rotation-effect radius around FAZ 1.05 mm; iterations
  100 | 100; oxygen sinks added per iteration 1000 | 2000; terminal segment length 0.1 | 0.04 mm;
  terminal vessel radius 0.0025 | 0.0025 mm; min distance between sinks 0.135 | 0.045 mm; satisfaction
  range 0.135 | 0.045 mm; perception distance 0.2925 | 0.0975 mm; perception cone 50 | 90 deg; min SD
  of attraction-vector angles for symmetric bifurcation 15 | 15 deg; weight of optimal growth direction
  0.3 | 0; bifurcation exponent kappa 2.55 | 2.9; growth rate of simulation space per iteration 0.02.
- Minimum distance sink-to-node depends on radius (eq. 1): eps_n = 0.02 * 203.9 * (r/3.5um) *
  exp(1 - r/3.5um).
- Radii: every new terminal gets r = 2.5 um; parents updated up to the root with r^kappa = r1^kappa +
  r2^kappa (eq. 5). Bifurcation angles from Murray's law (eq. 4).
- SVC and DVC are grown with two parameter sets "in the same volume" because only the MIP is used
  (Sec. II-A4); "we relax the realism in depth" (Sec. II-A).
- FAZ: no sinks inside a circle of radius r_FAZ; fewer bifurcations near it; a rotation term and an
  outward term added to the elongation vector within r_rot (eq. 7).
- Labels: the graph is voxelised and MIP-projected to an anti-aliased grey image; the label is the
  binarised image at high resolution: 3x3 mm, 304x304 px images are upsampled bilinearly to 1216x1216
  (pixel = 2.5 um = minimal vessel radius), labels are rasterised directly at that size (Sec. II-B).
- Label alignment with each test set: synthetic labels are filtered by vessel radius; "for the OCTA-500
  dataset, we only include vessels with r > 10 um"; thresholds were estimated by looking at a few
  samples of each set (Sec. III-B).
- Image formation, handcrafted noise model (Sec. II-C1, eq. 8): (1) background image I_D of dense
  capillaries from the same simulator, multiplied by Beta noise Delta whose parameters vary over a 9x9
  control-point grid (bicubic interpolation): I_Delta = max(X, I_D * lambda_Delta * Delta);
  (2) speckle/brightness: I_N = (1 - lambda_N) I_Delta + lambda_N N I_Delta with Beta noise N;
  (3) local contrast: NM(X) = I_N^(lambda_Gamma * Gamma~ + 1), Gamma in [-1,1]^(9x9);
  (4) random down-sampling by s ~ U(0.25, 1) and up-sampling again.
  Used values: lambda_Delta = 1, lambda_N = 0.7, lambda_Gamma = 0.3 (Sec. III-C4).
- Adversarial version: the control points are optimised by 3 steps of projected gradient ascent on the
  segmentation loss, lr 1e-3 (Sec. II-C2, III-C4).
- GAN version: ResNet generator with 9 residual blocks, 70x70 PatchGAN discriminator; the reverse
  generator of CycleGAN is replaced by the segmentation network (segmentation loss as cycle
  consistency), plus an identity loss on real images; no real labels are used; generator trained 50
  epochs; edges and all their descendants removed with probability U(0, 0.02) to imitate non-perfusion
  (Sec. II-C3, III-C4).
- Training set: 500 synthetic images; nnU-Net-style U-Net; 30 epochs, batch 4; rotations by k*90 deg
  and flips; supervised baseline 60 epochs, batch 4 (Sec. III-C).
- Speed: > 10,000 nodes in < 1 minute (Python, k-d trees) against about 8 hours per image for
  Menten et al. (Sec. IV-A).
- Test sets (Table III): OCTA-500 3 mm subset, 304x304, 200 images, "coarse" labels; ROSE-1, 304x304,
  40 images [see dataset notes: ROSE-1 has 39 subjects, 117 images of three slabs], "medium" labels,
  "includes small and faint vessels inconsistently and may ignore larger ones"; Giarratano, 91x91, 55
  ROIs, "detailed".
- Table IV, 5-fold cross-validation, mean +- standard error, DSC / clDice:
  OCTA-500: supervised nnU-Net 0.912 / 0.940; Frangi 0.807 / 0.848; OOF 0.734 / 0.785; Menten synthetic
  0.765 / 0.779; ours without adaptation 0.734 / 0.731; +RNM 0.841 / 0.880; +ANM 0.842 / 0.883;
  +GAN 0.866 / 0.916.
  ROSE-1: supervised 0.717 / 0.700; Frangi 0.670 / 0.601; OOF 0.594 / 0.559; Menten 0.591 / 0.615;
  ours plain 0.613 / 0.546; RNM 0.650 / 0.656; ANM 0.644 / 0.654; GAN 0.670 / 0.666.
  Giarratano: supervised 0.907 / 0.954; Frangi 0.769 / 0.833; OOF 0.812 / 0.848; Menten 0.638 / 0.791;
  ours plain 0.781 / 0.808; RNM 0.845 / 0.936; ANM 0.841 / 0.932; GAN 0.842 / 0.929.
- Table V, ablation of the noise model on OCTA-500 (DSC): none 0.734; + background vessel noise 0.805;
  + speckle 0.819; + contrast 0.836; + down/up-sampling 0.841.
- Table VI, simulation x augmentation (DSC on OCTA-500 | ROSE-1 | Giarratano): Menten sim + Menten aug
  0.765 | 0.591 | 0.638; new sim + Menten aug 0.792 | 0.593 | 0.777; Menten sim + GAN 0.776 | 0.603 |
  0.578; new sim + GAN 0.866 | 0.670 | 0.842. "the incorporation of small capillaries yielded the most
  substantial performance gains, particularly evident in the dataset by Giarratano et al."
- Table VII, GAN frameworks (DSC on OCTA-500 after 25 | 50 | 100 GAN epochs): CycleGAN 0.852 | 0.818 |
  0.826; NICE-GAN 0.336 | 0.358 | 0.391 (changed the vessel structure); CUT 0.845 | 0.833 | 0.820;
  NEGCUT 0.836 | 0.828 | 0.819; DCLGAN 0.843 | 0.827 | 0.837; ours 0.836 | 0.866 | 0.826. Longer GAN
  training misaligns vessels and labels.
- Stated limitations: human labels differ in detail and are inconsistent, so numbers "need to be taken
  with a grain of salt"; the network "interprets stronger motion and shearing artifacts as vessels,
  since we did not explicitly steel our network against them" (Fig. 12); depth is not realistic; 3D
  left for future work.

### Public code of Kreitner 2024: github.com/TUM-AIMED/OCTA-seg (commit 9cdc313, 11 Aug 2025) -- README and configs read

- Licence: MIT ("Copyright (c) 2023 Linus Kreitner"), file LICENSE. The repository ships 500 synthetic
  images, 500 labels, 500 vessel graphs (CSV: node1, node2, radius, coordinates in a unit cube) and 100
  "background images" under ./datasets, and a pre-trained GAN and segmentation model (trained for
  OCTA-500) under ./docker/trained_models. No separate licence file for the data was found.
- Generation config vessel_graph_generation/configs/dataset_18_June_2023.yml (the one named in
  datasets/README.md), units of the simulation space (largest side = 1, param_scale 3 = 3 mm):
  slab 1 x 1 x 0.0131 (= 3 mm x 3 mm x 39 um); d 0.1; r 0.0025; FAZ radius ~ N(0.44, 0.04)
  ["FAZ_radius_bound"]; rotation radius 1.05; FAZ centre (0.5, 0.5); N_trees 8, stumps on the four
  lateral faces; SVC: I 100, N 2000, eps_n 0.18, eps_s 0.135, eps_k 0.135, delta 0.2925, gamma 50 deg,
  phi 15, omega 0.3, kappa 2.55, delta_sigma 0.02; DVC: I 150, N 2000, eps_n 0.09, eps_s 0.0675,
  eps_k 0.0675, delta 0.14625, gamma 90 deg, phi 15, omega 0, kappa 2.9, delta_sigma 0.02.
  These differ from Table I of the paper in several places (FAZ radius N(0.45, 0.021) in the paper;
  DVC I = 100, eps_s = eps_k = 0.045, delta = 0.0975 in the paper; 16 root stumps in the paper against
  N_trees 8 in the config). The README of the generator says the FAZ is "about 0.35 mm in diameter"
  while the configured FAZ radius is about 0.44-0.45 mm; which of the two the simulator realises was
  not checked by running it.
- Label alignment in the training configs (configs/config_ves_seg-S_RA.yml and template):
  "min_radius: [0, 0.0033] # OCTA-500", "[0, 0.0015] # ROSE-1", "[0, 0] # Giarratano (detailed)".
  The two entries belong to the two keys (image, label): the image is always rasterised with ALL
  vessels (min radius 0, 304x304) and only the label (1216x1216) leaves out vessels below the radius
  threshold (0.0033 x 3 mm = 9.9 um for OCTA-500; 0.0015 x 3 mm = 4.5 um for ROSE-1).
- Other training settings in the configs: DynUNet (MONAI), 2D, 5 levels, kernel 3, strides
  [1,2,2,2,1]; 30 epochs with 10 epochs of linear decay; batch 4; lr 1e-4; loss Dice + BCE; label
  binarised at 0.1 after bilinear rasterisation; prediction post-processing removes connected objects
  smaller than 160 px (128 px in one test block) at 1216x1216; random flip, 90 deg rotations and a
  further rotation of up to +-10 deg (0.1745 rad).
- Noise model defaults (models/noise_model.py): control-point grid 9x9; Beta parameters alpha, beta
  drawn per control point as 10^(2 b - 1) with b ~ Beta(2,2), i.e. between 0.1 and 10; contrast
  exponent between 1 - lambda_Gamma and 1 + lambda_Gamma (0.7 to 1.3 for lambda_Gamma = 0.3);
  RandomDecreaseResolution factor U(0.25, 1) applied to the 1216-px image (so the coarsest image has
  the native 304-px sampling).
- The README advises: for Giarratano's 91x91 ROIs "you have to apply random cropping in the training
  data augmentations"; for OCTA-500 "make sure ... not to include the FAZ segmentation".

### Wittmann et al. 2024 (MICCAI; arXiv:2403.07116v1) -- FT (arXiv HTML incl. supplement). MOUSE BRAIN, 3D.

- Vessels are not simulated: patches are cut from graphs of six whole-brain vascular corrosion casts of
  mice (Walchli et al. 2021), 1,137 volumes of 250^3 voxels at 2 um isotropic; patches are discarded if
  deeper than 3 mm, with fewer than 2,000 vessels, or without a vessel of r > 13 um (Sec. 3).
- Label: the unmodified voxelised volume (centre lines + 3D binary dilation to the radius).
- Image formation (Sec. 3 and supplement Algorithm 1): (i) voxel intensity = radius term (radius
  clipped at r_max, scaled to [0,1]) + lambda_int x angle term; (ii) angle-dependent signal loss: an
  exponential decay with the deviation of the vessel from perpendicular to the beam, applied only to
  microvessels (sigmoid soft threshold at r_micro), after Zhu et al. (RBC backscattering vs
  orientation); (iii) projection ("tail") artifacts under vessels as a geometric progression whose
  length and start intensity grow with radius, plus Gaussian noise; (iv) Gaussian noise on the whole
  volume followed by Gaussian smoothing; clip and rescale. Parameter values are in the code's
  config.yaml, not in the paper.
- Test data: six manually annotated volumes of 160^3 voxels at 2 um (one expert, six months); 3 test,
  1 validation, 2 for the supervised upper bound.
- Table 1 (test set, mean +- SD over 4 seeds; Dice / clDice in %, "all" region):
  3D U-Net on own real labels (upper bound) 79.46 / 85.29; 3D U-Net on real labels from another OCT
  set-up 54.13 / 65.41; Frangi 40.84 / 53.13; Otsu 50.62 / 33.47; synthetic with all three artifacts
  (L+T+A) 74.83 / 80.92.
  Ablation: no artifacts 50.85 / 29.98; + local noise (L) 52.68 / 46.15; + tails (LT) 70.38 / 72.80;
  + angle-dependent loss (LTA) 74.83 / 80.92; + elastic deformation for curvature (LTAC) 74.46 / 80.84
  (no gain); simulated arterial trees (Schneider-type) instead of real corrosion-cast graphs
  60.00 / 74.48 (large vessels Dice 51.84 against 80.66).
- Authors' observations: manual annotations of capillaries are inflated relative to the true calibre
  (supplement Fig. 6), which partly explains the remaining gap; a supervised network trained on
  another instrument's labels generalised worse (54.1) than the synthetic-trained one (74.8).

### ROSE: Ma et al. 2021 (IEEE TMI 40:928; arXiv:2007.05201) -- FT of Sec. III, V, VI (arXiv HTML)

- ROSE-1: 117 images from 39 subjects (26 Alzheimer's disease, 13 healthy controls; mean age 68.4 +- 7.4
  and 63.0 +- 10.2 y; known eye disease excluded). RTVue XR Avanti SD-OCT (Optovue) with AngioVue,
  3x3 mm fovea-centred, 304x304 px. Three en face images per subject: SVC, DVC, SVC+DVC (Sec. III-A).
- ROSE-1 labels: (1) centreline-level: centrelines traced by hand in ImageJ on SVC, DVC, SVC+DVC;
  (2) pixel-level on SVC and SVC+DVC only: one image expert graded "the complete microvascular
  segments with varying diameters" at pixel level, but "since it is difficult for a human expert to
  perceive the diameters of small capillaries located around the macula region" the small capillaries
  were graded at centreline level; the final pixel-level label is the union. The DVC has centreline
  labels only. "the consensus of them was then used as the ground truth". No agreement statistic is
  given anywhere in the paper.
- ROSE-2: 112 images of 112 eyes with various macular diseases; Heidelberg OCT2 / Spectralis, SVC,
  3x3 mm, 512x512 repeated A-scans, resized to 840x840 px; all visible vessels traced as one-pixel
  centrelines by one ophthalmologist with an in-house Matlab program (Sec. III-B).
- Splits: ROSE-1 90 train / 27 test images (30 / 9 subjects); ROSE-2 90 / 22 (Sec. V-A).
- For centreline labels (ROSE-1 DVC, all ROSE-2) a prediction within a three-pixel tolerance of the
  traced centreline counts as true positive (Sec. V-B).
- Results (Tables I-IV; AUC / ACC / Dice): ROSE-1 SVC: U-Net 0.9218 / 0.8955 / 0.7116; CS-Net 0.9392 /
  0.9152 / 0.7608; OCTA-Net 0.9453 / 0.9182 / 0.7697; COSFIRE filter 0.9286 / 0.9227 / 0.7517; curvelet
  + OOF (COOF) 0.8689 / 0.8530 / 0.6606. ROSE-1 DVC: U-Net Dice 0.6605; OCTA-Net 0.7074; COSFIRE 0.2405;
  COOF 0.1003. ROSE-1 SVC+DVC: U-Net 0.7012; OCTA-Net 0.7576. ROSE-2: U-Net 0.6564; OCTA-Net 0.7077.
- Projection artefacts: the exported AngioVue images had Optovue's proprietary projection-artefact
  removal applied; nothing further was done (Sec. VI-C).
- Access: https://imed.nimte.ac.cn/dataofrose.html (terms to be checked on the page).

### OCTA-500: Li et al. 2024 (Med Image Anal, article 103092; arXiv:2012.07261) -- FT of Sec. 3, 5 and supplement tables (arXiv PDF)

- 500 subjects, one eye each, Jiangsu Province Hospital, March 2018 - July 2020; RTVue-XR (Optovue),
  70 kHz SD-OCT, 840 nm; OCTA by SSADA (the axial resolution of the OCTA volume is 1/4 of the OCT
  volume; resized bilinearly) (Sec. 3.1-3.2).
- OCTA_6mm: 300 subjects (No. 10001-10300), 6x6x2 mm, 400x400x640 px, age 49.18 +- 17.28 y, 69.7% with
  eye disease (AMD, DR, CNV, CSC, RVO, others) -> about 91 normal. OCTA_3mm: 200 subjects
  (No. 10301-10500), 3x3x2 mm, 304x304x640 px, age 33.12 +- 16.17 y, 20% with disease (AMD, DR, CNV)
  -> about 160 normal (Sec. 3.1, 3.4).
- Six projections; the one that is labelled is B5: OCTA maximum projection between ILM and OPL (the
  whole inner retina, i.e. superficial and deep plexuses together) (Sec. 3.3).
- Labels (Sec. 3.5): LARGE VESSELS by hand in Photoshop on B5 (coarse brush wider than the vessel,
  then fine correction of the boundary "so that the shape of the blood vessels was consistent with the
  gray distribution"); ARTERY / VEIN: main vessels typed from colour fundus photographs where
  available, branches by crossing and branching rules on projections B5 and B3; where no fundus image
  existed, the type of the main vessels came from the mean of three networks trained on a private set
  of 100 subjects; "some vessels with relatively small calibers that could not be identified as
  arteries and veins were excluded"; CAPILLARIES are NOT manual: 100 random 76x76 px slices of B5 were
  annotated by hand and, with the 55 ROIs of Giarratano, used to train a network (IMN); its output on
  the whole image was cleaned with the FAZ mask and by "label adversarial learning" with an
  undisclosed backbone, then the large vessels were removed; FAZ: by hand in Photoshop (largest closed
  capillary-free loop), "reviewed by multiple experts", later adjusted pixel-wise to the capillary
  label; 3D FAZ and six retinal layer surfaces (Iowa software, corrected by hand).
- No agreement between graders is reported.
- Splits used by the authors: 6mm 240 train (10001-10240) / 10 val / 50 test (10251-10300); 3mm 140
  train (10301-10440) / 10 val / 50 test (10451-10500) (Sec. 5.1).
- Baselines, supplement Table S4, LARGE VESSEL Dice (%): 6mm U-Net 89.11, UNet++ 89.25, Attention
  U-Net 89.26, CS-Net 87.85, IPN-V2 89.17; 3mm U-Net 92.04, UNet++ 92.02, CS-Net 90.38, IPN-V2 92.32.
  Table S5 CAPILLARY Dice: 6mm U-Net 88.48, IPN-V2 94.82; 3mm U-Net 90.63, IPN-V2 95.55 (against
  machine-made labels). Table S6 ARTERY Dice: 6mm U-Net 87.27, IPN-V2 87.27; 3mm U-Net 89.58, IPN-V2
  90.78. Table S7 VEIN Dice: 6mm U-Net 86.90, IPN-V2 87.30; 3mm U-Net 87.99, IPN-V2 89.71. Table S8
  FAZ Dice: 6mm U-Net 87.55, IPN-V2 90.12; 3mm U-Net 96.48, IPN-V2 97.68.
- Joint CAVF task, Table 3, IoU (%) of U-Net | IPN-V2: 6mm capillary 71.01 | 84.34, artery 75.94 |
  76.74, vein 77.29 | 77.26, FAZ 86.04 | 88.76, mean 77.57 | 81.77; 3mm capillary 78.63 | 86.16,
  artery 78.95 | 82.26, vein 78.32 | 81.38, FAZ 95.24 | 95.81 (Attention U-Net) | 95.15, mean 82.78 |
  86.24.
- Training-set size (Sec. 5.2, Fig. 13; U-Net and IPN-V2 on 6mm with 5, 10, 20, 40, 80, 120, 160, 200,
  240 training subjects): mIoU rises fast up to 120 subjects and slowly after; "the number of samples
  required for capillary segmentation using U-Net is very small"; FAZ needs the most. The figure's
  values are not given as numbers in the text.
- Input (Table 2, U-Net on 6mm): projection B5 alone gives capillary IoU 69.05, artery 75.49, vein
  76.68, FAZ 84.99; OCT projections alone (B1-B3) 27.01 / 63.62 / 65.21 / 69.92.
- Access: https://ieee-dataport.org/open-access/octa-500 (licence to be checked on the page).

### Giarratano et al. 2020 (TVST 9(13):5; PMC7718823; doi 10.1167/tvst.9.13.5) -- FT (PubMed Central)

- RTVue-XR Avanti (Optovue), 304x304 A-scans, 3x3 mm, SUPERFICIAL layer only (ILM to IPL), maximum
  decorrelation projection; PREVENT cohort. 55 ROIs from 11 participants (9 women, 2 men, 44-59 y, no
  ocular disease); five ROIs per image (superior, nasal, inferior, temporal, foveal); 30 ROIs train /
  25 test. ROIs with major artefacts (very poor SNR, stretching, quilting) excluded (Methods).
- Label: pixel-wise manual segmentation "selecting all pixels enclosed in the vasculature" in
  ITK-SNAP by one rater (A); deliberately not continuous tracing ("this approach may overinterpret
  vessel connectivity"). "we cannot distinguish vessels going past each other at different depths".
- Agreement (Cohen's kappa on pixels): rater A twice on 20 ROIs: mean 0.80; rater A vs rater B on
  another 20 ROIs: mean 0.77; every pair > 0.7 (Results, "Interrater and Intrarater Agreements").
- Table 1 (25 test ROIs; Dice / LCC / TopS / vessel-density error): adaptive threshold alone 0.86 /
  0.83 / 0.70 / 14%; Frangi + AT 0.83 / 0.88 / 0.72 / 21%; Gabor + AT 0.77 / 0.76 / 0.59 / 24%; OOF 0.86
  / 0.94 / 0.80 / 10%; pixel-wise CNN 0.83 / 0.94 / 0.70 / 14%; U-Net 0.89 / 0.93 / 0.67 / 17%; CS-Net
  0.89 / 0.93 / 0.83 / 6%.
- Table 2: Dice per ROI for U-Net: foveal 0.87, others 0.89-0.90; FAZ area error 5% (U-Net), 24% (OOF).
- U-Net of the paper: 1000 patches of 32x32 px per ROI (30,000 inputs), lowest resolution 8x8, BCE,
  SGD: a network of a size that trains on a CPU.
- "up to 25% differences in vessel density accuracy depending on the method used, with differences up
  to 11% for methods with identical ... Dice".
- Data: https://doi.org/10.7488/ds/2729 (Edinburgh DataShare); code github.com/giaylenia/OCTA_segm_study.

### Dataset access (pages opened)

- OCTA-500: IEEE DataPort page (WebFetch): "Open Access", CC BY 4.0; download needs a free IEEE account;
  the archives are password-protected and the password is obtained by e-mailing the authors with
  organisation and intended use; Label.zip 158 MB, OCTA_3mm about 10.5 GB, OCTA_6mm about 25.6 GB.
- ROSE: project page says "released for academic research use only" and points to Zenodo record
  10.5281/zenodo.12775880; the Zenodo API gives licence cc-by-4.0 but access_right "restricted" (files
  not listed; access has to be requested).
- Giarratano: Edinburgh DataShare record https://doi.org/10.7488/ds/2729 (page fetched with curl):
  rights "Creative Commons Attribution 4.0 International Public License"; two files,
  original_images.zip (382 KB) and segmented_images.zip (61 KB), direct download links, no login.

### VAMAE: Abolade et al. 2026 (arXiv:2604.06583v1, preprint) -- FT of Sec. 1-4.3 (arXiv HTML). LOW TRUST.

- Masked-autoencoder pre-training (ViT-Base, 86 M parameters) on 500 unlabelled OCTA-500 images with
  vessel-aware masking (Frangi vesselness, sigma 0.5-2.5; skeleton) and three reconstruction targets
  (intensity, vesselness, skeleton), then fine-tuning on the 3 mm labels (128 train / 32 val / 40
  test, images resized 304 -> 224).
- Reported Dice (%), large vessels, 50% | 100% of labels: random-masking MAE 68.5 | 76.8; VAMAE 78.4 |
  82.4; U-Net from scratch 56.8 | 69.2; CS2-Net 74.3 | 81.7 (Tables 1-2). FAZ 92.7 | 94.1; vein 61.2 |
  67.3 (Table 3).
- Caveat: the U-Net-from-scratch value (69.2) is 23 points below the U-Net of the dataset's authors on
  the same labels (92.04, OCTA-500 Table S4) and below Kreitner's supervised nnU-Net (91.2); the paper
  also misdescribes the dataset (it states 200 healthy / 200 DR / 100 AMD). The absolute numbers are
  not usable as a benchmark; at most the ordering inside their pipeline is.

### SynthSeg: Billot et al. 2023 (Med Image Anal 83:102789; arXiv:2107.09559) -- FT of Sec. 3, 5.2, 6 (arXiv HTML). BRAIN MRI.

- Training images are sampled on the fly from label maps with fully randomised parameters: a Gaussian
  mixture per label with mean ~ U(0,255) and SD ~ U(0,35); a bias field (4^3 Gaussian field of random
  SD, up-sampled, exponentiated); a gamma transform with exponent exp(N(0, sigma_gamma^2)); random
  resolution (slice spacing ~ U(r_HR, b_res), blur to that thickness, down- and up-sampling) so that
  the network "is trained to produce crisp HR segmentations, regardless of the simulated resolution"
  (Sec. 3.1).
- Ablation (Sec. 5.2, Fig. 9): variants whose synthetic contrast and/or resolution were narrowed to
  the target domain ("to look more realistic") were on average 1.4 and 2.6 Dice points LOWER than the
  fully randomised model although retrained per domain; tighter intensity priors (mean in [50,200],
  SD in [1,15]) cost 2.1 points; removing the bias field cost 3.7 and removing spatial deformation 4.3
  Dice points.
- Number of training label maps (Fig. 10): one map already gives Dice 0.68-0.80; plateau at 5 maps.
- Authors' reading: "By producing highly diverse samples that make no attempt at realism, this
  approach forces the network to learn domain-independent features."

### clDice: Shit et al. 2021 (CVPR; arXiv:2003.07311v7) -- definition and Table 1 read (arXiv HTML)

- Tprec(S_P, V_L) = |S_P ∩ V_L| / |S_P|, Tsens(S_L, V_P) = |S_L ∩ V_P| / |S_L| with S the skeletons of
  prediction P and label L (eq. 1); clDice = 2 Tprec Tsens / (Tprec + Tsens) (eq. 2); training loss
  (1 - alpha)(1 - softDice) + alpha (1 - soft-clDice), alpha in [0, 0.5] (eq. 3).
- DRIVE (fundus), FCN: soft-Dice loss gives Dice 78.23, clDice 78.02, Betti-0 error 2.187, Betti-1
  error 1.860; with alpha = 0.3: Dice 78.29, clDice 80.28, Betti-0 1.888, Betti-1 1.332 (Table 1).

### vesselFM (arXiv:2411.17386v2) -- FT of Sec. 3, 4 (arXiv HTML). 3D, mostly not retina.

- Three training sources: 115,000 real 128^3 patches from 23 datasets; 500,000 domain-randomised
  pairs (foreground: the 1,137 corrosion-cast patches of Wittmann 2024, random crop / flip / rotate /
  dilate / zoom / elastic deformation; background: Perlin noise, spheres, Voronoi polyhedra, or flat;
  merged by addition, subtraction or replacement; then bias field, Gaussian / Rician / Gibbs noise,
  k-space spikes, contrast, smoothing, sharpening, histogram shifts); 10,000 pairs from a
  mask-conditioned flow-matching generator. Mix 70% randomised / 20% real / 10% generated.
- Table 2, 3D mouse-brain OCTA (the test volumes of Wittmann 2024), Dice / clDice (%): zero-shot 46.94 /
  67.07; one-shot (one 128^3 patch) pre-trained 72.10 / 83.73 against the same network from scratch
  65.57 / 73.79; few-shot (three patches) 75.70 / 84.03 against 67.37 / 75.79. Human brain MRA
  (SMILE-UHURA): one-shot 76.43 / 78.36 pre-trained against 37.99 / 45.72 from scratch.
- Table 3, zero-shot on SMILE-UHURA: real only 65.45 / 63.53; real + randomised 69.38 / 72.10; all
  three 74.66 / 75.27; randomised only 55.34 / 63.16; generated only 14.33 / 16.14.
- Table 4: conditioning the generator on real (annotated) masks instead of synthetic ones lowers Dice
  by 4.54 (70.12 against 74.66): the authors attribute it to annotator errors in real masks.

### FreeCOS: Shi et al. 2023 (arXiv:2307.07245) -- abstract, Tables 1-7 read (arXiv HTML). X-RAY CORONARY / FUNDUS.

- Curvilinear structures drawn by a fractal L-system are pasted into real unlabelled images through
  Fourier domain adaptation (FDA); the U-Net sees only these.
- XCAD (coronary X-ray), Dice: supervised U-Net upper bound 0.724; FreeCOS 0.661; DARL (diffusion
  adversarial, self-supervised) 0.636; SSVS 0.557; Hessian filter 0.465; U-Net trained on DRIVE labels
  and applied 0.365 (Table 1).
- Ablation of the synthesis (Table 5, synthesis only, Dice): full 0.615; without Gaussian blur 0.547;
  without FDA (no real background statistics) 0.459; without varied intensities 0.569; without varied
  angles 0.415; without varied lengths 0.358; without varied widths 0.354.
- Number of synthetic images (Table 6): 15 -> 0.629; 45 -> 0.642; 75 -> 0.652; 150 -> 0.661.

### Chollet et al. 2024 (MIDL short paper; arXiv:2405.13757, CC BY) -- FT (arXiv HTML). POST-MORTEM HUMAN BRAIN, serial-sectioning OCT.

- Labels from random cubic splines with "wide" (complex) or "peaked" (simple) parameter distributions,
  or from the Schneider-type simulated trees released by Tetteh 2020; images by domain randomisation
  (random textures, dark vessels, slab-wise non-uniformity, speckle); residual U-Net, 7.4 M parameters.
- One labelled 301^3 test volume: complex splines Dice 0.627, simulated (CCO-type) trees 0.605, simple
  splines worse; error patterns differ: simulated trees under-segment (FPR 0.055, FNR 0.511), complex
  splines over-segment (FPR 0.330, FNR 0.213); many "false positives" were small real vessels that the
  expert had missed. "it is unnecessary to construct vessels according to rigid physical models".

### DeepVesselNet: Tetteh et al. 2020 (Front Neurosci, doi:10.3389/fnins.2020.592352; arXiv:1803.09340) -- pre-training experiment and Tables I-III read (arXiv PDF). 3D MRA / microCT.

- Synthetic trees from the Schneider 2012 angiogenesis simulator are used to pre-train.
- Clinical TOF-MRA, DeepVesselNet-FCN: fine-tuned after synthetic pre-training Dice 86.68%; trained
  from scratch 86.39% ("does not make much difference regarding the accuracy"), but from scratch needs
  about 600 more iterations (50% longer) to converge (Sec. IV-C c, Table II).
- Without any real label (pre-trained only), Dice on TOF-MRA: DeepVesselNet-FCN 81.48, U-Net 81.67,
  V-Net 78.98; fine-tuned 86.68, 84.68, 84.97; classical Schneider filter 83.46, Forkert 78.57
  (Table III).
- The FCN without any sub-sampling has 0.05 M convolutional parameters against 7.41 M for the U-Net
  and scores as well or better; "sub-sampling and max pooling layers may lead to drop in performance
  in tasks that involve voxel-sized structures" (abstract, Table I).

### X-GAN (arXiv:2503.06743, preprint) -- abstract and Tables 1-3 read. NOT USABLE AS A BENCHMARK.

- Space-colonisation skeleton + CycleGAN for "main vessel" extraction; reports Dice 99.3-99.7% for its
  method and 97.5-99.4% for a plain U-Net on OCTA-500 and ROSE. These are 7 to 28 points above every
  other published supervised number on the same data (OCTA-500 authors' U-Net 92.0 on 3 mm large
  vessels; ROSE-1 SVC U-Net 71.2), so they cannot be measured against the public labels in the usual
  way. Listed only so that nobody takes it as the state of the art.

### "In Defense of OCTA" (arXiv:2608.15626, preprint 2026) -- abstract, Sec. 1, Table 1 read

- Two OCT-to-OCTA synthesizers (XOCT, TransPro) reach 3D PSNR 31.2 / 29.5 dB and SSIM 0.90 / 0.88 on
  OCTA-500 6 mm, yet a frozen segmenter trained on real OCTA (Dice 0.873 large vessel / 0.866 FAZ /
  0.833 capillary on real images) loses little on large vessels (0.862 -> 0.831 for XOCT) and much on
  capillaries (0.798 -> 0.635); a matched-blur control shows the synthetic capillary detail "is
  fabricated, not blurred". Reconstruction fidelity (PSNR, SSIM) does not measure usefulness.

### OCTA-25K-IQA-SEG: Wang et al. 2021 (arXiv:2107.10476) -- abstract, dataset section, Table 7 read (arXiv HTML)

- Swept-source Triton DRI-OCT (Topcon), 1050 nm, 100,000 A-scans/s; images scaled to 320x320 px;
  community screening in Guangzhou; healthy subjects and patients (DR, DME, glaucoma, cataract, AMD,
  CSC) mixed, the number of healthy eyes is not given.
- Four subsets, 25,665 images: sOCTA-3x3-10k (10,480 superficial 3x3 mm images, three quality classes),
  sOCTA-6x6-14k (14,042), sOCTA-3x3-1.1k-seg (1,101 superficial 3x3 mm images with pixel-level FAZ
  masks; called "sFAZ" in later papers), dOCTA-6x6-1.1k-seg (1,143 deep-layer images with FAZ masks;
  the text gives 6x6 mm in one place and 3x3 mm in another). Labelled "by professional
  ophthalmologists"; no agreement statistic.
- FAZ segmentation with an nnU-Net-style network (Table 7): Dice 0.95, Jaccard 0.91 on the superficial
  3x3 set; Dice 0.89, Jaccard 0.79 on the deep set.
- Zenodo records 10.5281/zenodo.5111975 and 5111972: access "restricted", no licence in the metadata
  (Zenodo API read).

### DRAC 2022: Qian et al. (arXiv:2304.02389) -- abstract and dataset section read (arXiv HTML)

- 1,103 ultra-wide OCTA images, 1024x1024 px, of diabetic patients; three tasks: lesion segmentation
  (IRMA, non-perfusion area, neovascularisation; 109 train / 65 test images), image quality (665 /
  438), DR grade (611 / 386). No vessel, artery/vein or FAZ labels, no healthy-eye subset: of no direct
  use for the healthy-eye tasks. (Instrument not found in the part of the text that was read.)

### Brown et al. 2024 (Nat Commun; PMC11316734; doi 10.1038/s41467-024-50911-y) -- FT of Results, Discussion, parts of Methods (Europe PMC)

- Whole-retina procedural model, 26 randomly sampled parameters: L-system seeding from the optic disc
  (first arterial and venous segment "radii" 135 +- 15 um and 151 +- 15 um), growth to the edge by a
  variant of constrained constructive optimisation, Murray exponent 2.4 +- 0.11, a separate macular
  growth step (radial arterioles and venules, flow density 1.5-2.0 times the rest, vessel-free fovea),
  sinusoidal tortuosity (more in veins), artery-vein collisions resolved by out-of-plane excursions,
  then "a continuous capillary bed" by either a 2D Voronoi algorithm or 2D space colonisation after
  removing the low-flow side of arterio-venous intersections below 5 um radius; everything is grown
  in a plane and projected onto a hemispherical mesh of 23-25 mm diameter (Results; Methods).
- Validation of the geometry: 19 OCTA images (PLEX Elite 9000, Zeiss; volunteers "not ascertained for
  disease status", mean age 39.9 +- 11.3 y) traced by hand in 3D with in-house software; ANOVA found no
  significant difference to 100 simulated networks in branching angle (p = 0.824), segment length
  (0.177), tortuosity (0.095), volume (0.061), diameter (0.593), by region (macula 5.5 mm circle, disc
  3.6 mm circle, periphery) (Fig. 3). (Non-significance with n = 19 is weak evidence of agreement.)
- Image formation is entirely learned: synthetic retinas embedded in 3D grids of 6.3 um axial and 21 um
  lateral resolution, three CycleGANs trained for 400 epochs with 43 OCTA en face images, 590 colour
  photographs, 570 FA images and 130 simulated networks; FID 3.06 for OCTA.
- Segmentation by the reverse generator, no manual labels: on OCTA mean Dice 0.35 (SD 0.12) against
  manual tracing with sensitivity 87.1% (SD 1.20): the network marks many small vessels that the manual
  tracing lacks; 0.67% of predicted vessels were judged hallucinations. On fundus photographs (label
  filtered at the camera's resolution) Dice 0.75 (0.11) on DRIVE and 0.82 (0.091) on STARE.
- Code: github.com/simonwalkersamuel/retinasim; simulation data on FigShare
  (10.6084/m9.figshare.26364181); clinical data not shareable.

### Lo et al. 2020 (TVST 9(2):38; PMC7424950; doi 10.1167/tvst.9.2.38) -- abstract, Methods, Tables 1-5 read (Europe PMC). Private data.

- Zeiss PlexElite swept-source, 6x6 mm sampled 500x500 (axial resolution 6.3 um, transverse 20 um),
  two repeats per B-scan, OMAG; superficial plexus (SCP) and deep vascular complex (DVC) en face images
  with the device's projection-artefact removal, exported at 1024x1024; 8 controls and 28 diabetic
  subjects.
- Labels for single-frame images were made on registered AVERAGES of several volumes (better contrast)
  and then paired with the single-frame image: the network learns to output the segmentation of the
  averaged image from one frame.
- INTER-RATER agreement for manual capillary-level segmentation: SCP accuracy 0.8300, Dice 0.6700; DVC
  accuracy 0.6874, Dice 0.7416 (Tables 3-4).
- Networks (Dice, SCP | DVC on 6x6 mm): A = initial weights only, trained on 76 manually segmented
  2x2 and 3x3 mm SCP images from other instruments: 0.8060 | 0.6469; B = trained only on the 6x6 mm
  set: 0.8586 | 0.8065; C = A fine-tuned on the 6x6 mm set (transfer learning): 0.8618 | 0.8139. The
  gain of pre-training on real images of another device is 0.3 (SCP) and 0.7 (DVC) Dice points.

### Soul: Xue et al. 2024 (Sci Data; PMC11297209; doi 10.1038/s41597-024-03665-7) -- abstract, methods, Tables 2-3 read (Europe PMC)

- Branch retinal vein occlusion only (no healthy eyes); Optovue RTVue XR, 6x6 mm; six subsets by
  number of injections and follow-up (48, 36, 37, 26, 20, 11 samples); vessel labels made by
  networks pre-trained on ROSE-1 SVC labels, fused, then corrected by hand ("human machine
  collaborative annotation"); on Figshare. The labels inherit the ROSE-1 labelling policy.

### Artery/vein labelling in OCTA

- Alfauri et al. 2026 (J Med Imaging 13:025501; PMC13004414) -- abstract and criteria read: Spectralis
  10x10 deg (about 2.9x2.9 mm) macular OCTA, 465 vessels of 20 healthy eyes; two masked readers using
  OCTA criteria (peri-arterial capillary-free zone, artery-vein crossings, caliber, intensity,
  tortuosity) reached 95.1% and 92.3% accuracy against colour-fundus / NIR ground truth, Cohen's
  kappa 0.84; no significant artery-vein difference in diameter (p = 0.261; OCTA-500: p = 0.442);
  mean intensity differed by 1.45% (n.s.) in their data and 1.63% (veins brighter, p < 0.0001) in
  OCTA-500. So in a 3 mm field the type of a vessel is carried by the capillary-free zone, by
  alternation and by crossings, not by width or brightness.
- Manjaly et al. 2026 (Ophthalmol Sci; PMC13734878) -- abstract, methods, Table 1 read: 17 eyes (29
  3x3 mm scans) of 9 healthy adults; labels traced on colour fundus photographs from the disc outwards
  and mapped to OCTA through NIR, deliberately sparse (capillary mesh unlabelled, masked loss), an
  "overlap" class at crossings; trained on 12 eyes, tested on 5: vessel Dice 88.6% (AUC 0.973);
  artery/vein classification inside true vessels Dice 96.3% / 96.1%; end to end 87.3% (arteries) and
  84.1% (veins).
- Gao et al. 2022, CAVnet (Ophthalmol Sci; PMC9562370; doi 10.1016/j.xops.2022.100149) -- abstract, methods, Table 2 read:
  montaged 6x17 mm widefield OCTA (RTVue-XR Avanti 70 kHz; Solix), 232 participants (32 healthy, 27
  diabetes without DR, 109 DR, 64 BRVO); 240 angiograms of 88 eyes for training, 302 of 144 eyes for
  testing; labels drawn by hand on enhanced OCTA images following the fundus photograph; artery F1
  94.2 +- 4.1%, IoU 89.3 +- 7.0%; vein F1 94.1 +- 4.3%, IoU 89.2 +- 7.2%; crossing points sensitivity
  76.3 +- 18.6%. Data not public.
- OCTA-500 baselines for comparison (above): artery Dice 87.3 (6 mm) / 89.6-90.8 (3 mm); vein 86.9-87.3 /
  88.0-89.7.

### Galdran et al. 2022 (Sci Rep; PMC9007957; doi 10.1038/s41598-022-09675-y) -- abstract, architecture section, Tables 6-7 read (Europe PMC)

- A minimal U-Net of about 34,000 parameters and a cascade of two ("Little W-Net", about 70,000
  parameters), "1-3 orders of magnitude less parameters than previously proposed CNNs"; training
  "takes approximately 20 min in a single consumer GPU".
- ROSE, same split as Ma 2021 (Tables 6-7; AUC / Dice %): ROSE-1 SVC: Little W-Net 94.95 / 79.03,
  OCTA-Net 94.53 / 76.97, CS-Net 93.92 / 76.08; ROSE-1 SVC+DVC: 94.05 / 78.47 against 93.75 / 75.76;
  ROSE-1 DVC: 97.71 / 70.82 against 96.73 / 70.74; ROSE-2: 86.25 / 69.70 against 86.03 / 70.77.
  A 70 k-parameter network is at the state of the art on ROSE, so small networks are a fair test bed.

### OCTAGON: Diaz et al. 2019 (PLoS One, doi:10.1371/journal.pone.0212364; arXiv:1811.10374) -- dataset section, Tables 3 and 5 read (arXiv HTML)

- DRI OCT Triton (Topcon), 320x320 px; 144 images of healthy eyes = 6 age decades (10-19 ... 60-69 y) x
  3 subjects x 2 eyes x 4 configurations (superficial / deep x 3x3 / 6x6 mm), plus 24 images of
  diabetic eyes (6 per configuration): 168 images in the paper. (The OCTA-500 paper's Table 1 lists
  OCTAGON with 213; a catalogue entry found by web search gives 144 healthy + 69 diabetic. Not
  resolved.)
- FAZ outlined by two expert clinicians in every healthy image (one in the diabetic ones).
- Agreement between the two experts: FAZ AREA, Pearson r: 3 mm superficial 0.93, 3 mm deep 0.54, 6 mm
  superficial 0.68, 6 mm deep 0.74 (Table 3); FAZ OVERLAP, Jaccard: 3 mm superficial 0.83, 3 mm deep
  0.72, 6 mm superficial 0.72, 6 mm deep 0.68 (Table 5). (Jaccard 0.83 = Dice 0.91; 0.72 = Dice 0.84.)
- The classical method of the paper: Jaccard 0.82 / 0.81 against the two experts on 3 mm superficial.

### SAM-OCTA (arXiv:2310.07183v2) -- Tables 7 and 8 read (arXiv HTML)

- LoRA fine-tuning of Segment Anything on OCTA-500 (full supervision). Table 8, Dice on the large
  vessel ("RV") label, 3 mm | 6 mm: U-Net 0.9068 | 0.8876; IPN 0.9062 | 0.8864; IPN-V2+ 0.9274 | 0.8941;
  FARGO 0.9112 | 0.8798; Joint-Seg 0.9113 | 0.8972; SAM-OCTA 0.9199 | 0.8869; SAM without fine-tuning
  0.5366 | 0.3101. FAZ Dice: U-Net 0.9747 | 0.8770; Joint-Seg 0.9843 | 0.9051; IPN-V2+ 0.9755 | 0.9084;
  SAM-OCTA 0.9838 | 0.9073; SAM without fine-tuning 0.9221 | 0.7802.
- Table 7 (no prompt points | with prompt points): capillary 0.8790 (3 mm), 0.8354 (6 mm); artery 0.8342 |
  0.8747 (3 mm), 0.8352 | 0.8602 (6 mm); vein 0.8409 | 0.8817 (3 mm), 0.8263 | 0.8526 (6 mm).
- A general-purpose foundation model without OCTA fine-tuning finds the FAZ (Dice 0.92 at 3 mm) but
  not the vessels (0.54).

### ROSE-O / ROSE-Z / ROSE-H: Hao et al. 2022 (arXiv:2208.10745) -- dataset section and Table I read (arXiv HTML)

- ROSE-O: the 117 ROSE-1 images (Optovue, 304x304, 3x3 mm) with new labels on the inner-vascular-
  complex image (SVC+DVC): vessels (RV), FAZ, and vessel junctions (RVJ) typed as bifurcation or
  crossing; split 90 / 27 (30 / 9 subjects; 10 + 3 healthy controls).
- ROSE-Z: Zeiss Cirrus HD-OCT 5000 AngioPlex, 126 images of 42 subjects (25 healthy, 15 DR, 2 AD),
  3x3 mm, 512x512 px, SVC / DVC / IVC. ROSE-H: Heidelberg Spectralis OCT2, 60 images of 20 eyes (12
  healthy, 8 CNV), 3x3 mm, used for testing only.
- Labelling: three trained imaging experts, reviewed and refined by two senior ophthalmologists,
  consensus = ground truth; a vessel pixel is one "with significantly higher pixel values than the FAZ
  area", isolated points are treated as noise; FAZ = "the largest closed loop surrounded by
  capillaries". No agreement statistic.
- Table I (Dice %, mean +- SD): ROSE-O vessels: U-Net 70.32 +- 4.34, OCTA-Net 75.83 +- 4.45, VAFF-Net
  76.58 +- 4.74; FAZ: U-Net 93.82 +- 1.61, VAFF-Net 95.19 +- 1.57; junction detection F1 75.42 +- 3.91,
  junction classification (bifurcation vs crossing) F1 72.35 +- 4.29. ROSE-Z vessels: U-Net 78.39,
  VAFF-Net 80.84; FAZ 91.17 / 92.71. ROSE-H (other device, test only): vessels U-Net 78.60, VAFF-Net
  81.62; FAZ U-Net 74.28 +- 23.36, VAFF-Net 81.06 +- 11.30: FAZ segmentation degrades strongly on an
  unseen device while vessel segmentation does not.
- Page: https://imed.nimte.ac.cn/ROSE-O.html.

### Preprint arXiv:2512.11060v1 (2025; authors not read, Cornell affiliations; builds on Kreitner's simulator) -- abstract read. DISEASE, out of scope now.

- The same simulator with a pathology module (capillary dropout, microaneurysms, neovascularisation,
  tortuosity) and automatic text; 100,000 image-text pairs; a vision-language model trained on them
  reaches 89.67% balanced accuracy on real OCTA for diabetic retinopathy without real training
  labels. Shows that the simulate-then-adapt route extends to disease.

### FRNet and ROSSA: Ning et al. 2024 (ICASSP; arXiv:2309.09483) and Gao et al. 2025 FRNet V2 (Biomimetics 10:207; PMC12024856) -- FT of dataset and results sections; public repository github.com/nhjydywd/OCTA-FRNet (commit 53e87f8, 9 Jan 2024, MIT) cloned and inspected

- ROSSA: 918 en face OCTA images, 320x320 px PNG; No. 1-300 annotated by hand (10-30 min per image),
  No. 301-918 by a Segment-Anything model fine-tuned on the first 300, with a little manual
  correction (about 2 min per image). Split: train_manual 100 (1-100), val 100 (101-200), test 100
  (201-300), train_sam 618 (301-918). Device, field size, slab and health status are NOT stated in the
  paper or README. Labels: larger vessels only (see the measurement below); no data licence stated.
- The repository also redistributes the OCTA-500 en face projection (ILM-OPL maximum projection) and
  large-vessel labels as image files: OCTA500_3M 140 / 10 / 50 (304x304 BMP, IDs 10301-10500) and
  OCTA500_6M 180 / 20 / 100 (400x400). A plain `git clone` (362 MB) gives all three sets without a
  login. (The 6 mm split of this repository, 180 / 20 / 100, is not the 240 / 10 / 50 of the OCTA-500
  paper.)
- FRNet-base: six residual blocks of 32 channels at full resolution, no down-sampling, 0.12 M
  parameters. Dice (%) (Ning 2024 Table 1, mean +- SD): OCTA_3M 91.15 +- 0.13 (U-Net, 14.3 M: 88.35 +-
  1.21; FARGO, 17.5 M: 91.68 +- 2.05); OCTA_6M 88.85 +- 0.09 (U-Net 85.03 +- 1.14; FARGO 89.15 +- 2.39);
  ROSSA 92.12 +- 0.11 (U-Net 89.53 +- 1.12). FRNet V2 (0.19 M): 91.63 / 89.10 / 92.52.
- Rationale stated by the authors: "OCTA images contain many tiny vessels, which may only consist of
  a few pixels"; down- and up-sampling loses them.

### Own measurements on the public label files (made in this session with ImageMagick; fraction of label pixels that are vessel)

- OCTA-500 3 mm, large-vessel label (FRNet repository copy): train 0.0657 +- 0.0085 (n = 140), val
  0.0623 +- 0.0103 (n = 10), test 0.0675 +- 0.0100 (n = 50); range 0.044-0.094. About 6.6% of the pixels.
- OCTA-500 6 mm, large-vessel label: train 0.0925 +- 0.0139 (n = 180), val 0.0897 (n = 20), test 0.0921
  +- 0.0140 (n = 100); range 0.046-0.131. About 9.2%.
- ROSSA: manual labels 0.1094 +- 0.0184 (train_manual, n = 100), 0.1082 +- 0.0174 (val), 0.1053 +- 0.0193
  (test); model-assisted labels 0.1217 +- 0.0159 (train_sam, n = 618). The model-assisted labels mark
  about 1.3 percentage points (12% relative) more pixels than the manual ones of the same data set.
- Giarratano (Edinburgh DataShare, 55 masks of 91x91 px): 0.4030 +- 0.1060, range 0.148-0.525. At
  9.87 um per pixel (3 mm / 304 px) every capillary is drawn one to two pixels (10-20 um) wide, i.e.
  two to three times the lumen; 40% of the pixels of a superficial-plexus image are "vessel" under
  this capillary-level labelling policy against 6.6% under OCTA-500's large-vessel policy on the same
  instrument and field.
- Visual check of one sample of each: the OCTA-500 3 mm label holds only the arterioles and venules
  that run towards the fovea (no capillary, no FAZ ring); the ROSSA sample shows a wider field with
  arcade vessels and their branches labelled down to small twigs, capillaries unlabelled.

### UniVG (arXiv:2604.10737v1, Apr 2026, preprint) -- abstract, setup, Tables 1 and 8 read (arXiv HTML). MEDIUM TRUST (preprint; own re-implementations of the baselines).

- Generative "data engine" (Stable Diffusion fine-tuned on 58,689 vascular images of five modalities;
  masks from space colonisation) for 5-shot vessel segmentation. OCTA task: OCTA-500 6 mm (300 images),
  five labelled images for training, the rest for testing; label = the large-vessel label.
- Table 1, OCTA-500, DSC / clDice (%), mean +- SD: U-Net with 5 labelled images 77.70 +- 5.45 / 84.99 +-
  5.38; nnU-Net with 5 labelled images 80.88 +- 4.99 / 86.93 +- 4.71; U-Net with all labels (5-fold) 83.01
  +- 4.21 / 88.90 +- 4.26; nnU-Net with all labels 85.77 +- 2.89 / 90.43 +- 2.81; "SOCT" (500 synthetic
  images made with Kreitner's configuration, same U-Net) 80.79 +- 4.64 / 86.92 +- 5.07; YoloCurvSeg 80.05
  / 86.07; MedSAM fine-tuned on 5 images 80.68 / 86.91; UniVG 81.71 +- 4.53 / 87.79 +- 4.68. Table 8:
  best published with 180 training images 88.68.
- Reading: on the large-vessel label a plain U-Net with FIVE labelled images is already within 5 Dice
  points of full supervision, and every pre-training or synthetic-data method tested sits in a band of
  2 points (80-82). Large-vessel segmentation is too easy a task to separate simulators by.

### Three-dimensional retinal OCTA and plexus labels (abstracts only)

- Luo et al. 2026 (Med Image Anal 110:103988; PMID 41689982), ABS: "the scarcity of manually annotated
  3D OCTA microvascular data"; introduces a "publicly accessible 3D microvascular dataset" and plans to
  release manual annotations. Size, device and access not read.
- Li et al. 2024 (Opt Express 32:471; PMID 38175076), ABS: 3D vessel segmentation in OCTA-500 volumes
  from 2D labels only, "considering that it is difficult to manually label 3D vessels".
- Zhang et al. 2020 (IEEE TMI 39:1335; PMID 31647423), ABS: 3D vessel surfaces from curvelet denoising
  and OOF; analysis restricted to small capillaries "to avoid the effect of tailing artifact from large
  vessels"; 260 repeated-scan volumes.
- Shaffer et al. 2025 (Ophthalmol Sci; PMC11609517; doi 10.1016/j.xops.2024.100605), ABS: a U-Net separates superficial, deep
  and avascular slabs from OCTA alone (235 cubes of 33 patients; Dice > 0.82 single-class, > 0.95 with
  synthetic two-class composites); "the vascular plexuses do not always obey the retinal laminations".
- Enders et al. 2019 (PLoS One; PMC6347178; doi 10.1371/journal.pone.0210505), ABS: Cirrus 5000 AngioPlex, 75 eyes (6 without
  retinal disease): projection artefacts in every eye below the superficial layer; segmentation
  artefacts in 55% (41/75) and motion artefacts in 49% (37/75) of eyes.
- Schneider et al. 2012 (Med Image Anal 16:1397; PMID 22705288), ABS: the angiogenesis-type arterial
  tree generator (oxygen demand, VEGF chemotaxis, bifurcation statistics) developed for macaque visual
  cortex, on which Menten 2022, DeepVesselNet and the "simulated arterial trees" of Wittmann 2024 rest.
- Coronado et al. 2023 (Sci Rep; PMC10504307; doi 10.1038/s41598-023-42062-9), ABS: a GAN that turns fundus photographs into
  OCTA-like vessel maps, trained with OCTA as target instead of manual labels.

### Todorov et al. 2020, VesSAP (Nat Methods 17:442; PMID 32161395) -- bioRxiv preprint v1 (10.1101/613257) read in part. MOUSE BRAIN, light-sheet microscopy, 3D.

- "the network was first pre-trained on a large, synthetically generated vessel-like data set and then
  refined on a small amount of manually annotated part of the real brain vessel scans"; the network
  trained on synthetic data alone "already yields acceptable segmentations"; refinement "converged
  after a few training epochs"; the real labelled set was 1.7% of the size of the synthetic set (0.02%
  of one brain scan).
- Accuracy 0.93 +- 0.01, F1 0.76 +- 0.01; Frangi filter F1 0.47 +- 0.18; four human annotators were not
  better than the network and "disagreed substantially".
- On labels at the resolution limit: "the radius of the capillaries (about 3 um) is in the range of
  our voxel resolution, therefore, a segmentation of the correct thickness down to a single pixel is
  difficult. This inconsistency with the label ... introduces a significant reduction to the
  F1-Score"; the authors ask for a metric that weights detection and tolerates the wall position.

### Own measurements on the public synthetic set of Kreitner 2024 (repository ./datasets, 500 graphs; made in this session)

- Vessel graphs (CSV; coordinates in units of 3 mm), all 500: 13,619 +- 226 edges per graph; projected
  vessel length per image area 57.6 +- 1.0 mm/mm^2 (range 50.6-60.8), both "complexes" together; sum of
  2 r L over the area 0.484 +- 0.009 (lumen area fraction if no vessel overlapped another); share of the
  length by radius: < 4 um 69.3%, 4-6 um 16.4%, 6-10 um 9.0%, >= 10 um 5.3%; radius minimum = 5th
  percentile = median = 2.50 um, 95th percentile 8.8 um, 99th 16.3 um, maximum 54 um; z extent of the
  nodes 91 +- 6 um.
- Labels (1216x1216, binary), first 100: fraction of vessel pixels 0.351 +- 0.005.
- Vessel-free centre of the label (flood fill from the centre pixel, 100 labels): area 0.366 +- 0.064 mm^2
  (range 0.204-0.553), equivalent diameter 0.68 +- 0.06 mm. Neither the "about 0.35 mm in diameter" of
  the paper's text nor twice the configured radius of 0.44-0.45 mm.
- Images shipped are 304x304 (GAN-adapted); one sample viewed next to a real OCTA-500 image: plausible
  texture; in the label the vessels are trees without closed capillary loops (meshes arise only where
  arterial and venous trees overlap in projection), the avascular zone is bordered by twig ends, not by
  a closed capillary ring, and the stems enter from random points of the image border.
