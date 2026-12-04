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
