"""Append the checker's sources and searches to the depth_flow JSON files (never removes entries; writes valid JSON)."""
import json
import sys
from pathlib import Path

research = Path(sys.argv[1])
src_path = research / "depth_flow.sources.json"
sea_path = research / "depth_flow.searches.json"
my_searches = research / "work_verify_depth_flow" / "my_searches.jsonl"


def src(citation: str, doi: str, pmid: str, url: str, read_as: str, says: str) -> dict:
    return {"citation": citation, "doi": doi, "pmid": pmid, "url": url, "read_as": read_as,
            "what_it_says": "Added by the verification pass. " + says, "topic": "depth_flow"}


NEW = [
    src("Hwang Y, Won J, Yaghy A, Takahashi H, Girgis JM, Lam K, Chen S, Moult EM, Ploner SB, Maier A, Waheed NK, Fujimoto JG. 2023. Retinal blood flow speed quantification at the capillary level using temporal autocorrelation fitting OCTA [Invited]. Biomedical Optics Express 14(6):2658-2677.",
        "10.1364/BOE.488103", "37342704", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10278638/", "full text",
        "600 kHz swept-source OCT (1050 nm, 1.4 mm beam at the pupil), variable interscan time analysis: normalised OCTA(tau) = beta (1 - exp(-alpha tau)). Four healthy subjects (26-40 y), within 1.5 mm eccentricity: mean alpha of SVP+ICP capillaries about 2 per ms; DCP / (SVP+ICP) about 0.7 in every subject; NFL plexus lower than DCP; centres of DCP vortices often high; CV of alpha per capillary segment 0.19 (SVP+ICP) and 0.16 (DCP); alpha follows the pulse. At a 3 ms interscan time the OCTA signal is above 99% of saturation in the SVP+ICP; under 1.5 ms is needed to measure it."),
    src("Hwang Y, Takahashi H, Won J, Yaghy A, Marmalidou A, Kaiser SM, Jamil MU, Baumal CR, Waheed NK, Fujimoto JG. 2025. Quantification of capillary blood flow speeds in diabetic retinopathy using variable interscan time analysis optical coherence tomography angiography. Retina 45(1):35-43.",
        "10.1097/IAE.0000000000004279", "39325827", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12070804/", "full text",
        "Same method, 5 x 5 mm, 570 x 570 A-scans, fundamental interscan time 1.25 ms, 5 repeats; 37 normal eyes of 26 healthy subjects (43.3 +- 13.5 y) and 57 eyes with diabetic retinopathy. Example capillaries 0.88 and 1.99 per ms. Values of the normal eyes are in figures only; DCP speed marker and DCP / (SVP+ICP) are higher in retinopathy."),
    src("Ding Y, Metha A, Bedggood P. 2025. Red Blood Cell Distribution and Volume Changes at Capillary Junctions in the Living Human Retina. Investigative Ophthalmology & Visual Science 66(14):65.",
        "10.1167/iovs.66.14.65", "41294301", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12663880/", "full text",
        "Six healthy subjects, 60 capillary junctions (32 diverging, 28 converging), flood-illumination adaptive optics at 200-400 frames/s. Table 1: cell velocity 1.48 +- 0.59 and 1.37 +- 0.49 mm/s; red-cell column width 4.60 +- 0.75 um (cell-free layer not included); fraction of column length occupied by cells 45.8 +- 11.1 and 48.4 +- 11.8 %; 55.9 +- 19.3 and 57.5 +- 18.3 cells per mm; spacing 20.5 +- 8.6 and 19.5 +- 6.9 um; cell volume 75 +- 25 fL; asymmetry of blood flow between branches 2.13 +- 1.13, of red-cell flow 3.53 +- 3.18. The rat phase-separation law of Pries predicts red-cell partition with R2 0.73 and is significantly worse than a refit; simplified law for human retinal capillaries: logit FQ_r = 0.088 (D1^2/D2^2 - 1)/(D1^2/D2^2 + 1) + 1.47 logit FQ_b (R2 0.80); linear: FQ_r = 1.34 FQ_b - 0.17 (R2 0.79; zero at FQ_b = 0.127 by extrapolation). No plasma-only branch observed; branching angle has no effect."),
    src("Ding Y, Dierickx D, Metha A, Bedggood P. 2026. Flicker-Evoked Changes in Red Blood Cell Flow and Distribution in Human Retinal Capillaries. Investigative Ophthalmology & Visual Science 67(13):2.",
        "10.1167/iovs.67.13.2", "42969568", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13743823/", "full text",
        "Five healthy subjects, parafovea within 2.5 deg, 300 frames/s; 439 traced capillary segments, 238 analysed. Baseline: Vmax 1.67, Vmin 0.68, Vmean 1.18 mm/s (0.31-3.48), pulsatility index 0.85, transit time of one segment 147.5 ms, column width 4.55 um, length-fraction haematocrit 0.46, blood flow 19.9 pL/s and red-cell flow 9.46 pL/s per capillary. Flicker: speed +11%, diameter +3.5%. Eight capillary-like tubes without any red-cell passage and without net plasma flow were mapped (13 connection points)."),
    src("An D, Chung-Wah-Cheong J, Yu DY, Balaratnasingam C. 2022. Alpha-Smooth Muscle Actin Expression and Parafoveal Blood Flow Pathways Are Altered in Preclinical Diabetic Retinopathy. Investigative Ophthalmology & Visual Science 63(5):8.",
        "10.1167/iovs.63.5.8", "35522303", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9078056/", "full text",
        "Donor eyes; the control group is the donor set of An 2020 with the same counts. Table 3: 150 a3 arterioles identified, 79.3% (119) supply SVP then ICP then DCP, 20.7% (31) go to the ICP directly, none to the DCP; 518 v3 venules identified: 42.2% (219) from the SVP, 34.9% (181) ICP, 22.7% (118) DCP. In diabetes without retinopathy the direct supply of the ICP is 47.3%. Branching was studied on 1.27 x 1.27 mm stacks (10x lens)."),
    src("Zhao J, Sastry SM, Sperduto RD, Chew EY, Remaley NA. 1993. Arteriovenous crossing patterns in branch retinal vein occlusion. The Eye Disease Case-Control Study Group. Ophthalmology 100(3):423-428.",
        "10.1016/s0161-6420(93)31633-7", "8460014", "https://pubmed.ncbi.nlm.nih.gov/8460014/", "abstract",
        "Fundus photographs, 106 eyes with branch vein occlusion and three groups of comparison crossings: the artery lies anterior to the vein in 99% of occluded crossings and in 62%, 61% and 54% of the comparison crossings."),
    src("Feist RM, Ticho BH, Shapiro MJ, Farber M. 1992. Branch retinal vein occlusion and quadratic variation in arteriovenous crossings. American Journal of Ophthalmology 113(6):664-668.",
        "10.1016/s0002-9394(14)74791-9", "1598957", "https://pubmed.ncbi.nlm.nih.gov/1598957/", "abstract",
        "Fluorescein angiograms of 42 patients with branch vein occlusion and 126 consecutive controls: artery anterior to the vein in 337 of 457 temporal crossings and 89 of 149 nasal crossings; 164 of 209 superotemporal against 173 of 248 inferotemporal."),
    src("Du ZY, Tan JQ, Jiang DY. 1994. [Patterns of arteriovenous crossings in branch retinal vein occlusion]. Zhonghua Yan Ke Za Zhi 30(5):345-347.",
        "", "7805535", "https://pubmed.ncbi.nlm.nih.gov/7805535/", "abstract",
        "82 eyes with branch vein occlusion and 82 control eyes: artery anterior to the vein at 100% of occluded crossings and at 67.1%, 70.0% and 74.4% of the crossings of three control subgroups."),
    src("Srinivas S, Tan O, Wu S, Nittala MG, Huang D, Varma R, Sadda SR. 2015. Measurement of retinal blood flow in normal Chinese-American subjects by Doppler Fourier-domain optical coherence tomography. Investigative Ophthalmology & Visual Science 56(3):1569-1574.",
        "10.1167/iovs.14-15038", "25670487", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4351651/", "abstract",
        "266 normal eyes: total retinal blood flow 49.34 +- 10.08 uL/min (27.17-78.08); superior hemisphere 25.50 +- 6.62 against inferior 23.84 +- 7.19 uL/min."),
    src("Srinivas S, Tan O, Nittala MG, Wu JL, Fawzi AA, Huang D, Sadda SR. 2017. Assessment of retinal blood flow in diabetic retinopathy using Doppler Fourier-domain optical coherence tomography. Retina 37(11):2001-2007.",
        "10.1097/iae.0000000000001479", "28098726", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6581777/", "abstract",
        "44 normal eyes of 40 subjects: total retinal blood flow 44.98 +- 9.80 uL/min (30.18-64.58)."),
    src("Pechauer AD, Hwang TS, Hagag AM, Liu L, Tan O, Zhang X, Parker M, Huang D, Wilson DJ, Jia Y. 2018. Assessing total retinal blood flow in diabetic retinopathy using multiplane en face Doppler optical coherence tomography. British Journal of Ophthalmology 102(1):126-130.",
        "10.1136/bjophthalmol-2016-310042", "28495904", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5800769/", "abstract",
        "Healthy group: total retinal blood flow 46.7 +- 10.2 uL/min (en face Doppler OCT, 70 kHz)."),
    src("Rahimi M, Leahy S, Blair NP, Shahidi M. 2021. Variability of Retinal Oxygen Metrics in Healthy and Diabetic Subjects. Translational Vision Science & Technology 10(12):20.",
        "10.1167/tvst.10.12.20", "34661625", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8525846/", "abstract",
        "22 healthy subjects: total retinal blood flow 44 +- 15 uL/min (95% CI 37-51)."),
    src("Tayyari F, Yusof F, Vymyslicky M, Tan O, Huang D, Flanagan JG, Hudson C. 2014. Variability and repeatability of quantitative, Fourier-domain optical coherence tomography Doppler blood flow in young and elderly healthy subjects. Investigative Ophthalmology & Visual Science 55(12):7716-7725.",
        "10.1167/iovs.14-14430", "25335983", "https://pubmed.ncbi.nlm.nih.gov/25335983/", "abstract",
        "20 young (24.7 y) and 16 elderly (64.6 y) healthy subjects: mean retinal blood flow 39.8 and 46.4 uL/min; coefficient of repeatability 6.4 and 10.5 uL/min."),
    src("Rose K, Jong M, Yusof F, Tayyari F, Tan O, Huang D, Sadda SR, Flanagan JG, Hudson C. 2014. Grader learning effect and reproducibility of Doppler Spectral-Domain Optical Coherence Tomography derived retinal blood flow measurements. Acta Ophthalmologica 92(8):e630-e636.",
        "10.1111/aos.12479", "25041925", "https://pubmed.ncbi.nlm.nih.gov/25041925/", "abstract",
        "15 healthy young subjects: total retinal blood flow 45.29 +- 9.28 uL/min (trained grader), 44.39 +- 7.36 (novice)."),
    src("Garhofer G, Bata AM, Popa-Cherecheanu A, Hommer A, Vass C, Resch H, Schmidl D, Werkmeister RM, Schmetterer L. 2022. Retinal Oxygen Extraction in Patients with Primary Open-Angle Glaucoma. International Journal of Molecular Sciences 23(17):10152.",
        "10.3390/ijms231710152", "36077550", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9456494/", "abstract",
        "40 healthy controls matched in age to glaucoma patients: total retinal blood flow 35.6 +- 8.3 uL/min (Doppler OCT)."),
    src("Hommer N, Schmidl D, Kallab M, Bauer M, Werkmeister RM, Schmetterer L, Abensperg-Traun M, Garhofer G. 2021. The Effect of Orally Administered Low-Dose Dronabinol on Retinal Blood Flow and Oxygen Metabolism in Healthy Subjects. Journal of Ocular Pharmacology and Therapeutics 37(6):360-366.",
        "10.1089/jop.2020.0131", "33999707", "https://pubmed.ncbi.nlm.nih.gov/33999707/", "abstract",
        "24 healthy subjects: total retinal blood flow 38.9 +- 6.1 uL/min at baseline."),
    src("Bedggood P, Metha A. 2012. Direct visualization and characterization of erythrocyte flow in human retinal capillaries. Biomedical Optics Express 3(12):3264-3277.",
        "10.1364/boe.3.003264", "23243576", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3521302/", "abstract",
        "Capillary red-cell velocity 0.3-3.3 mm/s, changing by up to a factor of 4 within a capillary during 130 ms; ratio of standard deviation to mean across the imaged capillary network 0.50 +- 0.056."),
    src("Arichika S, Uji A, Murakami T, Unoki N, Yoshitake S, Dodo Y, Ooto S, Miyamoto K, Yoshimura N. 2014. Retinal hemorheologic characterization of early-stage diabetic retinopathy using adaptive optics scanning laser ophthalmoscopy. Investigative Ophthalmology & Visual Science 55(12):8513-8522.",
        "10.1167/iovs.14-15121", "25212778", "https://pubmed.ncbi.nlm.nih.gov/25212778/", "abstract",
        "20 healthy volunteers: velocity of erythrocyte aggregates in parafoveal capillaries 1.26 +- 0.22 mm/s."),
    src("de Castro A, Huang G, Sawides L, Luo T, Burns SA. 2016. Rapid high resolution imaging with a dual-channel scanning technique. Optics Letters 41(8):1881-1884.",
        "10.1364/ol.41.001881", "27082369", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5535314/", "abstract",
        "Dual-channel adaptive optics, three subjects, erythrocyte velocity in capillaries changing at the pulse rate. Values only as quoted in Table 4 of Gu 2018: mean 1.14 mm/s (0.30-2.26), maximum 1.88, minimum 0.82, pulsatility index 0.79."),
    src("Goldenberg D, Shahar J, Loewenstein A, Goldstein M. 2013. Diameters of retinal blood vessels in a healthy cohort as measured by spectral domain optical coherence tomography. Retina 33(9):1888-1894.",
        "10.1097/iae.0b013e31829477f2", "23719399", "https://pubmed.ncbi.nlm.nih.gov/23719399/", "abstract",
        "29 healthy subjects (58 eyes, 41.45 +- 15.53 y), SD-OCT B-scans of the main temporal vessels: artery 135.73 +- 15.64 um and vein 151.32 +- 15.22 um at 480 um from the disc border, falling to 123.01 +- 13.43 and 137.69 +- 13.84 um at 1440 um; artery-to-vein ratio about 0.9. No depth data."),
    src("Chan G, Balaratnasingam C, Yu PK, Morgan WH, McAllister IL, Cringle SJ, Yu DY. 2012. Quantitative morphometry of perifoveal capillary networks in the human retina. Investigative Ophthalmology & Visual Science 53(9):5502-5514. (author manuscript, full text)",
        "10.1167/iovs.12-10265", "22815351", "https://api.research-repository.uwa.edu.au/ws/files/2143155/34452_NHMRC%20PID%2034452%20YU%20_%20CRINGLE.pdf", "full text",
        "Full text of a source the report had as abstract. Perfusion-fixed donor eyes, 2 mm nasal of the fovea: mean capillary diameter 8.30 +- 0.07 um in the NFL network (n = 347), 8.29 +- 0.07 in the RGCL / superficial IPL network (304), 8.25 +- 0.07 in the deep IPL / superficial INL network (325), 8.26 +- 0.07 um in the deep INL network (372); no difference between networks."),
    src("Tan PEZ, Yu PK, Balaratnasingam C, Cringle SJ, Morgan WH, McAllister IL, Yu DY. 2012. Quantitative confocal imaging of the retinal microvasculature in the human retina. Investigative Ophthalmology & Visual Science 53(9):5728-5736. (author manuscript, full text)",
        "10.1167/iovs.12-10017", "22836777", "https://api.research-repository.uwa.edu.au/ws/files/2143115/34451_NHMRC%20PID%2034451%20YU%20and%20CRINGLE.pdf", "full text",
        "Full text of a source the report had as abstract. Perfusion-fixed donor eyes, 3 mm superior of the disc: mean capillary diameter for all networks 8.26 +- 0.03 um."),
]

sources = json.loads(src_path.read_text())
n_before = len(sources)
have = {(e.get("pmid"), e.get("read_as")) for e in sources}
added = [e for e in NEW if (e["pmid"], e["read_as"]) not in have]
sources.extend(added)
src_path.write_text(json.dumps(sources, indent=1, ensure_ascii=False) + "\n")

searches = json.loads(sea_path.read_text())
m_before = len(searches)
mine = [json.loads(line) for line in my_searches.read_text().splitlines() if line.strip()]
marker = "[verification pass] "
already = {e["query"] for e in searches}
new_searches = []
for e in mine:
    q = marker + e["query"]
    if q not in already:
        new_searches.append({"tool": e["tool"], "query": q, "results": e["results"], "opened": e["opened"]})
searches.extend(new_searches)
sea_path.write_text(json.dumps(searches, indent=1, ensure_ascii=False) + "\n")

# verify
s2 = json.loads(src_path.read_text())
q2 = json.loads(sea_path.read_text())
assert len(s2) == n_before + len(added) and s2[:n_before] == sources[:n_before]
assert len(q2) == m_before + len(new_searches)
print(f"sources: {n_before} -> {len(s2)} (+{len(added)}); searches: {m_before} -> {len(q2)} (+{len(new_searches)})")
