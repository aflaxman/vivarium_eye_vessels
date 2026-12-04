"""Append the sources and searches of the verification to imaging.sources.json and imaging.searches.json.

Usage: append_logs.py RESEARCH_DIR. Existing entries are kept; an entry whose key (sources) or
tool + query (searches) is already there is not added twice. The files are written through a temporary file.
"""
import json
import os
import sys
from pathlib import Path

V = "Added by the verification. "

SOURCES = [
    {
        "citation": "Hwang Y, Won J, Yaghy A, Takahashi H, Girgis JM, Lam K, Chen S, Moult EM, Ploner SB, Maier A, Waheed NK, Fujimoto JG. 2023. Retinal blood flow speed quantification at the capillary level using temporal autocorrelation fitting OCTA [Invited]. Biomed Opt Express 14(6):2658-2677",
        "doi": "10.1364/BOE.488103", "pmid": "37342704",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10278638/",
        "read_as": "full text",
        "what_it_says": V + "In vivo, healthy human retina, 600 kHz swept source (1050 nm, spot about 16 um 1/e2 = 10 um FWHM, A-scan spacing 6.7 to 8.8 um, 5 to 10 repeats, interscan times 0.83 to 7.5 ms): normalised OCTA = beta (1 - exp(-alpha t)); average alpha of superficial + intermediate capillaries about 2 per ms, deep plexus about 0.7 of that, display range 0.1 to 2.5 per ms; vessels above 40 um decayed at the shortest interval; at 3 ms the superficial capillary signal is more than 99 % saturated; 4 healthy subjects x 4 sessions; segment CV 0.16 to 0.19. No calibration of alpha in mm/s. Read through WebFetch extracts of the PMC page, twice (first 100,000 of 120,157 characters; figures not read).",
        "topic": "imaging", "key": "Hwang2023",
    },
    {
        "citation": "Hwang Y, Takahashi H, Won J, Yaghy A, Marmalidou A, Kaiser SM, Jamil MU, Baumal CR, Waheed NK, Fujimoto JG. 2025. Quantification of capillary blood flow speeds in diabetic retinopathy using variable interscan time analysis optical coherence tomography angiography. Retina 45(1):35-43",
        "doi": "10.1097/IAE.0000000000004279", "pmid": "39325827",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12070804/",
        "read_as": "full text",
        "what_it_says": V + "Same method, 5x5 mm, 570x570 A-scans, 600 kHz, fundamental interscan time 1.25 ms, 5 repeats; 37 eyes of 26 healthy subjects (43 +/- 13.5 y) and 57 eyes with diabetic retinopathy. The decay rate (called VFS) is lower in the deep plexus than in the superficial + intermediate plexuses of healthy eyes (ratio about 0.85 in the representative eye); two example capillaries 0.88 and 1.99 per ms; colour range 0.1 to 2.5 per ms; vessels above 40 um excluded. Group means only in a figure. Author manuscript from the PMC open-data collection.",
        "topic": "imaging", "key": "Hwang2025",
    },
    {
        "citation": "Ghasemi Falavarjani K, Al-Sheikh M, Darvizeh F, Sadun AA, Sadda SR. 2017. Retinal vessel calibre measurements by optical coherence tomography angiography. Br J Ophthalmol 101(7):989-992",
        "doi": "10.1136/bjophthalmol-2016-309678", "pmid": "27852583",
        "url": "https://pubmed.ncbi.nlm.nih.gov/27852583/",
        "read_as": "abstract",
        "what_it_says": V + "Widest artery and vein per quadrant on a 3.4 mm circle round the disc, 312 vessels, 29 healthy eyes and 20 with optic atrophy: 94.5 +/- 23.2 um on colour fundus photographs against 112.2 +/- 26.1 um on OCTA; difference 17.6 um (arteries 18.2 +/- 16.3, veins 15.1 +/- 16.2); larger for vessels up to 94.5 um (19.3 +/- 16.3) than for wider ones (15.6 +/- 14.4). Device not named in the abstract.",
        "topic": "imaging", "key": "GhasemiFalavarjani2017calibre",
    },
    {
        "citation": "[No authors listed]. 2017. Erratum (corrects Linderman R et al., Transl Vis Sci Technol 6(3):16). Transl Vis Sci Technol 6(4):17",
        "doi": "10.1167/tvst.6.4.17", "pmid": "28824828",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5558626/",
        "read_as": "full text",
        "what_it_says": V + "The model eye length of the AngioVue had been taken as 24.81 mm; the manufacturer gave 23.95 mm. Corrected results: FAZ area manual 0.257 +/- 0.104 mm2, semi-automatic 0.231 +/- 0.0939, automatic 0.234 +/- 0.0933; error without axial length correction up to 31.36 % (mean 8.29 %); repeatability 0.022 / 0.046 / 0.060 mm2. The PubMed abstract of the article still shows the uncorrected values (0.240, 0.216, 0.218; 25 %).",
        "topic": "imaging", "key": "Linderman2017erratum",
    },
    {
        "citation": "Lavia C, Bonnin S, Maule M, Erginay A, Tadayoni R, Gaudric A. 2019. Vessel density of superficial, intermediate, and deep capillary plexuses using optical coherence tomography angiography. Retina 39(2):247-258",
        "doi": "10.1097/IAE.0000000000002413", "pmid": "30550527",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6358199/",
        "read_as": "full text",
        "what_it_says": V + "RTVue XR Avanti, AngioVue software 'phase 7' with 3D projection artifact removal, 3x3 mm (304x304, 2 repeats), 148 eyes of 84 healthy subjects aged 22 to 76. Predefined slabs of the software: superficial plexus ILM to 9 um above the IPL/INL junction; deep complex from there to 9 um below the OPL/ONL junction. Device density (whole image / parafovea, %): superficial 47.8 +/- 2.8 / 50.5 +/- 2.8; deep complex 52.7 +/- 3.3 / 54.2 +/- 3.2; intermediate 45.4 +/- 4.2 / 46.9 +/- 4.2; deep plexus (custom split 6 um below INL/OPL) 31.6 +/- 4.4 / 32.7 +/- 4.3. FAZ 0.25 +/- 0.11 mm2, acircularity 1.14 +/- 0.05, FD-300 50.8 +/- 3.4 %. Superficial sectors: superior 51.4, inferior 51.8, nasal 49.9, temporal 48.9. Of 182 eyes screened 4 were excluded for quilting or motion, 9 for tilt, 2 for segmentation, 12 for low signal or quality. Tables 2 and 3 are images (not read).",
        "topic": "imaging", "key": "Lavia2019",
    },
    {
        "citation": "Corvi F, Corradetti G, Parrulli S, Pace L, Staurenghi G, Sadda SR. 2020. Comparison and repeatability of high resolution and high speed scans from Spectralis optical coherence tomography angiography. Transl Vis Sci Technol 9(10):29",
        "doi": "10.1167/tvst.9.10.29", "pmid": "33062392",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7533739/",
        "read_as": "full text",
        "what_it_says": V + "Spectralis OCTA, 15 x 10 deg (4.4 x 2.9 mm), 256 B-scans 12 um apart, 768 A-scans (5.73 um, high resolution) or 384 (11.46 um, high speed), 3.87 um per pixel in depth, ART 5; 41 healthy eyes. Superficial area density 32.18 +/- 2.80 % (HR) and 33.07 +/- 2.86 (HS); length density 8.30 +/- 0.53 and 7.38 +/- 0.30; deep 26.47 +/- 5.09 % and 27.75 +/- 4.25; 10.88 +/- 0.97 and 9.62 +/- 0.82 (all P < 0.0001 between modes); CV of repeated scans 1 to 4 %. Binarisation: Hessian filter + Huang threshold combined with a median local threshold; device projection removal for the deep slab.",
        "topic": "imaging", "key": "Corvi2020",
    },
    {
        "citation": "Arnould L, Haddad D, Baudin F, Gabrielle PH, Sarossy M, Bron AM, Aliahmad B, Creuzot-Garcher C. 2022. Repeatability and reproducibility of retinal fractal dimension measured with swept-source optical coherence tomography angiography in healthy eyes: a proof-of-concept study. Diagnostics (Basel) 12(7):1769",
        "doi": "10.3390/diagnostics12071769", "pmid": "35885673",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9323583/",
        "read_as": "full text",
        "what_it_says": V + "PLEX Elite 9000, 12x12 mm, no projection removal, box counting on the binarised image, 43 healthy eyes aged 30 +/- 6.2: fractal dimension 1.694 +/- 0.010 (range 1.656 to 1.709) superficial, 1.695 +/- 0.007 (1.662 to 1.704) deep; CV below 1 %. Results and Table 2 read; the rest not.",
        "topic": "imaging", "key": "Arnould2022",
    },
    {
        "citation": "Song Y, Cheng W, Li F, Lin F, Wang P, Gao X, Peng Y, Liu Y, Zhang H, Chen S, Fan Y, Zhang R, Wang W, Zhang X. 2022. Ocular factors of fractal dimension and blood vessel tortuosity derived from OCTA in a healthy Chinese population. Transl Vis Sci Technol 11(5):1",
        "doi": "10.1167/tvst.11.5.1", "pmid": "35499823",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9078077/",
        "read_as": "full text",
        "what_it_says": V + "Triton, 6x6 mm, 320x320 A-scans, image analysed at 1024x1024 pixels; Huang threshold, skeleton, box counting; 2189 healthy eyes aged 49.9 +/- 13.2: fractal dimension 1.7903 +/- 0.0091 superficial, 1.8649 +/- 0.0032 deep. Magnification: scaling factor 3.382 x 0.013062 x (AL - 1.82), equal to 1 at 23.82 mm. Methods and Table 2 read; the rest not.",
        "topic": "imaging", "key": "Song2022",
    },
    {
        "citation": "De Pretto LR, Moult EM, Alibhai AY, Carrasco-Zevallos OM, Chen S, Lee B, Witkin AJ, Baumal CR, Reichel E, de Freitas AZ, Duker JS, Waheed NK, Fujimoto JG. 2019. Controlling for artifacts in widefield optical coherence tomography angiography measurements of non-perfusion area. Sci Rep 9:9096",
        "doi": "10.1038/s41598-019-43958-1", "pmid": "31235795",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6591294/",
        "read_as": "full text",
        "what_it_says": V + "PLEX Elite 9000 (about 1050 nm, 6.3 um axial, 20 um lateral): 12x12 mm volume of 500 A-scans x 500 B-scans at 24 um with TWO repeated B-scans; FastTrac tracking. Describes how low OCT signal in wide fields (vignetting, defocus, tilt, opacities) becomes dark regions of the angiogram through thresholding and segmentation errors. Methods and the first part read.",
        "topic": "imaging", "key": "DePretto2019",
    },
    {
        "citation": "Chu Z, Zhang Q, Gregori G, Rosenfeld PJ, Wang RK. 2021. Guidelines for imaging the choriocapillaris using OCT angiography. Am J Ophthalmol 222:92-101",
        "doi": "10.1016/j.ajo.2020.08.045", "pmid": "32891694",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7930158/",
        "read_as": "full text",
        "what_it_says": V + "PLEX Elite 9000 en face images 'adjusted to 1024x1024 pixels': 2.9 um per pixel for 3x3 mm, 5.9 um per pixel for 6x6 mm; axial pixel 1.9531 um. Only the passages on image size read (author manuscript from the PMC open-data collection).",
        "topic": "imaging", "key": "Chu2021",
    },
    {
        "citation": "Wang J, Zhang M, Hwang TS, Bailey ST, Huang D, Wilson DJ, Jia Y. 2017. Reflectance-based projection-resolved optical coherence tomography angiography [Invited]. Biomed Opt Express 8(3):1536-1548",
        "doi": "10.1364/BOE.8.001536", "pmid": "28663848",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5480563/",
        "read_as": "full text",
        "what_it_says": V + "AngioVue 3x3 mm, 15 healthy eyes. Gives no ratio of projected to in situ signal. Vascular connectivity after projection-resolved against reflectance-based processing: superficial 0.96 +/- 0.02 / 0.98 +/- 0.01, intermediate 0.93 +/- 0.03 / 0.98 +/- 0.01, deep 0.80 +/- 0.08 / 0.95 +/- 0.05; a negative artifact remains under large vessels. Read through a WebFetch extract of the PMC page.",
        "topic": "imaging", "key": "WangJ2017",
    },
    {
        "citation": "Courtie E, Kirkpatrick JRM, Taylor M, Faes L, Liu X, Logan A, Veenith T, Denniston AK, Blanch RJ. 2024. Optical coherence tomography angiography analysis methods: a systematic review and meta-analysis. Sci Rep 14(1):9643",
        "doi": "10.1038/s41598-024-54306-3", "pmid": "38670997",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11053039/",
        "read_as": "abstract",
        "what_it_says": V + "191 prospective studies of at least 50 participants used 7 devices, 6 scan sizes, 4 subregions, 9 perfusion analyses and 5 layer definitions: 197 distinct ways of measuring macular perfusion; meta-analysis of 88 studies shows high heterogeneity, lowest in the superficial plexus.",
        "topic": "imaging", "key": "Courtie2024",
    },
    {
        "citation": "Lu Y, Wang JC, Cui Y, Zhu Y, Zeng R, Lu ES, Katz R, Husain D, Vavvas DG, Kim LA, Miller JW, Miller JB. 2021. A quantitative comparison of four optical coherence tomography angiography devices in healthy eyes. Graefes Arch Clin Exp Ophthalmol 259(6):1493-1501",
        "doi": "10.1007/s00417-020-04945-9", "pmid": "32975683",
        "url": "https://pubmed.ncbi.nlm.nih.gov/32975683/",
        "read_as": "abstract",
        "what_it_says": V + "16 healthy eyes on RTVue-XR, Spectralis OCT2, PLEX Elite 9000 and Triton, 3x3 mm: FAZ area does not differ between devices (ICC above 0.95); superficial and deep density differ before and after skeletonisation; fractal dimension differs in the deep plexus only; 5 Triton images excluded for quality. Values are in the full text (not opened).",
        "topic": "imaging", "key": "LuY2021",
    },
    {
        "citation": "Mehta N, Liu K, Alibhai AY, Gendelman I, Braun PX, Ishibazawa A, Sorour O, Duker JS, Waheed NK. 2019. Impact of binarization thresholding and brightness/contrast adjustment methodology on optical coherence tomography angiography image quantification. Am J Ophthalmol 205:54-65",
        "doi": "10.1016/j.ajo.2019.03.008", "pmid": "30885708",
        "url": "https://pubmed.ncbi.nlm.nih.gov/30885708/",
        "read_as": "abstract",
        "what_it_says": V + "21 eyes of 11 healthy individuals, Zeiss swept source: five threshold rules and five brightness or contrast adjustments give significantly different measures (P < 0.0001) and can reverse the direction of trends. No values in the abstract.",
        "topic": "imaging", "key": "Mehta2019",
    },
    {
        "citation": "Arrigo A, Aragona E, Saladino A, Amato A, Bandello F, Battaglia Parodi M. 2021. The impact of different thresholds on optical coherence tomography angiography images binarization and quantitative metrics. Sci Rep 11(1):14758",
        "doi": "10.1038/s41598-021-94333-y", "pmid": "34285328",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8292484/",
        "read_as": "abstract",
        "what_it_says": V + "Thirteen threshold rules on images of 30 volunteers: all underestimate density and FAZ detection to different degrees; Huang, Li, Mean and Percentile most reliable; tortuosity and dispersion more stable.",
        "topic": "imaging", "key": "Arrigo2021",
    },
    {
        "citation": "Salas M, Augustin M, Ginner L, Kumar A, Baumann B, Leitgeb R, Drexler W, Prager S, Hafner J, Schmidt-Erfurth U, Pircher M. 2017. Visualization of micro-capillaries using optical coherence tomography angiography with and without adaptive optics. Biomed Opt Express 8(1):207-222",
        "doi": "10.1364/BOE.8.000207", "pmid": "28101412",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5231293/",
        "read_as": "abstract",
        "what_it_says": V + "OCTA shows capillaries smaller than the transverse resolution but cannot give their true extent; adaptive optics OCTA reduces shadowing and projection and separates the vascular layers better; healthy volunteers and diabetic patients. Qualitative in the abstract.",
        "topic": "imaging", "key": "Salas2017",
    },
    {
        "citation": "Chen TH, Wu YC, Tsai TY, Chueh CB, Huang BH, Huang YP, Tsai MT, Yasuno Y, Lee HC. 2021. Effect of A-scan rate and interscan interval on optical coherence angiography. Biomed Opt Express 12(2):722-736",
        "doi": "10.1364/BOE.409636", "pmid": "33680538",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7901325/",
        "read_as": "abstract",
        "what_it_says": V + "ANIMAL (ear skin of five mice), 1.06 um swept source at 100 or 200 kHz: a longer interscan time (12.5 against 6.25 ms) shows more of the fine vessels. Mechanism only.",
        "topic": "imaging", "key": "ChenTH2021",
    },
    {
        "citation": "Zahid S, Dolz-Marco R, Freund KB, Balaratnasingam C, Dansingani K, Gilani F, Mehta N, Young E, Klifto MR, Chae B, Yannuzzi LA, Young JA. 2016. Fractal dimensional analysis of optical coherence tomography angiography in eyes with diabetic retinopathy. Invest Ophthalmol Vis Sci 57(11):4940-4947",
        "doi": "10.1167/iovs.16-19656", "pmid": "27654421",
        "url": "https://pubmed.ncbi.nlm.nih.gov/27654421/",
        "read_as": "abstract",
        "what_it_says": V + "RTVue XR Avanti, box counting on binarised superficial and deep slabs of 56 control eyes and 13 eyes with diabetic retinopathy; fractal dimension lower in diabetic eyes. Values are in the full text (not opened).",
        "topic": "imaging", "key": "Zahid2016",
    },
]

SEARCHES = [
    {"tool": "verification: Europe PMC REST fullTextXML (direct open, curl)",
     "query": "PMC3381646, PMC4968918, PMC7907556, PMC5015963, PMC6404988, PMC6347178, PMC8920677, PMC8933532, PMC5425250, PMC6110792, PMC7545061, PMC6502070, PMC6340247, PMC4968771, PMC6193681, PMC5469394, PMC6010462, PMC5430594, PMC5558626, PMC6358199, PMC5301488, PMC11053039, PMC7533739, PMC9323583, PMC9078077, PMC6591294; refused with HTTP 500 for 27 others (publisher does not allow XML, or author manuscript)",
     "results": 26,
     "opened": "all read in the parts named in imaging_verified.md, except PMC5301488 (Campbell 2017) and PMC11053039 (Courtie 2024, abstract only)"},
    {"tool": "verification: PMC open-data collection on AWS (pmc-oa-opendata, direct open, curl)",
     "query": "PMC8463411, PMC6778507, PMC4712934, PMC5193243, PMC5640169, PMC5600872, PMC5015963 (with equation, table and figure image files), PMC12070804, PMC7930158; 17 other identifiers not in the collection",
     "results": 9,
     "opened": "author manuscripts of Kamalipour 2021, Yu JJ 2019, Spaide 2015, Ploner 2016, Cole 2017, Kashani 2017, Hwang 2025, Chu 2021 read; Gao 2016 equations 1 to 5, table and figure 2 read as images"},
    {"tool": "verification: PMC HTML page (direct open, curl)",
     "query": "PMC4995373 (Su 2016), PMC4948624 (Choi WJ 2016), PMC4581446 (Gao 2015), PMC3799655 (Tokayer 2013)",
     "results": 4,
     "opened": "the first three read whole; the fourth answered with a browser check, after which no further PMC page was fetched this way"},
    {"tool": "verification: PubMed get_full_text_article", "query": "PMC4995373", "results": 1,
     "opened": "no full text served (publisher forbids XML); abstract only"},
    {"tool": "verification: NCBI E-utilities efetch db=pmc, BioC, OA service (direct open, curl)",
     "query": "PMC4995373", "results": 3, "opened": "front matter only; no full text by these routes"},
    {"tool": "verification: PubMed get_article_metadata",
     "query": "28616362, 28824828; 27409475, 27792812, 29075766, 26469536, 26921803, 31747685; 27997512, 29169882, 28318637, 29448042, 26098464, 27893622, 27439739, 30939622, 29982897, 28097291; 24156053, 27231591, 31065439, 27867702, 27231598, 30450309, 28910435, 28301651, 26024105, 27286188, 31804666, 33282519; 27852583, 39061979, 27409462, 27367508; 33680538, 37342704, 39325827; 38670997; 27654421, 35885673, 35499823, 32975683, 33062392, 30885708, 34285328; 28663848; 28101412",
     "results": 51,
     "opened": "abstracts read and compared with the report; the abstract of 28616362 found superseded by the erratum 28824828"},
    {"tool": "verification: WebFetch (PMC pages; extracts by a small model, quotes limited to 125 characters)",
     "query": "PMC3799655, PMC6232334, PMC5710485, PMC5470403, PMC4866458, PMC6491019, PMC5102549, PMC4901200, PMC4455309, PMC4866465, PMC6902206, PMC7687964, PMC4881033, PMC10278638 (twice), PMC5480563",
     "results": 16,
     "opened": "all answered; text beyond 100,000 characters not read for PMC4866465, PMC4881033, PMC10278638"},
    {"tool": "verification: WebFetch and direct download (other sites)",
     "query": "accessdata.fda.gov K222166.pdf; academy.heidelbergengineering.com tutorial PDF 210111-001; iovs.arvojournals.org article 2343002 (Tan 2015)",
     "results": 3,
     "opened": "FDA: direct download refused (excessive requests page), PDF saved by WebFetch read with pdftotext; Heidelberg: text read with pdftotext and page 4 (Figure 3) rendered and read as an image; ARVO: HTTP 403, not read"},
    {"tool": "verification: PubMed search_articles",
     "query": "optical coherence tomography angiography interscan time capillary flow speed saturation retina",
     "results": 0, "opened": ""},
    {"tool": "verification: PubMed search_articles",
     "query": "variable interscan time analysis optical coherence tomography angiography",
     "results": 15, "opened": "titles of all 15 via esummary; 37342704 (Hwang 2023), 39325827 (Hwang 2025), 33680538 (Chen 2021) opened"},
    {"tool": "verification: PubMed search_articles",
     "query": "optical coherence tomography angiography decorrelation flow velocity phantom saturation",
     "results": 1, "opened": "39816137 (already in the report)"},
    {"tool": "verification: PubMed search_articles",
     "query": "retinal vessel calibre measurements optical coherence tomography angiography fundus photography",
     "results": 4, "opened": "27852583 (Ghasemi Falavarjani 2017, calibre), 27409462 (Fondi 2016, OCT phase images, not used), two unrelated"},
    {"tool": "verification: PubMed search_articles",
     "query": "foveal avascular zone area healthy optical coherence tomography angiography meta-analysis",
     "results": 21, "opened": "titles of the first 15 via esummary; 38670997 (Courtie 2024) abstract"},
    {"tool": "verification: PubMed search_articles",
     "query": "Spectralis OCTA intermediate capillary plexus healthy vessel density normative",
     "results": 0, "opened": ""},
    {"tool": "verification: PubMed search_articles",
     "query": "Spectralis OCTA healthy vessel density plexus",
     "results": 17, "opened": "titles via esummary; 33062392 (Corvi 2020) full text; 32975683 (Lu 2021) abstract"},
    {"tool": "verification: PubMed search_articles",
     "query": "fractal dimension healthy eyes optical coherence tomography angiography normative superficial deep",
     "results": 0, "opened": ""},
    {"tool": "verification: PubMed search_articles",
     "query": "fractal dimension[Title] AND optical coherence tomography angiography AND healthy",
     "results": 7, "opened": "titles via esummary; 35885673 (Arnould 2022) and 35499823 (Song 2022) full text"},
    {"tool": "verification: PubMed search_articles",
     "query": "binarization thresholding optical coherence tomography angiography vessel density quantification impact",
     "results": 2, "opened": "34285328 (Arrigo 2021) abstract"},
    {"tool": "verification: PubMed search_articles",
     "query": "Mehta N[Author] AND binarization AND optical coherence tomography angiography",
     "results": 6, "opened": "30885708 (Mehta 2019) and 27654421 (Zahid 2016) abstracts"},
    {"tool": "verification: PubMed search_articles",
     "query": "PLEX Elite 9000 healthy 3 x 3 6 x 6 repeated B-scans four times twice vessel density",
     "results": 0, "opened": ""},
    {"tool": "verification: PubMed search_articles",
     "query": "reflectance-based projection-resolved optical coherence tomography angiography",
     "results": 1, "opened": "28663848 (Wang 2017) abstract and WebFetch extract"},
    {"tool": "verification: PubMed search_articles",
     "query": "adaptive optics optical coherence tomography angiography capillary diameter comparison clinical OCTA",
     "results": 0, "opened": ""},
    {"tool": "verification: PubMed search_articles",
     "query": "adaptive optics OCT angiography micro-capillaries visualization with and without adaptive optics",
     "results": 1, "opened": "28101412 (Salas 2017) abstract"},
    {"tool": "verification: PubMed search_articles",
     "query": "optical coherence tomography angiography vessel diameter overestimation capillary width lateral resolution measurement",
     "results": 0, "opened": ""},
    {"tool": "verification: NCBI E-utilities esummary (direct open, curl)",
     "query": "titles of 47 PMIDs returned by the searches above",
     "results": 47, "opened": "titles only"},
    {"tool": "verification: WebSearch",
     "query": "PLEX Elite 9000 OCTA scan patterns 3x3 mm 300x300 A-scans \"repeated\" four times 6x6 mm 500x500 \"repeated twice\" 12x12 mm",
     "results": 10, "opened": "PMC6591294 (De Pretto 2019) and PMC7930158 (Chu 2021) opened"},
    {"tool": "verification: WebSearch",
     "query": "Optovue Solix OCTA \"120 kHz\" AngioVue \"two repeated B-scans\" OR \"2 repeated\" OR \"repeated twice\" 6.4 mm 512 x 512 SSADA healthy eyes methods",
     "results": 10, "opened": "none opened; number of repeats of the Solix not found"},
]


def write_json(path: Path, data: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    json.loads(tmp.read_text(encoding="utf-8"))
    os.replace(tmp, path)


def main() -> None:
    root = Path(sys.argv[1])
    sources_path = root / "imaging.sources.json"
    searches_path = root / "imaging.searches.json"
    sources = json.loads(sources_path.read_text(encoding="utf-8"))
    searches = json.loads(searches_path.read_text(encoding="utf-8"))
    n_sources, n_searches = len(sources), len(searches)
    known = {entry.get("key") for entry in sources}
    for entry in SOURCES:
        if entry["key"] not in known:
            sources.append(entry)
    seen = {(entry.get("tool"), entry.get("query")) for entry in searches}
    for entry in SEARCHES:
        if (entry["tool"], entry["query"]) not in seen:
            searches.append(entry)
    write_json(sources_path, sources)
    write_json(searches_path, searches)
    print(f"sources {n_sources} -> {len(sources)}; searches {n_searches} -> {len(searches)}")


if __name__ == "__main__":
    main()
