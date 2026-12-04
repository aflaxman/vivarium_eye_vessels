"""Append the checker's sources and searches to the JSON logs of the prior-work report.

Usage: python3 -I append_logs.py SOURCES_JSON SEARCHES_JSON

Entries are appended (nothing is removed); an entry whose citation or query is already present is
skipped, so the script can be run twice without duplicating.
"""
import json
import sys

TOPIC = "prior_work"

SOURCES = [
    {
        "citation": "Holmen IC, Konda SM, Pak JW, McDaniel KW, Blodi B, Stepien KE, Domalpally A, 2020, Prevalence and severity of artifacts in optical coherence tomographic angiograms, JAMA Ophthalmol, 138(2), 119-126 [added by the checker]",
        "doi": "10.1001/jamaophthalmol.2019.4971",
        "pmid": "31804666",
        "url": "https://doi.org/10.1001/jamaophthalmol.2019.4971",
        "read_as": "abstract",
        "what_it_says": "406 OCTA images of 234 eyes from multicentre trials (3 and 6 mm, several commercial systems), reading-centre grading: at least one artefact in 97.3%, severe in 53.5%; shadow 26.9%, defocus 20.9%, movement 16.0%; prevalence did not differ between systems. Movement artefacts three times rarer than in Enders 2019 (49% of 75 eyes).",
    },
    {
        "citation": "Hu D, Li H, Liu H, et al., 2024, AdaptDiff: cross-modality domain adaptation via weak conditional semantic diffusion for retinal vessel segmentation (arXiv:2410.04648v1, 6 Oct 2024) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2410.04648",
        "read_as": "full text",
        "what_it_says": "No OCTA label: networks trained on fundus labels (DRIVE, STARE, HRF) adapted to OCTA through a diffusion model conditioned on pseudo-labels. Dice %: OCTA-500 3 mm 72.73 +- 5.34, 6 mm 81.94 +- 2.76, ROSE (30 images) 76.15 +- 2.55; trained on target labels 87.61 / 84.78 / 78.74; fundus-trained network without adaptation 65.97 / 73.16 / 67.41; CycleGAN 31.97 / 37.47 / 16.05, CUT 28.44 / 39.82 / 14.87 (Tables 1-2).",
    },
    {
        "citation": "Cross-domain vessel segmentation via latent similarity mining and iterative co-optimization (arXiv:2604.01553v1, 2 Apr 2026, preprint; author list not read) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2604.01553",
        "read_as": "full text",
        "what_it_says": "Fundus (FIVES, 563 labelled images) to OCTA without target labels: Dice 78.33% on OCTA-500 (450 images) and 75.28% on ROSE (30); its no-adaptation baseline is 6.56% and 11.89%, far below the 66-73% of AdaptDiff for the same idea (Table 1). Dataset section and Table 1 read.",
    },
    {
        "citation": "Gaze into the details: locality-sensitive enhancement for OCTA retinal vessel segmentation (LSENet) (arXiv:2605.20651v1, 20 May 2026, preprint; author list not read) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2605.20651",
        "read_as": "full text",
        "what_it_says": "Supervised comparison with the official splits, Dice %: OCTA-500 3 mm U-Net 91.02, FRNet 90.80, DGNet 91.26, LSENet 92.03; 6 mm 88.13, 87.59, 88.17, 89.14; ROSE-1 SVC (39 images, 27 / 3 / 9) U-Net 86.75, OCT2Former 87.78, FRNet 85.86, LSENet 88.22; ROSSA 90.60-91.59 (Table 1; experimental section read). The ROSE-1 values are 9-16 points above those of Ma 2021, Galdran 2022 and Kreitner 2024.",
    },
    {
        "citation": "An ultra-widefield swept-source OCTA dataset and a polar-gated Mamba network for retinal vessel segmentation (WOIVES) (arXiv:2609.12574v1, 11 Sep 2026, preprint; author list not read); data set: Zenodo record 21904672, version 1.0.0, published 12 Aug 2026 [added by the checker]",
        "doi": "10.5281/zenodo.21904672",
        "pmid": "",
        "url": "https://arxiv.org/abs/2609.12574",
        "read_as": "full text",
        "what_it_says": "Open, CC BY 4.0 (Zenodo API: access open, 2.4 GB). TowardPi swept source, 400 kHz, axial 3.8 um, lateral 10 um, 24x20 mm, 1536x1280 px; 206 eyes of 152 participants (emmetropic to highly myopic; severe retinal disease excluded); soft vessel labels on the 'superficial retina' image (ILM to OPL) made by five annotators with a Segment-Anything model and corrected by two experts; also 160 'deep retina' images (OPL to Bruch's membrane, i.e. outer retina), 63 colour photographs, 128 SLO images. Supervised Dice 89.8%, clDice 92.0%. Dataset sections of the paper and the Zenodo README read.",
    },
    {
        "citation": "Hu D, Cui C, Li H, Larson KE, Tao YK, Oguz I, 2021, LIFE: a generalizable autodidactic pipeline for 3D OCT-A vessel segmentation, MICCAI 2021 (arXiv:2107.04282v1) [added by the checker]",
        "doi": "10.1007/978-3-030-87193-2_49",
        "pmid": "",
        "url": "https://arxiv.org/abs/2107.04282",
        "read_as": "full text",
        "what_it_says": "Self-supervised 3D vessel segmentation of human foveal OCTA volumes (depth slices from GCL to IPL) without manual labels; evaluated against three manually labelled vessel trees in one human volume: Dice 0.7736, more than 0.20 above Otsu, k-means, Frangi and OOF; zebrafish 0.8594. Introduction, data and results read. (The DOI is taken from a search result, not from the publisher's page.)",
    },
    {
        "citation": "Huang C, Xie W, Gao F, et al., 2025, BioVessel-Net and RetinaMix: unsupervised retinal vessel segmentation from OCTA images (arXiv:2509.23617v1, 28 Sep 2025, preprint) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2509.23617",
        "read_as": "full text",
        "what_it_says": "From the group of X-GAN; reports IoU and Dice above 99% on OCTA-500, ROSE and its own RetinaMix set (550 images, 2D and 3D, 250 subjects, Intalight device). Incompatible with every other published number on the same labels; not usable as a benchmark. Dataset and results sections read in part; access to RetinaMix not checked.",
    },
    {
        "citation": "Wang L, Wang B, Chhablani J, Sahel JA, Pi S, 2025, Freqformer: frequency-domain transformer for 3-D reconstruction and quantification of human retinal vasculature, IEEE Trans Biomed Eng (arXiv:2411.11189v2) [added by the checker]",
        "doi": "10.1109/TBME.2025.3612332",
        "pmid": "",
        "url": "https://arxiv.org/abs/2411.11189",
        "read_as": "abstract",
        "what_it_says": "Enhances single-scan OCTA volumes slice by slice, trained with volumetrically merged OCTA as ground truth; 3D vascular metrics agree with merged volumes. A possible source of clean 3D reference volumes; not examined further.",
    },
    {
        "citation": "Chollet E, Balbastre Y, Mauri C, Magnain C, Fischl B, Wang H, 2024, Neurovascular segmentation in sOCT with deep learning and synthetic training data (arXiv:2407.01419v1) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2407.01419",
        "read_as": "abstract",
        "what_it_says": "Long version of the MIDL short paper in the report: synthesis engine with 'minimal priors and high variance sampling' for vessels in serial-section OCT of human brain, five acquisitions, no manual labels, 'human-level precision'; compares label sets and ablates noise and artefact models. Post-mortem brain, not retina.",
    },
    {
        "citation": "Alam M, Le D, Son T, Lim JI, Yao X, 2020, AV-Net: deep learning for fully automated artery-vein classification in optical coherence tomography angiography (arXiv:2006.03742) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2006.03742",
        "read_as": "full text",
        "what_it_says": "6x6 mm OCT and OCTA, 50 subjects (20 controls, 30 with diabetic retinopathy): artery/vein accuracy 86.75% (86.71% arteries, 86.80% veins), mean IoU 70.72%, F1 82.81%. Abstract, data and results read.",
    },
    {
        "citation": "Prentasic P, Heisler M, Mammo Z, Lee S, Merkur A, Navajas E, Beg MF, Sarunic M, Loncaric S, 2016, Segmentation of the foveal microvasculature using deep learning networks, J Biomed Opt, 21(7), 075008 [added by the checker]",
        "doi": "10.1117/1.JBO.21.7.075008",
        "pmid": "27401936",
        "url": "https://doi.org/10.1117/1.JBO.21.7.075008",
        "read_as": "abstract",
        "what_it_says": "80 foveal OCTA images of 12 eyes of 6 healthy volunteers, prototype instrument, manual pixel labels; network accuracy 0.83 against manual labels, 'comparable' to inter- and intra-rater accuracies (values not in the abstract).",
    },
    {
        "citation": "Wang XN, Li S, Cai X, Li T, Long D, Wu Q, 2024, Imaging artifacts and quality evaluation with ultrawide-field swept-source OCTA in diabetic retinopathy, Curr Eye Res, 49(4), 410-416 [added by the checker]",
        "doi": "10.1080/02713683.2023.2296362",
        "pmid": "38116796",
        "url": "https://doi.org/10.1080/02713683.2023.2296362",
        "read_as": "abstract",
        "what_it_says": "70 eyes (52 diabetic, 18 healthy), 23.5x17.5 mm composite scans: at least one artefact in 98.57% of eyes, severe in 58.57%; loss of signal 90%, displacement and masking 61.4%. Wide field; of little use for a 3 mm simulator.",
    },
    {
        "citation": "TUM-AIMED/OCTA-seg, commit 9cdc3137 (HEAD on 2 Dec 2026): further files read by the checker for how parameters are applied (vessel_graph_generation/greenhouse.py, simulation_space.py, forest.py, generate_vessel_graph.py, models/noise_model.py) and 36 data files fetched fresh for comparison with the local clone [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://github.com/TUM-AIMED/OCTA-seg",
        "read_as": "full text",
        "what_it_says": "Config lengths are in mm and divided by param_scale 3; the FAZ value is drawn with numpy's normal (0.04 is an SD) and halved when the sink-free mask is built, so the sink-free circle has a diameter of 0.44 +- 0.04 mm; arterial and venous forests have N_trees = 8 stumps each (16 in all); distance parameters are divided by 1 + 0.02 t and the factor restarts with each phase; Beta parameters of the noise model are 10^(2b-1), b ~ Beta(2,2), on a 9x9 grid. No code copied.",
    },
    {
        "citation": "Synthetic Vasculature Reasoning (SVR) and OCTA-100K-SVR (arXiv:2512.11060v1): Tables 1-2 read by the checker (the report's entry is from the abstract) [added by the checker]",
        "doi": "",
        "pmid": "",
        "url": "https://arxiv.org/abs/2512.11060",
        "read_as": "full text",
        "what_it_says": "Diabetic-retinopathy classification on OCTA-500 (189 test scans), balanced accuracy: vision-language model fine-tuned on real data alone 0.531 (collapsed), trained on synthetic pairs only 0.897, synthetic then real 0.913. By number of synthetic pairs: 1 k 0.476, 5 k 0.516, 10 k 0.507, 25 k 0.610, 50 k 0.779, 75 k 0.897, 100 k 0.826: the 89.67% of the abstract is the 75 k model.",
    },
]

SEARCHES = [
    ("curl (direct fetch)", "arXiv HTML or PDF, fetched again by the checker: 2306.10941v2 2207.11102v1 2403.07116 2007.05201 2012.07261 2003.07311 2411.17386v2 2604.06583 2307.07245 2405.13757 2107.09559 1803.09340 2503.06743 2608.15626 2107.10476 2304.02389 1811.10374 2310.07183 2208.10745 2512.11060 2309.09483 2604.10737", 22, "tables and sections named in prior_work_verified.md read in 18 of them; 2604.06583, 2503.06743, 2107.10476, 2304.02389 downloaded and not read"),
    ("curl (direct fetch)", "raw.githubusercontent.com/TUM-AIMED/OCTA-seg at commit 9cdc3137: README.md, LICENSE, datasets/README.md, vessel_graph_generation/README.md, configs, generator sources, models/noise_model.py; 12 graphs, 12 labels, 12 images of datasets/", 50, "configs and parameter handling read; 36 data files byte-identical to the report's local clone"),
    ("git ls-remote", "https://github.com/TUM-AIMED/OCTA-seg HEAD ; https://github.com/nhjydywd/OCTA-FRNet HEAD", 2, "9cdc3137 and 53e87f8c, the commits of the local clones"),
    ("curl (direct fetch)", "raw.githubusercontent.com/nhjydywd/OCTA-FRNet at commit 53e87f8c: LICENSE, readme.md, 9 label and image files of OCTA500_3M and OCTA500_6M", 11, "MIT licence and README read; 9 files byte-identical to the local clone"),
    ("curl (direct fetch)", "https://datashare.ed.ac.uk/handle/10283/3528 and its four bitstreams (doi 10.7488/ds/2729)", 5, "rights statement (CC BY 4.0), original_images.zip, segmented_images.zip; 55 masks measured"),
    ("PubMed get_full_text_article", "PMC7718823 ; PMC7424950 ; PMC9007957 ; PMC11316734 ; PMC9203111", 5, "full texts of Giarratano 2020, Lo 2020, Galdran 2022, Brown 2024; PMC9203111 (DCSS-Net) returns no full text"),
    ("PubMed get_article_metadata", "41868564 42990860 41689982 30682050 ; 31804666 38116796 ; 40897160 42921770 42612329 ; 27401936", 10, "abstracts of Alfauri 2026, Manjaly 2026, Luo 2026, Enders 2019, Holmen 2020, Wang 2024, Prentasic 2016; three coronary-angiography hits not relevant"),
    ("PubMed search_articles", "optical coherence tomography angiography artifacts prevalence severity images", 2, "31804666 (Holmen 2020), 38116796 (Wang 2024)"),
    ("PubMed search_articles", "foveal avascular zone manual segmentation interobserver agreement OCTA Dice", 0, "none"),
    ("PubMed search_articles", "OCT angiography vessel segmentation deep learning manual interrater agreement capillary", 0, "none"),
    ("PubMed search_articles", "OCTA semi-supervised vessel segmentation limited labels", 1, "35774329 (DCSS-Net; no full text available)"),
    ("PubMed search_articles", "OCT angiography foundation model pretraining en face (from 2024)", 0, "none"),
    ("PubMed search_articles", "OCT angiography public dataset vessel segmentation annotations benchmark (from 2023)", 3, "three coronary-angiography papers, not relevant"),
    ("PubMed search_articles", "artery vein differentiation OCT angiography capillary-free zone accuracy", 0, "none"),
    ("PubMed search_articles", "foveal avascular zone OCTA manual segmentation graders Dice automated deep learning agreement", 0, "none"),
    ("PubMed search_articles", "synthetic OCTA images pretraining diabetic retinopathy classification OR segmentation simulated vasculature (from 2023)", 633, "none opened (query read as a broad OR)"),
    ("PubMed search_articles", "Segmentation of the foveal microvasculature using deep learning networks", 4, "27401936 (Prentasic 2016, abstract)"),
    ("WebSearch", "synthetic OCTA images retinal vessel segmentation without manual annotations 2025 simulation \"OCTA-500\" Dice outperforms Kreitner", 10, "arXiv 2407.01419 (abstract)"),
    ("WebSearch", "3D retinal OCTA volume vessel segmentation synthetic data simulation plexus depth \"superficial\" \"deep\" capillary plexus graph generation deep learning 2025 arXiv", 10, "arXiv 2509.23617, 2411.11189 (abstract), 2502.14935 (title only)"),
    ("WebSearch", "unsupervised OR self-supervised OCTA vessel segmentation without labels \"ROSE-1\" OR \"OCTA-500\" Dice 2024 2025 domain adaptation fundus to OCTA", 10, "arXiv 2410.04648 (AdaptDiff), 2604.01553, 2201.04812 (downloaded, not read)"),
    ("WebSearch", "OCTA vessel segmentation state of the art \"ROSE-1\" SVC Dice \"OCTA-500\" 3M Dice 2025 Mamba OR transformer comparison table", 10, "arXiv 2605.20651 (LSENet); 2311.02266 and 2110.13428 downloaded, not read"),
    ("WebSearch", "public retinal OCTA dataset 3D vessel annotation volumetric labels released 2025 2026 \"OCTA\" \"3D\" microvascular dataset manual annotation download", 10, "arXiv 2609.12574 (WOIVES); no retinal set with 3D vessel labels surfaced"),
    ("WebSearch", "OCTA foundation model pre-trained on OCTA en face images self-supervised vessel segmentation FAZ 2025 2026", 10, "arXiv 2409.09286 (SAM-OCTA2) downloaded, not read; no model pre-trained on a large OCTA collection surfaced"),
    ("WebSearch", "\"LIFE: A Generalizable Autodidactic Pipeline for 3D OCT-A Vessel Segmentation\" arXiv", 10, "arXiv 2107.04282 (LIFE)"),
    ("WebSearch", "foveal avascular zone OCTA manual segmentation inter-grader Dice coefficient two graders agreement deep learning 2021..2025", 10, "none opened; no two-grader Dice for the FAZ surfaced"),
    ("WebSearch", "OCTA capillary segmentation manual annotation inter-rater Dice agreement two annotators retina \"inter-rater\" vessel segmentation OCT angiography deep learning", 10, "none new; led to PMID 27401936"),
    ("WebSearch", "artery vein classification OCT angiography 3x3 mm macula accuracy human graders deep capillary plexus vortex criteria deep learning AV-Net accuracy", 10, "arXiv 2006.03742 (AV-Net)"),
    ("curl (direct fetch)", "arXiv, new for the check: 2509.23617 2411.11189 2502.14935 2407.01419 2410.04648 2604.01553 2605.20651 2201.04812 2311.02266 2110.13428 2107.04282 2609.12574 2409.09286 2006.03742", 14, "read as stated in the sources file; 2502.14935, 2201.04812, 2311.02266, 2110.13428, 2409.09286 not read"),
    ("curl (Zenodo API)", "records 12775880 (ROSE), 21904672 (WOIVES, with README.md), 5111975 (OCTA-25K-IQA-SEG)", 3, "access and licence fields; WOIVES README"),
    ("WebFetch", "https://ieee-dataport.org/open-access/octa-500", 1, "licence (CC BY), login, password by e-mail, file sizes"),
    ("WebFetch", "https://imed.nimte.ac.cn/dataofrose.html", 1, "terms ('academic research use only'), Zenodo DOI, contents of ROSE-1 and ROSE-2"),
    ("gh api", "repos/TUM-AIMED/OCTA-seg (commits, repository metadata)", 0, "refused: GitHub API access is not enabled for this repository in the session; raw file fetches used instead"),
    ("local analysis", "checker's re-measurements with new scripts (verify_prior_work/scripts): graph statistics of the 500 OCTA-seg graphs; label fraction, vessel-free centre and largest vessel-free disc of 100 OCTA-seg labels; lumen area above radius cuts; label fractions of OCTA-500, ROSSA and Giarratano label files; centre-line length and stroke width of OCTA-500 and Giarratano labels; calibration of the length estimator on drawn strokes", 0, "own measurements, reported as such in prior_work_verified.md, section (f)"),
]


def main() -> None:
    sources_path, searches_path = sys.argv[1], sys.argv[2]
    with open(sources_path, encoding="utf-8") as handle:
        sources = json.load(handle)
    with open(searches_path, encoding="utf-8") as handle:
        searches = json.load(handle)
    n_sources, n_searches = len(sources), len(searches)
    have = {entry["citation"] for entry in sources}
    for entry in SOURCES:
        if entry["citation"] in have:
            continue
        full = {
            "citation": entry["citation"],
            "doi": entry["doi"],
            "pmid": entry["pmid"],
            "url": entry["url"],
            "read_as": entry["read_as"],
            "topic": TOPIC,
            "what_it_says": entry["what_it_says"],
        }
        sources.append(full)
    have_q = {(entry["tool"], entry["query"]) for entry in searches}
    for tool, query, results, opened in SEARCHES:
        if (tool, query) in have_q:
            continue
        searches.append({"tool": tool, "query": query, "results": results, "opened": opened})
    with open(sources_path, "w", encoding="utf-8") as handle:
        json.dump(sources, handle, indent=1)
        handle.write("\n")
    with open(searches_path, "w", encoding="utf-8") as handle:
        json.dump(searches, handle, indent=1)
        handle.write("\n")
    print(f"sources {n_sources} -> {len(sources)}; searches {n_searches} -> {len(searches)}")


if __name__ == "__main__":
    main()
