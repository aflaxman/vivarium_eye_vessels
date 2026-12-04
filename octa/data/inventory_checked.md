# Check of the OCTA data inventory

Checked on 2 December 2026 by a second reader. Nothing in `inventory.md` was taken on trust: every hosting page and licence of the sets on disk was opened again, every file was recounted with new scripts, and all 24 contact sheets were looked at. "The compiler" below is the colleague who made the inventory. `DATA/` stands for

`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data/`

and `OCTA/` for its parent folder, `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`.

`inventory.json` was corrected in place (28 records now; each has the new keys `checked` and `check_notes`, and each set with a healthy count has `healthy_basis`). The version before the check is kept at `DATA/_scripts/check/backup/inventory.before_check.json`. `inventory.md` was not changed; where it and this file differ, this file is the later one.

## In short

- **Licences hold.** For 16 of the 17 sets on disk the licence on the host is the one the inventory states (not for the MGH raw volume, whose record states none: table of section 1), every quotation is word for word, and every checksum the hosts publish equals the file on disk.
- **Nothing in `DATA/` needed a registration, a request or an agreement where it was downloaded, and nothing is a third party's copy.** Two sets (OCTAGON, FOCTAIR) come from the authors' own open deposit although their web page still describes an email request; one set (UT-FSOCTA) is open but bound by a stated user agreement. The inventory already said both, except that it forgot FOCTAIR.
[Left out of this copy: a passage written for the owner of the project.]

- **File counts, image sizes, bit depths and micrometres per pixel were right** wherever they were recounted.
- **Five things were wrong or misleading** and matter for the next step:
  1. The headline "1,626 images of eyes their source calls healthy" is too strong. Sources call 519 files healthy or control. 843 (AROMA) are of eyes "without macular disease". 264 (WOIVES) were chosen by the compiler by refraction; the source never calls them healthy.
  2. OCTA-CVD was misread. `_L` and `_R` are the left and right half of one eye's scan, not the two eyes. One half holds the disc and one the macula, and the file name says which.
  3. Labels do not always belong to their image: 15 UT-FSOCTA vessel maps were made from another scan, and 146 Soul images have conflicting label versions.
  4. DRAC is not uniformly 12x12 mm, and its 1,171 files are 1,001 distinct images.
  5. The WOIVES "deep retina" slab is the outer retina with projected vessels, not a deep-plexus image.
- **Contact sheets show what the inventory says they show**, but four of them print subject codes, examination dates or ages, and the DRAC sheet shows six untypical files.
- **The three unobtained sets that were checked (OCTA-500, ROSE, RASTA) could not have been had by an official open route.** For ROSE two details of how to ask were wrong.

## 1. Licences and access

"Read again" means the record was fetched from the host on 2 December 2026 by this check, not taken from the compiler's saved copies.

| set | host record read again | licence found | registration, request or agreement to download | remark |
|---|---|---|---|---|
| Giarratano | Edinburgh DataShare item, doi:10.7488/ds/2729 | dc.rights "Creative Commons Attribution 4.0 International Public License" | none | as stated |
| OCTAGON | Zenodo 24341401 | cc-by-nc-4.0; description quoted word for word | none on Zenodo | The paper and the group's page name an email-and-password route "for statistical purposes only". The Zenodo record was created on 18 November 2026 in the Zenodo community "Varpa Research Group" by the Zenodo account of Joaquim de Moura (University of A Coruna), who is that community's listed member, the record's first creator and the contact person named on the web page. It is the authors' own deposit, not a mirror. The web page does not link it. |
| FOCTAIR | Zenodo 24341396 | cc-by-nc-4.0; quoted word for word | none on Zenodo | Same situation as OCTAGON; the inventory mentioned the email route for OCTAGON only. |
| OCTA-Mosaicking | Zenodo 15105761 (two versions) | cc-by-nc-4.0 | none | Deposit by co-authors of the paper. |
| AROMA | Zenodo 18258095 | cc-by-4.0 | none | No paper is linked and none was found. |
| WOIVES | Zenodo 21904672 | cc-by-4.0; README section 13 quoted word for word | none | The README states ethics approval and written consent. No published paper to compare with. |
| DRAC 2022 | Zenodo 10280359 | cc-by-4.0 | none on Zenodo | The challenge site asked for registration; the paper itself names this Zenodo deposit, so it is the organisers' open release. |
| COIPS sample | Zenodo 5592621 | cc-by-4.0 | none | as stated |
| UT-FSOCTA | Zenodo 6476639 | no licence field; "User Agreement: ... free to use for non-commercial scientific research only" | none to download; the agreement binds the use | as stated |
| Soul | figshare 24893358 v3 | CC BY 4.0 | none | as stated |
| OCTA-CVD | Hugging Face `Luxuriant16/OCTA-CVD` | licence tag `mit`; not gated, not private | none | The paper names the authors' GitHub repository as the place of release, and its README links this Hugging Face repository. |
| Kreitner synthetic | GitHub `TUM-AIMED/OCTA-seg`, fresh clone | LICENSE: MIT, (c) 2023 Linus Kreitner | none | Same commit as on disk (9cdc3137). |
| Cardiff | G-Node doi:10.12751/g-node.ginh76 | "Creative Commons Attribution 4.0 International Public License" | none | Files were cloned from the authors' working repository, which has moved on since the DOI archive; the 99 images are identical in both. |
| Edmond controls | Edmond doi:10.17617/3.06MNJD (API) | CC0 1.0; files not restricted | none | as stated |
| Kafieh samples | Mendeley Data kmz4ryk9kr | CC BY NC 3.0; quoted word for word | none | as stated |
| MGH raw volume | figshare 30334420 | none stated in the record (corrected 3 Dec; the MIT licence is that of the authors' code repository; see _logs/mgh_raw_volume_licence_and_citation_2032.md) | none | NOT as stated before: numbers with citation only, nothing derived from it passed on |
| UC Davis raw data | figshare 5735154 | CC BY 4.0 | none | as stated |

Checksums recomputed on disk and compared with the hosts' values: MD5 for Giarratano (2 files), OCTAGON, FOCTAIR, Mosaicking, AROMA, WOIVES (3), DRAC (2), COIPS (2), UT-FSOCTA (2), Soul, Edmond (2), MGH, UC Davis (3); SHA-256 for OCTA-CVD and the five Kafieh files; git blob hashes for the 99 Cardiff files; commit hash for the Kreitner clone. All equal.

[Left out of this copy: a remark on a record that other people posted, and the row of that record in the table of section 5.]

The seven code repositories under `DATA/_repos/` hold no image sets (a few figure files and two synthetic samples only).

Reference figures (`DATA/reference_figures/`): the licences of the eight articles were read again in Europe PMC. Seven are CC BY; An et al. 2020 is CC BY-NC-ND, as the inventory says. The captions of Sampson et al. 2022 mark Figures 2, 3, 4 and 7 as "adapted with permission", as stated. The nine figure files the summary names exist.

## 2. Recount

Read with `/opt/vev/bin/python -I` and the scripts in `DATA/_scripts/check/`. Nothing downloaded was executed.

| set | recount | against the inventory |
|---|---|---|
| Giarratano | 55 TIFF (8-bit grey, 91x91), 55 PNG (1-bit); each label is the best-matching label of its own image in 55 of 55 cases; vessel fraction 0.403 (0.148 to 0.525) | agrees |
| OCTAGON | 18 subjects, 36 eyes, 36 images per field and slab (111 JPEG and 33 TIFF behind `.tif`, 320x320, R=G=B); 288 labels (275 of 960 px, 8 of 320, 5 of 630); 69 diabetic images (19, 17, 17, 16), 69 patient numbers | agrees; labels are filled colour pictures, not outlines |
| FOCTAIR | 29 patients, 86 cases (healthy fellow eye 18 + 13, diseased 27 + 28), 172 OCTA images (320x320), 86 angiograms (1536x1536); 66 cases without, 20 with an artefact flag | agrees; the 62 healthy images are of 19 eyes |
| OCTA-Mosaicking | 71 JPEG (320x320), 19 eyes of 10 patients; 3, 4 or 5 fields per eye (6, 12, 1 eyes) | agrees; three file names depart from the pattern |
| AROMA | 245 + 36 scan folders, 26 PNG each; 137 scans of 3 mm and 144 of 6 mm; 216 right, 65 left eyes; en face 300x300 and 500x500, 8-bit grey; maps 256 and 512 px; label tables match the folders (Good 180/24, Sufficient 23/6, Poor 42/6) | agrees; 255 subject codes, 9 with both eyes, 3 in both training and test |
| WOIVES | 206 eyes of 152 participants; emmetropia 30, myopia 76, high myopia 71, not recorded 29; deep, full and choriocapillaris 160 each (24, 55, 54, 27); 1536x1280, 8-bit grey; 206 labels, one per image | agrees; 18 labels (not 7) have extra channels |
| DRAC 2022 | task C 611 + 386, task A 109 + 65; masks 86, 106, 35; grades 329, 212, 70; 1024x1024, 8-bit grey | agrees; only 1,001 distinct images; 14 files of another scale |
| COIPS sample | 6 folders of 100 PNG; 241 of 320x320, 359 of 256x256 | agrees |
| UT-FSOCTA | macula 188 (171 of 304 px, 17 of 400 px; 97 subjects), disc 174 (400 px; 90 subjects); maps for 186 + 174; fundus crops for 165 + 162 | counts agree; pairing does not (section 6, item 9) |
| Soul | 1,023 image files, 282 distinct, 48 subject folders; 1,023 label files, 429 distinct | agrees; label versions conflict |
| OCTA-CVD | 3,914 PNG (448x448, 8-bit grey) in each of three folders; 994 prefixes, 1,957 UUIDs; labels for 3,318 files of 843 people; 1,270 files of 321 people without any of five flags | counts agree; structure was misread (section 6, item 4) |
| Kreitner synthetic | 500 images (304x304, 8-bit), 500 labels (1216x1216, 1-bit), 500 graphs, 100 background images; names match one to one | agrees |
| Cardiff | 99 JPEG (320x320), 23 participants, 50 sessions, 49 left and 50 right eyes | agrees |
| Edmond controls | 80 superficial, 79 deep PNG (RGBA, 400x400); 477 analysis pictures (897x770); 318 `.roi`; 6 `.pzfx` | agrees |
| Kafieh samples | 3 PNG of 304x304, 2 of 400x400 | agrees |
| MGH raw volume | `tomRaw` (2, 960, 448, 300) and `tomDark` (2, 1, 2048, 300) in file order, the reverse of MATLAB's | agrees |
| UC Davis raw data | 344,525,280 bytes = 172,262,640 16-bit samples; two CSV files | agrees |

Micrometres per pixel are the nominal field divided by the pixel count in every case, as the inventory says; all values were recomputed and agree (DRAC only for its 12 mm files).

## 3. Contact sheets

All 24 sheets in `DATA/_sheets/` were viewed.

- **As described:** `giarratano_edinburgh_images`, `giarratano_edinburgh_labels`, `octagon_images`, `octagon_labels`, `foctair_images`, `aroma_images`, `aroma_labels`, `woives_labels`, `drac2022_labels`, `coips_quality_images`, `ut_fsocta_images`, `ut_fsocta_labels`, `soul_images`, `soul_labels`, `kreitner_synthetic_images`, `kreitner_synthetic_labels`, `cardiff_menstrual_octa_images`, `behcet_control_edmond_images`, `behcet_control_edmond_derived`. Labels sit on their images in every label sheet.
- **`octa_mosaicking_images`:** en face images as described, but the eyes are not unremarkable. One patient shows patches without capillaries and a tuft of fine tortuous vessels at one optic disc.
- **`woives_images`:** the "deep retina" tiles show the large superficial vessels again and a fine speckle, not a deep capillary plexus.
- **`drac2022_images`:** the six tiles (training 001 to 005 and 010) all belong to a group of 14 untypical files; tile 005 is a field of about 6 mm. The sheet does not represent the set.
- **`octa_cvd_images`:** rows 1 to 3 are the macula halves and row 4 a disc half of four examinations, which the file names would have told.
- **`kafieh_flow_index_samples_images`:** two macular images of a deeper slab and three optic-disc images; none is a plain superficial macular image.
- **`foctair_images`:** the subtitle names the Topcon DRI OCT Triton as a fact; the record does not name the instrument.
- **Sheets that print identifiers:** `aroma_images` and `aroma_labels` print subject codes; `coips_quality_images` prints study numbers and examination dates; `cardiff_menstrual_octa_images` prints participant codes and dates; `octa_cvd_images` prints date-like person numbers with ages.

## 4. Three sets that were not obtained

| set | stated reason | found | missed official open route |
|---|---|---|---|
| OCTA-500 | IEEE login and a password sent on an email application | Right. The page says "LOGIN TO ACCESS DATASET FILES" and "To get the password of the compressed package, an application email must be sent"; the paper names this page only. | none found |
| ROSE | Zenodo files restricted, access on request | Right, with two corrections. A Zenodo account is not needed: the record accepts requests from guests, whose email address is verified. The group's page no longer has a form of its own; it points to the Zenodo record and adds "This dataset is released for academic research use only", which is narrower than the CC BY 4.0 shown on Zenodo. | none |
| RASTA | download link dead | Right. The link answered HTTP 404 ("Page not found") again; the site asks to write to Fabrice Meriaudeau in that case. | none found |

## 5. Final table, corrected

"Healthy images" counts files. The wording after the number says what the source claims; the inventory's own rule was to count only eyes the source calls healthy, control or free of eye disease.

| dataset | on disk | healthy images | device | field and pixels | slab | labels | licence in one line | checked |
|---|---|---|---|---|---|---|---|---|
| Giarratano et al. (Edinburgh DataShare, 2019) | yes: `giarratano_edinburgh/` | 55, of 11 participants "not presenting any ocular disease" | Optovue RTVue-XR Avanti (AngioVue) | regions of about 0.9 mm cut from 3x3 mm scans; 91x91 px, 9.9 um/px | superficial (ILM to IPL) | 55 binary masks of every visible vessel, capillaries included, one rater; each matches its image | CC BY 4.0 | confirmed |
| OCTAGON (VARPA; Zenodo 2026) | yes: `octagon/` | 144, of 18 "healthy" subjects | Topcon DRI OCT Triton | 3x3 and 6x6 mm; 320x320 px, 9.4 and 18.8 um/px | superficial and deep as the instrument exports them (boundaries not given) | filled masks of the foveal avascular zone by two clinicians per healthy image, saved as colour pictures; no vessel labels | CC BY-NC 4.0 | corrected: labels are filled colour pictures; access note completed |
| FOCTAIR (VARPA / UNED; Zenodo 2026) | yes: `foctair/` | 62, of 19 fellow eyes of patients, called "Healthy Eye" | not named (form of Topcon exports) | 3x3 and 6x6 mm; 320x320 px | superficial capillary plexus | none; each case has a fluorescein angiogram (1536x1536) | CC BY-NC 4.0 | corrected: email route applies here too; 19 eyes |
| OCTA-Mosaicking (Zenodo 2025) | yes: `octa_mosaicking/` | 0 (health not stated; one patient shows vascular disease) | Topcon DRI OCT Triton | 6x6 mm, 3 to 5 overlapping fields per eye; 320x320 px, 18.7 um/px | superficial capillary plexus | none | CC BY-NC 4.0 | corrected: images are not all unremarkable |
| AROMA (CHU Dijon; Zenodo 2026) | yes: `aroma/` | 843, of eyes "without macular disease"; not called healthy | Zeiss PLEX Elite 9000 | 3x3 mm (137 scans, 300x300 px, 10 um/px) and 6x6 mm (144 scans, 500x500 px, 12 um/px) | superficial (ILM to IPL), deep with projection removed (IPL to OPL), whole retina; a structural en face image for each | artefact grades per scan; the software's vessel skeleton and binarised image; no manual vessel labels | CC BY 4.0 | corrected: health wording; shared subject codes |
| WOIVES (Zenodo 2026) | yes: `woives/` | 264 by the compiler's choice of emmetropic and myopic eyes; the source lists exclusions and does not say healthy | TowardPi swept source | 24x20 mm, circular field; 1536x1280 px, 15.6 um/px | "superficial retina" (ILM to OPL), "deep retina" (OPL to Bruch's membrane: outer retina with projected vessels), full retina, choriocapillaris | 206 soft labels of the larger vessels, one per superficial image; 18 files carry extra channels | CC BY 4.0 | corrected: health basis; label storage; meaning of the deep slab |
| DRAC 2022, tasks A and C (Zenodo 2023) | yes: `drac2022/` | 0 (329 files graded "no retinopathy"; diabetes status unknown) | VG200D swept source | 12x12 mm for all but 14 files, eight of which are fields of about 6 mm; 1024x1024 px, 11.7 um/px at 12 mm | "inner retinal layer" | retinopathy grade for 611 files; lesion masks on diseased eyes; no vessel labels | CC BY 4.0 | corrected: 1,001 distinct images; mixed scale |
| COIPS public sample (Zenodo 2021) | yes: `coips_quality/` | 0 (health of single eyes not given) | Topcon DRI OCT Triton | 3x3 mm; 320x320 (241 files) and 256x256 (359) | superficial vascular layer | quality class by folder | CC BY 4.0 | confirmed |
| UT-FSOCTA (Zenodo 2022) | yes: `ut_fsocta/` | 0 (99 of 112 subjects without retinal pathology, not identifiable) | Optovue Avanti (AngioVue) | macula 3x3 mm (171 files, 304 px, 9.9 um/px) and 6x6 mm (17 files, 400 px, 15 um/px); disc 4.5 mm (174 files, 400 px, 11.25 um/px) | superficial (ILM to IPL) | automatic vessel maps only; 171 of the 188 macula images have a map of the same scan | no licence; "non-commercial scientific research only" | corrected: pairing |
| Soul (figshare 2024) | yes: `soul/` | 0 (all eyes have branch retinal vein occlusion) | Optovue RTVue XR | 6x6 mm resized to 304x304 px, 19.7 um/px | superficial vascular complex | masks of the larger vessels as JPEG; 146 of 282 images have two or three differing versions | CC BY 4.0 | corrected: label versions; labels are large vessels only |
| OCTA-CVD (Hugging Face 2026) | yes: `octa_cvd/` | 0 (eye status not recorded) | Velite C3000 | a strip of about 12x6 mm per eye stored as two halves of 448x448 px (13.4 um/px): 1,957 macula and 1,957 disc images | Superficial (ILM to IPL), Deep (INL to OPL), third folder "Choriocapillaris" (paper: avascular, OPL to Bruch's membrane) | none for vessels; cardiovascular flags and values for 1,659 of the 1,957 examinations | MIT | corrected: meaning of `_L`, `_R`, `-0`, `-1` |
| SYNTHETIC: Kreitner et al. (GitHub) | yes: `kreitner_synthetic/` | 0 (not real eyes) | none: simulated graphs with contrast from a generator network | simulated 3x3 mm; images 304x304, labels 1216x1216 | one en face image | exact masks and vessel graphs with three coordinates per node | MIT | confirmed |
| Cardiff menstrual-cycle study (G-Node 2025) | yes: `cardiff_menstrual_octa/` | 99, of 23 "healthy volunteers" | Topcon Triton | 3x3 mm; 320x320 px, 9.4 um/px | superficial (ILM to IPL as defined by the instrument) | none | CC BY 4.0 | confirmed |
| Control eyes of the Behcet study (Edmond 2025) | yes: `behcet_control_edmond/` | 159, of 41 "controls" | not named (form of Optovue AngioVue exports) | 6x6 mm; 400x400 px, 15 um/px | superficial (80) and deep (79), projection not removed | outline of the avascular zone and fovea centre as ImageJ files; analysis pictures | CC0 1.0 | corrected: "controls", not "healthy controls" |
| Kafieh sample images (Mendeley Data 2020) | yes: `kafieh_flow_index_samples/` | 0 | not stated | not stated; two macular and three optic-disc images of 304 and 400 px | not stated; none is a plain superficial macular image | none | CC BY-NC 3.0 | corrected: what the five images are |
| MGH raw complex volume (figshare 2026) | yes: `mgh_fc_octa_fovea/` | 1 raw volume of "a healthy adult volunteer" | custom swept-source system | 9.2 x 9.2 degrees at the fovea | none: 300 depth samples x 448 A-lines x 960 B-scans x 2 channels | none | none stated in the record (corrected 3 Dec; MIT is the code's licence) | corrected |
| UC Davis raw spectra (figshare 2017) | yes: `ucdavis_fdml_octa/` | 0 | 1.64 MHz research system | 1.2 mm | none: raw spectra; the paper is about the choriocapillaris and choroid | none | CC BY 4.0 | confirmed in part (paper read as abstract only) |
| OCTA-500 (IEEE DataPort) | no | 0 | Optovue RTVue-XR | 6x6x2 mm (300 subjects) and 3x3x2 mm (200 subjects) volumes | volumes and six projection maps | large vessels, capillaries, arteries, veins, avascular zone, layers | "Creative Commons Attribution" on the page | confirmed |
| ROSE (Zenodo, restricted) | no | 0 | Optovue RTVue XR Avanti; Heidelberg Spectralis | 3x3 mm | superficial, deep, both (ROSE-1); superficial (ROSE-2) | centreline and pixel vessel labels | CC BY 4.0 on the record; "academic research use only" on the group's page | corrected: how to ask; terms |
| RASTA (Dijon) | no | 0 | Zeiss PLEX Elite 9000 | 6x6 mm | superficial, deep, choriocapillaris; cubes | cardiovascular data | paper: CC-BY 4.0 | confirmed |
| AI-READI (FAIRhub) | no | 0 | several | several | volumes and en face images | clinical data | own licence | not checked |
| FAZID (openICPSR) | no | 0 | not read | 6x6 mm, 420x420 px | en face | manual avascular-zone masks | none in the registry record | not checked (host does not serve automated clients) |
| OCTA-25K-IQA-SEG full sets | no | 0 | Topcon DRI OCT Triton | 3x3 and 6x6 mm | superficial and deep | quality classes; avascular-zone masks | restricted record, no licence shown | confirmed in part |
| Other restricted Zenodo records (FAROS, FOCA, 3D annotations, Zaragoza, M3-OCTA, OCTA-SVR-100K and others) | no | 0 | various | various | various | various | mostly CC BY 4.0 on the record, files restricted | confirmed in part (all restricted on 2 December 2026) |
| sFAZ and the OCTAVA healthy cohort | no | 0 | Zeiss Cirrus and three others | 3x3 mm | superficial | avascular-zone masks (sFAZ) | none given | confirmed in part |
| STOC-T raw data (Mendeley Data 2024) | no | 0 | full-field research system | about 0.7 mm | none: raw camera file | none | CC BY 4.0 | confirmed |
| ROSSA (GitHub `nhjydywd/OCTA-FRNet`) - added by this check | no (a clone lies outside `DATA/`) | 0 (health not stated) | not stated | 918 images of 320x320 px; field not stated | not stated | masks of the larger vessels: 300 drawn by hand, 618 made with a fine-tuned segmentation model | MIT (repository) | new |

Sum of the healthy column: 519 files of eyes their source calls healthy, control or free of ocular disease (55 + 144 + 62 + 99 + 159), plus 843 of eyes "without macular disease", plus 264 chosen by the compiler; 1,626 in all, as before, but of three different strengths.

## 6. List of corrections

Each line: what the inventory said, then what is the case.

1. **Number of healthy images.** Said: 1,626 files show eyes that their source calls healthy or free of eye disease. Is: sources say so for 519 files. AROMA's 843 are of patients of clinical studies who "did not have any macular disease or severe ocular media alteration". WOIVES's 264 are the compiler's selection of emmetropic and myopic eyes; the README lists exclusions (proliferative diabetic retinopathy, vessel occlusion, glaucoma and others) and never says healthy.
2. **OCTAGON labels.** Said: two outlines per image. Is: two filled masks per image, saved as colour pictures (278 yellow on purple, 10 white on black; 275 of 960x960 px). All 288 lie on the dark centre of their image.
3. **FOCTAIR access and cohort.** Said: nothing about the group's web page; 62 healthy images. Is: the page asks for an email for FOCTAIR as it does for OCTAGON; the open Zenodo deposit is the group's own, made on 18 November 2026. The 62 images are of 19 fellow eyes of patients (12 seen twice); a later paper lists the disease as retinal vein occlusion, and one fellow eye's angiogram shows many bright dots.
4. **OCTA-CVD structure.** Said: one UUID is one examination with a left and a right image; about half of the files are disc-centred by a guess from the images (1,891 macula, 1,909 disc, 114 unclear); the files do not say. Is: one UUID is one eye; `_L` and `_R` are the left and right half of a strip of about 12x6 mm (their edges continue into each other: correlation 0.53 against 0.03 for other pairs); `-0` and `-1` are the two eyes of a person. The disc is in `_L` for `-0` and in `_R` for `-1` in 1,939 of 1,957 examinations by an independent image measure, so there are 1,957 macula and 1,957 disc images and the name tells which. The paper's "1659 images" are the 1,659 labelled examinations (3,318 files). `derived/scan_type_guess.csv` is wrong for about 5 % of files.
5. **OCTA-CVD identifiers and flags.** Said: file names begin with a visit number. Is: the 14 digits read as a date and time between August and December 2022 and are also the PatientID. "No risk flag" leaves out the sixth flag, abnormal homocysteine, which is set for 89 % of files; only 96 files of 24 people carry no flag at all.
6. **WOIVES label files.** Said: seven labels are stored as LA, RGB or RGBA. Is: 18 (7 LA with a varying alpha channel, 7 RGB, 4 RGBA). Read the first channel.
7. **WOIVES deep slab.** Said: WOIVES adds a superficial and deep pair. Is: by the README's boundaries the "deep retina" is the outer retina, which has no vessels of its own; the image shows the superficial vessels by projection. The field is a circle with black corners.
8. **DRAC composition.** Said: 997 grading images and 174 segmentation images of 12x12 mm at 11.7 um/px. Is: 170 of the 174 segmentation images are byte-identical to grading images, so there are 1,001 distinct images. 14 files (training 001 to 005, 008 to 013, 015, 016; test 1131) have twice the texture scale; eight of them are fields of about 6 mm (005, 008, 009, 012, 013, 015, 016 macular; 011 disc-centred).
9. **UT-FSOCTA pairing.** Said: for each OCTA image there is a network vessel map and a fundus crop. Is: two macula images have no map (35_OD, 36_OD); for 15 left-eye macula images (subjects 9, 13, 16, 19, 23, 24, 25, 28, 29, 37, 38, 57, 58, 60, 61) the OCTA file is 304x304 while map and crop are 400x400 and do not match it (correlation 0.00 against 0.76); fundus crops exist for 165 of 188 macula and 162 of 174 disc images.
10. **Soul labels.** Said: vessel masks, 282 distinct images. Is: also 429 distinct label files: 146 images have two or three versions that differ in 3.7 % of pixels on average after thresholding. The masks cover the larger vessels only (vessel fraction 0.145).
11. **AROMA subjects.** Said: the test folder holds both eyes of some people. Is: 255 subject codes; 9 have both eyes; 3 (<name of a scan removed>, <name of a scan removed>, <name of a scan removed>) are in both the training and the test folder. Folder names are subject codes and the two AROMA sheets print them.
12. **OCTA-Mosaicking.** Said: the images look unremarkable. Is: one patient shows patches without capillaries and an abnormal vessel tuft at one disc. Three files are named `angio6infsup`, `angio6sup` and `angiodisc6sup`.
13. **Edmond controls.** Said: 41 healthy controls. Is: the record says "control group" and the abstract "controls". One superficial image (<name of a scan removed>) has no deep image.
14. **Kafieh samples.** Said: five en face angiograms, slab not stated. Is: by their look and slab icons, two macular images of a deeper slab and three optic-disc images, two with the disc masked.
15. **UC Davis.** Said nothing about the subject of the paper. Is: the paper is about the choriocapillaris and choroid. Wavelength, sampling and scan pattern could not be checked again.
16. **ROSE, how to obtain.** Said: log in to Zenodo; the older form on the group's page is another route. Is: no account is needed (guest requests); the group's page only points to Zenodo and says "academic research use only".
17. **Missing set.** Said: manual vessel labels of real eyes exist on disk only in Giarratano, and no other open labelled set is named. Is: ROSSA (918 images with large-vessel masks, 300 drawn by hand) is released by its authors in a GitHub repository under MIT. Its paper does not say whether the eyes are healthy.
18. **Smaller points.** The FOCTAIR sheet states the instrument as a fact. The AROMA record writes "100 Hz" for 100 kHz. The Kreitner graphs have three coordinates per node (a depth as well). Sizes given in MB in the inventory are mebibytes.

[Left out of this copy: a passage written for the owner of the project.]

## 8. What was not checked

- FAZID's terms: the host does not serve automated clients.
- AI-READI.
- Full text of five papers: the two FOCTAIR papers and the mosaicking paper (publisher pages not readable), the Edmond study (abstract only), the UC Davis paper (abstract only).
- `sources.json` and `searches.json`.
- The image content of the two raw sets (MGH, UC Davis): only file structure and checksums.
- Whether the search for datasets was complete. One missed set turned up by chance (ROSSA); there may be others.

## 9. Files of this check

All under `DATA/_scripts/check/`:

- `census.py`, `pix.py`, `pairing.py`, `octagon_check.py`, `aroma_check.py`, `recount_extra.py`, `scale_probe.py`, `texture_scale.py`, `xlsx_rows.py`: the recounts.
- `zen.py`, `kw.py`: reading saved host records and papers. `montage.py`, `shrink.py`: making the pictures in `view/`.
- `apply_corrections.py`: every change made to `inventory.json`, in one place.
- `web/`: the host records, pages and papers as fetched by this check; `web/octacvd_disc_half.csv` lists, for every OCTA-CVD examination, which half holds the disc; `web/drac_C_texture.csv` the texture scale of every DRAC grading image.
- `view/`: reduced copies of the sheets and the montages made to settle single questions.
- `backup/inventory.before_check.json`: the inventory as it was.

Outside that folder this check wrote two files, `DATA/inventory_checked.md` and `DATA/inventory.json`. One side effect: asking git for the state of the clone in `DATA/kreitner_synthetic/raw/OCTA-seg` made git rewrite its cache file `.git/index`; the commit and all files of the clone are unchanged.
