"""Verdicts of the re-reading, one entry per row of the colleague's claims table.

status: "confirmed"      the number is in the source with the meaning, unit, population, device and region of the row
        "corrected"      the number, or what the row says it means, has to be changed; "was" and "is" say how
        "not_checkable"  the source could not be opened to the depth the row needs
how:    how the source was read in this check (own fetch from PubMed Central unless said otherwise)
"""

FULL = "full text, fetched again from PubMed Central for this check"
PAGE = "PMC page, extract with verbatim quotes (the publisher gives PMC no XML)"
ABST = "abstract (PubMed); no open full text"

VERDICTS: dict[str, dict[str, str]] = {
    "Q1-01": {
        "status": "confirmed", "how": FULL,
        "evidence": "19 subjects without known retinal disease (23 to 49 years), AngioVue 3x3 mm, 304x304, slab 3 um above ILM to "
        "16 um below IPL; end points -32 % (five frames) and -37 % (ten); 'average vessel length' of AnalyzeSkeleton "
        "+14 % and +17 %; asymptote statements 8 % and 5 %, 4 % and 3 %.",
        "note": "In the study with ten acquired frames the 'one frame' is the best of ten by mean gradient; the second study, "
        "with frames in the order of acquisition, gives the same 32 %. The binarisation before the skeleton is not "
        "described, so only the relative change is usable. A frame is a merged X-fast/Y-fast volume.",
    },
    "Q1-02": {"status": "confirmed", "how": FULL,
              "evidence": "'The results suggest that the average PICA was unaffected by frame averaging'; within 500 um of the FAZ."},
    "Q1-03": {
        "status": "confirmed", "how": FULL + "; S1 table downloaded again from the publisher and summarised with an own reader",
        "evidence": "22 healthy controls, 99 ROIs; means 213.0 / 176.8 / 154.2 / 139.2 / 129.4 / 102.6 at 1 / 2 / 3 / 4 / 5 / 10 "
        "frames; paper: -51.2 % from 1 to 10, Table 1: -35.0 to -41.1 % at five frames.",
        "note": "The single frame is the 'reference image', chosen as the one 'with the highest contrast and the least motion "
        "artifact' of ten. End points are those of a skeleton of the ROI resized x6 after an adaptive threshold "
        "(50x50 px); skeleton ends at the ROI border are counted.",
    },
    "Q1-04": {"status": "confirmed", "how": FULL + "; S1 table, own reader",
              "evidence": "15.9 / 18.5 / 20.9 / 24.9 / 30.7 um at 1 / 2 / 3 / 5 / 10 frames; +91.0 % in the text.",
              "note": "A segment runs between end points and/or branch points, so the length also depends on branch points."},
    "Q1-05": {"status": "confirmed", "how": FULL + "; S1 table, own reader",
              "evidence": "22.63 / 24.34 / 24.80 / 24.98 / 25.01 mm-1; +10.6 %; ICD 34.5 and 36.1 um (+4.5 %, not significant)."},
    "Q1-06": {
        "status": "corrected", "how": "recomputed from the S1 table",
        "evidence": "213.0 / (22.633 x 0.3506) = 26.8 per mm; 14.8 and 11.7 at five and ten frames; 608, 369 and 293 per mm2.",
        "was": "26.8, 14.8 and 11.7 free ends per mm of skeleton at 1, 5 and 10 frames",
        "is": "26.8, 14.8 and 11.7 END POINTS per mm, of which about 34 per ROI are ends at the ROI border (about 17 rows "
        "35 um apart cross a ROI 592 um wide); interior free ends about 23, 11 and 8 per mm (own estimate, not in the "
        "paper), a fall of about 60 % from one frame to ten instead of 52 %",
        "note": "The arithmetic is right. The single frame is the best of ten.",
    },
    "Q1-07": {"status": "confirmed", "how": FULL + "; S1 table, own reader",
              "evidence": "0.722 / 0.974 / 1.038; +44.4 % in the text.",
              "note": "This 'SNR' is (mean signal - mean background) / sqrt(sum of the two variances) on masks made from the "
              "ten-frame skeleton dilated to 15 um, i.e. a contrast-to-noise ratio."},
    "Q1-08": {
        "status": "corrected", "how": FULL,
        "evidence": "Table 2, control eyes (28 eyes of 19 subjects): SRL inner ring VLD 19.48 (0.83) averaged, 21.75 (1.21) single; "
        "SRL total 18.22 and 20.66; DRL inner ring 20.59 and 21.88; PD inner ring 0.36 and 0.40. Cirrus 5000, 3x3 mm, "
        "245x245, four repeats, OMAG.",
        "was": "single frames carry noise fragments that the skeleton counts; a tenth of the single-frame skeleton is noise",
        "is": "numbers right; the authors put the lower value down to 'less vessel discontinuity and artefactual spines in the "
        "averaged images' and fewer artifactual flow signals in non-vascular areas. The single image is the one with the "
        "highest signal strength of five; the averaged picture is a registered 819x819 px stack given back to the "
        "device algorithm. The share that is noise in the background, as against spurs on rough vessel edges or the "
        "algorithm meeting a smoother picture, is not measured",
    },
    "Q1-09": {"status": "confirmed", "how": FULL + " (abstract and Table 1 agree)",
              "evidence": "RVO eyes: SRL 15.5 +- 2.5 against 17.8 +- 2.4 per mm; DRL 16.2 +- 1.4 against 18.5 +- 1.6; ten patients."},
    "Q1-10": {"status": "confirmed", "how": FULL,
              "evidence": "Skeleton density 0.187 / 0.183 / 0.181 (suspects) and 0.176 / 0.169 / 0.163 (glaucoma) at 1 / 2 / 3 frames; "
              "ICD 22.46 to 25.11 um; 'fewer capillary endpoints' is a description of a figure."},
    "Q1-11": {"status": "confirmed", "how": ABST,
              "evidence": "Uji 2017: 21 healthy, 18 eyes analysed, nine cubes, Cirrus 5000; VD, VLD and FD fall, VDI rises. Uji 2018: gain "
              "diminishes beyond five frames, significant at three.",
              "note": "No values in either abstract; none found quoted in the open articles that cite them."},
    "Q1-12": {"status": "confirmed", "how": FULL,
              "evidence": "20 healthy eyes, PLEX Elite, nine frames; 'VLD and FD were lower in averaged images than in single images of "
              "the same size'; 6 mm averaged equal to or better than 3 mm single.",
              "note": "Direction only; the values are in a figure."},
    "Q1-13": {
        "status": "corrected", "how": ABST,
        "evidence": "'Fifteen eyes of eight healthy individuals'; three devices; devices differ P < .0001; vessel length P > .107; "
        "'After averaging images, VD was significantly different from the single images for each device and plexus "
        "(P < .05) but remained within 1% of the value of a single scan'.",
        "was": "15 healthy eyes; after averaging the density stays within 1 % of the single scan",
        "is": "15 eyes of 8 healthy people; after averaging the density differs significantly from the single scan (P < .05) "
        "and stays within 1 % of it; the abstract does not say whether 1 % is relative or a percentage point, nor name "
        "the devices",
    },
    "Q1-14": {"status": "confirmed", "how": ABST,
              "evidence": "0.52 +- 0.22 to 0.77 +- 0.25; 19.58 +- 4.04 to 25.05 +- 4.73 dB; six normal subjects, ten volumes, prototype 1060 nm."},
    "Q1-15": {"status": "confirmed", "how": FULL,
              "evidence": "Mouse brain, OMAG, N = 2 to 12; 'steepest from N = 2 to 4 ... plateau at N>10'; AngioVue: '2 consecutive "
              "orthogonal volume scans with 2 repeated B-scans'."},
    "Q1-16": {
        "status": "confirmed", "how": FULL,
        "evidence": "Ten healthy subjects, AngioVue 2018.1, 20 merged volumes, full retinal slab exported raw; medians 32.1 to 34.8 % "
        "in the capillary categories (IQR 9 to 12), 15 to 16 % in major arterioles and venules.",
        "note": "One pairwise difference between capillary categories is 'only just significant' (venule-net against FAZ-net, "
        "p = 0.05). The value is of the exported intensity after x2 upscaling and rigid plus non-linear registration, "
        "in a full-thickness projection, at centrelines taken from the mean picture (segments that are dark in most "
        "frames are not in it). Own bound, not in the paper: if the only variation were a pixel being fully dark in a "
        "share p of the frames, the coefficient of variation would be sqrt(p / (1 - p)); 33 % then allows p of at most "
        "0.10.",
    },
    "Q1-17": {"status": "confirmed", "how": "recomputed",
              "evidence": "sqrt(33^2 - 16^2) = 28.9.",
              "note": "Right as arithmetic. The premise is untested: misregistration and partial volume act more on a line two "
              "pixels wide than on the middle of a wide vessel, and wide vessels sit near the top of the display range; "
              "the share proper to capillaries is then below 29 %. Not a number to fit to."},
    "Q1-18": {"status": "confirmed", "how": FULL,
              "evidence": "Control superficial complex mean VD 0.1288; 'capillary shunting with a frequency on the order of 10 s of "
              "seconds is particularly visible in the inner-ring capillaries of the FAZ' (description of a figure)."},
    "Q1-19": {
        "status": "corrected", "how": PAGE + ", two extracts",
        "evidence": "Section 3.4: more than 100 segments per plexus traced in 'four repeated volumes from subject #1 (healthy)'; "
        "mean and median coefficient of variation 0.194 and 0.164 for SCP + ICP, 0.160 and 0.154 for DCP.",
        "was": "0.194 and 0.164 (superficial and intermediate), 0.160 and 0.154 (deep), between two acquisitions",
        "is": "mean 0.194 and median 0.164 for the superficial + intermediate segments, mean 0.160 and median 0.154 for the "
        "deep ones, over four repeated volumes of ONE healthy subject",
    },
    "Q1-20": {
        "status": "corrected", "how": FULL,
        "evidence": "82 eyes of 82 healthy subjects (18 to 50 years), Cirrus 3x3 mm, five successive scans; vessel density of the "
        "annulus 22.4 mm-1, CoV 3.0 % (3 mm circle 21.3, 3.1 %); ICC 0.859 and 0.867; first measurement against the mean "
        "of five: 'superior region (2.7 mm^-1) ... nasal region (1.9 mm^-1)'.",
        "was": "ICC 0.86 to 0.88; one acquisition within 2 mm-1 of the mean of five",
        "is": "ICC of the skeleton length 0.86 to 0.87 (0.88 is perfusion density); discrepancy of the first acquisition 1.9 to "
        "2.7 mm-1 by sector",
    },
    "Q1-21": {
        "status": "corrected", "how": FULL,
        "evidence": "94 healthy participants (11.6 to 66 years), AngioVue, five registered volumes averaged, FULL retinal slab (ILM to "
        "9 um below OPL), field 2380 um square; density 48.91 +- 2.01 %; mean PICA without FAZ 0.0012 +- 0.0001 mm2, "
        "PICA SD 0.0016; summed 2.623 without and 2.895 mm2 with the FAZ.",
        "was": "the summed intercapillary area with the FAZ equals the whole background of the field: a real image has all its "
        "background in small cells after five frames, a dual threshold and smoothing",
        "is": "the equality is an identity of the method: the intercapillary areas are ALL connected components of the "
        "background (regionprops; those under 51 px2 left out), open or closed. The picture analysed is not a "
        "threshold of the image but a skeleton (dual threshold 20/35, adaptive threshold with a 15-px window on the x6 "
        "image, median filter, spur removal) dilated with a disk of radius 5 px, plus a mask of large vessels, of a "
        "full-thickness slab. What the paper shows is that in such a picture the background falls into about 2200 "
        "components of 1200 um2 on average",
    },
    "Q1-22": {"status": "confirmed", "how": "recomputed",
              "evidence": "2.623 / 0.0012 = 2186 regions (386 per mm2); (0.0016^2 + 0.0012^2) / 0.0012 = 0.0033 mm2.",
              "note": "The regions are those of Q1-21 (dilated skeleton, full slab)."},
    "Q1-23": {
        "status": "confirmed", "how": FULL + " (the colleague had it from the notes only)",
        "evidence": "15 eyes without ocular pathology (23 to 50 years), AngioVue, slab 3 um above ILM to 16 um below IPL, five best "
        "of ten frames averaged; 1872 +- 276 / 1535 +- 96 / 484 +- 119 end points; average PICA 2003 +- 248 / 2612 +- 415 / "
        "7820 +- 2127 um2; total PICA 3.78 +- 0.44 mm2 and density 49.0 % at 3 mm.",
        "note": "Superficial slab. From total PICA, FAZ (0.316 mm2) and density the analysed area is about 8.0 mm2, and the "
        "background holds about 1890 regions (235 per mm2).",
    },
    "Q1-24": {
        "status": "corrected", "how": "recomputed with the area that the paper's own totals give",
        "evidence": "(3.78 + 0.316) / (1 - 0.490) = 8.03 mm2; 1872 / 8.03 = 233 per mm2.",
        "was": "about 200 to 330 end points per mm2; roughly 10 to 25 per mm of skeleton",
        "is": "about 230 per mm2; 12 to 18 per mm for a skeleton of 13 to 20 mm-1 (the skeleton length is not reported)",
    },
    "Q1-25": {"status": "confirmed", "how": FULL,
              "evidence": "Canon OCT HS-100, 112 eyes of 108 patients (64.2 +- 13.1 years); VD does not differ between original, "
              "averaged and denoised (P = 0.92, 0.42, 0.23); VLD, VDI and FD of the denoised image differ.",
              "note": "Direction only; the values are in a figure."},
    "Q2-01": {
        "status": "corrected", "how": FULL,
        "evidence": "AOSLO FA 31.5 +- 4.2, 32.3 +- 6.0, 34.4 +- 7.1 mm-1; OCTA 31.4 +- 4.3, 31.7 +- 6.0, 33.6 +- 6.8; differences "
        "4.2 %, 5.2 %, 5.6 %; four healthy controls and 11 vasculopathic patients; one AngioVue acquisition.",
        "was": "next to the FAZ one acquisition holds nearly all of the length",
        "is": "numbers right, pooled over 4 healthy and 11 diseased eyes. Both skeletons were made semi-automatically and "
        "'manual cleanup was done by an expert reader', on the superficial and deep slabs superimposed: the agreement "
        "is that of a skeleton an expert has tidied, and says nothing about breaks in the raw picture",
    },
    "Q2-02": {"status": "confirmed", "how": FULL,
              "evidence": "Lumen 19.9 +- 5.9 um on OCTA against 14.2 +- 6.3 um; difference 5.7 +- 3.2 um over 273 segments; missing "
              "segments 'likely owing to slow flow' and to vessels 'very close to ones that were already identified'."},
    "Q2-03": {"status": "confirmed", "how": FULL,
              "evidence": "10.2 +- 2.8 um (n = 15) against 10.1 +- 2.4 um (n = 15), P = 0.95; median score +2.5 at 0.5 and 1.0 mm; 16 "
              "healthy, 7 usable.",
              "note": "The OCTA scan is 216x216 A-scans with five repeats (13.9 um per pixel; stated beam width 22 um), coarser "
              "than the 304x304 exports of the test sets, so pairs merge more easily here."},
    "Q2-04": {
        "status": "corrected", "how": FULL,
        "evidence": "'40.5% of vessels, which AO-SLO recognized as the deep layer was imaged in the superficial vessel layer in OCTA'; "
        "'three superficial and three deep vessels were randomly chosen' per image at 1.0 mm (14 images).",
        "was": "40.5 % of the vessels of the deep layer appear in the superficial slab of the OCTA",
        "is": "40.5 % of about 42 chosen vessels that the adaptive optics image showed only with the focus on the "
        "photoreceptors; the paper itself says that with the focus on the nerve fibre layer 'part of capillary network "
        "in the inner vascular plexus could not be imaged well', so some of these are superficial vessels. Old AngioVue "
        "slab (ILM - 3 um to IPL + 15 um). Not a measure of how much of the deep bed a superficial slab shows",
    },
    "Q2-05": {"status": "confirmed", "how": FULL,
              "evidence": "Table 2 (vessels per 100 um of grid line): 1.02 / 0.47, 1.62 / 0.93, 1.74 / 1.11, 1.73 / 1.11; all 1.58 +- 0.106 "
              "against 0.95 +- 0.07 (n = 35); twenty volumes averaged voxel-wise; spot 13 um; haematocrit about 40 %.",
              "note": "Layer projections of the OCTA carry projection tails of the vessels above, so the layer values are upper "
              "bounds. Pig eyes perfused with expired human red cells."},
    "Q2-06": {"status": "confirmed", "how": FULL, "evidence": "669.2 +- 30.98 against 439.6 +- 43.3 um; 5.5 +- 0.45 against 2.6 +- 0.28; n = 49."},
    "Q2-07": {"status": "confirmed", "how": FULL,
              "evidence": "Table 5A: 81.5 / 47.0 (A), 47.4 / 37.6 (B), 59.7 / 45.9 (C); Table 6: dive 50.6 and 18.8 deg; after the dive "
              "64.8 of 368.7 um and 248.7 of 464.6 um."},
    "Q2-08": {
        "status": "corrected", "how": FULL,
        "evidence": "Table 5B: track missing at a branch point 25.00 / 36.84 / 50.00 %; end of track 7.40 +- 0.25 (OCTA) against "
        "7.01 +- 0.31 um (confocal), P = 0.168.",
        "was": "visibility is lost at a division, not with calibre",
        "is": "numbers right; the abstract of the same paper lists 'an underrepresentation of retinal microvessels smaller "
        "than 10 um'. The 7.4 against 7.0 um compares two points on tracks that are all of capillary size: among "
        "capillaries calibre does not decide, but capillaries as a class are what is missed",
    },
    "Q2-09": {"status": "confirmed", "how": ABST,
              "evidence": "'density of vascular structures on OCTA (40.2% +- 10.1%) ... histology (52.1% +- 9.3%)'; capillary diameter "
              "10.2 +- 2.4 against 8.2 +- 2.4 um; 23 pairs from 4 of 13 donor eyes.",
              "note": "The density is of all vascular structures, the diameter of capillaries."},
    "Q2-10": {"status": "confirmed", "how": "recomputed",
              "evidence": "(40.2 / 10.2) / (52.1 / 8.2) = 0.62.",
              "note": "Right as arithmetic; it divides a density of all vessels by a width of capillaries, so it is an order of "
              "magnitude, not a length ratio of capillaries."},
    "Q2-11": {"status": "confirmed", "how": FULL,
              "evidence": "'number of capillaries per 100 um of retinal artery in the capillary-free zone was significantly greater on "
              "histology images (1.80 +- 0.33) than in OCTA (0.60 +- 0.19)'.",
              "note": "Histology: five donor eyes, 69.8 years; OCTA: 16 normal subjects, 24 to 51 years."},
    "Q2-12": {"status": "confirmed", "how": FULL,
              "evidence": "43 healthy controls (45.9 +- 17.5 years), Solix 3x3 mm 400x400, six volumes averaged, deep plexus slab, "
              "annulus 0.6 to 1.5 mm; 1.79 +- 1.42 segments, 0.35 +- 0.40 mm.",
              "note": "Both the structural and the flow picture pass a deep-learning denoiser trained on angiograms, and only "
              "capillaries that the structural picture shows can be counted: a lower bound."},
    "Q2-13": {"status": "confirmed", "how": "recomputed", "evidence": "pi (1.5^2 - 0.6^2) = 5.94 mm2; 0.35 / 5.94 = 0.059 mm per mm2."},
    "Q2-14": {"status": "confirmed", "how": PAGE,
              "evidence": "'at least one nonperfused capillary segment in five (31%) of the 16 healthy nonfellow eyes'."},
    "Q2-15": {"status": "confirmed", "how": FULL,
              "evidence": "Three rats, 1300 nm: 'signal from RBCs in 80 to 90 deg vessels is 3.4 +- 0.6 (mean +- SD) times that of 20 to "
              "30 deg connecting vessels'; some connecting vessels 'were only seen afterwards'.",
              "note": "The authors add that 'hematocrit differences and sporadic RBC flow through capillaries may also contribute'."},
    "Q2-16": {"status": "confirmed", "how": PAGE,
              "evidence": "Healthy volunteer, AngioPlex beside AO-OCTA: 'different closed loops can be observed that are not present in "
              "the AO-OCTA image'; 'vessels that are close together cannot be separated'; about 20 um against about 4 um."},
    "Q2-17": {"status": "confirmed", "how": FULL, "evidence": "'so many capillaries are displayed with discontinuities' (introduction; no data)."},
    "Q2-18": {"status": "confirmed", "how": ABST,
              "evidence": "Spaide 2015: 95.3 % against 4.7 % (12 healthy eyes). Mammo 2015: 31.2 +- 1.6 % against 19.3 +- 1.9 % (12 normal eyes)."},
    "Q3-01": {"status": "confirmed", "how": PAGE,
              "evidence": "'For the 8 um channels, the decorrelation value increase from 0.05 to ~0.11 while the HCT changes from 32% to "
              "45%'; channels 17 um high; about 1 mm/s; lateral resolution 14.6 um; effective haematocrit 6.73 to 9.46 %.",
              "note": "0.281, 0.293 and 0.298 are fitted saturation values of Table 1, not measured plateaus."},
    "Q3-02": {"status": "confirmed", "how": "recomputed; Su 2016 as a PMC page extract",
              "evidence": "Su 2016: blood at rest 0.036 +- 0.0045, paper 0.030 +- 0.0047; (0.11 - 0.03) / (0.05 - 0.03) = 4, with 0.036: 5.3.",
              "note": "Right as arithmetic and very uncertain: a difference of two numbers from two experiments, one of them "
              "printed as '0.05'; with a background of 0.02 the factor is 3, with 0.04 it is 7. Not a number to fit to."},
    "Q3-03": {"status": "confirmed", "how": PAGE + " (Hwang 2023); " + FULL + " (Hwang 2025)",
              "evidence": "'the average alpha0 SCP + ICP is ~2 ms-1'; ratio deep over superficial + intermediate about 0.7; '>99% saturated "
              "in the SCP + ICP' as an illustration for a 3 ms fundamental interval.",
              "note": "The example values 0.88 and 1.99 per ms are not in the text of Hwang 2025 (a figure?). At 3.3 ms a decay "
              "rate of 0.88 per ms gives 94.5 %, not '95 % or more'. Research swept source at 1050 nm, not a commercial "
              "device; on AngioVue hardware the phantom of Su 2016 saturates at 5.8 mm/s."},
    "Q3-04": {
        "status": "corrected", "how": FULL,
        "evidence": "Healthy (9 eyes): SCP 0.413 +- 0.012 / 0.415 +- 0.010 / 0.416 +- 0.010; DCP 0.420 / 0.422 / 0.422; Canon OCT-A1, "
        "3x3 mm, five scans averaged.",
        "was": "the binary flow density of the superficial slab does not change with interscan time; under 1 % of flow pixels "
        "are gained by doubling it",
        "is": "numbers right; by the methods the evaluation area is 'a 1.5-mm-diameter circle centered on the images without "
        "the FAZ' (the table title says whole 3x3 mm), binarised in ImageJ by a rule that is not given, on five-scan "
        "averages; the superficial slab is written as ILM to 50 um below the IPL. A binary density of an averaged "
        "picture cannot show segments that only brighten",
    },
    "Q3-05": {"status": "confirmed", "how": FULL,
              "evidence": "14 healthy eyes, OCT-A1 4x4 mm (464x464), ten averaged, slab ILM to IS/OS; new capillaries in 10 (71 %) and "
              "11 (78 %) eyes; FAZ 0.334 / 0.320 / 0.319 mm2."},
    "Q3-06": {
        "status": "corrected", "how": FULL,
        "evidence": "Table 2, capillary only: VSD +2.01 +- 3.24 % and -3.94 +- 4.38 %; VSF +4.5 +- 7.0 % and -6.18 +- 8.44 %; 29 subjects, "
        "PLEX Elite 3x3 mm.",
        "was": "PLEX Elite 3x3 mm, capillaries only: change under 5 % carbon dioxide and 100 % oxygen",
        "is": "numbers right; the pictures are FULL-THICKNESS en face images taken '1 minute after starting to breathe' each "
        "gas, binarised with a global threshold, a Hessian filter and an adaptive threshold (a rule made to keep dim "
        "vessels)",
    },
    "Q3-07": {
        "status": "corrected", "how": FULL,
        "evidence": "44.3 +- 9.0 and 18.7 +- 4.2 uL/min; eight healthy subjects; 'Retinal hemodynamic measurements were performed 15 "
        "minutes after the start of inhalation'.",
        "was": "with the row above: a fall of flow by more than half removes about 4 % of the capillary skeleton of one acquisition",
        "is": "the two numbers are right and cannot be joined: the flow was measured after 15 minutes of oxygen, the angiograms "
        "were taken after one minute. How far the flow had fallen when the skeleton was 4 % shorter is not known",
    },
    "Q3-08": {"status": "confirmed", "how": FULL,
              "evidence": "15 healthy eyes (29.1 +- 8.3 years), AngioVue 3x3 mm, parafoveal SCP VLD 14.35 +- 0.11 / 14.01 +- 0.16 / "
              "13.81 +- 0.17 mm-1 (mean +- SE).",
              "note": "The area density rose at the same time (49.04 to 50.31 %); the authors read dilation of large superficial vessels."},
    "Q3-09": {
        "status": "corrected", "how": FULL,
        "evidence": "20 healthy; VLD % of the SCP: Cirrus 9.8 +- 0.22 / 9.2 +- 0.34 / 9.2 +- 0.48 at signal strength 10 / 8.2 / 4.0; PLEX "
        "Elite 11.6 / 11.2 / 10.8 at 10 / 9.5 / 7.2; 'the small vessels faded and disappeared'.",
        "was": "filters that cut the light to 50 % and 25 %",
        "is": "numbers right; the scans are 6x6 mm; the filters are optical density 0.3 and 0.6 in single pass, so the detected "
        "signal falls to about a quarter and a sixteenth; binarisation with Hessian, Huang and median local thresholds",
    },
    "Q3-10": {"status": "confirmed", "how": FULL,
              "evidence": "22 eyes of 22 healthy subjects (21 to 28 years), 3x3 mm; Cirrus parafoveal density 88.3 +- 11.9 % of baseline at "
              "optical density 0.38 (difference 11.7, CI 6.4 to 16.9; rs -0.539); Triton rs -0.143, P = 0.137."},
    "Q3-11": {"status": "confirmed", "how": FULL + " (three articles)",
              "evidence": "Istvan 2026: 3.46 % (CI 1.85 to 5.07) per SQ unit in controlled attenuation. Yu JJ 2019: slope 0.509 with a "
              "filter, 0.442 with defocus. Lim 2018: 12.71 / 14.56 / 16.18 / 17.17 mm-1 at signal strength 7 / 8 / 9 / 10.",
              "note": "The four groups of Lim 2018 are different eyes; in 17 eyes scanned twice 15.31 against 16.64 mm-1 at 8 and 9."},
    "Q3-12": {"status": "confirmed", "how": FULL,
              "evidence": "Table 2, healthy control subjects: 1.55 +- 0.65 (n = 164 tracked cells), SVP 1.46 +- 0.64, ICP 1.59 +- 0.59, DCP "
              "1.59 +- 0.84 mm/s.",
              "note": "The range 0.46 to 4.50 mm/s is over all human subjects, with and without glaucoma."},
    "Q3-13": {"status": "confirmed", "how": FULL + " (Jia 2012, Rabiolo 2018, Gao 2016); Wang J 2017 not opened",
              "evidence": "Jia 2012: connectivity 0.61 +- 0.08 (full spectrum) and 0.82 +- 0.07 (split spectrum). Rabiolo 2018: 35.1 +- 0.7 "
              "to 51.6 +- 1.9 % by rule. Gao 2016: background decorrelation in the FAZ rises with reflectance.",
              "note": "The values 0.96 / 0.93 / 0.80 and 0.98 / 0.98 / 0.95 of Wang J 2017 were not checked."},
    "Q3-14": {"status": "confirmed", "how": FULL,
              "evidence": "Raghavendra 2026: 'This is primarily due to the sparse sampling of RBCs at each slow scan position, a "
              "consequence of single-file flow in these narrow vessels' (about flow rates along capillary segments)."},
    "Q3-15": {"status": "confirmed", "how": FULL + " (three articles)",
              "evidence": "Neriyanuri 2023: 48.06 +- 14.84 cells/mm, haematocrit 0.41 +- 0.08 (59 vessels). Ding 2025: 55.9 and 57.5 "
              "cells/mm, spacing 20.54 +- 8.64 and 19.54 +- 6.86 um, 45.8 and 48.4 %. Bedggood 2024: 20.42 +- 7.18 um.",
              "note": "The interscan times of the devices were not checked again."},
    "Q4-01": {"status": "confirmed", "how": FULL,
              "evidence": "Five healthy adults; 238 of 439 traced segments; Qr 9.46 pL/s, SD across segments 6.14; transit time 147.5 ms, "
              "SD 109.4 (84 capillaries).",
              "note": "The selection 'favored segments with slower and less crowded RBC flow' and left out fast and clustered "
              "segments as well as interrupted ones: both ends of the distribution are cut, not only the low one."},
    "Q4-02": {
        "status": "corrected", "how": FULL,
        "evidence": "'Eight of these were successfully mapped onto flood-illumination images within the accessible eccentricity range "
        "(<2.5deg from fovea)'; 'only a small subset of these structures could be co-localized, our observations should "
        "be considered preliminary'.",
        "was": "8 among 439 traced segments (1.8 %): wholly empty segments are about 2 %",
        "is": "eight tubes, with no denominator in the paper. 439 is the count of capillary segments traced for the flow "
        "analysis, and the paper does not relate the tubes to it; the eight are the subset of the tubes seen in the "
        "wide atlas that could be matched within 2.5 deg. 1.8 % is the colleague's own ratio and a lower bound of "
        "unknown tightness. The authors also consider that the tubes may not be blood vessels",
    },
    "Q4-03": {"status": "confirmed", "how": "recomputed",
              "evidence": "Log-normal with SD over mean 0.65: 0.8 % below 0.2 of the mean, 5.8 % below 0.33.",
              "note": "Illustration only: the distribution is not known to be log-normal (in the mouse it is reported as normal) "
              "and the sample is cut at both ends."},
    "Q4-04": {"status": "confirmed", "how": FULL,
              "evidence": "60 junctions of six healthy adults; FQb 0.14 to 0.86 (FQr 0.06 to 0.96); asymmetry of red-cell flow "
              "3.53 +- 3.18 (1.19 to 14.29) in 32 diverging junctions, 2.69 +- 1.85 in 28 converging ones; 'at least one "
              "second of clear single-file flow in all three vessels'."},
    "Q4-05": {"status": "confirmed", "how": FULL,
              "evidence": "One subject, 21 segments; six leukocyte-preferred paths, plasma gaps 1.73 +- 0.28 against 1.30 +- 0.55 mm/s; two "
              "plasma-gap capillaries, 'short capillary segments that served as anastomoses', 'with occasional changes in "
              "flow direction'."},
    "Q4-06": {"status": "confirmed", "how": FULL,
              "evidence": "102.77 +- 65.12 cells/s; range 0 to 410; nine stalls in 589 segment observations (1.52 %); 'seconds to minutes'.",
              "note": "Capillaries of the deepest layer of anaesthetised mice."},
    "Q4-07": {"status": "confirmed", "how": ABST + " (Erdener 2019, Flower 2008); Gu 2018 not opened",
              "evidence": "Erdener: about 7.5 % of about 200 capillaries, 0.45 % at any instant, about 15 s. Flower: pauses 'as long as 20 "
              "seconds' of ghost cells in the monkey.",
              "note": "The one arrest in 92 human capillaries (Gu 2018) is not in its abstract and was not checked."},
    "Q4-08": {"status": "confirmed", "how": FULL, "evidence": "'Among all capillary vessels, H ranges ~0.14-0.31'; mean about 0.22 (model)."},
    "Q5-01": {"status": "confirmed", "how": PAGE,
              "evidence": "16 healthy adults (21 to 29 years): 42.0 +- 4.2 mm-1 (33 to 50); annulus 300 to 400 um 35 mm-1, annuli 400 to "
              "800 um 46 mm-1; 'limited to a single superficial focal depth'.",
              "note": "The paper says maps of 800 um radius with 'the central 400 um' excluded; the row's '300 to 800 um' could "
              "not be settled from the extract. Skeletons corrected by hand."},
    "Q5-02": {"status": "confirmed", "how": PAGE + " (Tam 2010); " + ABST + " (Popovic 2011)",
              "evidence": "Tam: 34.0, 31.5, 30.3, 30.7 mm-1 within 0.15 deg of the FAZ edge, 7 healthy. Popovic: 38.0 +- 4.0 and "
              "36.4 +- 4.0 mm-1, 5 healthy."},
    "Q5-03": {"status": "confirmed", "how": FULL,
              "evidence": "Control parafovea: SVP 41.4 +- 9.5, ICP 47.1 +- 10.8, DCP 38.8 +- 6.5, combined 127.6; 'a 3 x 3 grid was drawn "
              "... the number of capillaries intersected by the grids were manually counted ... in a 1.24 mm x 1.24 mm field'.",
              "note": "Six control eyes of five donors aged 75.8 +- 10.3 years; fields beside the FAZ."},
    "Q5-04": {"status": "confirmed", "how": "recomputed",
              "evidence": "(pi / 2) x 41.4 / 4.96 mm = 13.1 mm-1; 40.4 for all.",
              "note": "Right under its stated assumption (four lines); the figure of the grid is in a supplement that could not be "
              "opened, and the donors are elderly."},
    "Q5-05": {"status": "confirmed", "how": "full text, authors' accepted manuscript (copy kept by the earlier research)",
              "evidence": "17 eyes of 14 donors (22 to 72 years), 2 mm nasal: density 17.37 / 22.32 / 19.56 / 17.95 % ('percentage of the "
              "sample area occupied by capillary lumens'); loops 4940 / 3954 / 5424 / 6867 um2; diameter 8.30 / 8.29 / 8.25 / "
              "8.26 um."},
    "Q5-06": {"status": "confirmed", "how": ABST + " (Iafe, Garrity); " + FULL + " (Nesper, Jung, Khan, Corvi, Lim); " + PAGE + " (Durbin)",
              "evidence": "13.431 +- 1.758 and 5.913 (Iafe); 15.48 +- 2.04 (Garrity); 14.35 (Nesper); 21.75 and 19.48 (Jung); 22.4 "
              "(Khan); 22.5 +- 0.7 (Durbin); 8.30 +- 0.53 and 7.38 +- 0.30, no unit (Corvi); 17.17 (Lim).",
              "note": "The healthy groups differ in age (Durbin 64.0 +- 7.1 years; Iafe 48 +- 20; Garrity 42 +- 25)."},
    "Q5-07": {"status": "confirmed", "how": "recomputed", "evidence": "0.396 / 22.4 mm-1 = 17.7 um (Durbin: 0.419 / 22.5 = 18.6 um)."},
    "Q5-08": {"status": "confirmed", "how": FULL + " (Jia 2017); " + ABST + " (Mase 2016)",
              "evidence": "'absent where the NFL is thin (<17.9 um in the model)'; half maximum 42 % at 48 um; ceiling 84 %; ten healthy "
              "eyes; not 'within 0.9 +- 0.1 mm of the fovea'."},
    "Q5-09": {"status": "confirmed", "how": "recomputed; thicknesses read in Najeeb 2022",
              "evidence": "Under 30 years: 16.31 (IT), 20.14 (IN), 22.63 (IS), 24.43 (II), 46.82 um (ON); rule gives 0, 4.2, 8.8, 11.9 "
              "and 41.3 %.",
              "note": "Thickness from Spectralis, rule from Optovue: the threshold of 17.9 um lies within the difference between "
              "two segmentations, so the inner-ring values carry several points of uncertainty."},
    "Q5-10": {"status": "confirmed", "how": "S1 table of Mo 2017; " + ABST + " (Mase 2016)",
              "evidence": "22.6 and 25.0 mm-1; 13.6 +- 0.8, 11.9 +- 0.9, 10.4 +- 0.9 mm-1.",
              "note": "The same device gives 13.6 mm-1 at 0.5 mm from the disc edge (Mase) and 22.6 to 25.0 at about 0.3 mm (Mo): "
              "a factor of 1.7 to 1.8 between two published pipelines for one bed."},
    "Q5-11": {
        "status": "corrected", "how": FULL + " (Lavia 2020, Campbell 2017)",
        "evidence": "Lavia, 1 mm: temporal 33.0 of 68.9, nasal 33.2 of 75.2, superior 29.3 of 83.2, inferior 32.5 of 81.2. "
        "Campbell, parafovea: 0.28 of 0.63. Both: large vessels masked out.",
        "was": "OCTA 44 to 48 % against 32 % in histology: the superficial slab holds more than its own bed (large vessels, "
        "vessels of the layer below)",
        "is": "35, 40, 44 and 48 % by sector at 1 mm (Lavia) and 44 % (Campbell): 1.1 to 1.5 times the 32 % of histology. "
        "Large vessels are excluded in both sources and cannot be the reason; these are shares of thresholded area, "
        "not of length, with different slab limits",
    },
    "Q5-12": {"status": "confirmed", "how": FULL + " (An 2020, Cabral 2022)",
              "evidence": "An 2020: 150 inflow and 150 outflow pathways in 16 eyes, 11 per mm2 each. Cabral 2022: 9 +- 3 and 10 +- 3 per "
              "mm2 (eight healthy eyes).",
              "note": "These are traced pathways from an artery or to a vein, not counts of vessels that leave the superficial slab."},
}
