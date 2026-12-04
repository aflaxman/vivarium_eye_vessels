# Synthetic OCTA and pre-training: what has been done and what made it work

Research pass of 2 December 2026. Topic: prior work on synthetic OCT angiography (OCTA) and on what
makes synthetic data useful for training.

How to read this file

- "FT" = the full text was read in this session; "PART" = the named sections and tables of the full
  text were read; "ABS" = abstract only; "SEC" = taken from another paper that was opened;
  "OWN" = measured in this session on public files (method given). Every number is followed by its
  place in the source. Animal and non-retinal work is marked.
- Articles found through PubMed and PubMed Central are cited with their DOI; the list with links is
  `prior_work.sources.json`. According to PubMed, the bibliographic data of those articles are as given
  there.
- Dice, DSC and F1 are the same overlap measure, 2TP / (2TP + FP + FN). clDice is defined in section 1.B.
- "Label" always means what a data set marks as vessel. It is a property of a labelling policy and of
  an instrument's image, not an anatomical quantity; section 1.C says for each data set what the policy
  is. No OCTA "vessel density" value of a device is reported here as anatomy.
- Appendix A holds the notes per source, in the order of reading, with more numbers than the summary.

## 1. Answers to the questions

### 1.A Menten et al. 2022 and Kreitner et al. 2024

Sources: Menten et al., MICCAI 2022, arXiv:2207.11102v1, FT with supplement; Kreitner et al., IEEE
Trans Med Imaging 43:2061-2073 (2024), [doi:10.1109/TMI.2024.3354408](https://doi.org/10.1109/TMI.2024.3354408),
arXiv:2306.10941v2, FT; the public repository github.com/TUM-AIMED/OCTA-seg at commit 9cdc313 (11 Aug
2025): README files and configuration files read, parameter defaults looked up, no code copied.

How the vessels are generated

| | Menten 2022 | Kreitner 2024 |
|---|---|---|
| Algorithm | Schneider 2012 angiogenesis model: oxygen and VEGF fields recomputed each step; sprouting, elongation, bifurcation of rooted binary trees (Sec. 3.1) | space colonisation after Rauch and Harders 2021: random "oxygen sinks" attract the nearest arterial node; a satisfied sink becomes a CO2 source that attracts venous trees (Sec. II-A) |
| Time per image | about 8 hours (stated by Kreitner, Sec. I) | "more than 10,000 nodes in less than a single minute" (Sec. IV-A) |
| Domain | 3200 x 3200 x 64 um slab, then deformed to retinal layers (suppl. Table 4) | 3 x 3 x 1/76 mm slab; repository config 1 x 1 x 0.0131 units of 3 mm (= 39 um) |
| Roots | "large vessel stumps that are radially distributed along the edges of the volume" | 16 root stumps at random on the four lateral faces (paper); `N_trees: 8` in the config |
| Plexuses | SVC first; DVC seeded by "vertical sprouts" from SVC nodes; SVC sheared to the ganglion cell layer and DVC to the inner nuclear layer of OCTA-500 OCT volumes (Iowa layer segmentation) | two parameter sets, "SVC" then "DVC", grown "in the same volume"; "we relax the realism in depth" (Sec. II-A, II-A4) |
| Avascular zone | VEGF secretion suppressed by a binary mask; size "based on previously reported sizes" (Samara 2015); no number given | no oxygen sinks inside a circle of radius r_FAZ ~ N(0.45, 0.021) mm (Table I; config N(0.44, 0.04)); fewer bifurcations near it; a rotation term and an outward term within 1.05 mm (eq. 7) |
| Smallest radius | r_min 2.25 um (SVC), 1.5 um (DVC); r_prune 1.5 / 1.0 um | every terminal 2.5 um; parents by r^k = r1^k + r2^k, k = 2.55 (SVC), 2.9 (DVC) |
| Other parameters | theta_c 1.025, theta_p 0.90, r_initial 22.5 um, m_b 16 / 12, lambda_g 1.00 / 0.25, bifurcation exponent 3.0 / 2.5 (suppl. Table 4) | iterations 100 / 100 (config: 100 / 150); sinks per iteration 1000 / 2000 (config 2000 / 2000); terminal segment 0.1 / 0.04 mm; sink spacing 0.135 / 0.045 mm (config 0.135 / 0.0675); perception distance 0.2925 / 0.0975 mm (config 0.2925 / 0.14625), cone 50 / 90 deg (Table I) |
| Capillaries | not simulated: "It is computationally infeasible to simulate the entire capillary vasculature" (Sec. 3.2) | the "DVC" phase produces a dense tree canopy of 2.5-um-radius twigs; trees only, no closed loops |

What the published Kreitner data set contains (OWN, 500 public graphs and 100 of the 500 labels):
13,619 +- 226 edges per graph; projected vessel length 57.6 +- 1.0 mm per mm^2 of image; 69.3% of the
length has the terminal radius (2.5 um), 5.3% has a radius of 10 um or more; radii up to 54 um; the
binary label at 1216 x 1216 px marks 35.1 +- 0.5% of the pixels; the vessel-free centre measures
0.366 +- 0.064 mm^2 (equivalent diameter 0.68 +- 0.06 mm); the nodes span 91 +- 6 um in depth without
any layer structure.

How the labels are derived

- Menten: the graph is voxelised; the image is a maximum intensity projection; the label holds every
  simulated vessel (Sec. 3.1).
- Kreitner: the same, but the label is rasterised at four times the image sampling: images 304 x 304
  (about 10 um per pixel), labels 1216 x 1216 (2.5 um per pixel = the smallest radius); the network
  receives the image up-sampled bilinearly and predicts at 1216 x 1216 (Sec. II-B). To be scored against
  a data set the label is filtered by radius and the image is not: OCTA-500 label only r > 10 um
  (config 0.0033 x 3 mm = 9.9 um), ROSE-1 r > 4.5 um (config 0.0015), Giarratano all vessels (Sec.
  III-B; config comments). "We estimate the thresholds by manually analyzing a few samples from each
  set."

Image formation

- Menten (Sec. 3.2; supplement Algorithms 1-4; sizes in pixels): (1) vitreous floaters: U(10,20) line
  segments, length N(30,10), thickness N(10,5), opacity U(0.5,1), Gaussian blur SD 10, multiplied into
  the image; (2) flow projection: vessels of radius >= 10 um projected along the beam and added with
  weight 0.5; (3) motion: U(2,5) cuts, shift U(0,5) px, as shear, stretch, buckle or "whiteout" (uniform
  noise U(0.5,1) along the cut); (4) capillary background: binomial noise, rate 0.01, one dilation step,
  mixed with weight 0.33.
- Kreitner, hand-made noise model (Sec. II-C1, eq. 8; defaults in the repository): (1) background: a
  second, dense simulated capillary image I_D multiplied by Beta noise whose two parameters vary over a
  9 x 9 control grid (each drawn as 10^(2b-1), b ~ Beta(2,2), i.e. 0.1 to 10) and combined by a
  pixel-wise maximum with the vessel map; (2) speckle and brightness: multiplication by a second Beta
  field, weight 0.7; (3) local contrast: exponent between 0.7 and 1.3 over a 9 x 9 grid; (4) blur: down-
  sampling by a factor U(0.25, 1) and up-sampling again. Weights lambda = 1, 0.7, 0.3 (Sec. III-C4).
  Further: flips, rotations by 90 deg and by up to +-10 deg.
- Kreitner, adversarial variant: the control points are moved by three steps of projected gradient
  ascent on the segmentation loss (lr 1e-3).
- Kreitner, learned variant (GAN): ResNet generator with 9 blocks, 70 x 70 PatchGAN discriminator; the
  reverse generator of CycleGAN is replaced by the segmentation network, so the cycle loss is a
  segmentation loss against the simulated label; an identity loss on real images; 50 epochs; real
  images of the target data set are needed, their labels are not. Edges with all descendants are
  removed with probability U(0, 0.02) to imitate non-perfusion.

Training set and network: Menten 32 to 3,200 synthetic images, the four networks of the ROSE paper;
Kreitner 500 synthetic images, a five-level 2D U-Net configured after nnU-Net (MONAI DynUNet), 30
epochs, batch 4, lr 1e-4, Dice + cross-entropy, connected components under 160 px removed.

Results (all against the public manual labels; mean +- SD over 5 splits in Menten, +- standard error over
5 folds in Kreitner)

| Test set | Method | Dice | clDice | Source |
|---|---|---|---|---|
| ROSE-1 | U-Net on real labels | 0.69 +- 0.02 | 0.60 +- 0.02 | Menten Table 1 |
| ROSE-1 | U-Net on 32 / 320 / 3,200 synthetic images | 0.54 / 0.56 / 0.57 | 0.47 / 0.48 / 0.49 | Menten Table 2 |
| ROSE-1 | synthetic, then fine-tuned on the real images | 0.71 +- 0.01 | 0.62 +- 0.02 | Menten Table 2 |
| ROSE-1 | CE-Net on synthetic (best of four networks) | 0.59 +- 0.02 | 0.51 +- 0.04 | Menten Table 1 |
| OCTA-500 3 mm (large vessels) | supervised nnU-Net | 0.912 | 0.940 | Kreitner Table IV |
| | Frangi / optimally oriented flux (OOF) | 0.807 / 0.734 | 0.848 / 0.785 | |
| | Menten's synthetic data | 0.765 | 0.779 | |
| | new simulation, no noise model | 0.734 | 0.731 | |
| | + random noise model / adversarial / GAN | 0.841 / 0.842 / 0.866 | 0.880 / 0.883 / 0.916 | |
| ROSE-1 | supervised nnU-Net | 0.717 | 0.700 | Kreitner Table IV |
| | Frangi / OOF | 0.670 / 0.594 | 0.601 / 0.559 | |
| | Menten's synthetic data | 0.591 | 0.615 | |
| | new simulation: none / random / adversarial / GAN | 0.613 / 0.650 / 0.644 / 0.670 | 0.546 / 0.656 / 0.654 / 0.666 | |
| Giarratano (all vessels) | supervised nnU-Net | 0.907 | 0.954 | Kreitner Table IV |
| | Frangi / OOF | 0.769 / 0.812 | 0.833 / 0.848 | |
| | Menten's synthetic data | 0.638 | 0.791 | |
| | new simulation: none / random / adversarial / GAN | 0.781 / 0.845 / 0.841 / 0.842 | 0.808 / 0.936 / 0.932 / 0.929 | |

Synthetic training beats the classical filters on all three sets once a noise model is used and stays
5 points of Dice (OCTA-500, ROSE-1) to 6 points (Giarratano) below supervised training on the same data.

Ablations that show which ingredient matters

- Noise model, OCTA-500 Dice (Kreitner Table V): none 0.734 -> + simulated capillary background 0.805
  -> + speckle 0.819 -> + local contrast 0.836 -> + down/up-sampling 0.841. The capillary background is
  the largest single step (+7.1 points).
- Simulation x image model, Dice on OCTA-500 | ROSE-1 | Giarratano (Kreitner Table VI): Menten simulation
  + Menten augmentation 0.765 | 0.591 | 0.638; new simulation + Menten augmentation 0.792 | 0.593 | 0.777;
  Menten simulation + GAN 0.776 | 0.603 | 0.578; new simulation + GAN 0.866 | 0.670 | 0.842. Modelling the
  small vessels gives +13.9 points on the capillary-level labels and +2.7 on the large-vessel labels.
- GAN frameworks (Kreitner Table VII, OCTA-500 Dice after 25 | 50 | 100 GAN epochs): CycleGAN 0.852 |
  0.818 | 0.826; CUT 0.845 | 0.833 | 0.820; NICE-GAN 0.336 | 0.358 | 0.391; own 0.836 | 0.866 | 0.826. A
  generator that is free to move vessels destroys the label; longer GAN training lowers the score.
- Menten Table 3 (ROSE-1, Dice / clDice / AUC): proposed 0.56 / 0.48 / 0.83; trees without the SVC/DVC
  structure 0.53 / 0.45 / 0.80; without the physics-based augmentations 0.52 / 0.47 / 0.70.

Limitations the authors state

- Menten: "our synthetic OCTA images are still distinguishable from real images"; the background
  "appears unrealistically empty"; scores below same-domain training, which they put down to ROSE-1
  labels lacking the smallest capillaries; the 3D result is only shown, "OCTA datasets with volumetric
  labels are not available".
- Kreitner on Menten: the simulation is rigid, slow, hard to tune and "partially ignoring the smallest
  capillaries".
- Kreitner on their own work: the label detail of the test sets differs and is inconsistent ("Poorly
  visible vessels, even if they were relatively large in diameter, were often ignored by the
  annotators"), so the numbers "need to be taken with a grain of salt"; the network "interprets
  stronger motion and shearing artifacts as vessels, since we did not explicitly steel our network
  against them" (Fig. 12); depth is not realistic and 3D is future work; the GAN needs more memory and
  became unstable on less realistic graphs.

Licences: the OCTA-seg repository is MIT (file LICENSE, "Copyright (c) 2023 Linus Kreitner"); it ships
500 synthetic images, labels and graphs, 100 background images and pre-trained models; no separate data
licence. The arXiv version of Kreitner 2024 is CC BY 4.0. Menten 2022 names no repository of its own.

### 1.B Other work on synthetic angiography and on what makes synthetic data transfer

Simulated or measured vessel graphs turned into images

- Wittmann et al. 2024 (MICCAI; arXiv:2403.07116; FT; MOUSE BRAIN, 3D OCTA). No simulation of vessels:
  1,137 patches of 250^3 voxels at 2 um are cut from graphs of corrosion casts. Image model: intensity
  from radius; angle-dependent signal loss for microvessels; projection "tails" under vessels as a
  geometric decay whose length grows with radius; Gaussian noise then smoothing. 3D U-Net, Dice / clDice
  in %: real labels of the same instrument 79.5 / 85.3; real labels of another instrument 54.1 / 65.4;
  Frangi 40.8 / 53.1; synthetic 74.8 / 80.9. Ablation: no artefacts 50.9 / 30.0; + noise 52.7 / 46.2; +
  tails 70.4 / 72.8; + angle-dependent loss 74.8 / 80.9; + elastic deformation 74.5 / 80.8; simulated
  arterial trees instead of the measured graphs 60.0 / 74.5 (large vessels 51.8 against 80.7) (Table 1).
- Brown et al. 2024 (Nat Commun, [doi:10.1038/s41467-024-50911-y](https://doi.org/10.1038/s41467-024-50911-y);
  PART). Whole-retina procedural model with 26 parameters (L-system seeding at the disc, constrained
  constructive optimisation, Murray exponent 2.4 +- 0.11, a macular growth step with a vessel-free
  fovea, a "continuous capillary bed" by a 2D Voronoi or space-colonisation step), planar, projected on
  a sphere. Image formation is learned only: CycleGANs trained with 43 OCTA en face images (PLEX Elite
  9000). Segmentation by the reverse generator: OCTA Dice 0.35 (SD 0.12) against manual tracing,
  sensitivity 87.1%; 0.67% of predicted vessels judged hallucinated; fundus photographs Dice 0.75
  (DRIVE), 0.82 (STARE). Code github.com/simonwalkersamuel/retinasim.
- Tetteh et al. 2020, DeepVesselNet (Front Neurosci, doi:10.3389/fnins.2020.592352; arXiv:1803.09340; PART; 3D MRA and
  microCT). Trees from the Schneider simulator for pre-training. TOF-MRA Dice: pre-trained only 81.5;
  fine-tuned 86.68; from scratch 86.39, with about 50% more iterations to converge (Tables II, III).
- Todorov et al. 2020, VesSAP (Nat Methods 17:442, [doi:10.1038/s41592-020-0792-1](https://doi.org/10.1038/s41592-020-0792-1);
  bioRxiv preprint read in part; MOUSE BRAIN, light-sheet). Pre-training on synthetic vessel-like
  volumes, refinement on real labels 1.7% the size of the synthetic set; F1 0.76 +- 0.01, Frangi 0.47.
- Chollet et al. 2024 (MIDL short paper; arXiv:2405.13757; FT; post-mortem human brain OCT). Random
  splines with wide parameter ranges gave Dice 0.627, simulated physiological trees 0.605, splines with
  narrow ranges less; the simulated trees under-segment (false negative rate 0.511), the wide splines
  over-segment (false positive rate 0.330).
- Schneider et al. 2012 (Med Image Anal 16:1397, [doi:10.1016/j.media.2012.04.009](https://doi.org/10.1016/j.media.2012.04.009);
  ABS; macaque cortex model): the generator behind Menten 2022, DeepVesselNet and the "simulated
  arterial trees" of Wittmann 2024. Rauch and Harders 2021 (Eurographics short paper): not opened.
- A 2025 preprint from another group (arXiv:2512.11060; ABS) uses Kreitner's simulator with diabetic
  lesions and automatic
  text; a vision-language model trained on 100,000 synthetic pairs reaches 89.67% balanced accuracy on
  real OCTA. Disease; out of scope for now.

Generative models and translation

- vesselFM (arXiv:2411.17386v2; PART; 3D, mostly not retina). Training mix 70%
  domain-randomised synthetic (500,000 pairs: measured vessel patches under random spatial transforms,
  Perlin-noise and geometric backgrounds, a long list of random intensity artefacts), 20% real (115,000
  patches of 23 data sets), 10% from a mask-conditioned flow-matching generator. 3D mouse-brain OCTA,
  Dice / clDice: zero-shot 46.9 / 67.1; one labelled patch 72.1 / 83.7 against 65.6 / 73.8 from scratch;
  three patches 75.7 / 84.0 against 67.4 / 75.8 (Table 2). Zero-shot on brain MRA: real only 65.5; real +
  randomised 69.4; all three 74.7; randomised only 55.3; generated only 14.3 (Table 3). Conditioning the
  generator on real annotated masks instead of synthetic ones costs 4.5 Dice points (Table 4).
- UniVG (arXiv:2604.10737, 2026 preprint; PART). Stable Diffusion fine-tuned on 58,689 vascular images
  as a "data engine" for 5-shot segmentation; OCTA-500 numbers in 1.D.
- OCT-to-OCTA translation: TransPro (Li et al. 2024, Med Image Anal 98:103311,
  [doi:10.1016/j.media.2024.103311](https://doi.org/10.1016/j.media.2024.103311); ABS) and a Brownian-
  bridge diffusion model (Badhon et al. 2025, [doi:10.3389/fmed.2025.1655453](https://doi.org/10.3389/fmed.2025.1655453);
  ABS) report image similarity. A 2026 preprint (arXiv:2608.15626; PART) probes two such synthesizers
  with a frozen segmenter trained on real OCTA: at PSNR 31 dB and SSIM 0.90 the large-vessel Dice falls
  from 0.862 to 0.831 and the capillary Dice from 0.798 to 0.635, and "this detail is fabricated, not
  blurred".
- X-GAN (arXiv:2503.06743) reports Dice above 97% for every method on OCTA-500 and ROSE; these values
  are incompatible with all other published numbers on the same labels and are not used.

What makes synthetic data transfer

- Domain randomisation, SynthSeg (Billot et al. 2023, Med Image Anal 83:102789, doi:10.1016/j.media.2023.102789; arXiv:2107.09559; PART;
  BRAIN MRI). Images are sampled from label maps with random contrast, bias field, gamma and
  resolution. Variants whose contrast and resolution were narrowed to the target domain were 1.4 and
  2.6 Dice points worse although retrained per domain; tighter intensity priors cost 2.1; removing the
  bias field 3.7; removing spatial deformation 4.3 (Sec. 5.2). Five training label maps suffice.
- Fractal structures on real backgrounds, FreeCOS (Shi et al. 2023, arXiv:2307.07245; PART;
  X-ray coronary angiography). Dice: supervised 0.724; FreeCOS 0.661; a U-Net trained on fundus labels
  and applied 0.365 (Table 1). The synthesis alone gives 0.615; without varied widths 0.354; without
  varied lengths 0.358; without varied angles 0.415; without real background statistics 0.459; without
  varied intensities 0.569; without blur 0.547 (Table 5). 15 synthetic images give 0.629, 150 give
  0.661 (Table 6).
- Topology-aware loss, clDice (Shit et al. 2021, CVPR; arXiv:2003.07311; PART). With skeletons S of the
  prediction P and the label L: Tprec = |S_P ∩ L| / |S_P|, Tsens = |S_L ∩ P| / |S_L|, clDice = their
  harmonic mean; loss (1 - a)(1 - Dice) + a (1 - clDice), a <= 0.5. Fundus (DRIVE): Dice 78.2 -> 78.3,
  clDice 78.0 -> 80.3, Betti-1 error 1.86 -> 1.33 (Table 1).
- The label at the limit of resolution. Kreitner: label at 2.5 um per pixel under a 10 um image, and a
  radius cut per test set (1.A). Todorov: capillaries of about 3 um radius at the voxel size make "a
  segmentation of the correct thickness down to a single pixel ... difficult", which "introduces a
  significant reduction to the F1-Score". Wittmann: manual capillary annotations are "inflated"
  relative to the true calibre (supplement Fig. 6). ROSE: experts could not "perceive the diameters of
  small capillaries" and traced centre lines instead (Sec. III-A). OWN: on the same instrument and
  field the large-vessel label of OCTA-500 marks 6.6% of the pixels and the capillary-level label of
  Giarratano 40%.
- Network size. Full-resolution networks without down-sampling: FRNet-base, 0.12 M parameters, Dice
  91.15 on OCTA-500 3 mm against 88.35 for a 14.3 M U-Net (Ning et al. 2024, arXiv:2309.09483, Table 1);
  a 70,000-parameter cascade is at the state of the art on ROSE (Galdran et al. 2022, Sci Rep,
  [doi:10.1038/s41598-022-09675-y](https://doi.org/10.1038/s41598-022-09675-y), Tables 6-7);
  DeepVesselNet-FCN has 0.05 M parameters.
- Self-supervised and foundation models for OCTA. SAM-OCTA (arXiv:2310.07183; PART): low-rank
  fine-tuning of Segment Anything with all OCTA-500 labels reaches the supervised level (large vessels
  0.9199 at 3 mm); without fine-tuning the same model gives 0.5366 on vessels and 0.9221 on the FAZ.
  A frozen encoder pre-trained by masked autoencoding on 26,685 structural OCT volumes with a trained
  decoder segments OCTA-500 at Dice 0.873 / 0.866 / 0.833 (large vessel / FAZ / capillary) (SEC, in
  arXiv:2608.15626). VAMAE (arXiv:2604.06583; PART) pre-trains a masked autoencoder on 500 OCTA-500
  images with vessel-aware masking and reports +5.6 Dice at full labels and +9.9 at half; its baselines
  are far below the published ones, so only the direction is usable. No model pre-trained on a large
  OCTA en face collection was found. DCSS-Net (Chen et al. 2022, [doi:10.1364/BOE.458004](https://doi.org/10.1364/BOE.458004);
  ABS) claims parity with full supervision from "very little labeled data"; the numbers could not be
  opened.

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

## Appendix A. Notes per source, in the order of reading

These are the working notes of the pass. Where a later check corrected something, the sections
above hold the corrected statement.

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

## Appendix B. Local copies made in this pass (scratchpad, not part of the project)

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/research/`.
They are downloads from public sources and are untrusted data: read them, do not run anything in them.

- `repos/octa-seg/`: shallow clone of github.com/TUM-AIMED/OCTA-seg (MIT), with `datasets/` (500 synthetic
  images 304x304, labels 1216x1216, vessel graphs as CSV, 100 background images).
- `repos/octa-frnet/`: shallow clone of github.com/nhjydywd/OCTA-FRNet (MIT code), with
  `dataset/OCTA500_3M` (140 / 10 / 50), `dataset/OCTA500_6M` (180 / 20 / 100) and `dataset/ROSSA`
  (100 / 100 / 100 manual + 618 model-assisted): images and large-vessel labels.
- `dl/giarratano_dl/`: the two archives of doi 10.7488/ds/2729 (CC BY 4.0), unpacked to `orig/` (55
  TIFF ROIs, 91x91) and `seg/` (55 PNG masks).
- `dl/arxiv/`, `dl/pmc/`, `dl/pages/`: the texts that were read.
- `tools/`: the small scripts used for fetching, for the search log and for the measurements
  (`graphstats.py` for the graph statistics; the label fractions were taken with ImageMagick
  `convert FILE -format '%[fx:mean]' info:`).
