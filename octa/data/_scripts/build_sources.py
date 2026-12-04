"""Write sources.json: every page, record and article that was read for the data inventory.

usage: build_sources.py DATA_DIR
"""
import json
import os
import sys

FULL, ABSTRACT, SECONDARY = "full text", "abstract", "secondary"


def src(citation: str, doi: str, pmid: str, url: str, read_as: str, what: str) -> dict:
    return {"citation": citation, "doi": doi, "pmid": pmid, "url": url, "read_as": read_as, "topic": "data", "what_it_says": what}


SOURCES = [
    # --- sets on disk: repository records
    src("Giarratano Y. Optical Coherence Tomography Angiography retinal scans and segmentations [dataset]. University of Edinburgh, Medical School; 2019.", "10.7488/ds/2729", "", "https://datashare.ed.ac.uk/items/e57622dd-0d38-4e84-bfce-39399a015eef", FULL,
        "Record read through the repository's interface: 55 regions of interest of superficial-layer scans (RTVue-XR Avanti, 3x3 mm, 304x304 A-scans) of 11 PREVENT participants with manual segmentations; two zip files; rights field 'Creative Commons Attribution 4.0 International Public License'."),
    src("Giarratano Y, Bianchi E, Gray C, et al. Automated segmentation of optical coherence tomography angiography images: benchmark data and clinically relevant metrics. Transl Vis Sci Technol. 2020;9(13):5.", "10.1167/tvst.9.13.5", "33344049", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7718823/", FULL,
        "The 55 ROIs come from 11 participants 'aged 44-59, not presenting any ocular disease'; 'pixelwise manual segmentation selecting all pixels enclosed in the vasculature (using the ITK-SNAP software)' by rater A; kappa 0.80 within and 0.77 between raters; 30 training and 25 test ROIs; data at the DataShare DOI. Quotations checked in the Europe PMC XML."),
    src("de Moura Ramos JJ, Novo Bujan J, Ortega Hortas M. OCTAGON: Retinal OCT angiography images and foveal avascular zone annotations [dataset]. Zenodo; 2026.", "10.5281/zenodo.24341401", "", "https://zenodo.org/records/24341401", FULL,
        "213 images (144 healthy, 69 diabetic retinopathy), superficial and deep plexus, 3x3 and 6x6 mm; healthy FAZ outlines by two clinicians; 'directly downloadable from the Files section without an access request'; CC BY-NC 4.0."),
    src("VARPA group, Universidade da Coruna. Ophthalmology research page, sections OCTAGON dataset and FOCTAIR dataset.", "", "", "http://www.varpa.org/research/ophtalmology.html#octagon", FULL,
        "The older access route: 'please send an email to ... and you will receive an authentication password to access the database. This is intended for statistical purposes only, no private data or fee is required.' Copy saved in _logs."),
    src("Diaz M, Novo J, Cutrin P, Gomez-Ulla F, Penedo MG, Ortega M. Automatic segmentation of the foveal avascular zone in ophthalmological OCT-A images. PLoS One. 2019;14(2):e0212364.", "10.1371/journal.pone.0212364", "30794594", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6386246/", FULL,
        "OCTAGON images 'were taken using the Optical Coherence Tomography capture device DRI OCT Triton; Topcon Corp', 320x320 px, superficial and deep, 3x3 and 6x6 mm; manual measurements of two expert clinicians; slab boundaries are not given. Quotations checked in the Europe PMC XML."),
    src("de Moura Ramos JJ, Novo Bujan J, Carmona Suarez EJ, Ortega Hortas M. FOCTAIR: Fluorescein angiography and OCT angiography dataset for retinal image registration [dataset]. Zenodo; 2021 (deposited 2026).", "10.5281/zenodo.24341396", "", "https://zenodo.org/records/24341396", FULL,
        "86 eye cases of 29 patients, each with one fluorescein angiogram (1536x1536) and two superficial-plexus OCTA images (3x3 and 6x6 mm, 320x320); open download; CC BY-NC 4.0. The README in the archive defines SANO (healthy eye) and ENF (pathological eye)."),
    src("de Moura Ramos JJ, Novo Bujan J, Carmona Suarez EJ, Ortega Hortas M. OCTA-Mosaicking Dataset [dataset]. Zenodo; 2025.", "10.5281/zenodo.15105761", "", "https://zenodo.org/records/15105761", FULL,
        "71 superficial-plexus images of 19 eyes of 10 patients, 6x6 mm, 320x320 px (18.7 um/pixel), Topcon DRI OCT Triton, overlapping fields from disc to temporal retina; CC BY-NC 4.0; health of the patients not stated."),
    src("Szwarcberg L, Anwer A, Gozlan A, Drouard P, Gabrielle PH, Creuzot-Garcher C, Meriaudeau F, Arnould L. AROMA dataset [dataset]. Zenodo; 2026.", "10.5281/zenodo.18258095", "", "https://zenodo.org/records/18258095", FULL,
        "281 PLEX Elite 9000 scans (3x3 and 6x6 mm) of patients who 'did not have any macular disease or severe ocular media alteration'; superficial, deep (projection removed) and retina slabs with their definitions; artefact grades 0 to 3 by two fellows and a senior; CC BY 4.0."),
    src("Liu Y, Shen Y. WOIVES: An Ultra-Widefield Swept-Source OCTA Dataset for Retinal Vessel Segmentation, v1.0 [dataset]. Zenodo; 2026.", "10.5281/zenodo.21904672", "", "https://zenodo.org/records/21904672", FULL,
        "README read in full: 206 eyes of 152 participants (emmetropia, myopia, high myopia; severe vitreoretinal disease excluded), TowardPi SS-OCTA, 24x20 mm, 1536x1280 px; slab definitions; soft vessel labels from five junior and two senior ophthalmologists; CC BY 4.0."),
    src("DRAC Challenge. Diabetic Retinopathy Analysis Challenge Dataset [dataset]. Zenodo; 2023.", "10.5281/zenodo.10280359", "", "https://zenodo.org/records/10280359", FULL,
        "Three archives (segmentation, image quality, grading); CC BY 4.0; asks to cite Qian et al. 2024."),
    src("Qian B, Chen H, Wang X, et al. DRAC 2022: A public benchmark for diabetic retinopathy analysis on ultra-wide optical coherence tomography angiography images. Patterns. 2024;5(3):100929.", "10.1016/j.patter.2024.100929", "38487802", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10935505/", FULL,
        "Images 'acquired with the VG200D UW swept-source OCTA device. The scan captures a 12 x 12 mm area of the inner retinal layer'; 1,103 images of 1,024x1,024 px; 'our dataset does not contain meta-information about the images', so numbers of eyes and patients are unknown. Quotations checked in the Europe PMC XML."),
    src("Wang Y, Shen Y, Yuan M, et al. OCTA image dataset with label annotation for quality assessment [dataset]. Zenodo; 2021.", "10.5281/zenodo.5592621", "", "https://zenodo.org/records/5592621", FULL,
        "Public archive quality_assessment.7z (600 images) and readme: 'If you need the raw data ... please send the mail'; CC BY 4.0. The companion record 10.5281/zenodo.5111972 (FAZ masks) is restricted."),
    src("Wang Y, Shen Y, Yuan M, et al. A deep learning-based quality assessment and segmentation system with a large-scale benchmark dataset for optical coherence tomographic angiography image. arXiv:2107.10476; 2021.", "10.48550/arXiv.2107.10476", "", "https://arxiv.org/abs/2107.10476", FULL,
        "Read through an HTML rendering: Topcon Triton DRI-OCT (100 kHz, 1050 nm), 3x3 and 6x6 mm, 320x320 px; patients with general ophthalmic diseases and community screening at Zhongshan Ophthalmic Center; definitions of the classes ungradable, gradable, outstanding; three ophthalmologists graded."),
    src("Coronado I, Pachade S, Abdelkhaleq R, et al. UTHealth - Fundus and Synthetic OCT-A Dataset (UT-FSOCTA), v1.0 [dataset]. Zenodo; 2022.", "10.5281/zenodo.6476639", "", "https://zenodo.org/records/6476639", FULL,
        "Record and README: fundus photographs and AngioVue superficial en face OCT-A of 112 subjects, macula and disc; ROSE-network vessel maps; 'free to use for non-commercial scientific research only'."),
    src("Coronado I, Pachade S, Trucco E, et al. Synthetic OCT-A blood vessel maps using fundus images and generative adversarial networks. Sci Rep. 2023;13:15325.", "10.1038/s41598-023-42062-9", "37714881", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10504307/", FULL,
        "112 patients, mean age 45.3; 'Number of patients without retinal pathologies 99 (88.39%)'; Optovue Avanti with AngioVue; superficial (ILM to IPL) projections; 400x400 px for disc and 6x6 mm macula, 304x304 px for 3x3 mm macula. Quotations checked in the Europe PMC XML."),
    src("Xia J. Soul: An OCTA dataset based on a human-machine collaborative annotation framework [dataset]. figshare; 2024.", "10.6084/m9.figshare.24893358.v3", "", "https://figshare.com/articles/dataset/Soul____/24893358", FULL,
        "Soul.zip with six subsets of images and labels and an Excel table; CC BY 4.0."),
    src("Xue J, Feng Z, Zeng L, et al. Soul: An OCTA dataset based on Human Machine Collaborative Annotation Framework. Sci Data. 2024;11:838.", "10.1038/s41597-024-03665-7", "39095383", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11297209/", FULL,
        "Optovue RTVue XR, 6x6 mm fovea-centred, images resized to 304x304; 53 patients with branch retinal vein occlusion; 'These datasets do not include normal disease-free eye imaging data'; labels from fused network outputs corrected in Labelme by ophthalmologists. Quotations checked in the Europe PMC XML."),
    src("Wang L, Wang H, Ou C, Chen L, Liang Y, Li X. VAMPIRE: Uncovering vessel directional and morphological information from OCTA images for cardiovascular disease risk factor prediction. MICCAI 2025, LNCS 15974:649-659. arXiv:2507.20017.", "10.48550/arXiv.2507.20017", "", "https://arxiv.org/html/2507.20017v1", FULL,
        "OCTA-CVD: 1,659 en face images of 843 patients of a hospital health check-up centre (August to December 2022), Velite C3000, 6x6 mm, 'Superficial (ILM-IPL), Deep (INL-OPL), and Avascular (OPL-BM) layers'; labels for cardiovascular risk and four conditions; no statement on eye disease."),
    src("xmed-lab. VAMPIRE repository (README and LICENSE) and the Hugging Face dataset Luxuriant16/OCTA-CVD it links.", "", "", "https://github.com/xmed-lab/VAMPIRE", FULL,
        "README: 'OCTA-CVD dataset is released here' with the Hugging Face link; folder layout OCTA-Enface/{Choriocapillaris, Deep, Superficial} and Label/folds_info; LICENSE is MIT (HKUST); dataset card says 'license: mit'."),
    src("Kreitner L, et al. Synthetic optical coherence tomography angiographs for detailed retinal vessel segmentation without human annotations. IEEE Trans Med Imaging. 2024;43(6).", "10.1109/TMI.2024.3354408", "", "https://github.com/TUM-AIMED/OCTA-seg", ABSTRACT,
        "Repository README (with the paper's abstract), datasets/README and LICENSE read: 500 synthetic training samples with labels and vessel graphs are in ./datasets; simulation plus GAN contrast; MIT licence. The paper itself was not read."),
    src("Wright ME, Driver I, Crofts C, et al. Endocrine modulation of cortical and retinal baseline blood flow across the menstrual cycle [dataset]. G-Node; 2025.", "10.12751/g-node.ginh76", "", "https://doi.gin.g-node.org/10.12751/g-node.ginh76/", FULL,
        "Landing page, README and LICENSE: MRI and OCT-A data of 26 healthy volunteers at three points of the menstrual cycle; folder structure participant / session / scan type; CC BY 4.0."),
    src("Wright ME, Driver ID, Crofts C, et al. Endocrine modulation of cortical and retinal baseline perfusion across the menstrual cycle. J Cereb Blood Flow Metab. 2026;46(7):1889-1904.", "10.1177/0271678X261421106", "41696811", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12913051/", FULL,
        "'OCT-A images were acquired on a Triton Swept-Source OCT device (TOPCON ...). A fovea-centred OCT-A scan was acquired in both eyes (scan area = 3 x 3 mm)'; superficial layer from ILM to IPL as defined by the instrument; at least two images per eye with quality 60/100 or more. Quotations checked in the Europe PMC XML."),
    src("Yildiz E. Automated Quantification of Macular Perfusion in Behcet's Uveitis Using Optical Coherence Tomography Angiography [dataset]. Edmond (Max Planck Society); 2025.", "10.17617/3.06MNJD", "", "https://doi.org/10.17617/3.06MNJD", FULL,
        "Record read through the repository's interface: five files (Behcet Active.zip, Behcet Inactive.zip, Control.zip, OCTOPUS-Code.mlapp, Statistics.zip); licence CC0 1.0."),
    src("Ardic C, Sarigul Sezenoz A, Yildiz E, Gur Gungor S. Automated quantification of macular perfusion in Behcet's uveitis using optical coherence tomography angiography. Curr Eye Res. 2026.", "10.1080/02713683.2026.2765591", "43069497", "https://pubmed.ncbi.nlm.nih.gov/43069497/", ABSTRACT,
        "'92 eyes of 48 BU patients and 80 eyes of 41 controls were analyzed in the superficial layer, and 92 BU eyes and 79 control eyes in the deep layer'; 6x6 mm images of both plexuses. The instrument is not named in the abstract."),
    src("Kafieh R, FardAfshari P, Aghsaei Fard M, Hojati S. Data for: A MATLAB package for automatic extraction of flow index in OCT-A images by intelligent vessel manipulation [dataset]. Mendeley Data; 2020.", "10.17632/kmz4ryk9kr.1", "", "https://data.mendeley.com/datasets/kmz4ryk9kr/1", FULL,
        "'These sample data are provided for testing OCTA analyser software'; five PNG files; CC BY NC 3.0."),
    src("Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea [dataset]. figshare; 2026.", "10.6084/m9.figshare.30334420.v1", "", "https://figshare.com/articles/dataset/OCTA_mini-dataset_i_phase-unstable_i_b_fovea_b_/30334420", FULL,
        "SampleData.zip with 'a cropped reconstructed OCT tomogram of the fovea using the entire spectrum (tomRaw.mat) and its respective background measurement (tomDark.mat)'; the record states no licence (first written here as MIT, which is the licence of the authors' code; corrected 3 December 2026)."),
    src("Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. Phase-noise tolerant fully-coherent optical coherence tomography angiography for high-contrast 3D microvasculature mapping. bioRxiv; 2026.", "10.64898/2026.09.30.755749", "42856543", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13648703/", FULL,
        "Custom swept-source system (MEMS-VCSEL, 100 kHz); 'a healthy adult volunteer's fovea and optic nerve head'; fovea tomograms with '4 repetitions per B-scan location, 2048 depth samples, 512 A-lines per B-scan, and 240 B-scan locations', 9.2 x 9.2 degrees; inter-B-scan time about 5 ms. Read in the Europe PMC XML."),
    src("Migacz J. Example dataset for OCTA processing [dataset]. figshare; 2017.", "10.6084/m9.figshare.5735154.v2", "", "https://figshare.com/articles/dataset/Example_dataset_for_OCTA_processing/5735154", FULL,
        "Raw files UCDavis_Sample_OCTA_small.I16 (344 MB) and large1.I16 (4.3 GB) with two calibration CSV files, to be processed with the authors' MATLAB scripts; CC BY 4.0."),
    src("Migacz JV, Gorczynska I, Azimipour M, Jonnal R, Zawadzki RJ, Werner JS. Megahertz-rate optical coherence tomography angiography improves the contrast of the choriocapillaris and choroid in human retinal imaging. Biomed Opt Express. 2019;10(1):50-65.", "10.1364/BOE.10.000050", "30775082", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6363198/", FULL,
        "Two research systems (100 kHz and 1.64 MHz), 1.2 mm field, about 3.1 um sampling; five healthy subjects aged 20 to 45; links the figshare example data. Read through a page extraction; article under the Optica open access agreement, not Creative Commons."),
    # --- not obtained
    src("Li M, Chen Y, Yuan S, Chen Q. OCTA-500 [dataset page]. IEEE DataPort.", "", "", "https://ieee-dataport.org/open-access/octa-500", FULL,
        "Page read directly: files need a login ('Open Access dataset files are accessible to all logged in users') and the archives a password by email to <address removed> in a fixed form; 'License: Creative Commons Attribution'; list of archives and sizes; obligation to cite. The page shows the DOI of the Medical Image Analysis paper; the registry lists many version DOIs of the form 10.21227/...."),
    src("Li M, Huang K, Xu Q, et al. OCTA-500: A retinal dataset for optical coherence tomography angiography study. Med Image Anal. 2024:103092. arXiv:2012.07261.", "10.1016/j.media.2024.103092", "", "https://arxiv.org/abs/2012.07261", FULL,
        "Text of the preprint: 300 subjects (No. 10001-10300) with 6x6x2 mm volumes of 400x400x640 px and 200 subjects (No. 10301-10500) with 3x3x2 mm volumes of 304x304x640 px, RTVue-XR 70 kHz, 840 nm; projections between ILM, OPL and BM; diseased share 20 % (3 mm) and 69.7 % (6 mm); annotation of large vessels, arteries and veins, capillaries, FAZ, layers."),
    src("iMED. ROSE: Retinal OCT-Angiography segmentation dataset [dataset]. Zenodo; 2021.", "10.5281/zenodo.12775880", "", "https://zenodo.org/records/12775880", FULL,
        "Record: ROSE-1 (117 images of 39 subjects, 26 with disease; RTVue XR Avanti; 3x3 mm; 304x304; superficial, deep, both; centreline and pixel annotations) and ROSE-2 (112 Spectralis images, 840x840); 'files are restricted'; request message must give name, organisation, main works, use; licence CC BY 4.0."),
    src("RASTA dataset site (Retinal oct-Angiography and cardiovascular STAtus), Universite de Bourgogne.", "", "", "https://rasta.u-bourgogne.fr/", FULL,
        "Download link to a cloud share (answered HTTP 404 on 2 December 2026); 'If the link is no longer available for download, please contact Fabrice Meriaudeau'; citation of the data paper."),
    src("Germanese C, Meriaudeau F, Eid P, et al. A Retinal Oct-Angiography and Cardiovascular STAtus (RASTA) dataset of swept-source microvascular imaging for cardiovascular risk assessment. Data. 2023;8(10):147.", "10.3390/data8100147", "", "https://www.mdpi.com/2306-5729/8/10/147", FULL,
        "'Dataset: https://rasta.u-bourgogne.fr/', 'Dataset License: CC-BY 4.0'; 499 participants, 2,005 en face images, 814 angiocubes; PLEX Elite 9000, 6x6 mm; superficial, deep and choriocapillaris. Read through a page extraction."),
    src("AI-READI Consortium. Dataset access pages and documentation.", "", "", "https://fairhub.io/datasets/2/access", FULL,
        "Access steps: Overview, Log In, Diabetes Research, Training, Research Purpose, License, Select Data, Storage, Submitted. Documentation (docs.aireadi.org, version 4): 4,048 participants, 8.28 TB; public data 'available ... upon agreement with a license'. A search result gave 10.60775/fairhub.3 as the DOI of version 3; not checked."),
    src("Contreras J, Evans B, Hurst S, Patel B, McWeeney S, Lee C, Lee A. License terms for reusing the AI-READI dataset. Zenodo; 2024.", "10.5281/zenodo.10642459", "", "https://zenodo.org/records/10642459", ABSTRACT,
        "Record description only: a licence written for reuse 'for commercial or research purpose while putting strong requirements around data usage, security, and secondary sharing'. The PDF was not read."),
    src("Agarwal A, Jothi Balaji J, Raman R, Lakshminarayanan V. The Foveal Avascular Zone Image Database (FAZID), version 2 [dataset]. ICPSR; 2020.", "10.3886/E117543V2", "", "https://www.openicpsr.org/openicpsr/project/117543/version/V2/view", ABSTRACT,
        "Registry metadata only (the host refused automated access): 304 images of 420x420 px for 6x6 mm, diabetic 107, myopic 109, normal 88, each with a manual segmentation by a clinical expert."),
    src("Guo M, Zhao M, Cheong AMY, Dai H, Lam AKC, Zhou Y. Automatic quantification of superficial foveal avascular zone in optical coherence tomography angiography implemented with deep learning. Vis Comput Ind Biomed Art. 2019;2:21.", "10.1186/s42492-019-0031-8", "32240395", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7099561/", FULL,
        "405 Cirrus 5000 AngioPlex images (3x3 mm) of 45 myopic participants with manual sFAZ masks; data 'available from the corresponding author on reasonable request'. Read through a page extraction; authors and volume checked in the Europe PMC XML."),
    src("Untracht GR, Durkee MS, Zhao M, et al. Towards standardising retinal OCT angiography image analysis with open-source toolbox OCTAVA. Sci Rep. 2024;14:5979.", "10.1038/s41598-024-53501-6", "38472220", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10933365/", FULL,
        "120 healthy participants on four instruments (Cirrus 5000, Revo NX 130, RTVue-XR Avanti, Spectralis OCT2), 3x3 mm, export sizes 717, 640, 304 and 1000 px; data 'available from the corresponding author upon reasonable request'. First 100,000 characters read through a page extraction; authors and volume checked in the Europe PMC XML."),
    src("Untracht GR, Matos R, Dikaios N, et al. OCTAVA: an open-source toolbox for quantitative analysis of optical coherence tomography angiography images [dataset]. Zenodo; 2021.", "10.5281/zenodo.5564643", "", "https://zenodo.org/records/5564643", FULL,
        "24 TIFF files named ...Hand...500um.tif: OCTA of the skin of the hand, not of eyes; CC BY 4.0."),
    src("Al-Hinnawi AR. OCTA Macula Coronal Views [dataset]. Mendeley Data; 2023.", "10.17632/p5h7x55zw7.1", "", "https://data.mendeley.com/datasets/p5h7x55zw7/1", FULL,
        "129 subjects (90 normal, 29 DR, 5 AMD, 5 CNV), each with 640 coronal views 'generated from OptoVeu OCTA B-Scan'; CC BY 4.0."),
    src("Al-Hinnawi AR, BaniMustafa A, Al-Latayfeh M, Tavakoli M. Reconstruction and visualization of 5 um sectional coronal views for macula vasculature in OptoVue OCTA. IEEE Access. 2023;11:28280-28293.", "10.1109/ACCESS.2023.3257720", "", "https://doaj.org/article/eeea024ef7da47b7a6b29cf3426faf8e", SECONDARY,
        "From a search summary: the method's subjects 'were obtained from the OCTA500 dataset'."),
    src("Zenodo records with restricted files: FAROS (6381668), FOCA (13999507), 3D OCTA Microvascular Annotations (17149202), Manual OCT-A FAZ segmentation for MD1, MD2, and healthy patients (14886870), OCTA-SVR-100K (17706653), M3-OCTA (11435162).", "", "", "https://zenodo.org/records/6381668", FULL,
        "Record descriptions read through the Zenodo interface: contents as listed in the inventory; all files restricted; M3-OCTA: 'You can request this dataset through signing the attached agreement.'"),
    src("Lizewski K, Tomczewski S, Borycki D, Wegrzyn P, Wojtkowski M. Imaging the retinal and choroidal vasculature using Spatio-Temporal Optical Coherence Tomography (STOC-T) [dataset]. Mendeley Data; 2024.", "10.17632/j39vyvp8ny.1", "", "https://data.mendeley.com/datasets/j39vyvp8ny/1", FULL,
        "One .mraw camera file (268 MB) and its header from a full-field research system; CC BY 4.0."),
    src("Menten MJ, et al. Physiology-based simulation of the retinal vasculature enables annotation-free segmentation of OCT angiographs. MICCAI 2022. arXiv:2207.11102.", "10.48550/arXiv.2207.11102", "", "https://arxiv.org/abs/2207.11102", SECONDARY,
        "From a search summary: no separate data release was found; the later repository TUM-AIMED/OCTA-seg supersedes it."),
    # --- reference figures
    src("Campbell JP, Zhang M, Hwang TS, et al. Detailed vascular anatomy of the human retina by projection-resolved optical coherence tomography angiography. Sci Rep. 2017;7:42201.", "10.1038/srep42201", "28186181", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5301488/", FULL,
        "Licence text and all figure captions read in the XML: CC BY 4.0; figures of the four plexuses (radial peripapillary, superficial, intermediate, deep), of the interconnecting layers and of projection removal."),
    src("Lavia C, Mece P, Nassisi M, et al. Retinal capillary plexus pattern and density from fovea to periphery measured in healthy eyes with swept-source optical coherence tomography angiography. Sci Rep. 2020;10:1474.", "10.1038/s41598-020-58359-y", "32001769", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6992636/", FULL,
        "Licence text and captions read: CC BY 4.0; wide montages of the superficial vascular plexus, intermediate and deep capillary plexus and B-scans with flow from fovea to periphery."),
    src("Hirano T, Chanwimol K, Weichsel J, Tepelus T, Sadda S. Distinct retinal capillary plexuses in normal eyes as observed in optical coherence tomography angiography axial profile analysis. Sci Rep. 2018;8:9380.", "10.1038/s41598-018-27536-5", "29925927", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6010462/", FULL,
        "Licence text and captions read: CC BY 4.0; axial density profiles and en face Spectralis images of the plexuses of healthy eyes."),
    src("Munk MR, Giannakaki-Zimmermann H, Berger L, et al. OCT-angiography: A qualitative and quantitative comparison of 4 OCT-A devices. PLoS One. 2017;12(5):e0177059.", "10.1371/journal.pone.0177059", "28489918", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5425250/", FULL,
        "Licence text and captions read: CC BY; superficial and deep plexus of healthy eyes on Topcon Triton, Optovue Avanti, Heidelberg Spectralis prototype and Zeiss Cirrus; examples of motion and projection artefacts."),
    src("Enders C, Lang GE, Dreyhaupt J, Loidl M, Lang GK, Werner JU. Quantity and quality of image artifacts in optical coherence tomography angiography. PLoS One. 2019;14(1):e0210505.", "10.1371/journal.pone.0210505", "30682050", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6347178/", FULL,
        "Licence text and captions read: CC BY 4.0; examples of each artefact with en face image and B-scan."),
    src("Yu PK, Balaratnasingam C, Xu J, et al. Label-free density measurements of radial peripapillary capillaries in the human retina. PLoS One. 2015;10(8):e0135151.", "10.1371/journal.pone.0135151", "26252395", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4529151/", FULL,
        "Licence text and captions read: CC BY; speckle-variance OCT beside confocal histology of the radial peripapillary capillaries of donor eyes."),
    src("Sampson DM, Dubis AM, Chen FK, Zawadzki RJ, Sampson DD. Towards standardizing retinal optical coherence tomography angiography: a review. Light Sci Appl. 2022;11:63.", "10.1038/s41377-022-00740-9", "35304441", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8933532/", FULL,
        "Licence text and captions read: CC BY 4.0, but figures 2, 3, 4 and 7 are 'Adapted with permission' from other publications; figure 6 compares AngioVue images at several fields and sampling densities."),
    src("An D, Yu P, Freund KB, Yu DY, Balaratnasingam C. Three-dimensional characterization of the normal human parafoveal microvasculature using structural criteria and high-resolution confocal microscopy. Invest Ophthalmol Vis Sci. 2020;61(10):3.", "10.1167/iovs.61.10.3", "32749461", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7443114/", FULL,
        "Licence text and captions read: CC BY-NC-ND 4.0; confocal images of perfusion-labelled donor retinas showing the superficial, intermediate and deep plexus and their inflow and outflow patterns."),
]


def main() -> None:
    data = sys.argv[1]
    with open(os.path.join(data, "sources.json"), "w", encoding="utf-8") as handle:
        json.dump(SOURCES, handle, indent=1, ensure_ascii=False)
    kinds: dict[str, int] = {}
    for item in SOURCES:
        kinds[item["read_as"]] = kinds.get(item["read_as"], 0) + 1
    print(len(SOURCES), "sources;", kinds)


if __name__ == "__main__":
    main()
