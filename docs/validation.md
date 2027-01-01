# Validation

How the realism of the simulated retinal vasculature was tested, what the tests found, and how
to repeat them. The model itself is described in [model.md](model.md).

**The result in five sentences.** The default model grows a complete, valid pair of trees on every
seed tried (30 of 30), with the gross plan of a healthy posterior pole: disc and fovea in place,
two temporal arcades, a vessel-free centre, alternating arterioles and venules, trunk calibers as
in real eyes in the mean, the nasal trunks excepted, which are a fifth to a quarter too thin
(section 3.6), and eyes that differ from each other, in the median of what was measured, about 0.9
times as much as real eyes do. Of 49 anatomical quantities, 31 lie within one tolerance of their
target (for most, the standard deviation between real eyes) and 3 lie more than two away, all
three about junctions, in the mean of the eight seeds of the report (32 and 3 with thirty seeds,
the eight among them); of 31 image statistics, 30 have their mean inside the range of the 15 real
eyes with these seeds and all of them with thirty, and one lies just outside with the eight; and a
single simulated eye falls outside that range on more statistics than a real eye does, on 6.2 with
the eight seeds of the report, a wide draw of the caliber trait, and on 4.3 with thirty, against
3.7. In the last of four blind panels the engine of this package was rated 5.7 out of 10 for
realism against 7.7 for expert masks of real eyes, and one of its 24 ratings said "real": the only
such verdict among the 258 ratings of simulated images in the four panels, given by one judge of
three, and not a sign that the eyes pass for real. That panel judged the eyes as they were before
the spread of their calibers was calibrated (section 3.7) and before the vessels round the fovea
swept in from the side of the disc ([model.md](model.md), section 4.2); no panel has judged the
eyes as they are now. Drawings of the macula alone were read twice, by nine readers each (section
4.9): with a template that leans 13 of 36 were called real, for 7 of the engine before, and with
the narrower raphe of the eyes as they are now 10 of 36, for 5 with the wider one. All judges and
readers were AI vision models, not ophthalmologists or trained graders; no human has graded these
images.

**The capillary beds.** On a finished eye the package builds the capillary beds of a square field,
in three dimensions ([model.md](model.md), section 12), in one of two ways. *Grown beds*
(`side_trees` 0) have been measured, row by row, on fields of eight eyes (section 3.9), and
pictures of them were measured against the scans of a public set under one preset of the OCTA
instrument (section 7.8). *Beds with side trees and lines* (`side_trees` 1) have been measured as
networks in a few rows alone, on two eyes ([model.md](model.md), section 12.15). Their numbers were
chosen in two turns, both against pictures of 3 mm at the fovea: first, together with those of one
preset, beside published pictures, five of the superficial and four of the deep slab, from five
articles (sections 1 and 7.9), and then forty-one of them anew, by readers who put versions in the
order of their likeness to scans as a device saves them (section 7.12). In the test that counts
each of twelve eyes that nobody had looked at was scanned once by the preset that is fitted on such
scans, as `octa_dataset` wrote them then, and shown among saved scans to four of the eight readers of a
slab, who did not know which was which. *Most of them still told two kinds of picture apart.* In
the deep slab they called 25 of 48 scans of the model real and 29 of 48 saved ones. That is most
likely the work of two scans with the trace of a blink, and not of the vessels: all 25 calls came
from the five readers who were shown one of these, and the three others had every picture right.
Read again on twelve other eyes without a blink, by sixteen readers, none of 64 deep scans of the
model was called real, and all of 64 saved ones were. With the deep beds and the camera that the
package has since 31 December 2026 it was 12 of 64, and 59 of 64 saved ones. In
the superficial slab they called 47 of 48 of the model real and 13 of 48 saved ones: they take the
one for the other. Asked whether the finest vessels look like a spider's web or like tiny arteries
and veins, other readers marked those of the superficial slab as they marked saved ones, and in
that slab those of beds without side trees far nearer to the web; in the deep slab the marks lie
closer together. The readers were AI vision models: no ophthalmologist and no trained grader has
judged a bed of either kind. Everything above is said of the arterioles and venules of the eye,
which the beds do not change.

**The OCTA instrument is not validated.** The package also holds a model of an OCT angiography
instrument ([model.md](model.md), section 13): the chain of an acquisition, the labels of a shot
and a command that writes scans with their labels as a data set, from networks that it is given or
of eyes that it grows. It can picture a field of the model with its capillary beds, and three tests
picture one field each: of a small field nothing is measured but that there are pictures, of that
field of the eye with side trees nothing of its pictures (the test holds where the labels of
arteries and of veins lie), and of a field at the largest pattern that the command takes nothing
but the memory of the run. Pictures of eyes of the model were held against real ones five times, by
scripts outside the package, and no command and no test repeats any of it: once with one preset as
it stands and nothing fitted, on eight eyes without side trees, against one set of real scans of
one device at one site (section 7.8); once while the numbers of `plex_3mm_matched` and of the side
trees were chosen (section 7.9), which shows likeness to the published pictures of five articles
and nothing about others; once by the rows of 7.8 again, on eight eyes with side trees under both
presets and with nothing fitted (section 7.10), where the dark middle has the size of the real one
in both slabs under `plex_3mm_matched` and its display is harder than that of the scans; once after
another preset, `plex_3mm_export`, had been fitted on the medians of these scans (section 7.11),
which says which rows are near them and which are not; and once more while the vessels were chosen
anew and that preset was fitted again beside 73 of these scans, at the end of which readers still
told the two kinds apart (section 7.12). None of the presets is fitted on a set of scans and held
against another, no human grader has seen a picture of the instrument in a blind test, and no rule
of its labels is calibrated. Section 7 says how such a picture is measured, how the parts are
tested, what a bench of straight vessels gives, what was measured on the steps of the chain and
what the five readings of pictures gave; section 1 names the real pictures and labels on which the
numbers of its presets and of its label rules rest, and their terms.

Contents: [1. The reference data](#1-the-reference-data) · [2. The observation
model](#2-the-observation-model) · [3. The scorecards](#3-the-scorecards) · [4. The blind
panels](#4-the-blind-panels) · [5. The lesson about scorecards](#5-the-lesson-about-scorecards) ·
[6. How to repeat each step](#6-how-to-repeat-each-step) · [7. The OCTA instrument: what is
measured, and what is tested](#7-the-octa-instrument-what-is-measured-and-what-is-tested) · [8.
References](#8-references)

Lengths that anatomy fixes are given in disc-fovea distances (DFD): the distance from the centre
of the optic disc to the fovea of the eye itself, about 4.8 mm. A photograph gives it without
knowing its scale. Calibers are in micrometres (um) through the image scale of section 1.

## 1. The reference data

**The dataset.** The HRF (High-Resolution Fundus) image database holds 45 fundus photographs of
3504 x 2336 pixels, 15 of healthy eyes, 15 with diabetic retinopathy and 15 with glaucoma, each
with a binary vessel mask drawn by experts and a mask of the camera's field of view (Budai et
al. 2013). Every vessel pixel of the same masks was later labelled artery, vein or neither by
Hemelings et al. (2019): red, blue and green, a partition of the mask pixel for pixel. This
package uses the 15 healthy eyes, named `01_h` to `15_h`; eight have the optic disc on the right
of the picture and seven on the left.

**What a mask is.** A mask is a drawing that a person made on a photograph, not a measurement of
vessels. What follows from that is the subject of section 2; three facts matter already here.

- The masks come from two kinds of hand. Masks 01 to 10 are drawn in smooth strokes, masks 11 to
  15 are painted by hand with ragged edges.
- The thinnest strokes are 3 pixels (16 um) wide, and an expert stops following a twig where
  its true caliber falls to 3.7 to 5.2 pixels (19 to 27 um), each expert at a caliber of their
  own. Capillaries and the last generations of arterioles and venules are not in the reference
  at all.
- Statistics and figures use the masks reduced by 4 to 876 x 584 pixels with a majority vote
  (the "working" image, 20.8 um per pixel). The dashes of thin vessels seen at that resolution
  are made by the reduction: at the resolution of the photograph a label is a few pieces (2 to
  14 of 19 pixels or more per eye, 120 in the 15 masks, besides specks of fewer pixels, of
  which a hand-painted mask has up to 26), and the largest piece holds 92 % of the label in
  the mean.

**Scale.** One pixel of a photograph is taken as 5.2 um on the retina, uncertain by 5 %
(`observation.UM_PER_NATIVE_PX`). Three derivations agree on 5.1 to 5.3 um: a 60 degree field
across the 3260 pixel circle of the field of view (5.3 um at 0.288 mm per degree); the
disc-fovea distance of the 15 eyes, 912 pixels, against 4.76 mm in the population (Jonas RA et
al. 2015; 5.2 um); and the disc diameters, 344 x 375 pixels, against published disc sizes
(1.76 x 1.92 mm in Jonas JB et al. 1988; 5.1 um). The frame is then 18.2 x 12.1 mm and the field
circle 17.0 mm across. An independent check of the derivation puts the central value at
5.1 ± 0.3 um; 5.2 um lies inside both intervals.

The dataset's own documents do not state the field angle of these photographs. Sixty degrees
rests on the camera (a Canon CF-60UVi according to the dataset's 2011 poster; the model is
listed with 60, 40 and 30 degree settings and none of 45, which was not checked against the
manufacturer's specification) and on anatomy: at 45 degrees the mean disc-fovea distance of the
15 eyes would be 3.6 to 3.8 mm, at or below the smallest value among the 2836 people of Jonas RA
et al. (3.76 mm). The sentence about a 45 degree camera on the dataset's page describes another
sub-dataset. The validation code of the earlier model assumed a 45 degree field, 17.6 um per
working pixel where this package has 20.8
([comprehensive_review.md](comprehensive_review.md), findings measurement-4 and 5).

**What is packaged.** The data is not redistributed. The vessel masks and the artery/vein
labels of the 15 eyes are downloaded on first use (about 30 MB) and cached under
`~/.cache/vivarium_eye_vessels` (or `$VEV_DATA_DIR`); the package never reads the photographs
themselves. Packaged are three files of measurements made once on the data
(`src/vivarium_eye_vessels/vnv/data/`):

- `hrf_frames.json`: for each photograph the fovea and the optic disc (centre and diameters,
  placed by hand and checked against the disc centres published with the dataset), the circle
  of the field of view, and descriptors of the hand of its labellers;
- `hrf_anatomy_reference.json`: 48 anatomical quantities of each eye, measured on its labels;
- `hrf_structure_reference.json`: 31 image statistics of each eye and its map of wide vessels.

A model can therefore be drawn and evaluated without downloading anything. The data is needed
to show real masks beside simulated eyes, to make a blind panel, and to derive the two files of
measurements again (section 6.4), which gives the packaged values exactly.

**The field of view.** The camera's field is the same in all 15 photographs: a circle cut by
the frame above and below, with a small orientation tab beyond the circle at the upper right.
The package takes it in that analytic form (`observation.native_fov`), for real masks and for
drawings alike, and the packaged measurements of the real eyes were made in it. It differs from
the masks of the field that come with the dataset in 2,063 to 2,775 of the 6.9 million pixels
of a field (0.03 to 0.04 %), along the rim. Until this was settled, a field was the dataset's
mask where it was cached and the analytic form elsewhere, so that the same command gave
numbers that differed in the last digits from one machine to another. The dataset's masks are
used only where a field is asked for as `"real"`, and they have to be in the cache then:
`reference_data.fetch_hrf_fov_masks()` downloads them (1.6 MB).

**Limits of the reference.** Fifteen eyes, and probably fewer people: the times recorded in the
photographs pair right and left eyes minutes apart, which suggests eight persons (an inference;
the dataset does not say). One camera and one group of labellers. Healthy adults only. "The
range of the 15 real eyes" is therefore a small-sample range: a real eye held out of the
reference falls outside the range of the other 14 on 3.7 of the 31 image statistics on average
(0 to 10).

**Data whose terms restrict it: ROSE.** The ROSE dataset (Ma et al. 2021) and ROSE-O (Hao et
al. 2022) hold en face OCT angiograms of the macula with expert labels of vessels, of the
avascular zone and of junctions. They are not public in the way the HRF
data is. Their authors release them on request: the files of the record at Zenodo
(doi:10.5281/zenodo.12775880) are restricted, the record names the licence CC BY 4.0, and the
pages of the dataset say "This dataset is released for academic research use only." Where
these differ, this project follows the stricter statement. The use that access was asked for
is a calibration target for simulated vascular data that train machine-learning methods, and
ROSE is used for that and for nothing else: measurement, calibration, and tests of methods
that were trained on simulated images. Four rules follow, and they have no exception.

- No ROSE image or label goes into this repository, into the package, into a dataset made with
  the package, or into anything public, as a file or as part of a figure.
- Numbers measured on ROSE (statistics, calibrated parameters, the scores of a test) may be
  published, with a citation of the dataset.
- Network weights trained or fine-tuned on ROSE are not distributed.
- Commercial use, by anyone, needs the permission of the dataset's authors.

The package does not download ROSE. Whoever wants to repeat a step that uses it asks the
authors for the data and puts it into the cache directory. Two numbers measured on ROSE-O are
in the package, each with its citation: the crossings of an artery and a vein that are marked
on the images, and the length of the vessels that are labelled on them (section 3.9).

**Hand tracings of capillaries.** One row of the capillary beds (B4, section 3.9) is read
beside numbers that were measured on hand tracings of the capillaries of OCT angiograms: the
set of Giarratano et al. 2020, 55 regions of interest from 3 x 3 mm angiograms of the
superficial layer of 11 participants, in each of which one rater marked the vessels by hand,
pixel by pixel (the article calls them manual segmentations), 30 regions for training and 25
for testing. The terms: the article (doi:10.1167/tvst.9.13.5) is published under CC BY 4.0,
and the record of the data (Edinburgh DataShare, doi:10.7488/ds/2729) carries the Creative
Commons Attribution 4.0 International Public License among its files, beside the depositor
agreement of the repository; its two licence files were read on 5 December 2026. For the
capillary beds the package holds numbers measured on regions 1 to 30, with the citation
(`capillary_anatomy.TARGETS`, B4, which a test requires), and no image and no tracing; it
does not download the set. Regions 31 to 55 shape no number of the capillary beds, like the
test folders of ROSE-1 and all of OCTA-500 ([model.md](model.md), 12.13). The label rules of
the OCTA instrument rest on tracings of this set as well, and one of their start values on
all 55 regions: the paragraphs that follow say which.

**Real OCTA pictures and labels behind the instrument.** The presets of the OCTA instrument
([model.md](model.md), section 13.3), its randomiser and the rules of its labels hold numbers that
were fitted on, or read from, the exports of real devices and the labels of public sets. The entry
of each number in its evidence (`presets.EVIDENCE`, `presets.RANDOMISER_EVIDENCE`,
`randomise.EVIDENCE`, `labels.POLICY_EVIDENCE`) names the set, the part of it and the statistic.
Only numbers are in the package. No picture or label of these sets is in the repository, as a file,
as an array in a source or as part of a figure; the package downloads none of them, and no test of
the instrument needs one. Three tests are safety nets for that, and are not the rule: no file of
the repository is a byte copy of a file of the cache directory; every file of the repository that
is no Python source and no document (`.md`, `.rst`) is named in a list with what it holds and where
it is from, whatever its kind, because a histogram as JSON, profiles as a table or a patch as text
would carry numbers of a picture as well as a picture file does (27 files today: the four figures,
the three files of HRF measurements, the model specification, the text of the notice of three
presets, and the sums and the pinned parameters of the reference of the capillary beds among them);
and no source of the instrument holds an array of more than 64 numbers or a text of more than 512
characters without a blank, which is how a picture, a profile or encoded data would be written out
(`tests/test_vnv_octa_measures.py`).

| Set | What the evidence names of it | Terms |
|---|---|---|
| ROSE-1 (Ma et al. 2021; doi:10.5281/zenodo.12775880) | AngioVue, 3 mm, 304 x 304 pixels: 39 scans, 30 in its training folder and 9 in its test folder, with the thick and the thin labels of their superficial pictures and the labels of their deep pictures | on request, for academic research use only (above) |
| OCTAGON (Díaz et al. 2019; doi:10.5281/zenodo.24341401) | Triton, 3 mm and 6 mm: superficial and deep pictures | CC BY-NC 4.0 |
| AROMA (doi:10.5281/zenodo.18258095) | PLEX Elite: 137 scans of 3 mm and 144 of 6 mm with the grades of its graders, 109 and 95 of them graded Good: the counts by the folders of the set as it is downloaded (281 folders, 137 of them with files of 3 mm). Table 4 of the data paper of the set ([model.md](model.md), section 14) has 141 scans of 3 mm and 140 of 6 mm in its two parts together (132 and 9, 113 and 27), 113 and 91 of them graded Good. Beside the evidence: 79 of the scans of 3 mm graded Good are the real scans of the measurement of section 7.8, and the look of the preset `plex_3mm_export` was fitted first on their medians (section 7.11) and then on 73 of these scans themselves, beside which forty-one numbers of the side trees and of the capillary beds were chosen as well (section 7.12) | CC BY 4.0 |
| Published pictures of a PLEX Elite 9000 at 3 x 3 mm, a superficial and a deep one in each of five articles: Sacconi et al. 2020 (Scientific Reports, doi:10.1038/s41598-019-57034-1), Singer et al. 2020 (PLOS ONE 15(9): e0233871, doi:10.1371/journal.pone.0233871), Terheyden et al. 2020 (PLOS ONE 15(3): e0230260, doi:10.1371/journal.pone.0230260), Kawai et al. 2021 (TVST 10(13):16, doi:10.1167/tvst.10.13.16), Zheng et al. 2026 (IOVS 67(10):16, doi:10.1167/iovs.67.10.16) | numbers of the pictures, against which the numbers of `plex_3mm_matched` and of the side trees and lines of the capillary beds were set together, outside the package (section 7.9; [model.md](model.md), sections 12.15 and 13.3): of the superficial ones the greys and their correlation, the grain of the dark centre, the brightness along single capillaries and the lines beside the dark centre; of four of the deep ones the greys, the grain of the dark centre, the lines and the small trees and the patches of 0.06 to 0.24 mm, and what they show where the superficial one of the same scan is bright, by which the numbers of the two deeper beds and those of the deep slab of that preset were set. How the fine structure of the deep picture goes with that of the superficial one just outside the rim of the dark centre was counted on the four pairs, on which the place rests at which the two slabs of that preset meet; and how far the rows of four of the superficial ones lie aside of each other, with those of the fifth beside them (section 7.1, `line_wander`), on which its drift of the eye rests. The gain and the speckle of each of the four pairs, and how much of its motion each of the five superficial ones has, are what the spreads between its drawn scans rest on ([model.md](model.md), section 13.6) | each article is published under CC BY 4.0 |
| The control eyes of a study on Edmond (doi:10.17617/3.06MNJD) | 80 superficial and 79 deep pictures of 400 x 400 pixels, the deep ones exported without removal of projections. The pictures do not name their device: by their form they are taken for exports of AngioVue HD at 6 mm | CC0 1.0 |
| UT-FSOCTA (doi:10.5281/zenodo.6476639) | a part of the evidence of the noise numbers of `angiovue_3mm` | non-commercial scientific research, by its user agreement |
| The traced regions of Giarratano et al. (2020; doi:10.1167/tvst.9.13.5) | AngioVue, 3 mm: 55 regions of 91 x 91 pixels of superficial pictures with hand tracings of their vessels, which `policy_all` is to imitate | the article (doi:10.1167/tvst.9.13.5) is published under CC BY 4.0, and the record of the data (Edinburgh DataShare, doi:10.7488/ds/2729) carries the Creative Commons Attribution 4.0 International Public License among its files, beside the depositor agreement of the repository; its two licence files were read on 5 December 2026 |
| OCTA-500 (Li et al. 2024; doi:10.1016/j.media.2024.103092) | 3 mm, projections of the inner retina with labels of the large vessels, which `policy_large` is to imitate: the eyes 10301 to 10440 | the page of the set at its host, IEEE DataPort, names the licence Creative Commons Attribution, with a link to version 4.0 of it, and obliges whoever uses the set to cite one of its papers (read on 5 December 2026) |
| Flow and structure cubes of a PLEX Elite 9000 (Kaggle, `cnzakimuena/retinal-oct-and-octa-data-4`) | 3 mm, two people, both eyes, ten scans: the test in depth of section 7.15. No number of a preset, a label or `depth_scan.py` is from it | CC BY 4.0, by the page of the set (read on 1 January 2027) |
| A raw OCT volume of one research system (Jie et al., figshare 2026; doi:10.6084/m9.figshare.30334420.v1) | the law of one look, read as no exported picture shows it. The forms of a preset are named after it, and no number of a preset is a number of that volume | The registry entry of its record names the MIT License (DataCite, read on 5 December 2026) |

Four things follow for whoever fits a preset, calibrates a label or repeats a number.

- **Which part of a set a number may rest on.** The test folder of ROSE-1 is kept for testing
  methods that were trained on simulated pictures, and no number is to be fitted on it. The
  numbers of `angiovue_3mm` that rest on ROSE-1 were measured on all 39 scans: 23 of the 80
  entries of that preset, what three other presets carry of them (four entries of
  `angiovue_6mm_hd` and one of each Triton preset), and the spread of the speckle in the
  randomiser. Each of these entries says that the number stands as a start value until it is
  measured again on the 30 scans of the training folder, and `presets.rests_on_all_scans(name)`
  gives their places. Until then these numbers are shaped, however faintly, by the nine scans of
  the test folder: a method that has been trained on renderings of such a preset has not left
  that folder unseen, no result on it should be reported from such a method as if it had, and
  the README of every data set that is rendered with such a preset says so, with the numbers. An
  entry that sets a rendering beside ROSE-1 names the part that it used, which is the training
  folder (`speckle_cv`, the rates of motion).
- **The label sets.** The same rule holds for the label sets on which such methods are to be
  tested. Of the regions of Giarratano et al. the regions 31 to 55 are kept for testing. No
  number of a preset rests on OCTA-500, and none is to. The rules of the labels are to rest on
  the training parts proper: the pictures 01 to 25 of the training folder of ROSE-1, the regions
  1 to 21, and the eyes 10301 to 10440 of OCTA-500, which are what the evidence of the five
  policies names for the statistics that a fit is to aim at; no other eye of OCTA-500 is to
  shape a number. Three numbers do not keep to that yet, and their entries say so:
  `level` of `policy_thin` and `level` and `ring_um` of `policy_deep` were chosen against
  statistics over all 39 pictures of ROSE-1. They stand as start values until they are measured
  again on the training parts, and until then a method that was taught such a label has not left
  those test parts unseen, which the README of a data set says as well. The measures have the size
  of the regions, 91 pixels a side, so that a picture can be cut the same way
  (`octa_measures.REGION_PX`).
- **The icon of the slab.** The export of an AngioVue stamps an icon into the lower left corner
  of a picture. Its place was read on the pictures: rows 273 to 296 and columns 7 to 21 of 304
  in the 30 scans of the training folder of ROSE-1, and rows 358 to 389 and columns 10 to 29 of
  400 in the 159 pictures of the Edmond controls. `octa_measures.valid_mask` leaves that place
  and a few pixels round it out of every picture of the two AngioVue presets, real or rendered
  (`SLAB_ICONS`). It is given the name of a preset and refuses a name that it does not know: the
  device of a preset or a misspelt name would otherwise pass for a device without an icon, and
  the icon would stay in what is measured. For a picture of a device that is none of the presets
  it is given None.
- **Three presets carry a notice of their own.** The terms of OCTAGON and of UT-FSOCTA are for
  non-commercial use (the table above). How numbers that rest on these two sets are held in the
  package was decided by the owner of the repository on 4 December 2026: the three presets whose
  evidence names one of the two, `angiovue_3mm`, `triton_3mm` and `triton_6mm`, carry a notice
  of their own. The notice stands at the head of the module that holds these presets,
  `octa/presets_noncommercial.py`, and in the text file `presets_noncommercial_notice.txt`
  beside it, which is shipped with the package; `presets.NOTICE` has its words,
  `presets.NONCOMMERCIAL` names the three presets and `presets.terms(name)` gives the notice of
  a preset. This document does not repeat the words. With the presets the module holds what else
  rests on those pictures: two lines of what a preset must not be taken to claim, and the shape
  of the motion number with which the scans of these three presets are drawn. The other
  presets name neither set, and their scans draw no number that was fitted on one: the shape of
  the motion number of the randomiser is assumed ([model.md](model.md), section 13.6). A data
  set in which one of the three rendered a scan holds the notice, in its README and in
  `dataset.json`. Tests hold the rule (`tests/test_octa_presets_noncommercial.py`): a preset
  carries the notice exactly if its evidence names one of the two sets; outside the module and
  its text file no source of the package names one of them, but for two lines of a list that
  hold no number; no file of the repository says the words of the notice a second time; and the
  move changed no number of any preset. The numbers themselves follow the same rule: those of
  the three presets whose evidence names one of the two sets are read from the module, and no
  line of a source or of a test and no sentence of a document outside the module, its text file
  and the two files of the tests of the notice holds one of them together with the name of its
  field, or, where its digits tell it from every other number of the instrument, with the name
  of its preset. So the tests take such a number from the table beside the tests of the notice
  or read the preset, and the documents show the scan patterns of all presets and the other
  numbers of the presets without a notice. What is beyond that reading is held by review,
  and the test lists it: among it a bare number that stands far from both names, a number that
  follows from one, and a number that the digits do not tell apart where its field is said in
  other words than those of its name. The numbers of ROSE are covered by the rules above.

## 2. The observation model

`src/vivarium_eye_vessels/vnv/observation.py` models how a camera and an expert labeller turn
vessels into a vessel mask, so that a simulated network can be compared with real masks as one
drawing with another.

### 2.1 Why a network cannot be compared with a mask directly

A simulated network is a set of centrelines with true lumen calibers, every twig continuous
down to 7 to 10 um. A mask is what an expert drew. Compared directly, the two differ in ways that
have nothing to do with the vessels:

- Experts draw thin vessels narrower than they are, with a few brush sizes, and stop where a
  vessel is no longer detectable on the photograph. A network drawn at its true calibers has
  two and a half times the vessel length of a mask (in the field of a photograph a simulated eye
  holds about 1,100 mm of vessels, of which an expert would label 450 mm) and none of its broken
  thin vessels.
- Where the eye sits in the frame, which eye it is and the outline of the field of view differ
  from photograph to photograph; a simulation drawn with the fovea at the centre of one fixed
  frame is recognisable by that alone.
- Statistics of fragmentation, free ends and thin-vessel share respond to the drawing more than
  to the network: 0.3 pixels of stroke width changed the number of connected pieces per image
  by 70 % in a first attempt at this model.

None of this is hypothetical. The earlier model's objective counted the dots and dashes that its
own rasteriser made of vessels parked at a caliber floor (comprehensive review, findings
flow_plexus-04 and realism-11). And in the first blind panel, where simulated networks were
still drawn at their true widths in one fixed frame, the forensic judge could tell every
simulated tile by its constant-width strokes, by the one field mask that all of them shared and
by the fovea at the exact centre of the frame, whatever its vessel pattern (section 4.5).

### 2.2 What it does

`observation.render(nodes, frame, seed)` takes a node table in mm and the name of one of the 15
photographs, and returns the mask that the expert of that photograph would have drawn:

1. **Frame.** The network is placed in the frame of the photograph: its fovea where that
   image's fovea is (never at the centre of the frame), mirrored when that eye's disc is on the
   left, under the camera's field of view (section 1).
2. **Labeller.** The network is drawn at the resolution of the photograph the way the expert of
   that photograph drew: which stretches of a vessel are seen, how wide the stroke is, where it
   lies and how ragged its edge is (2.3).
3. **Artery/vein labeller.** Every stretch that is drawn gets the colour that the experts of the
   artery/vein labels would have given it: artery, vein or unassigned (2.4).
4. **Reduction.** The drawing is reduced exactly as the real masks are: a working pixel is
   vessel when more than half of its 4 x 4 block is.

The model never adds or bends a vessel; the stroke of a wide vessel wanders about the vessel by
a pixel or so, as real strokes do. Whether and how wide a stretch is drawn depends on its
caliber, on local random noise and on two places that the camera and the experts knew: the
nerve head, where vessels are lost in the cup, and the rim of the field, before which they are
let go. Nothing else in the vessel mask knows where in the eye a vessel lies. The same node
table, frame and seed always give the same picture.

What a network must provide in return: true lumen calibers; twigs continued to 17 um or
thinner, below the threshold of the keenest labeller (19 um); and its roots where the central
artery and vein emerge on the disc, because the rule of the cup acts around the roots. The
radius of the cup is read from the node table if it carries one
(`attrs["anat"]["cup_radius"]`, which the growth engine provides) and is drawn per eye
otherwise. A network must not break, hide or dot its own vessels to look like a mask.

### 2.3 The labeller: each rule and the measurement behind it

Every parameter was measured on the 15 expert masks and photographs at the resolution of the
photographs, and is kept in pixels (`observation.PARAMS`, where each has its evidence in a
comment); values in um are at 5.2 um per pixel.

**The stroke.**

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| A vessel is drawn at its true width only above a caliber; below it the stroke is caliber^2 / that caliber wide, so a vessel of 4.3 px gets a 3 px stroke | `d_true_px` 6.23 px (32 um) | On the photographs the absorbance integrated across a vessel grows as the square of its diameter (fitted exponent 1.5 to 2.1, median 2.0). Calibrated on labels 8.5 to 14.5 px wide, it gives the true caliber under strokes of each width: strokes of 3.0 to 8.1 px hold vessels of 4.4 to 8.0 px (medians of the 15 eyes), which the law follows within 0.2 px |
| Thin twigs are drawn with one usual brush, kept to the twig's end | `w_usual_px` 4.2 px (22 um); six labellers have a wider one of their own, 4.6 to 5.7 px | The free ends of labelled twigs are 4.24 px wide (median of 15 eyes) over their last 15 px and the same further back, although the caliber there has faded to 4.6 px; 12.8 % of all label length is 4.0 to 4.5 px wide |
| Twigs that are thin throughout get the finest brush; the caliber under which they do moves with the labeller's threshold | `w_min_px` 3.0 px (16 um), and 4.0 px in the frame of 05_h, whose labeller had no finer brush; `brush_lag_px` 75 px | In masks 01 to 10, 0.7 % of the label length is under 3 px wide, 3.9 % under 3.5 px and 7.3 % under 4.0 px; 14 % of the free ends are under 3.5 px. On the photographs a stroke of 3 px holds a vessel of 1.00 times the caliber at which the twigs of the same mask end (sd 0.04 over masks 01 to 10). In mask 05 the lower quartile of the widths of thin strokes is 4.0 px (3.5 to 3.75 px in the other smooth masks) |
| An expert stops following a vessel below a caliber, and every expert at a caliber of their own | `d50_px` of the photograph: 3.74 to 5.15 px (19.4 to 26.8 um). Pooled over masks 01 to 10 it is 4.34 px (22.6 um, the value in `PARAMS`), over the hand-painted masks 9 % more | The true caliber over the last 30 px of the free ends of the labelled twigs of each mask (49 to 229 ends per mask), from the absorbance integrated across the vessel. Beyond a real end the integrated absorbance is 11 % of the value inside: labels end where the vessel stops being detectable. The masks themselves show that the difference is the labeller's: over the 15, the logarithm of the threshold correlates with that of the length of thin label at -0.79 and with the number of free ends at -0.74 |
| The threshold drifts from place to place, so stretches are seen or missed in runs | `vis_sigma` 0.07; `vis_corr_px` 94 px (0.49 mm) | The 105 detached pieces of the 15 labels are 126 px long in the median. The spread is not resolved by the data; 0.07 is a judgement within what the data allow |
| A vessel that was lost is picked up again only where it is clearly above threshold and near | `pickup_ratio` 1.15; `gap_max_px` 94 px | The gap between a detached piece and the rest of a label is 15 px in the median and 83 px at the 95th percentile. `pickup_ratio` is the least well founded number of the model |
| A piece shorter than a least length is not drawn; a side twig counts from the edge of its parent's stroke | `min_dash_px` 28 px (0.15 mm); `dash_from_edge` | Of the 105 detached pieces two are 16 and 17 px long and the next 28 px |
| The edge of a stroke is ragged, more so in hand-painted masks | `edge_jitter_px` per photograph: 0 to 0.19 px (masks 01 to 10), 0.50 to 0.79 px (11 to 15), over 4 px; in 11 to 15 a second, slower wobble of 1.2 times that over 6 px | The wobble of the thinnest strokes of each mask about their running mean; the second difference of stroke width at a lag of 20 px reads 2.1 to 3.9 px on the hand-painted masks against 1.4 to 1.8 px on smooth ones |
| The stroke of a wide vessel wanders sideways about the vessel, in the masks drawn in smooth strokes | `WANDER_PX` 0.8 px, persisting over `wander_corr_px` 18 px; in full for strokes of 10 px or more, none under 6 px, none in the frames of masks 11 to 15 | The centre of labels 10 to 22 px wide against the centre of the vessel on the photograph. The offset changes along a vessel like a random walk that saturates: its mean squared change at 3 to 65 px apart is 0.17 to 1.26 px^2 on four smooth masks, a standard deviation of 0.74 to 0.87 px. On two hand-painted masks it is 0.44 px, less than their ragged edges already move a drawn stroke |

**Fifteen labellers.** The masks were not drawn alike, and a network is drawn as the labeller of
its frame drew: with that labeller's visibility threshold, usual and finest brush and
raggedness. One network therefore looks different from frame to frame, as real eyes do from mask
to mask. Over the 15 frames the vessel share of the field of one simulated eye has a standard
deviation of 0.4 to 0.5 % (the default eye covers 9.3 to 10.8 %), and drawings of the model fall
into 37 to 491 pieces per megapixel of field (eight eyes in all 15 frames, named in 2.5; both are
of eyes from before the template round the fovea leaned, [model.md](model.md), section 4.2); the 15
real masks cover 8.9 to 12.2 % (standard deviation 1.0 %) and fall into 32 to 562 pieces. The
labellers thus account for about 0.4 of the spread of vessel area between the real masks; the
rest is the eyes'. A statistic of a model has to be taken over several frames.
`observation.pooled_labeller_params(frame)` returns the parameters with which a frame is drawn
by the labeller pooled over the masks of its kind, without the two rules below: that is how the
model drew before it had a labeller for every photograph, and with these parameters the vessel
area of a network has a standard deviation of 0.13 to 0.17 % over the frames.

**Two places.** Two rules of the vessel mask read where a vessel lies.

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| *The nerve head.* The central vessels come up through the cup of the optic disc, and what descends to them over its wall is hidden from the camera. A share of the vessel courses, which differs from eye to eye, is not drawn closer to the place where the central vessels emerge than a distance of its own. Trunks then end bluntly on the disc and the trees may fall apart there, as they do in real masks. The place is taken to be the roots of the two trees | share of courses lost: drawn per eye from a beta distribution of mean 0.40 and standard deviation 0.23 (`CUP_LOST_BETA`); distance: `cup_depth` 0.55 cup radii in the median, with a spread `cup_sigma` of 0.55 in its logarithm; cup radius from the node table, else 0.55 ± 0.055 disc radii | Of the trunks at least 7 px wide that a mask shows on a circle of 0.6 disc radii about the vessel origin published with the dataset, 0.385 end bluntly inside the circle: 0.40 in the mean of the eyes, none in two eyes, with a standard deviation between eyes of 0.29, of which 0.19 is the scatter of seven trunks. The 42 blunt ends lie 0.30 disc radii from the origin in the median (quartiles 0.17 and 0.40). On the photographs the pale pit of the disc has an equivalent radius of 0.55 disc radii (sd 0.055; 0.46 to 0.67) and its centre lies 0.27 disc radii temporal of the disc centre; 0.10 of the pit is label, against 0.35 of the rest of the disc |
| *The rim of the field.* Towards the round stop of the camera a photograph is dark, and most vessels are let go a little before it. A vessel that is not let go is drawn as far as the field reaches, which at the upper right is the orientation tab beyond the stop: 7 of the 15 masks hold vessels there. Where the frame cuts the field straight, the rule does not act | vessels thinner than 31 um: `rim_stop_thin` 0.75 of the courses, at a margin before the rim of 55 px (0.29 mm) in the mean; wider ones: `rim_stop_wide` 0.70, at 18 px (0.09 mm) | The length of label centreline per area in bands 0 to 10, 10 to 20, 20 to 40, 40 to 80 and 80 to 160 px inside the round boundary, relative to 80 to 320 px inside: 0.43, 0.58, 0.70, 0.76 and 0.97 for labels under 6 px wide and 0.32, 0.76, 0.81, 0.89 and 0.98 for wider ones. The values were set by reading drawings back. The caliber at which twigs end does not rise towards the rim (0.94 to 1.04 of the photograph's median in seven bands of field radius; 2,314 free ends): the visibility threshold itself is the same over the field |

With a visibility threshold of zero (`d50_px`) every vessel is drawn, at the nerve head and at
the rim too, and no stroke wanders: these are the parameters with which a tracing of a real
label is drawn again (2.5).

### 2.4 The artery/vein labeller

The artery/vein labels are painted in three colours. Green, "unassigned", is 1.1 to 5.6 % of the
vessel pixels in labels 01 to 04 and 5.2 to 11.1 % in labels 05 to 15, at the resolution of the
photographs (the reduction to the working image moves these shares by about a tenth of a percent
of the vessel pixels at most). It is not where an artery lies on a vein: it is the trunk on the
optic disc (1.0 to 4.8 %), generous patches where an artery and a vein cross (0.9 to 3.1 %, in
labels 05 to 15 only), stretches where the two lie on each other and thin twigs that leave such
a patch, and whole twigs. A simulated tile that showed green only at exact overlaps (1.1 to
1.6 % of its vessel pixels) was recognised by that alone in panel 2. The labeller follows four
rules:

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| A trunk is unassigned on the disc, out to a hand-over distance that differs from vessel to vessel and from labeller to labeller | `handover` per photograph, 0.46 to 1.14 disc radii (mean 0.87); `handover_sigma` 0.30 | 200 hand-overs of vessels at least 7 px wide in the 15 labels |
| Where an artery and a vein lie on each other, the patch is unassigned, in the frames of the labels that paint it so: the overlap of the two strokes and a stretch beyond it along both vessels, longer along the thinner one and cut straight across each. In the other frames, and wherever only the edges of two strokes overlap, one vessel is painted over the other | `crossings_green` per photograph (labels 05 to 15); the patch reaches `cross_arm_thin` 0.56 and `cross_arm_wide` 0.26 widths of each vessel's own stroke beyond the overlap, and in a share `cross_swap` of 0.08 the wider vessel carries the longer arm; `cross_arm` 0.43 decides which twigs leave a patch; `artery_on_top` 0.47 | Labels 05 to 15 hold 26 to 59 green crossing patches each, labels 01 to 04 one between them. 435 patches are 1.73 times as long as wide in the median (3.06, 1.99 and 1.49 where the vessels cross at under 40, at 40 to 65 and at more than 65 degrees), with the long axis 19 degrees from the thinner vessel, and along the wider vessel 0.89 times as long at its edges as on its axis. The area of 331 patches is 2.8 times the product of the two widths. In labels 01 to 04 red is painted across blue 54 times and blue across red 62 times |
| A thin vessel cannot be typed by its own look and takes the label of the place where it leaves its parent | `d_typed_px` 5.66 px (29 um); `stay_unassigned` 1.0 | 1.5 to 2 disc radii from the disc centre, 21.6 % of the centreline under 4.5 px of label width is green and connected to the green of the disc, against 6.2 % at 4.5 to 6.5 px and 4.4 % above |
| A share of the detached pieces and of the thin side twigs of assigned vessels is left unassigned | `detached_unassigned` 0.37; `undetermined_twig` 0.04 | 29 of 79 detached pieces are entirely green; 1.34 % of the length of thin vessels away from disc and crossings is in green twigs |

This labeller reads a place as well: it has to know where the optic disc is, as the experts
did. It takes the centre and the radius of the disc from the node table and, without them, the
mean position of the roots and the mean radius of the 15 real discs. There are two kinds of
artery and vein images as a result. `render(...)["artery"]` and `["vein"]` hold every drawn
vessel by its true kind and are what the scorecards read; `["label_artery"]` and
`["label_vein"]` are what an expert would have painted and are what a picture set beside a real
label must be made from (`observation.label_display`).

### 2.5 Tests of the observation model

**Closed loop on real masks, without any generator.** A real mask at the resolution of the
photograph was vectorised into centrelines with local widths, drawn again by the model in its
own frame and reduced. The redrawn mask agrees with the real one at working resolution with a
Dice coefficient of 0.993, 0.992, 0.983 and 0.975 for masks 07, 10, 12 and 14, and keeps the
statistics that respond to the drawing:

| Mask | Share of centreline one pixel wide: real / redrawn / redrawn with smoothed widths and the model's edge raggedness | Connected pieces per megapixel | Vessel pixels in small pieces |
|---|---|---|---|
| 07_h (smooth) | 0.505 / 0.501 / 0.505 | 248 / 241 / 255 | 0.024 / 0.023 / 0.023 |
| 10_h (smooth) | 0.614 / 0.607 / 0.614 | 516 / 502 / 616 | 0.044 / 0.042 / 0.045 |
| 12_h (hand-painted) | 0.484 / 0.464 / 0.480 | 234 / 218 / 262 | 0.014 / 0.013 / 0.015 |
| 14_h (hand-painted) | 0.505 / 0.473 / 0.511 | 190 / 125 / 236 | 0.016 / 0.009 / 0.020 |

The third value of each cell smooths the stroke widths over 5.5 px before the model's raggedness
is added, which leaves the slow wobble of a hand-painted stroke in place. With the widths
smoothed over 17 px, which removes it, and both wobbles of the model added back, mask 12 redraws
with 266 pieces per megapixel (real 234) and mask 14 with 241 (real 190); with the faster wobble
alone they redraw with 187 and 130. The slower wobble of the hand-painted masks is in the model
for that reason. The closed loop draws with a visibility threshold of zero, so the rules of the
nerve head, of the rim and of the wander do not act in it; it was repeated after they were
added and gave the same pictures.

**The model's own twig ends.** On a test tree with twigs continued far below the threshold, the
ends that the model draws with the pooled threshold of 4.34 px have a true caliber of 4.60 px
(real labels 4.60 px) and a drawn width of 4.20 px (4.24 px), and 20 % of them are under 3.5 px
wide (14 %).

**The rules read back on eyes of the growth engine.** Three eyes of the engine (seeds 4099, 6007
and 271829) were drawn in the frames of the photographs (9 to 45 drawings, depending on the
measurement) and measured by the code that measured the real masks and labels. They are three of
the eyes of the fourth panel, grown with the caliber spread of that time (`eye_caliber_sd` 0.07;
section 3.7). With the spread of now the same three eyes had vessels 0.4 to 1.0 % wider, and since
the template round the fovea leans ([model.md](model.md), section 4.2) these seeds give other eyes;
the measurements were repeated on neither. The two rows of the rim were measured again on the same
three eyes after the rule of the rim was corrected (a vessel that is not let go had been cut at
the round stop): the first three bands of thin labels read 0.54, 0.43 and 0.59 before, and the
row of wide labels did not move. Like the rest of the table they are read under the dataset's
masks of the field; under the analytic field (section 1) the drawings read 0.61, 0.44, 0.59 and
0.92 in the row of thin labels and 0.35, 0.58, 0.74 and 0.89 in that of wide ones.

| What | Real masks and labels | Drawings | Drawings without the rule |
|---|---|---|---|
| Blunt ends of trunks on the disc, per eye | 4.3 (sd 3.1) | 2.3 (sd 2.1) | 0.2 |
| Share of the area within half a disc radius of the disc centre that is label | 0.235 ± 0.129 | 0.373 ± 0.054 | 0.426 |
| Share of the label in its largest piece, at the resolution of the photograph | 0.923 (0.50 at least) | 0.976 (0.51 at least) | 0.998 |
| Thin labels in bands 0 to 10, 10 to 20, 20 to 40 and 40 to 80 px inside the rim, relative to further in | 0.43, 0.58, 0.70, 0.76 | 0.62, 0.44, 0.60, 0.93 | 1.38, 0.76, 0.90, 1.02 |
| Wide labels in the same bands | 0.32, 0.76, 0.81, 0.89 | 0.35, 0.57, 0.73, 0.89 | 0.73, 0.88, 0.90, 0.94 |
| Isolated pixels per working image | 11.5 (0 to 43) | 14.1 (0 to 34) | |
| Pieces per megapixel of field | 278 (32 to 562) | 252 (32 to 417) | |
| Green share of an artery/vein label at working resolution, frames of 05 to 15 | 7.2 % (5.2 to 11.0) | 6.1 % (4.4 to 8.1) | |
| The same, frames of 01 to 04 | 2.8 % (1.1 to 5.7) | 2.3 % (0.1 to 3.9) | |
| Green crossing patches per label, frames of 05 to 15 | 30.1 | 38.8 | |
| Length over width of a crossing patch, median and quartiles | 1.73 (1.43 to 2.18) | 1.69 (1.55 to 1.91) | 1.31 (1.18 to 1.45) with the patch painted by the brush |
| Distance at which trunks are handed over to their colour, disc radii, median of a label | 0.94 (sd 0.12) | 1.06 (sd 0.10) | |

Eight further eyes of the default model, as it was before its template round the fovea leaned
([model.md](model.md), section 4.2), drawn in all 15 frames, agreed where they overlap: the green
share was 6.0 % in the frames of 05 to 15 (4.2 to 7.9 %) and 1.9 % in those of 01 to 04 (0.0 to
3.8 %), with 37 to 491 pieces per megapixel and 1 to 42 isolated pixels. Single drawings therefore
fall below the range of the real labels in green. The eight are seeds 123456, 11, 202, 909, 4242,
15, 103 and 8675309, each drawn in frame number k (from 0) with the labeller seed 100 + k.

**Against the version before.** With `observation.pooled_labeller_params(frame)` and under the
dataset's masks of the field (`field="real"`; section 1) the module gives, bit for bit, the
pictures of the version that drew before every photograph had its own labeller (60 drawings of
four eyes in all 15 frames). Against that version the present defaults change 7 to 17 % of the
vessel pixels in the frames of masks 01 to 10 and 2 to 3 % in those of 11 to 15.

The measurements of this section and the evidence columns of 2.3 and 2.4 were made with scripts
that were written while the model was built and are not part of the package. The package's own
tests (`tests/test_vnv_observation.py`, 66 tests) check each rule on vessels built by hand, the
reduction against whole-number block sums, and, where the HRF data is cached, that real labels
hold the green shares quoted above.

### 2.6 Known limits

What this list says of drawings of eyes was measured on the three eyes of section 2.5, with the
calibers that they had there.

- Real ragged labels are also jagged pixel by pixel and carry single-pixel specks; the model's
  hand-painted edges are 30 to 40 % smoother at lags of 3 to 5 px. This is not visible at working
  resolution.
- The model has the finest brush, one usual brush per hand and a continuum above; real strokes
  come in whole brush sizes at every width.
- A drawn twig ends where the drifting threshold first exceeds its caliber, which is above the
  median of the threshold (drawn ends read 4.60 px for a threshold of 4.34 px), so a drawing
  follows its twigs a little less far than the mask whose frame it borrows. Drawings in the
  frames of the masks with most thin labels are less broken up than those masks (01_h, 09_h and
  10_h: 380, 310 and 320 pieces per megapixel against 562, 433 and 516), and in the frame of
  05_h more (220 against 104).
- The calibers behind the width law rest on labels 8.5 to 14.5 px wide being as wide as the blood
  column. If experts draw those 10 % wide, the thresholds and the width law are 10 % high.
- The rule of the cup hides vessels; it cannot move the knot of the trunks or empty the cup.
  Drawings hold 0.37 of label within half a disc radius of the disc centre against 0.235 in the
  real masks, and 2.3 blunt ends of trunks against 4.3. The real masks also hold 4.5 thin twigs
  per eye that end on the disc, the drawings 2.0: a network has no such vessels.
- The rule of the rim thins thin labels too much 10 to 40 px inside the rim and too little 40
  to 80 px inside it and in the last 10 px (0.62 of their density further in, against 0.43).
  Where the frame cuts the field straight, real thin labels thin out a little over the last
  40 px, which is not modelled.
- The artery/vein labeller never mistypes a vessel. Its green is more on the disc than in real
  labels (4.0 % of the vessel pixels against 3.3 %) and less at crossings (1.9 % against 3.3 %),
  and it makes few of the long thin green twigs of real labels: 1.5 to 2 disc radii from the
  disc centre, 3 % of the thin vessels are green and connected to the green of the disc against
  17 %. The hand-over of a trunk is counted from the disc centre, so an eye whose central
  vessels surface far to the nasal side has no unassigned trunk in the frame of a label that
  hands over near the centre: drawn in the frame of 04_h, such an eye has 0.04 % of green where
  the real label has 2.1 %.
- Crossing patches are all painted by one rule. They have the shape of the real ones in the
  median and vary less.
- The wander of wide strokes closes half of a gap. Between chords of 0.12 mm, vessels wider than
  10 px turn by 4.1 to 6.1 degrees in real masks, by 3.6 to 3.8 in drawings and by 2.8 to 3.1
  without the wander; the rest is in the vessels that were drawn. A slow irregularity of the
  width of wide strokes, about 2 % in real labels, is not modelled.
- The eye is neither rotated to the photograph's disc-fovea angle nor scaled to its disc-fovea
  distance, and the retina is drawn flat at one scale.
- The records that the tools write (`contact_sheet.json`, `report.json`, the key of a panel)
  hold the pooled parameters, with nothing where a value is left to the frame or to the eye.
  What a drawing was made with is these and `observation.frame_info(frame)`.

## 3. The scorecards

Two sets of numbers are computed for a simulated eye, both against the 15 real eyes. They are
diagnostics. There is no composite score and none should be made (section 5). A third set is
read on the capillary beds of a field, a three-dimensional network, with a command of its
own (3.9).

### 3.1 The anatomy scorecard (`vnv/anatomy.py`)

Forty-nine quantities read on the network itself: where the disc and the fovea lie, how many
trunks leave the disc and how wide they are, where the arcades run, how close vessels come to
the fovea, what crosses the raphe, how arteries and veins relate, how trunks branch and bend.
Every quantity has a target, a tolerance and a source (`anatomy.targets()`):

- 42 targets are **measured on the HRF labels** at the resolution of the photographs. The
  target is the mean over the 15 eyes and the tolerance their standard deviation; for calibers
  the 5 % uncertainty of the image scale is added.
- 5 come from the **literature**: disc-fovea distance and angle and their ratio to the disc
  (Jonas RA et al. 2015a, 2015b), and the junction exponents of arteries and veins (Luo et al.
  2017; Stanton et al. 1995).
- 2 are **invariants**: no crossing between vessels of one type, no visible artery-to-vein
  connection.

**The same definition on both sides.** A target measured on a label is a statement about what
experts draw, so the network is read as a label would show it: only vessels that would be
labelled are counted (down to the visibility threshold of the labeller pooled over the masks,
22.6 um, and nothing downstream of where a vessel is lost); vessels are sorted into caliber
classes by their label width, not their true caliber; strokes that would overlap on the circle
round the disc count as one. The scorecard does not go through a drawing, so the rules of the
nerve head and of the rim of the field (section 2.3) do not act on it. Each measurement exists
for a label image and for a node table, and both feed one summary.

Six things about the label side decide numbers. Four of them were wrong in earlier versions
of the targets, and one is still read wrong at some crossings:

- *The width of a labelled vessel* is the area of its stroke over its length, along a stretch
  of 2.5 widths each way about the place (`anatomy.stroke_width`). Twice the distance
  transform at the place, which was used first, reads a stroke on a lattice of values (5.66, 6,
  6.32 px and so on), so that a brush of exactly 6 or 10 px lay on the limit of a caliber class
  and was never counted above it, and at a junction it reads the blob and no vessel. It is
  still the reading where a run reaches nothing but a piece of centreline that is too short
  to read a stroke on, as between two junctions close together: 15 of the 2,253 runs that are
  read on the 15 labels, three of them wider than 10 px. Were such a piece held to be no wider
  than the vessels it joins, one entry of the 15 label cards would move (the arcade vein of
  mask 03 at 1.5 DFD, from 107 to 105 um). A piece that is only a little longer than the
  blobs at its two ends is read on the few pixels between them, and that reading is rough.
  On built strokes of 20 to 29 px read on 3 to 8 px of centreline it has a standard deviation
  of 0.4 to 0.7 px, where a full stretch has 0.1 to 0.2, and a built trunk of 25.0 px between
  twigs 45 px apart read 21.3 px. On the 15 labels 17 runs are read on a stretch shorter than
  the stroke is wide, and so are 324 of the 8,775 pieces of centreline whose widths the
  measurements at junctions use. With twice the distance transform in the place of these
  readings, 62 of the 720 entries of the label cards move, and no target by more than 0.06
  of its tolerance.
- *A run of label on a curve can lie on more than one vessel*: where a branch leaves its vessel
  along the circle, and where the curve passes through a junction. The run is one crossing, as
  one blob of a label is, and as wide as the widest vessel whose centreline it reaches
  (`anatomy.curve_crossings`); a run on one vessel is read as before. The stroke under the
  middle of the run, which was read until the targets were derived a third time, was that of the
  branch in two real eyes: in mask 04 a tributary of 17.8 px lies along the circle for 180 px
  and was read where the vein that it joins is 30.5 px wide, and in mask 09 a twig of 4.1 px on
  a vein of 14.1 px. Of the 820 crossings of the two trees that were then read on the 15
  labels, 17 read differently for it, 11 of them by less than 3 px, and 14 entries of the label
  cards in ten quantities; the central venular equivalent of mask 04 is 227 um where it read
  198. Among several, a piece of centreline that is too short to read is no wider than the
  widest vessel that it joins, where one that can be read meets it: 14 runs on the 15 labels
  read 1 to 43 % less for it than twice the distance transform does on such a piece. The
  vessels that a piece joins are looked for beyond joined pieces that cannot be read either: a
  trunk from which twigs leave close together is as wide as it is where it can be read beyond
  them, where a built vein of 20 px with five twigs 35 px apart first read 4 px, a twig. On
  the labels that moves one crossing and no entry of a card (a vein of mask 12 that an artery
  lies on, at the station 1.0 DFD from the disc: 21.0 px where it read 19.0). What is read
  beyond can be the trunk itself grown thinner. On a drawing of the calibration (section 3.7)
  a vein of 33.5 px from which twigs leave every 44 to 68 px reads 32.2 px at a twig that can
  be read: its width some 220 px further out, where the trunk can first be read. A piece that
  meets nothing readable is therefore held to nothing and keeps the reading of the distance
  transform, as the same vein does where the circle crosses it (33.5 px); no piece on the 15
  labels is such a one. And a trunk that can be read nowhere is as wide as the widest of its
  twigs that can: a built trunk of 25 px that ends 40 px beyond its two twigs reads 3 px
  along one of them. The two sides still differ where a branch lies along a curve and crosses
  it further on: on a label it is one crossing with its vessel, on a network a crossing of
  its own where the two strokes do not overlap there. They differ on the rays of the raphe
  and on the horizontal line too, where vessels lie on each other. A network counts every
  vessel that crosses a ray: strokes that overlap are taken as one on the circle round the
  disc only. A label has one run there, on however many vessels it lies, and the rays are
  read on the mask of all vessels, in which an artery and a vein that cross are one run. On
  the 15 labels 40 of the 1,359 runs on the 21 rays lie on several pieces of centreline or on
  a junction, and none of the 69 on the horizontal line. None of the 40 is on a ray that the
  fewest vessels cross in its eye, from which the count is taken: with every piece that a
  run reaches counted as a vessel, no entry of the cards moves.
- *One vessel is one crossing.* Where a curve meets a thin stroke at a shallow angle, or lies
  along its ragged edge, it leaves the label for a pixel and comes back, and each of the two
  runs was a crossing. Runs that reach the same piece of centreline and are no more than 2 px
  apart on the curve are now one, as wide as the widest of them (`anatomy.SPLIT_RUN_PX`). That
  joins 12 of the 2,253 runs on the 15 labels to the run beside them. Nine are on rays of the
  raphe, where no count moves, and three on a circle round a disc, where they had made three
  veins too many (two in mask 09, one in mask 13). Only the number of veins at the disc moves:
  10.2 ± 1.8 where the targets had 10.4 ± 2.0. The two runs must lie on one pass of the vessel.
  A vessel that turns back and crosses the curve again beside itself is two crossings on a
  network, however little background lies between its two limbs, and in a label two runs on one
  piece of centreline: were runs joined wherever they reach one piece, a built vein of 4 px
  that turns 60 px beyond the circle and comes back 6 px to the side, with 1.5 px of background
  between its limbs, would be one vein. Two runs are joined where the centreline has no more
  pixels between the places at which they reach it than these places are apart, to 2 px: on one
  pass it goes straight from the one run to the other, and not round a turn. In the 12 pairs of
  the labels it is 0.8 px longer than straight at most. What tells a turn is the way round it,
  so a turn that lies close to the curve is not told. Built strokes of 3 to 6 px that turn back
  with 1.5 to 2 px of background between their limbs are two crossings in each of 788
  placements with the turn 5 to 30 px beyond the line that is read, and one in 3 of 145 with
  the turn 4 px beyond it and in 66 of 144 with 3 px, where the stroke of the turn comes within
  a pixel or two of the line. Nor is a vessel told that bends on the curve: where a line cuts
  the inside of a bend of 60 or 90 degrees with 2 px or less of background between the two
  arms, a label has one crossing (389 of 402 built placements) and a network two, 5 to 14 px
  apart; at a bend of 120 degrees a label has one in two placements of three (144 of 220). None
  of the 12 pairs of the labels is a turn or a bend. Limbs with a pixel of background between
  them are one stroke before any of this, in all but 7 of 900 built placements: a tree's label
  is read with its pinholes and its enclosed slivers of background smaller than 60 px filled
  (`anatomy.MASK_SPECK_PX`), each of which would add a loop to its centreline. (In 29 of the
  900, with the turn 2 to 3 px beyond the line, the line passes the end of that stroke without
  reaching its centreline, and nothing is counted.) The built vein that turns back is one
  crossing where its limbs are 5.2 px apart, centre to centre, in one direction of three also
  at 5.6 px, and two from 5.8 px. On the 15 labels the filling changes 0 to 43 pixels of the
  image of a tree, and none of the 822 crossings on the circles and the station lines has a
  filled pixel under it. Runs on one piece that are further apart stay crossings of their own,
  as they must where a vessel comes back across a curve: 22 pairs on the 15 labels, four of
  them 2.5 to 4 px apart, four 6.5 to 13.5 px and 14 more than 20 px. So a vessel that lies
  along a curve, with the curve on the edge of its stroke for a longer way, is still counted
  more than once. One vein of mask 13 is, which lies along the circle for some 50 px (two runs
  6.5 px apart). With runs up to 5 px apart taken as one, no entry of the cards moves; with 10
  or 20 px that vein is one, and the 15 eyes have 10.17 veins at the disc; with all runs on one
  piece taken as one, whatever lies between them, they have 10.10. On built labels a twig of 4
  px that lies along the circle for 94 px, the circle on its very edge, is counted ten times,
  and a vein whose centreline is 1.5 px inside the circle once; neither crosses it.
- *The third colour.* What the artery/vein label leaves unassigned is in the image of either
  tree, and was first counted as an artery and as a vein. Now a crossing on unassigned label is
  a vessel of the tree whose colour joins the piece, and half a vessel of either kind where
  the label does not say, as on a twig that is unassigned over its length; such a half is
  neither the widest vessel of a tree nor part of its central equivalent or of the
  alternation. A piece that both colours join is shared: an artery and a vein that cross in a
  patch are a vessel each, no wider than its stroke beside the patch. A piece that one colour
  alone joins is the vessel itself, which is handed over to its colour further on or has
  branches of that colour, and keeps its own width, on whichever sides of the curve the colour
  joins it. (A rule that narrowed such a piece where its colour joined it on both sides of the
  curve took an unassigned trunk with a twig on either side for the twig, and narrowed nothing
  on the 15 labels; it is gone.) A label cannot say more than that. A vessel of one colour
  that ends on an unassigned piece is taken to go on under it, as a vein does that lies on an
  artery for a stretch, and is counted so also where it only touches a piece of the other
  tree. And a vessel that passes through an unassigned vessel which the other colour does not
  join is not told from two branches of it, so the crossing is as wide as the wider of the
  two: a built artery of 6.4 px through an unassigned twig of 12 px that lies along the
  circle reads 12.4 px. The arcade veins are read on vessels that the label calls veins, and
  the spacing of arteries and veins from the centreline that the label calls artery: an
  unassigned stretch lay at no distance from "the nearest vein", itself (7.5 % of the artery
  centreline in the mean of the 15 labels). The nearest vein of an artery may still be
  unassigned label, as the vein of a crossing patch is; with assigned veins alone the spacing
  of the real eyes would read 0.082 instead of 0.080 DFD.
- *A stretch can lie in a patch or in a blob.* A width is read on a stretch of centreline about
  the place where the curve reaches it, and nothing holds the stretch to the vessel that is
  crossed. Unassigned label is in the image of either tree, and a patch in which an artery and a
  vein cross reaches beyond the edges of each vessel along the other (section 2.4): the image is
  wider there than the vessel. A stretch that reaches into a patch therefore reads the vessel
  too wide, also where the curve lies on the vessel's own colour beside the patch, and so does
  the stroke beside a patch from which a crossing on the patch takes its width. With no
  unassigned label at all, the same happens where a stretch runs into the broad stroke in which
  a label joins two vessels for a way before a fork or a confluence, or into the blob of a
  junction, as where a twig meets a trunk more than twice as wide. None of this is repaired. Of
  the 817 crossings that are counted on the circles and the station lines of the 15 labels (five
  more are left to the other tree), 25 were found to read 1 to 5 px (5 to 25 um) wider than the
  vessel is beside the patch or the blob, about half of them 2 px or more: twenty for a patch or
  another piece of unassigned label, all in masks 05 to 15, which paint patches, and five for a
  blob, one of them in mask 03; twelve on the circles and thirteen on the station lines. The
  count is not sharp at its limit of 1 px. The twenty are 1 px or more narrower when the same
  rules read them on the part of their stretch that lies beside the patch; but a painted vessel
  is not of one width there, and the chords of the stroke, which are rough at that size
  themselves, put one to three of the twenty below 1 px and three to five other crossings above
  it. The blobs hold no unassigned label to go by and were found by chords and by eye (a twig of
  mask 09 that is 3.7 to 4.0 px wide and reads 4.8 px next to its trunk is on the limit and not
  among them). The widest vein of mask 11 reads 171 um where it is 158 um wide beside its patch
  and the widest artery of mask 12 reads 150 um for 139; the widest artery of mask 15 reads
  99 um beside a fork where it is 82 to 84 um wide (another, of 89 um, is then the widest); the
  arcade vein of mask 08 at 0.25 DFD reads 172 um for 147 to 151; a vein of mask 08 that is
  70 um wide at most reads 82 um and counts among those wider than 78 um; and a vein of mask 03
  reads 83 um at 0.5 DFD, in the broad stroke before a confluence, where it is 69 um wide. The
  least certain of those that decide an entry of a card is the arcade vein of mask 12 at
  0.5 DFD, which reads 165 um on a stretch that lies half in an unassigned piece: it is 150 to
  158 um wide beside that piece and 164 um by its chords next to the line. With the 25 as wide
  as their vessels, 27 entries of the label cards of seven eyes would move and ten targets: the
  widest artery from 118.5 to 116.5 um, 0.12 of its tolerance, and the widest vein, the two
  central equivalents and their ratio, the veins wider than 78 um (4.47 for 4.53) and the four
  arcade calibers by less than 0.1 of theirs; with the widths that chords give, the same entries
  and targets move, the widest artery by 0.11. The tolerances of the ten would be 0.90 to 1.02
  times what they are, and no quantity of section 3.5 would change its class, with eight seeds
  or with thirty; nor would one with every crossing read beside its patches, however small the
  difference, which moves the widest artery by 0.13 of its tolerance. The reading errs the other
  way where a label paints one vessel across the other without a patch, as masks 01 to 04 do and
  the others in places: where a curve passes the overlap, the vessel underneath is read on what
  shows of it. Two crossings are known to be read so, a vein of 129 um in mask 05 that reads
  90 um on the circle and an arcade vein of 103 um in mask 03 that reads 75 um at 1.0 DFD; there
  may be more. With these two as well, 30 entries would move, the ratio of the equivalents by
  0.07 of its tolerance and the venular equivalent by 0.03 where the 25 alone move it by 0.07.
  Where a curve passes along such an overlap, the vessel underneath is a crossing on either side
  of the vessel on top: two veins are counted twice so, on station lines of masks 01 and 02,
  where only the widest vein of a side is read, and none on a circle. On the rays of the raphe
  two crossings were found on the other side of 40 um for a blob: a spur of mask 14 that is 7 px
  long and tapers from 10 to 3 px reads 46 um where a ray touches its tip, and where two ragged
  vessels of mask 15 meet, neither of them wider than 38 um along its course, the ray that lies
  along one of them reads 47 um. None was found on the horizontal line. No count moves, the
  count of the raphe being that of the ray that the fewest vessels cross. The widths at
  junctions are read on whole pieces of centreline, patches and all: read on what holds no
  unassigned label, 182 of the 8,775 pieces would change by 1 px or more and 87 entries of the
  cards, the area ratio at junctions most among their targets, by 0.11 of its tolerance (1.155
  for 1.148); with the length of what is left taken run by run it is the asymmetry of junctions
  with parents over 78 um, by 0.10 (0.420 for 0.427). No class changes with either, alone or
  together with the crossings. Those pieces were not looked at one by one. Drawings are read
  with the same faults, though not as often. Of the 3,564 crossings that are counted on the
  circles and the station lines of the 60 drawings of the first set of section 3.7, 60 read 1 px
  or more too wide by a reading beside patches and blobs that finds 22 on the real labels (1.7 %
  against 2.7 %), and 39 by one that leaves the blobs as they are and finds 23 (1.1 % against
  2.8 %). The widest artery of a drawing reads 1.6 ± 3.5 um above the one of its node table as
  the package reads it and 0.7 ± 2.0 um above it beside patches by the first of these readings
  (0.6 ± 2.0 um by the second). A vessel that is painted over is read on a drawing as on a
  label: in the 16 drawings in the frames of masks 01 to 04 the widest vein reads 2.4 ± 9.9 um
  below the one of the node table, where it reads 0.2 ± 2.9 um above it in the other 44, and
  four vessels are counted twice on a circle. With both sides read beside their patches, the
  five ratios of the table of section 3.7 that are read on labels would be 0.62, 0.82, 1.00,
  0.53 and 0.79 at the spread of 0.055 by the first reading and 0.61, 0.82, 0.97, 0.53 and 0.80
  by the second, where they are 0.64, 0.80, 1.00, 0.53 and 0.71: the widest vein of the real
  eyes has a standard deviation of 16.6 um beside its patches and of 18.3 um with them.
- *The field of a network grows with the eye.* A label is read in the field of its
  photograph, 17.0 mm across. A network is read in the mean field of the photographs in
  disc-fovea distances (`anatomy.standard_field`), 1.79 of its own disc-fovea distance in
  radius where the real eyes have 1.62 to 1.99: for the eight eyes of the report that is 8.0 to
  9.5 mm against the camera's 8.5 mm. Counts and lengths of an eye with a long disc-fovea
  distance are those of a larger piece of retina than a photograph shows, and quantities per
  area or length move by a few tenths of a tolerance. A field in mm would tie the scorecard to
  the image scale, which is uncertain by 5 %.

`tests/test_vnv_anatomy.py` (109 tests) draws synthetic trees as labels, with vessels beside
the limits of the classes, vessels that are left unassigned among them, twigs that leave a
trunk at the circle, along it or close together, thin vessels that cross it at a shallow
angle and one that turns back beside itself, and requires the two sides to agree.

**Where sources disagreed**, the choice is recorded with the target (`Target.choice`). The ones
that changed a number are in section 5.

### 3.2 Image statistics (`vnv/structure.py`)

Thirty-one statistics of a vessel mask, computed by one function on a real mask and on a
simulated eye drawn through the observation model: density (how much vessel), caliber (how
wide), drawing (how the mask breaks up, which is mostly the labeller), topology (tree or mesh),
layout (where the wide vessels run relative to disc and fovea), voids (how evenly tissue is
covered) and course (how vessels bend). A statistic of a simulated eye is compared with the mean,
standard deviation and range of the 15 real eyes.

Left out on purpose, because each measured something other than its name: a box-counting
dimension (across real eyes it restates centreline density, r = 0.99, and reads random sticks on
target); fragments counted after bridging gaps (the number followed the rule by which thin
vessels were drawn); the take-off angle at skeleton junctions; the radial alignment of wide
vessels about a disc estimated from the image, and the largest vessel-free disc near the centre
of the frame (the first cannot tell an arcade from a hairpin, the second is a void anywhere:
layout is read from the true landmarks instead); and arc over chord from a pixel chain code (a
straight vessel at 22.5 degrees to the pixel grid read 1.08; lengths here come from a smoothed
chain that reads a straight line as 1.00 at every angle).

### 3.3 Negative controls: images that must fail

If images that are not retinas pass, the statistics see nothing that matters. `structure.CONTROLS`
names five controls and the statistics that must put each clearly outside the range of real
eyes; the tests require at least three real standard deviations beyond the range, and require a
real eye held out of the reference to stay within 1.5 on the same statistics. Measured with the
package (controls built on seed 11 drawn in the frame of 07_h, the random ones with the
generator of the tests, `numpy.random.default_rng(2)`; another generator moves the values of
the chords and of the sticks, the void heterogeneity of the chords for instance between 3.6
and 4.8 in twelve generators, in every one of which both controls are rejected by each of
their statistics, by 3.2 real standard deviations at least):

| Control | Statistic that must reject it | Value in the control | Real range | Beyond the range by |
|---|---|---|---|---|
| Random straight chords at the centreline density of a real eye | share of terminal branches | 0.12 | 0.41 to 0.48 | 14 sd |
| | enclosed loops per DFD^2 | 17.5 | 3.2 to 6.9 | 11 sd |
| | void heterogeneity | 4.13 | 2.60 to 2.98 | 10 sd |
| | correlation with the real layout of wide vessels | -0.02 | 0.55 to 0.87 | 6 sd |
| A square lattice at the same density | share of terminal branches | 0.15 | 0.41 to 0.48 | 13 sd |
| | enclosed loops per DFD^2 | 16.3 | 3.2 to 6.9 | 9 sd |
| | 99th percentile of caliber, um | 59 | 150 to 172 | 10 sd |
| | layout correlation | 0.00 | 0.55 to 0.87 | 6 sd |
| Random sticks with the density and the caliber mix of a real eye | share of terminal branches | 0.60 | 0.41 to 0.48 | 6 sd |
| | layout correlation | -0.13 | 0.55 to 0.87 | 7 sd |
| A realistic image with a trunk drawn through the fovea | fovea to nearest vessel, DFD | 0.002 | 0.088 to 0.167 | 4.5 sd |
| | fovea to nearest wide vessel, DFD | 0.002 | 0.277 to 0.536 | 3.8 sd |
| A network whose vessels are dashed | free ends per DFD | 26.3 | 2.9 to 8.4 | 11 sd |
| | share of terminal branches | 0.96 | 0.41 to 0.48 | 23 sd |
| | vessel pixels in small pieces | 0.174 | 0.002 to 0.045 | 11 sd |

The first three controls match real eyes in vessel density, so they are not rejected for having
too much or too little vessel. The fourth is the defect that the earlier objective could not
see: a trunk through the fovea of a real mask cost that objective 1.4 points against a spread
of 18 between real eyes.

### 3.4 Robustness of the default model

Thirty seeds of the default model were grown to completion through Vivarium and again through
`retina.network.generate`: 15, 123456, 11, 202, 909, 4242, 101 to 108, 0, 41, 42, 97, 2718,
4096, 31415, 65536, 271828, 999983, 20261128, 2^31 - 1, 2^32 - 1, 500, 777 and 8675309. They
are `report.THIRTY_SEEDS`, in this order, which decides the frame and the labeller of each
drawing; `vnv_report --seeds thirty` evaluates them. The eight seeds of the report are among
them, so the thirty are a larger sample and not a second one.

- 30 of 30 completed, without an exception, a logged warning or a numerical warning, in 205 to
  252 steps of one day each (mean 229; the specification runs to day 320), every one ended by
  the engine's own criterion and none by its limit of 420 steps;
- every network passed the integrity checks: every tissue site entered and attached in both
  systems, one root per system, every parent present and of the node's type, no cycle, radius
  positive, no vessel wider than its parent, within an eye one radius for a given flow and
  type, no segment of zero length, no venous vessel left in the plexus edge of an arterial
  vessel (`shared_edges_left` 0; about one default eye in a hundred keeps one such edge on its
  nerve head, [model.md](model.md), section 4.7), and no crossing of two arteries or of two
  veins;
- every one is exactly the eye that `generate(seed)` grows for that seed;
- 60,300 to 62,200 nodes and 3,367 to 3,453 mm of vessel per eye, 7.3 to 9.6 um wide at the
  thinnest and 146 to 224 um at the widest (the number of nodes of an eye can differ by a
  few between numerical environments; [model.md](model.md), section 5.4);
- for six seeds (0, 15, 40, 107, 123456 and 2^32 - 1) the vessel table was also computed and
  checked at every step of development, 1,362 steps in all, without a failure (with the numbers
  that the engine had before its template round the fovea leaned; [model.md](model.md), section
  4.2).

Any whole number from 0 up is a seed (2^63 and 10^30 were tried) when it is written in digits,
up to the 4,300 digits that Python converts between text and numbers unless it is set
otherwise. A negative seed and a parameter name that the model does not have are refused with
a message that names them, by the Vivarium component and by the functions of the `retina`
package; the component also refuses a seed of 2^53 or more that is written with a point or an
exponent, which a floating-point number does not hold exactly, and, where files are written,
the observer refuses one too long for the names of its result files ([model.md](model.md),
section 7).

Drawn through the observation model and looked at, all 30 have both temporal arcades, a
vessel-free fovea and no empty sector: none is plainly not a retina. Measured on the node
tables themselves:

- in every eye the widest vessel that crosses the vertical through the fovea is, above it, an
  artery of 85 to 115 um and a vein of 99 to 136 um and, below it, an artery of 81 to 114 um
  and a vein of 94 to 149 um, 2.9 to 6.2 mm from the fovea: the four temporal arcades;
- no vessel of any caliber lies within 0.29 to 0.54 mm of the fovea (mean 0.43 mm), which is
  the eye's own avascular zone to within 0.07 mm;
- of twelve 30-degree sectors round the fovea, 8 mm long, the emptiest holds 0.79 to 0.94 of the
  median sector's length of visible vessel.

Two things are plainly wrong in single eyes:

- **Sparse and heavy eyes.** The vessel share of the field in the 30 drawings is 8.6 to 13.5 %
  (mean 10.8 %), and 5 of the 30 lie outside the range of the 15 real masks (8.9 to 12.2 %):
  two below it (seeds 103 and 106) and three above (107, 8675309 and, by 0.01 % of the field,
  42). In the sparsest drawing (106 in the frame of 03_h) the macula looks bare; the heaviest
  (107 and 8675309) are bolder than any real mask. Section 3.7 has the cause, the calibration
  that made such drawings rarer and what it left.
- **A crank in an arcade.** In seed 107 the inferior arcade artery (113 um) has four corners of
  52 to 100 degrees within 0.5 mm. They are where the removal of crossings within a system sent
  nodes back to their places on the plexus ([model.md](model.md), section 5.7). Between two
  branches a turn of more than 60 degrees from one segment to the next, in a vessel of 40 um or
  more outside the nerve head, occurs in 3 of the 30 eyes, five times in all; where a branch
  leaves, the wider of the two that go on turns by so much twice in an eye. In a vessel of 80 um
  or more a turn of more than 45 degrees occurs in seed 107 alone.

No vessel wider than 40 um comes within 0.95 mm of the fovea in any of the 30 eyes, and none
wider than 55 um within 1.4 mm. The usual fault is that the wide ones stay away too far (section
3.5).

Robustness was established at the default parameters only.

### 3.5 Results: anatomy

`vnv_report` with its defaults: seeds 101 to 108 of the default model. Of the 49 quantities, the
mean of **31 lies within one tolerance** of its target, of **15 between one and two** and of
**3 beyond two**. With the 30 networks of section 3.4, which include these eight, the counts
are 32, 14 and 3. The three beyond two tolerances are the same with both; one other changes class
between eight and thirty eyes (below).

What the model reproduces: the position of disc and fovea; the number of arteries at the disc
in all and in every caliber class, and of veins over 78 um; the widest artery and the widest
vein; central retinal equivalents of 163 and 237 um against 162 and 241, and their ratio
(0.69 against 0.67); the position of the arcade veins at 0.25, 0.5 and 1.0 DFD from the disc
and their calibers at all four stations; the distance from the fovea to the nearest labelled
vessel; nothing wider than 40 um across the raphe in any of the thirty eyes, and 1.6 labelled
vessels against 2.4 (2.0 with thirty); arteries half of the labelled length; the spacing of
arteries and veins (0.077 DFD against 0.080); the number of artery-vein crossings (51.9 against
44.4); no crossing within a system and no visible connection between the systems.

What it misses, most first:

- **Junctions.** The daughters of a junction are 71.6 degrees apart against 81.4 (more than two
  tolerances off in 8 of 8 eyes, and in 29 of 30). The junction exponent of veins is 2.78
  against 2.0 (8 of 8; 30 of 30) and of arteries 3.23 against 2.65. Side branches of trunks are
  too small: smaller over larger daughter 0.27 against 0.43 for parents over 78 um (8 of 8; 28
  of 30) and 0.37 against 0.55 for 52 to 78 um. The area ratio at junctions is 1.06 against
  1.15; vessels branch too often (unbranched runs of 0.113 against 0.138 DFD); side branches
  leave at 62 against 72 degrees and bend their trunk by 8.9 against 13.1. The two exponents
  follow from the caliber law ([model.md](model.md), section 5.2): no seed can meet them.
- **The macula.** Vessels wider than 60 um keep 0.44 DFD from the fovea against 0.35 (more than
  two tolerances off in 3 of the 8 eyes), and those wider than 40 um 0.27 against 0.23. Over 30
  seeds it is 0.47 DFD (in 14 of 30 eyes) and 0.28.
- **The disc.** Too many veins cross a circle round it: 12.6 against 10.2 in all, 9.9 wider
  than 31 um against 8.4 and 8.5 wider than 52 um against 6.4. Arteries and veins alternate
  round the disc more strictly than in the real labels (0.92 of neighbours are of the other
  type, against 0.77: 1.31 tolerances with eight eyes and 1.03 with thirty; in 1 of the 8
  eyes and in 1 of the 30 every neighbour is of the other type, which is more than two
  tolerances from the real mean and is so in one of the 15 real eyes).
- **Too much labelled vessel** in the mean: 10.8 against 9.4 DFD per DFD^2 of centreline, with
  single eyes from 9.2 to 12.2.
- **Courses.** Wide vessels are too straight (arc over chord 1.004 against 1.011) and thin ones
  a little too crooked (1.036 against 1.028).

The complete table. "Deviation" is the mean of the eight eyes minus the target, in tolerances;
"eyes beyond 2 tol." counts single eyes; the last column is the deviation of the mean of the 30
networks of section 3.4. `se` is the standard error of the mean of eight eyes.

| Quantity | Unit | Target ± tolerance | Target from | 15 HRF eyes, mean ± sd | Model, mean ± se | Model, range | Deviation | Eyes beyond 2 tol. | Deviation, 30 seeds |
|---|---|---|---|---|---|---|---|---|---|
| `disc_fovea_distance_mm` | mm | 4.76 ± 0.34 | literature | 4.741 ± 0.25 | 4.9 ± 0.083 | 4.479 to 5.285 | +0.41 | 0 of 8 | +0.09 |
| `fovea_below_disc_deg` | degrees | 7.76 ± 3.63 | literature | 8.484 ± 2.2 | 5.432 ± 1.6 | -0.2559 to 11.82 | -0.64 | 2 of 8 | -0.57 |
| `disc_fovea_over_disc_diameter` | ratio | 2.65 ± 0.3 | literature | 2.554 ± 0.27 | 2.626 ± 0.051 | 2.402 to 2.81 | -0.08 | 0 of 8 | +0.09 |
| `disc_circle_arteries_all` | count | 11.23 ± 1.55 | HRF labels | 11.23 ± 1.5 | 12.62 ± 0.56 | 10 to 15 | +0.90 | 1 of 8 | +0.45 |
| `disc_circle_arteries_gt31um` | count | 9.233 ± 1.18 | HRF labels | 9.233 ± 1.2 | 10.12 ± 0.44 | 8 to 12 | +0.76 | 1 of 8 | +0.62 |
| `disc_circle_arteries_gt52um` | count | 6.8 ± 1.52 | HRF labels | 6.8 ± 1.5 | 7.875 ± 0.48 | 6 to 10 | +0.71 | 1 of 8 | +0.61 |
| `disc_circle_arteries_gt78um` | count | 4.4 ± 1.18 | HRF labels | 4.4 ± 1.2 | 3.875 ± 0.52 | 2 to 6 | -0.44 | 2 of 8 | -0.70 |
| `disc_circle_veins_all` | count | 10.23 ± 1.8 | HRF labels | 10.23 ± 1.8 | 12.62 ± 0.46 | 11 to 14 | +1.33 | 3 of 8 | +1.18 |
| `disc_circle_veins_gt31um` | count | 8.367 ± 1.11 | HRF labels | 8.367 ± 1.1 | 9.875 ± 0.44 | 7 to 11 | +1.36 | 2 of 8 | +1.50 |
| `disc_circle_veins_gt52um` | count | 6.4 ± 1.35 | HRF labels | 6.4 ± 1.4 | 8.5 ± 0.46 | 6 to 10 | +1.55 | 2 of 8 | +1.28 |
| `disc_circle_veins_gt78um` | count | 4.533 ± 0.915 | HRF labels | 4.533 ± 0.92 | 4.75 ± 0.56 | 2 to 7 | +0.24 | 2 of 8 | +0.51 |
| `widest_artery_um` | um | 118.5 ± 17.1 | HRF labels | 118.5 ± 16 | 119.9 ± 3.8 | 106.6 to 131.9 | +0.08 | 0 of 8 | +0.06 |
| `widest_vein_um` | um | 154.1 ± 19.8 | HRF labels | 154.1 ± 18 | 147.4 ± 5.2 | 126 to 176.7 | -0.34 | 0 of 8 | -0.26 |
| `crae_um` | um | 161.6 ± 16.9 | HRF labels | 161.6 ± 15 | 162.7 ± 4.6 | 145.7 to 178.7 | +0.06 | 0 of 8 | -0.04 |
| `crve_um` | um | 241.2 ± 25 | HRF labels | 241.2 ± 22 | 236.9 ± 9 | 199.3 to 282.6 | -0.17 | 0 of 8 | -0.21 |
| `avr` | ratio | 0.6713 ± 0.0408 | HRF labels | 0.6713 ± 0.041 | 0.6897 ± 0.017 | 0.6309 to 0.7548 | +0.45 | 1 of 8 | +0.33 |
| `disc_circle_alternation` | share | 0.765 ± 0.117 | HRF labels | 0.765 ± 0.12 | 0.9186 ± 0.019 | 0.8235 to 1 | +1.31 | 1 of 8 | +1.03 |
| `superior_vein_offset_dfd_at_0.25` | DFD | 0.6061 ± 0.173 | HRF labels | 0.6061 ± 0.17 | 0.4718 ± 0.051 | 0.3201 to 0.6911 | -0.78 | 0 of 8 | -0.47 |
| `inferior_vein_offset_dfd_at_0.25` | DFD | 0.6142 ± 0.204 | HRF labels | 0.6142 ± 0.2 | 0.4174 ± 0.056 | 0.2736 to 0.7788 | -0.97 | 0 of 8 | -0.47 |
| `superior_vein_offset_dfd_at_0.5` | DFD | 0.7653 ± 0.17 | HRF labels | 0.7653 ± 0.17 | 0.6849 ± 0.044 | 0.5634 to 0.9387 | -0.47 | 0 of 8 | -0.22 |
| `inferior_vein_offset_dfd_at_0.5` | DFD | 0.7373 ± 0.182 | HRF labels | 0.7373 ± 0.18 | 0.6665 ± 0.052 | 0.496 to 0.9647 | -0.39 | 0 of 8 | +0.13 |
| `superior_vein_offset_dfd_at_1.0` | DFD | 0.9618 ± 0.171 | HRF labels | 0.9618 ± 0.17 | 0.9604 ± 0.052 | 0.7311 to 1.107 | -0.01 | 0 of 8 | +0.07 |
| `inferior_vein_offset_dfd_at_1.0` | DFD | 0.8518 ± 0.178 | HRF labels | 0.8518 ± 0.18 | 0.8012 ± 0.047 | 0.6461 to 1.015 | -0.28 | 0 of 8 | +0.22 |
| `arcade_vein_caliber_um_at_0.25` | um | 132.8 ± 14.4 | HRF labels | 132.8 ± 13 | 143.2 ± 5.7 | 125.4 to 176.1 | +0.73 | 1 of 8 | +0.69 |
| `arcade_vein_caliber_um_at_0.5` | um | 125.5 ± 15 | HRF labels | 125.5 ± 14 | 131.9 ± 4.7 | 113.8 to 152 | +0.43 | 0 of 8 | +0.56 |
| `arcade_vein_caliber_um_at_1.0` | um | 111.3 ± 14.3 | HRF labels | 111.3 ± 13 | 118.1 ± 4.7 | 96.36 to 140.1 | +0.47 | 1 of 8 | +0.39 |
| `arcade_vein_caliber_um_at_1.5` | um | 101.1 ± 11.7 | HRF labels | 101.1 ± 11 | 99.74 ± 5.3 | 78.58 to 127.6 | -0.12 | 1 of 8 | -0.12 |
| `fovea_to_vessel_dfd` | DFD | 0.1045 ± 0.0199 | HRF labels | 0.1045 ± 0.02 | 0.1212 ± 0.0072 | 0.08647 to 0.1455 | +0.84 | 1 of 8 | +0.78 |
| `fovea_to_vessel_gt40um_dfd` | DFD | 0.2295 ± 0.0425 | HRF labels | 0.2295 ± 0.042 | 0.2728 ± 0.021 | 0.2083 to 0.3878 | +1.02 | 1 of 8 | +1.19 |
| `fovea_to_vessel_gt60um_dfd` | DFD | 0.3461 ± 0.0658 | HRF labels | 0.3461 ± 0.066 | 0.4419 ± 0.024 | 0.369 to 0.5415 | +1.46 | 3 of 8 | +1.95 |
| `raphe_crossings_gt40um` | count | 0 ± 1 | HRF labels (at most) | 0 ± 0 | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `raphe_crossings_all` | count | 2.4 ± 1.45 | HRF labels | 2.4 ± 1.5 | 1.625 ± 0.42 | 0 to 4 | -0.53 | 0 of 8 | -0.28 |
| `centreline_density_per_dfd` | DFD per DFD^2 | 9.431 ± 0.842 | HRF labels | 9.431 ± 0.84 | 10.8 ± 0.38 | 9.242 to 12.16 | +1.63 | 4 of 8 | +1.58 |
| `artery_share_of_length` | share | 0.4957 ± 0.0159 | HRF labels | 0.4957 ± 0.016 | 0.5051 ± 0.0069 | 0.4786 to 0.5334 | +0.59 | 1 of 8 | +0.40 |
| `artery_to_vein_spacing_dfd` | DFD | 0.07952 ± 0.00829 | HRF labels | 0.07952 ± 0.0083 | 0.07665 ± 0.0037 | 0.06084 to 0.09125 | -0.35 | 1 of 8 | -0.30 |
| `artery_vein_crossings` | count | 44.4 ± 8.31 | HRF labels | 44.4 ± 8.3 | 51.88 ± 3.4 | 33 to 63 | +0.90 | 1 of 8 | +0.91 |
| `same_type_crossings` | count | 0 ± 1 | anatomy | not measured | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `visible_anastomoses` | count | 0 ± 0.5 | anatomy | not measured | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `asymmetry_parent_gt78um` | ratio | 0.4267 ± 0.0625 | HRF labels | 0.4267 ± 0.063 | 0.2666 ± 0.0059 | 0.2356 to 0.2843 | -2.56 | 8 of 8 | -2.47 |
| `asymmetry_parent_52_78um` | ratio | 0.5454 ± 0.106 | HRF labels | 0.5454 ± 0.11 | 0.3718 ± 0.01 | 0.3215 to 0.4151 | -1.64 | 1 of 8 | -1.75 |
| `junction_area_ratio` | ratio | 1.148 ± 0.0637 | HRF labels | 1.148 ± 0.064 | 1.057 ± 0.0015 | 1.052 to 1.064 | -1.43 | 0 of 8 | -1.43 |
| `bifurcation_angle_deg` | degrees | 81.37 ± 3.06 | HRF labels | 81.37 ± 3.1 | 71.63 ± 0.75 | 68.69 to 74.38 | -3.19 | 8 of 8 | -3.05 |
| `side_branch_main_deviation_deg` | degrees | 13.09 ± 3 | HRF labels | 13.09 ± 3 | 8.867 ± 0.63 | 6.085 to 10.89 | -1.41 | 1 of 8 | -1.42 |
| `side_branch_deviation_deg` | degrees | 71.95 ± 5.46 | HRF labels | 71.95 ± 5.5 | 61.88 ± 0.46 | 60.03 to 64.26 | -1.84 | 1 of 8 | -1.82 |
| `junction_exponent_artery` | exponent | 2.65 ± 0.3 | literature | not measured | 3.232 ± 0.02 | 3.128 to 3.295 | +1.94 | 3 of 8 | +1.91 |
| `junction_exponent_vein` | exponent | 2 ± 0.3 | literature | not measured | 2.779 ± 0.026 | 2.624 to 2.853 | +2.60 | 8 of 8 | +2.63 |
| `run_between_junctions_dfd` | DFD | 0.1376 ± 0.0129 | HRF labels | 0.1376 ± 0.013 | 0.1135 ± 0.006 | 0.09539 to 0.1424 | -1.87 | 5 of 8 | -1.89 |
| `arc_over_chord_wide` | ratio | 1.011 ± 0.00484 | HRF labels | 1.011 ± 0.0048 | 1.004 ± 0.00039 | 1.003 to 1.005 | -1.48 | 0 of 8 | -1.49 |
| `arc_over_chord_thin` | ratio | 1.028 ± 0.00651 | HRF labels | 1.028 ± 0.0065 | 1.036 ± 0.0014 | 1.03 to 1.043 | +1.18 | 1 of 8 | +0.97 |

Four entries of the card have no target: crossings of the image horizontal temporal to the fovea
by vessels over 40 um (0.25 per eye, 0 or 1; HRF 0.4 ± 0.8) and by all labelled vessels (2.9;
HRF 4.6 ± 2.1), the number of junctions measured (215 per eye; HRF 129 ± 21) and the labelled
length in the field (453 mm, 392 to 514).

The eight eyes are a small sample for quantities that now vary between eyes as much as they do
between real eyes: the standard error of the mean is 9 um for the central retinal venular
equivalent and 0.02 DFD for the distance from the fovea to vessels over 60 um, and between 8 and
30 seeds one quantity changes class (the tortuosity of thin vessels comes within one tolerance).
The eight seeds also happen to be a wide draw of the caliber trait: the logarithms of their caliber
factors have a standard deviation of 0.079, where the trait has 0.053 in the population and the
30 seeds have 0.058; the summary of a report now says how wide a draw its eyes are. Read the
last column beside the mean of eight.

### 3.6 Results: image statistics

The same eight eyes, each drawn in the frame of a different photograph (01, 08, 15, 07, 14, 06,
13 and 05) by that photograph's labeller, so the spread between eyes includes the frames and
their labellers. The mean of **30 of the 31 statistics lies inside the range of the 15 real
eyes** with these 8 seeds, and of all 31 with the 30. The one outside is the number of junctions
per centreline length (4.37 against a real maximum of 4.30; 4.07 with thirty). With the numbers
that the engine had before its template round the fovea leaned ([model.md](model.md), section
4.2) the same eight seeds had all 31 inside, that one by 0.08, and other seeds had one or two
outside. Another eight seeds, 1 to 8, whose calibers happen to differ little, have two outside now,
the void heterogeneity (2.991 against a real maximum of 2.984) and the junctions per centreline
length (4.296 against 4.295), and in the anatomy scorecard 30, 14 and 5 quantities in the three
classes.

Inside the range, but one real standard deviation or more from the real mean: the distance
from the fovea to the nearest wide vessel (0.44 against 0.36 ± 0.07 DFD; 2 of 8 single eyes
outside the real range), centreline density (10.0 against 8.9 ± 0.8), the share of wide vessels
(0.16 against 0.19 ± 0.03), the caliber of the trunks 1.5 to 2.1 DFD from the disc (116 against
124 ± 7 um), the number of loops, the median void and void heterogeneity. With 30 seeds two are
left, the first and the last: wide vessels keep 0.48 DFD from the fovea, 1.6 real standard
deviations above the real mean, and 10 of 30 single eyes are outside the real range; and void
heterogeneity (the 95th percentile over the median of the distance from tissue to the nearest
centreline) is 2.94, 1.2 above it, against 2.60 to 2.98 in the real eyes.

That a mean is inside the range is a statement about means. A single simulated eye has 6.2
statistics outside the real range on average (2 to 11; 4.3 and 0 to 12 over 30 seeds). A real eye
held out of the reference has 3.7 (0 to 10). One of the eight eyes (103, with 11) has more
statistics outside than any real eye has; of the 30, two do (8675309 with 12 and 103 with 11), and
one has as many as the real eye with most (106). The eyes with most outside are those at the
ends of the model's caliber trait: thin ones are low in vessel area and trunk calibers and high
in voids, wide ones the reverse. Seed 103 has the thinnest
calibers of the thirty. Before the spread of the trait was
calibrated a single eye had 6.5 and 4.3 statistics outside (section 3.7).

`z` is the mean of the eight eyes minus the real mean, in real standard deviations.

| Statistic | Group | Unit | 15 real eyes, mean ± sd | Real range | Model, mean ± se | Model, range | z | Mean in real range | Eyes outside | z, 30 seeds | Eyes outside, 30 seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `vessel_area_share` | density | share of field | 0.1067 ± 0.01 | 0.08905 to 0.1215 | 0.1097 ± 0.0043 | 0.08696 to 0.1275 | +0.29 | yes | 2 of 8 | +0.09 | 5 of 30 |
| `centreline_density_per_dfd` | density | DFD per DFD^2 | 8.939 ± 0.76 | 7.268 to 10.33 | 10.03 ± 0.46 | 7.406 to 11.51 | +1.43 | yes | 5 of 8 | +0.69 | 7 of 30 |
| `mean_caliber_um` | caliber | um | 56.64 ± 4.2 | 48.23 to 63.54 | 53.91 ± 1.8 | 47.22 to 61.49 | -0.65 | yes | 1 of 8 | -0.46 | 1 of 30 |
| `caliber_p50_um` | caliber | um | 47.34 ± 8.4 | 41.6 to 58.83 | 45.91 ± 2.8 | 41.6 to 58.83 | -0.17 | yes | 0 of 8 | +0.07 | 0 of 30 |
| `caliber_p90_um` | caliber | um | 109.9 ± 13 | 93.02 to 124.8 | 106.2 ± 5.1 | 93.02 to 124.8 | -0.30 | yes | 0 of 8 | -0.54 | 0 of 30 |
| `caliber_p99_um` | caliber | um | 158 ± 8.9 | 150 to 171.5 | 151 ± 4.3 | 131.6 to 176.5 | -0.78 | yes | 2 of 8 | -0.10 | 3 of 30 |
| `one_pixel_share` | caliber | share of centreline | 0.5246 ± 0.051 | 0.446 to 0.6256 | 0.5398 ± 0.022 | 0.4254 to 0.6054 | +0.30 | yes | 1 of 8 | -0.00 | 3 of 30 |
| `wide_share` | caliber | share of centreline | 0.1923 ± 0.033 | 0.1283 to 0.2628 | 0.159 ± 0.014 | 0.1031 to 0.2344 | -1.01 | yes | 2 of 8 | -0.94 | 4 of 30 |
| `components_per_dfd2` | drawing | per DFD^2 | 14.57 ± 7.7 | 1.501 to 28.68 | 15.03 ± 1.3 | 10.14 to 22.04 | +0.06 | yes | 0 of 8 | -0.24 | 0 of 30 |
| `small_component_share` | drawing | share of vessel pixels | 0.02129 ± 0.012 | 0.001809 to 0.04465 | 0.02222 ± 0.0029 | 0.01171 to 0.03575 | +0.08 | yes | 0 of 8 | -0.27 | 0 of 30 |
| `free_ends_per_dfd` | topology | per DFD | 5.401 ± 1.6 | 2.868 to 8.384 | 5.651 ± 0.24 | 4.793 to 6.913 | +0.16 | yes | 0 of 8 | -0.21 | 2 of 30 |
| `junctions_per_dfd` | topology | per DFD | 3.762 ± 0.36 | 3.001 to 4.295 | 4.373 ± 0.25 | 2.885 to 5.273 | +1.71 | no | 7 of 8 | +0.85 | 13 of 30 |
| `terminal_branch_share` | topology | share of branches | 0.4429 ± 0.021 | 0.4103 to 0.478 | 0.4404 ± 0.0047 | 0.4209 to 0.4552 | -0.12 | yes | 0 of 8 | -0.10 | 1 of 30 |
| `loops_per_dfd2` | topology | per DFD^2 | 4.754 ± 0.99 | 3.225 to 6.939 | 6.245 ± 0.61 | 3.091 to 8.495 | +1.51 | yes | 5 of 8 | +0.76 | 10 of 30 |
| `single_tree_cycles_per_junction` | topology | per junction | 0.01047 ± 0.014 | 0 to 0.04545 | 0.003451 ± 0.00087 | 0 to 0.00738 | -0.51 | yes | 0 of 8 | -0.63 | 0 of 30 |
| `fovea_to_vessel_dfd` | layout | DFD | 0.1098 ± 0.019 | 0.08753 to 0.1672 | 0.1218 ± 0.0077 | 0.08405 to 0.1517 | +0.64 | yes | 1 of 8 | +0.93 | 3 of 30 |
| `fovea_to_wide_vessel_dfd` | layout | DFD | 0.3619 ± 0.072 | 0.2767 to 0.5355 | 0.4377 ± 0.044 | 0.2926 to 0.6427 | +1.05 | yes | 2 of 8 | +1.62 | 10 of 30 |
| `papillomacular_wide_per_dfd` | layout | DFD per DFD^2 | 0.1512 ± 0.27 | 0 to 0.948 | 0.0278 ± 0.021 | 0 to 0.1708 | -0.46 | yes | 0 of 8 | -0.51 | 0 of 30 |
| `wide_vertical_share_at_disc` | layout | share | 0.8396 ± 0.074 | 0.6701 to 0.9639 | 0.8683 ± 0.027 | 0.7535 to 0.9716 | +0.39 | yes | 1 of 8 | +0.60 | 5 of 30 |
| `layout_correlation` | layout | correlation | 0.7522 ± 0.09 | 0.5493 to 0.8731 | 0.7582 ± 0.017 | 0.6879 to 0.825 | +0.07 | yes | 0 of 8 | +0.20 | 0 of 30 |
| `trunk_caliber_um_0.2_0.5dfd` | layout | um | 164.9 ± 12 | 141.2 to 180.3 | 161.5 ± 6.3 | 139.4 to 188 | -0.28 | yes | 3 of 8 | +0.00 | 6 of 30 |
| `trunk_caliber_um_0.5_1.0dfd` | layout | um | 149.3 ± 11 | 135.5 to 179.1 | 143.3 ± 4.1 | 128.1 to 164.9 | -0.53 | yes | 2 of 8 | -0.54 | 6 of 30 |
| `trunk_caliber_um_1.0_1.5dfd` | layout | um | 135.1 ± 7.7 | 124 to 151 | 132.7 ± 3.9 | 119.7 to 157 | -0.33 | yes | 3 of 8 | -0.37 | 4 of 30 |
| `trunk_caliber_um_1.5_2.1dfd` | layout | um | 124.3 ± 7 | 111.5 to 135.9 | 116.2 ± 4.3 | 95.76 to 128.6 | -1.15 | yes | 2 of 8 | -0.81 | 8 of 30 |
| `void_median_dfd` | voids | DFD | 0.0271 ± 0.0023 | 0.02262 to 0.03204 | 0.0248 ± 0.0014 | 0.02119 to 0.0332 | -1.00 | yes | 3 of 8 | -0.34 | 8 of 30 |
| `void_p95_dfd` | voids | DFD | 0.07569 ± 0.0066 | 0.06595 to 0.08885 | 0.07245 ± 0.0038 | 0.06122 to 0.09464 | -0.49 | yes | 3 of 8 | +0.22 | 10 of 30 |
| `void_max_dfd` | voids | DFD | 0.1446 ± 0.016 | 0.1138 to 0.1686 | 0.1415 ± 0.0077 | 0.1141 to 0.1762 | -0.19 | yes | 1 of 8 | +0.50 | 8 of 30 |
| `void_heterogeneity` | voids | ratio | 2.795 ± 0.12 | 2.6 to 2.984 | 2.925 ± 0.03 | 2.828 to 3.045 | +1.13 | yes | 3 of 8 | +1.21 | 8 of 30 |
| `wide_turning_deg` | course | degrees | 11.75 ± 2.6 | 8.231 to 17.04 | 10.29 ± 0.86 | 6.168 to 13.91 | -0.56 | yes | 1 of 8 | -0.48 | 4 of 30 |
| `branch_tortuosity_median` | course | ratio | 1.017 ± 0.0041 | 1.011 to 1.026 | 1.017 ± 0.00067 | 1.015 to 1.021 | +0.08 | yes | 0 of 8 | +0.01 | 0 of 30 |
| `hairpin_share` | course | share of branches | 0.002626 ± 0.0027 | 0 to 0.009009 | 0.00137 ± 0.00056 | 0 to 0.004107 | -0.46 | yes | 0 of 8 | -0.40 | 0 of 30 |

**What neither scorecard shows: the trunks nasal of the disc.** The readings of this part are of the
thirty eyes that the engine grew before its template round the fovea leaned ([model.md](model.md),
section 4.2), which does not act there. Read again on the eyes as they are, across the line of the
table below, the widest artery is 72 ± 6 um, the widest vein 85 ± 9 um and 1.0 vessels are wider
than 83 um. `layout_correlation` is inside
the real range (0.77 ± 0.05 in the 30 drawings of section 3.4 against 0.75 ± 0.09), and the map
that it is computed from still differs from the map of the real eyes by region. The map holds
the label into which a square of 4 working pixels fits (`structure.LAYOUT_OPENING_PX`): a vessel
at least 83 um wide where it runs along the rows or the columns of the image, and up to 118 um
wide where it runs obliquely. In its three columns nasal of the disc, 0.3 to 0.5 DFD nasal of
the disc centre, the 30 drawings hold 1.4 ± 1.3 % of the imaged area and the 15 real masks
5.0 ± 1.9 %: 0.28 of the real density, and 23 of the 30 drawings hold less than any real mask.
At its temporal end, from 1.3 DFD temporal of the fovea, the drawings hold 0.26 of the real
density, and between the two ends 0.96. A correlation over the whole map does not show that:
over the 30 eyes the statistic does not go with what the map holds nasally (r = -0.11). The
ratio is that of a threshold. Of all label, the nasal columns of the drawings hold 0.93 of what
those of the real masks hold; of label into which a square of 3 pixels fits (62 um), 0.87; of
label into which one of 5 fits (104 um), 0.12. The vessels are there, and thinner.

The calibers were read where no drawing comes in: on the 30 node tables with the functions by
which the anatomy scorecard reads a network (labelled vessels, label widths, strokes of one type
that overlap as one: `anatomy.line_crossings`, `anatomy.overlapping_as_one`), and on the labels
of the 15 real eyes with the one by which it reads a label (`anatomy.tree_crossings`; section
3.1), across a line that is not one of its stations. The line lies 0.3 DFD nasal of the disc
centre, at right angles to the disc-fovea axis, and is read to 0.65 DFD on either side of the
axis; every one of the 15 photographs images that stretch. Calibers in um carry the 5 % of the
image scale; the ratios of the fifth row do not.

| Across that line, per eye | 30 node tables | Labels of the 15 real eyes |
|---|---|---|
| Labelled vessels | 10.1 ± 1.9 | 10.1 ± 1.3 |
| of them wider than 52 um; than 83 um; than 104 um | 6.8; 1.0; 0.03 | 5.7; 3.0; 1.6 |
| Widest artery, um | 73 ± 6 (64 to 84) | 96 ± 12 (74 to 112) |
| Widest vein, um | 85 ± 9 (68 to 105) | 113 ± 16 (78 to 146) |
| Widest artery; widest vein, over the widest of its kind that the eye has on the scorecard's circle round the disc | 0.61 ± 0.04; 0.57 ± 0.04 | 0.81 ± 0.08; 0.74 ± 0.11 |
| Vessels wider than 83 um that cross within 0.15 DFD of the axis; further from it | 0.3; 0.7 | 0.3; 2.7 |

As many labelled vessels run to the nasal side as in a real eye, and they are nearly alike in
caliber where about three of a real eye's are trunks. Twelve of the 15 real eyes have a nasal
artery wider than that of any of the 30 simulated eyes, and eleven a wider vein. The real trunks
cross the line more than 0.15 DFD above or below the axis; nearer to it the node tables and the
labels have as many wide vessels. On eight lines 0.2 to 0.6 DFD nasal of the disc centre the
widest artery of the node tables is 0.74 to 0.82 of that of the labels and the widest vein 0.74
to 0.83, 0.78 in the mean of the eight for both, as the functions read the two sides; the line
of the table is among those on which they differ most, and the rim of the field cuts the lines
beyond it in one to four of the photographs.

Three things about these readings. First, in two labels the functions read the patch in which an
artery and a vein cross where the line crosses a vessel beside it: the widest artery of mask 12
reads 139 um where the artery is 96 um wide, and the widest vein of mask 06 reads 123 um where the
vein is 105 um wide. The table has the two as they are beside the patch (in mask 12 another
artery, of 104 um, is then the widest on the line); as the functions read them, the real eyes have
98 ± 16 and 114 ± 16 um. A third vessel on the line is read so, an artery of mask 06 that is 52 to
55 um wide beside its patch and reads 79 um; it is not the widest. The counts of the table are as
the functions read them: with the artery of mask 12 as it is beside its patch, 1.5 vessels would
be wider than 104 um. Section 3.1 says how often the curves of the scorecard are read so, and what
that moves. Second, the 30 eyes drawn as artery/vein labels by the observation model, each in the
frame that the report gives it, and read as the real labels are, have 73 ± 6 and 86 ± 9 um, 0.1 ±
1.4 and 1.3 ± 2.8 um from their node tables: neither the drawing nor the reading of a label makes
the difference. Third, the anatomy scorecard holds a trace of it inside a tolerance. Of the
arteries wider than 78 um that cross the circle round the disc, 3.4 against 4.4 with these thirty
eyes (3.6 with those of section 3.5), 1.0 against 2.2 cross it on the nasal side of the disc
centre and 2.4 against 2.2 on the temporal side; of the veins wider than 78 um, 2.5 against 2.6
and 2.6 against 1.9.

Nor does the model of the labeller make the difference in the map. With the rule of the rim or
the rule of the cup switched off, with the labeller pooled over the masks, and with every vessel
drawn whatever its caliber, the 30 drawings hold 1.4 to 1.7 % in the nasal columns; each eye
drawn in each of the 15 frames, 1.3 to 2.0 % in the mean of a frame; and with the lumen of every
vessel beyond 0.2 DFD nasal of the disc centre made a fifth wider in the node tables, the same
drawings hold 4.6 %, 0.92 of what the real masks hold.

At the temporal end of the map the calibers differ less than the map does. Across a line 1.3 DFD
temporal of the fovea, read to 0.8 DFD on either side of the axis, the widest artery is
67 ± 6 um against 73 ± 19 and the widest vein 74 ± 9 um against 83 ± 23, and 10.7 labelled
vessels cross against 7.9, 0.2 of them wider than 83 um against 0.8: more vessels, and fewer
just above the width that the map counts. That end was not examined further.

**Where the thin nasal trunks come from, as far as it was followed.** A caliber of the model is
a function of the flow of the vessel, and the flow is the demand of the tissue beyond it
([model.md](model.md), section 5.2). The same 30 seeds were grown again with settings changed
and read on the same line; these runs are not part of the package. A setting of the growth makes
every seed another eye: seed by seed, the difference between such a run and the default one has
a standard error of about 1 um for the artery and 1.5 um for the vein.

| Setting | Widest nasal artery; vein, um |
|---|---|
| The default model | 73; 85 |
| No template of directions nasal of the disc (`fibre_gain` 0) | 74; 86 |
| The plexus held back more strongly and further out on the nasal side of the disc (`polar_bias_nasal` 0.85, `polar_reach_nasal` 5 mm) | 73; 85 |
| No planned twigs to the nasal rim (`nasal_twigs` (0, 0)) | 74; 85 |
| Nasal main branches that cross the rim 20 degrees from the pole instead of 42 (`exit_nasal` (20, 10)) | 74; 85 |
| One vessel of each system to each pole, its division grown (`division_apart` 0, `division_fork` 0) | 73; 86 |
| No fall of demand nasal of the disc (`nasal_fall` (2.2, 4.6, 0)) | 75; 88 |
| Full demand in the far periphery and no fall towards it (`periphery_demand` 1); `artery_trunk` (228.8, 113), `vein_trunk` (286, 150) | 80; 93 |
| A retina of the real area (`retina_radius` 19.6 mm); `artery_trunk` (222, 113), `vein_trunk` (277.5, 150) | 81; 93 |
| The real area and no fall of demand at all (the three settings above); `artery_trunk` (345.1, 113), `vein_trunk` (431.4, 150) | 88; 105 |
| Labels of the 15 real eyes | 96; 113 |

Of what was tried, only the demand of the retina beyond them moves the nasal trunks. The retina
of the model is a disc of 804 mm^2, and a real one has 1,204 ± 184 mm^2 (46 donor eyes;
Panda-Jonas et al. 1994). With a disc of 1,207 mm^2 an eye asks for 792 mm^2 instead of 570.
With the flows of the two trunk anchors of the caliber law raised by the same factor, so that
the trunks at the disc keep their calibers, its widest nasal artery and vein are 81 and 93 um:
about a third and a quarter of the way to the real ones. With no fall of demand as well, towards
the periphery or nasal of the disc (1,230 mm^2), they are 88 and 105 um. A part of both is the
caliber law and not the flow: raising the trunk anchors alone makes the law flatter (exponents
of 3.90 and 3.43 in the first run and of 4.18 and 3.66 in the second, where the shipped law has
3.69 and 3.25), and with every anchor raised alike, which keeps the exponents, the two runs have
80 and 90 um and 85 and 101 um. The second run is no repair. It has 6.7 veins wider than 78 um
at the disc, where the first run has 6.0, the default eyes have 5.1 and the labels 4.5; on the
nasal line 3.8 vessels wider than 83 um and 0.9 wider than 104 um, where the labels have 3.0 and
1.6; and a demand without the two falls, which were fitted to the vessel density of the labels
(model.md, sections 4.2 and 4.9). Whether real nasal trunks are wide because the retina beyond
them is large was not examined, and what gathers the nasal flow of a real eye into about three
trunks, where the model shares it out among vessels of like caliber, was not found.

### 3.7 The spread between eyes

With the engine that the package held first, that of the third panel (section 4.7), the simulated
eyes were more alike than real eyes: every eye had the same thinnest vessel, the central retinal
equivalents varied by 2 to 3 um between seeds where they vary by 15 and 22 um between real eyes,
and a sheet of several seeds showed one eye in variations. Every eye now has traits of its own
([model.md](model.md), section 4.1). The standard deviation between the 30 simulated eyes of
section 3.4, as a fraction of that between the 15 real eyes, with that first engine in brackets:

| Quantity | sd simulated / sd real |
|---|---|
| Area ratio at junctions | 0.09 [0.09] |
| Asymmetry of junctions, parents 52 to 78 um; over 78 um | 0.21 [0.14]; 0.31 [0.28] |
| Arc over chord of wide vessels | 0.24 [0.13] |
| Angle at which side branches leave; by which they bend their trunk | 0.30 [0.32]; 0.48 [0.34] |
| Widest artery; widest vein | 0.48 [0.22]; 0.75 [0.34] |
| Angle between daughters | 0.64 [0.56] |
| Central retinal arteriolar and venular equivalents; their ratio | 0.65 [0.16]; 0.98 [0.13]; 0.97 [0.25] |
| Calibers of the arcade veins at four stations | 0.75 to 1.17 [0.34 to 0.71] |
| Number of trunks at the disc, by class | 0.60 to 1.74 [0.55 to 1.42] |
| Position of the arcade veins | 0.80 to 1.05 [0.80 to 1.02] |
| Spacing of arteries and veins | 0.99 [0.41] |
| Unbranched runs | 1.06 [0.60] |
| Labelled centreline density | 0.99 [0.55] |
| Artery-vein crossings | 1.22 [0.77] |
| Distance from the fovea to vessels over 60 um; over 40 um | 1.20 [1.23]; 1.22 [0.86] |

The median over the 41 quantities that are measured on the labels and differ between the real
eyes is 0.89 [0.60]; over the eight eyes of the report it is 0.91 [0.61]. Between the 30 seeds
the central retinal arteriolar equivalent has a standard deviation of 10 um (real 15), the
venular one of 21 um (22) and their ratio of 0.039 (0.041), and the thinnest vessel of an eye
is 7.3 to 9.6 um wide. Over the 31 image statistics of the 30 drawings the median ratio is
1.00. Drawn in the same way, the eyes of that first engine give 0.94: between drawings the
labellers of the frames make most of that spread. When one labeller pooled over the masks
drew every frame, as the package did then (section 2.3), they gave 0.70.

**Junctions are still alike.** What is read at junctions (the area ratio, the asymmetry of the
daughters, the angles of side branches and of daughters) varies a tenth to two thirds as much
as between real eyes, and the straightness of wide vessels a quarter as much. The model has one
caliber law and one rule for the angles of a fork in every eye.

**The caliber trait was calibrated on drawings**, of eyes that the engine grew before its template
round the fovea leaned; that has not been done again. The caliber of an eye is one factor on every
lumen diameter, and `eye_caliber_sd` is the standard deviation of its logarithm between eyes.
It was first set to 0.07, the spread of trunk calibers between the real eyes
([model.md](model.md), section 5.2), and the eyes of the fourth panel were grown with that
value. What the same factor does to the twigs at a labeller's visibility threshold was found
afterwards, by that panel (section 4.8) and by the evaluation of that state. The factor moves a
large population of twigs across the threshold, so an eye of thin calibers was drawn sparse and
one of wide calibers heavy: the 30 drawings covered 8.2 to 14.1 % of the field, 7 of them
outside the 8.9 to 12.2 % of the real masks, their vessel area varied 1.4 times as much as
between the real masks, and a single eye lay outside the real range on 4.3 of the 31
statistics (6.5 in the eight eyes of the report).

A drawing differs from another for two reasons, the eye and the labeller of its frame, and the
labellers alone give 0.4 of the real standard deviation of vessel area (section 2.3). The
spread of the trait has to supply the rest and no more. It was calibrated to 0.055 on 60 eyes
whose seeds (1001 to 1060) are not among those of the scorecards (one of them, 1013, is an eye
of the fourth panel), each drawn in the frame that `vnv_report` would give it, so that every
frame is used four times, and measured by the functions that measure the real masks and
labels (`structure.image_statistics` and `anatomy.label_card`; the scripts that ran them are
not part of the package). Between the two columns only the factor of each eye differs; trees,
flows and landmarks are the same.

| Between the 60 drawings, standard deviation over that between the 15 real eyes | Spread 0.07 | Spread 0.055 |
|---|---|---|
| Vessel area (real 10.7 ± 1.0 % of the field; mean of the drawings 10.8 % in both columns) | 1.14 | 0.95 |
| Drawings whose vessel area is outside the range of the real masks | 9 of 60 | 7 of 60 |
| Central retinal arteriolar equivalent, read on the drawing as on a real label | 0.79 | 0.64 |
| Central retinal venular equivalent | 0.93 | 0.80 |
| Ratio of the two equivalents | 0.94 | 1.00 |
| Widest artery; widest vein at the disc | 0.63; 0.78 | 0.53; 0.71 |
| Caliber of the trunks in the four annuli of the image statistics, from the disc outwards | 1.53, 1.00, 1.25, 1.47 | 1.43, 0.92, 1.07, 1.36 |
| Centreline density | 1.70 | 1.61 |
| Junctions per centreline length | 1.68 | 1.56 |
| Loops | 2.25 | 2.12 |
| Distance from the fovea to the nearest vessel | 1.58 | 1.53 |

The table is as the package reads the 60 drawings now. When the spread was calibrated, the
widths of labels were read by the distance transform and unassigned label was counted in both
trees, on the drawings and on the real labels alike (section 3.1 says what was wrong with that).
Read so, the venular equivalent of the drawings varied 1.05 times as much as that of the real
labels at 0.07 and 0.91 times at 0.055, the arteriolar one 0.77 and 0.62 times, their ratio 1.00
and 0.92 times and the widest vein 1.16 and 1.17 times. A second reading took the stroke under
the middle of a run, and with it a branch for its vessel in two of the real eyes (section 3.1):
it had the venular equivalent of the drawings at 0.84 and 0.71 of the real spread and the ratio
at 0.76 and 0.78, because the real spread of both was too wide by one misread eye. In the
calibers that are read at the disc, the present reading differs from it in three real eyes
(masks 04, 08 and 09) and in 34 of the 240 drawings of the two sets. That runs which a pixel
of background splits are one crossing (section 3.1) moved no caliber, of a drawing or of a real
eye: it took one to four vessels from the arteries or the veins counted at the disc in 28 of
the 240 drawings, as it took three veins from two of the real eyes. The rows that are read on
the working image, the vessel area on which the spread was calibrated among them, are within
0.01 of what they were then: the field of view in its analytic form and the corrected rule of
the rim do not move them. A width that is read too wide beside the patch of a crossing
(section 3.1) is read so on drawings too, though not as often: read beside the patches on both
sides, the rows of the right-hand column that are read on labels move by 0.03 at most, but for
the widest vein, which has about 0.8 for 0.71. In the first table of this section only the real
side is read on labels. What that moves was read with the eyes of before the template leaned, for
which the table had 0.77 for the widest vein, 0.99 and 1.03 for the venular equivalent and the
ratio of the two, 0.73 to 0.99 for the arcade veins and 1.66 for the veins wider than 78 um: with
the 25 crossings of section 3.1 as wide as their vessels it would have had about 0.85, 1.03 and
1.10, 0.73 to 1.13 and 1.82; the arteriolar equivalent and the widest artery would have moved by
0.02 at most, and the median over the 41 quantities stayed 0.89.
Of what follows, the second set as `vnv_report` pairs eyes and frames was measured again in the
same way, at 0.10 without the reading of labels. What is said of all 900 pairings, of the window
of spreads, of a spread of 0 and of eyes without the traits of the macula is as it was measured
for the calibration.

In this set the thin eyes happened to fall on labellers with low thresholds a little more often
than chance would have it (the caliber factors correlate with the thresholds of their frames
at +0.21), which hides some of the spread. A second set of 60 eyes, with seeds that had not
been used before, each grown independently at both values and drawn in every one of the 15
frames, gave this. As `vnv_report` pairs eyes and frames, the vessel area varied 1.14 times as
much as between the real masks at 0.07 and 0.97 times at 0.055. Over all 900 pairings of an
eye with a labeller it varied 1.17 and 1.00 times as much, and 20.8 % of the drawings at 0.07
and 13.7 % at 0.055 lay outside the range of the real masks (at 0.055, 5.9 % below it and
7.8 % above); of the 15 real eyes, 2 lie outside the range of the other 14, which is 13.3 %.
The mean did not move (10.8 % of the field at both values). Any spread from 0.048 to 0.059
keeps the standard deviation of the vessel area within 10 % of the real one by every reading
of the two sets; 0.055 is a choice within that window, and the real standard deviation itself
rests on 15 eyes.

That change was one default. A seed was the same eye after it as before it, tree, flows, landmarks
and every other trait, with each lumen diameter multiplied by one number. Because the paths depend
on the calibers, the courses moved with that: 99 % of the nodes of an eye by less than 0.015 mm,
single ones by up to 0.3 mm (60 eyes). With `eye_caliber_sd` 0.07 and the numbers that
[model.md](model.md), section 4.2, gives for the engine before, the package grows the eyes that the
fourth panel saw. The spread of the vein trait (`eye_vein_to_artery_sd` 0.06) was left as it
was: the ratio of the two equivalents varies 1.00 and 1.10 times as much between the drawings of
the two sets as between the real labels, and a third as much on networks without the trait.

What the calibration left, and a spread cannot mend:

- **The arteriolar trunks now differ less than real ones.** Within one frame the vessel area
  of a drawing goes as the caliber factor to the power 1.3 to 1.6: the widths give 1.0 and the
  twigs that cross the threshold the rest. Among the 15 real eyes it goes as the level of
  their trunk calibers to the power 1.01 ± 0.15. One factor on every diameter therefore cannot
  give the real spread of vessel area and of trunk calibers at once. At 0.055, read on the
  drawings of the two sets, the arteriolar equivalent varies 0.64 and 0.65 times as much as
  between the real labels and the widest artery 0.53 and 0.61 times; the venular equivalent
  varies 0.80 and 0.85 times as much and the widest vein 0.71 and 0.74 times. The veins are
  nearer to the real spread because their calibers carry the vein trait as well. On the
  networks of the 30 eyes the equivalents vary 0.65 and 0.98 times as much and the widest
  vessels 0.48 and 0.75 times. At 0.07 the arteriolar equivalent of the drawings had 0.79 and
  0.81 of the real spread and the venular one 0.93 and 0.96. At 0.10 the arteriolar equivalent
  of the networks of the second set has the real spread (1.04 times it; the venular one 1.15
  times), and the vessel area of their drawings varies 1.5 times as much as between the real
  masks, with 20 of 60 drawings outside their range. A factor that acts on trunks more than
  on twigs, or on arteries apart from veins, would be a rule of the engine; it has none. As the
  image statistics read them, the calibers of the trunks next to the disc still vary 1.4 times
  as much as in the real masks, and 1.2 times with no caliber trait at all; those beyond 1.5 DFD
  from the disc vary 1.3 to 1.4 times as much.
- **Sparse and heavy drawings are rarer, not gone.** The 30 drawings of section 3.4 cover
  8.6 to 13.5 % of the field, with 5 outside the real range, and their vessel area varies 1.2
  times as much as between the real masks: those 30 seeds are a somewhat wide draw of the
  trait, as the eight of the report are a very wide one (section 3.5). Eight eyes drawn in all
  15 frames cover 8.3 to 14.5 %, from 8.9 % in the mean of an eye with a factor of 0.92 to
  13.6 % for one with 1.11. In the second set of 60 eyes the thinnest fifth of the eyes still
  has 28 % of its drawings below the real minimum (41 % at 0.07) and the widest fifth 24 %
  above the real maximum (41 %). The two sparse tiles of the fourth panel, drawn again in the
  frames of the panel with the calibrated spread, covered 8.5 % of the field (seed 1013 as 02_h;
  8.2 % at 0.07) and 8.2 % (seed 161807 as 03_h; 7.9 %), against a real minimum of 8.9 %. What makes
  such a drawing sparse is not the eye alone. Over the frames the vessel area of a drawing
  falls with the threshold of its labeller, as about its power -0.4, whereas the real mask of
  the frame with the highest threshold, 03_h, is the heaviest of the 15. Either the tree has
  too much of its length just at the calibers where labellers stop, or the thresholds of the
  frames overstate how much the labellers differ; which of the two it is has not been
  examined.
- **What a label shows of the tree still varies too much, and not because of the trait.** In
  the 30 drawings the centreline density, the junctions per length, the median void and the
  distance from the fovea to the nearest wide vessel vary 1.6 times as much as between the real
  masks, and loops 2.0 times. One and the same network drawn by the 15
  labellers already has a standard deviation of centreline density of 0.8 to 1.2 DFD per
  DFD^2, where the 15 real eyes together have 0.76, and with `eye_caliber_sd` 0 the first set
  of 60 drawings still varied 1.5 times as much as the real masks in centreline density, 1.45
  times in junctions and 1.7 times in loops.
- **The vessel-free centre.** The distance from the fovea to the nearest drawn vessel varied
  1.5 to 1.7 times as much as in the real masks, at either spread (1.2 times in the 30 drawings of
  the eyes of now). The size of the avascular
  zone, a trait of its own, is a part of that: with the same zone in every eye
  (`faz_radius_sd` 0) the ratio fell from 1.58 to 1.50 in the first set of 60 eyes and from
  1.62 to 1.21 in the second, and stayed above 1 in both. Which twig beside the zone is wide
  enough to be drawn decides the rest. The spreads of the zone and of the demand of the macula
  were left as they were, because no value of either gives the real spread and because a
  change to a spread of growth makes every seed another eye.
- **No panel has judged it.** The calibration is a fit of one parameter to one quantity of a
  scorecard, which is what section 5 warns about. It was made on eyes that are not those of
  the scorecards, was repeated on a second set, and leaves every tree as it was; but whether
  the calibrated eyes look more like real eyes has not been put to a panel. The fourth panel
  saw the eyes with the spread of 0.07 (section 4.8).

### 3.8 What the refinement before the fourth panel did to the scorecards

"The engine of this package" is in this section the one that the fourth panel judged, with the
calibrated spread, before its template round the fovea leaned and its watersheds moved together
([model.md](model.md), section 4.2). What that change did is in the sections 3.5 and 3.6 beside the
last column here: 31 / 15 / 3 and 32 / 14 / 3 quantities in the three classes, 30 and 31 of 31 means
inside the real range, and 6.2 and 4.3 statistics outside it for an eye.

The engine of this package is a refinement of the one that the package held before it;
section 4.7 says what was changed and why. Both were evaluated on the same seeds, the
refinement twice: as the fourth panel saw it, with the caliber spread of 0.07, and as it is
packaged, with the calibrated spread of 0.055 (section 3.7). The table gives all three as the
scorecards and the observation model read them now: the node tables of the two earlier states
were kept, and were drawn and measured again. The engine before had first been drawn by the
observation model of its time, in which one labeller pooled over the masks drew every frame
(section 2.3); read so, and with the targets as they were then, it had 34 / 11 / 4 and
36 / 9 / 4 quantities in the three classes, 30 of 31 means inside the real range, and 2.9 and
3.0 statistics outside the real range per eye.

| | Engine before | The refinement as panel 4 saw it | Engine of this package |
|---|---|---|---|
| Anatomy, 8 seeds: quantities within one tolerance / one to two / beyond two | 33 / 12 / 4 | 31 / 15 / 3 | 32 / 13 / 4 |
| The same, 30 seeds | 34 / 11 / 4 | 31 / 14 / 4 | 32 / 13 / 4 |
| Image statistics with their mean inside the real range, 8 seeds; 30 seeds | 29 of 31; 30 of 31 | 31 of 31; 31 of 31 | 31 of 31; 31 of 31 |
| Statistics outside the real range per eye, 8 seeds (a real eye held out: 3.7) | 4.0 (2 to 6) | 6.5 (0 to 13) | 6.1 (0 to 13) |
| The same, 30 seeds | 3.8 (1 to 8) | 4.3 (0 to 13) | 3.6 (0 to 10) |
| Spread between 30 eyes over the real spread, median: network quantities; image statistics | 0.60; 0.94 | 0.92; 0.96 | 0.89; 0.95 |

Closer to its target now (deviation of the mean of eight eyes in tolerances, before and now):
artery-vein crossings (+1.70, +0.43: 58.5 and 48.0 against 44.4), the spacing of arteries and
veins (-1.29, +0.08), the distance from the fovea to vessels over 40 um (+1.15, +0.50) and to
the nearest labelled vessel (+0.60, +0.14), unbranched runs (-2.13, -1.84), the asymmetry of
junctions with parents of 52 to 78 um (-1.98, -1.77) and the superior arcade vein next to the
disc (-1.04, -0.77); and the two image statistics whose mean was outside the real range: void
heterogeneity (3.07, 2.90, against 2.80 ± 0.12 and a real maximum of 2.98; with 30 seeds
3.08, 2.89) and, with eight seeds, the junctions per centreline length (4.39, 4.21, against
a real maximum of 4.30).

Further from its target now: the number of veins at the disc, in all and wider than 31 and
than 52 um (+0.70, +1.26; +0.35, +1.81; +0.26, +1.18), the alternation of arteries and veins
round the disc (+0.51, +1.29), the ratio of the two central equivalents (-0.01, +0.42), the
distance from the fovea to vessels over 60 um (+1.37, +2.06; with 30 seeds +1.17, +2.55),
labelled vessels across the raphe (+0.50, +0.93), the tortuosity of thin vessels (+0.25,
+1.05), the angle between daughters (-2.60, -3.04) and the two angles of side branches
(-1.35, -1.56 and -1.30, -1.53). The junction exponents and the asymmetry at the largest
junctions hardly moved.

By these diagnostics the refinement is neither an improvement nor a step back. One or two
fewer quantities lie within one tolerance of their target than before (32 against 33 with
eight seeds, 32 against 34 with thirty), and the means of two image statistics came inside the
real range. A single eye falls outside the range of
real eyes on more image statistics with the eight seeds of the report (6.1 against 4.0; a real
eye held out, 3.7), which are a wide draw of a trait that the engine before did not have, and
on about as many with thirty (3.6 against 3.8); the calibration of the caliber spread took
back what the trait had cost here (the last two columns). What the refinement bought is eyes
that differ from each other: in the median of what is read on the networks, 0.89 times as
much as real eyes do, where they had differed 0.60 times as much. It also bought 0.7 points of
realism over its base in the fourth panel (section 4.8), which saw it with the wider spread.
The two readings do not conflict. The scorecard counts what was built into it: the faults that
the refinement was aimed at, a bar of trunk across the disc, rails, and one eye in variations,
are not among its 49 quantities, while the new nerve head, which the judges still fault first,
costs it three counts of veins at the disc and the alternation round it.

### 3.9 The capillary beds: measurements on a network (`vnv/capillary_anatomy.py`, `vnv/capillary_report.py`)

The scorecards above read the arterioles and venules of the node table. The capillary beds are
read on a **network**: the three-dimensional vessels of one field of one eye, drawn vessels and
capillaries, as the package builds them and as the exchange format holds them
([model.md](model.md), section 12). `capillary_anatomy` measures a network, and the command
`vnv_capillary_report` grows eyes, builds fields of them and writes what it measured beside the
value of every quantity, row by row. What stands in this section is diagnostics in the sense of
section 5: there is no sum of the rows and no count of how many are met, and none is to be made.
**Every number of this section is of fields without side trees**, and of eyes that the engine grew
before its template round the fovea leaned ([model.md](model.md), section 4.2). Their superficial
bed is grown ([model.md](model.md), section 12.8). Whether such beds look like those of a retina
is not decided here; what was read on their pictures is in the sections 7.8 and 7.9.

    from vivarium_eye_vessels.vnv import capillary_anatomy as ca

    net = ca.load("out/eye2001_fovea6mm")        # or ca.network(nodes, segments, meta, layer_grid)
    ca.bed_lengths(net)                          # mm of vessel per mm^2, by bed
    ca.bed_loops(net, bed=3)["wall_to_wall"]     # the loops of the deep bed
    ca.avascular_zone(net)["area_mm2"]
    ca.crossings_without_a_junction(net)         # lumens that run through each other
    ca.capillary_flow(net)["beds"]               # speed and its unevenness, bed by bed

**What is measured.** `TARGETS` lists 72 quantities in twelve groups, each with the value
that it has in real eyes or that any network must have, a tolerance for the mean of eight
eyes, its source where it names one, what kind of value it is (`kind`, below) and the
functions that measure it: 56 functions in all, which with `network` and `load`, which make
a `Network`, and with `loops`, `whole_loops`, `depth_layer`, `vessels_between_junctions`,
`labelled` and `compare_fields` are the 64 public functions of the module. They never change
a network and do not validate it: a network that breaks a rule of the format can be
measured too, and part of what is measured is whether it does.

| Group | Quantities | What |
|---|---|---|
| A | 10 | how much of each bed there is and how it is meshed, in a window of 1 mm at 2 mm nasal of the fovea: length per area by bed label and by depth, the area of the loops and how closed the mesh is, the lumen of the capillaries, the junctions, the length of a capillary over its chord, loops that are slivers; and in the ring 0.5 to 1.4 mm about the fovea how much a bed differs between eyes and the intermediate bed over the superficial |
| B | 4 | the beds about the fovea: capillary length in bands outside the outline of the avascular zone and in rings about the foveal centre, and the direction of the superficial capillaries to the radius |
| C | 7 | depth and eccentricity: the maxima of the depth profile and the separations of the beds at 1 mm temporal, where the intermediate bed ends, the bed of the nerve fibre layer about the nerve head, the deep bed in the temporal periphery |
| D | 7 | the avascular zone: its area and its shape, whether a vessel reaches into the zone that a network declares, the inner retina at the innermost capillaries, the zone of each bed, whether the terminal ring is one closed chain, the zone on the graph over the one that is declared |
| E | 8 | how the beds hang on the drawn vessels: bare terminals, the first bed that the blood of an arterial pathway meets, where the blood of the deep bed comes from, collecting venules, the share of venous pathways with blood of the deep bed, pathways per area, the draining places of the intermediate bed, the order of the deep bed about its venules |
| F | 9 | flow: whether blood is kept at every node, what the beds deliver to the veins, flow and speed in the capillaries and how uneven the speed is, the pressures of the trees where the beds hang on them, roots through which blood runs the wrong way, the speed in the terminal ring |
| G | 8 | the trees in a field of 3 mm at the fovea: crossings of an artery and a vein among the labelled vessels and by lumen, vessels across a circle of 1.2 mm, lumens of an artery and a vein that run through each other, whether every vessel that a fundus photograph shows is kept whole, drawn vessels of one kind that cross, the length of the labelled vessels |
| H | 8 | what cannot be: capillaries inside the lumen of a drawn vessel, drawn vessels below the inner retina, what the removal took out and left, a bed that does not hang together, lumens that run through each other within a bed, between beds and between a bed and a vessel between beds, and vessels on no way from an artery to a vein |
| I | 4 | the capillary-free zone beside the drawn vessels, by class of vessel |
| K | 1 | whether the deep bed lies in the slab that each of three devices calls deep (`SLAB_RULES`) |
| L | 3 | order in a bed: the direction of the capillaries to the way from the nearest artery to the nearest vein, capillaries that run side by side, and how far a vessel runs straight on through junctions |
| M | 3 | the intermediate bed in depth: whether it lies in the thickness in which it belongs, how steep its capillaries are, and its loops level by level |

**How.** A length per area is the projected length of the centrelines in a region over the
area of the region, taken exactly: every piece is cut into parts of at most 2 um, and a part
counts where its middle lies. Loops and the avascular zone are found on a picture of the
projected centrelines (pixels of 0.5 and of 1 um), on which a line is drawn wide enough to
close. A bed is read twice: by the label that the files give its vessels, and by depth, in
the slabs in which histology counted the beds (`DEPTH_LAYERS`) and as an instrument finds
them, as the maxima of the profile along depth blurred to an axial resolution of 6.3 um.
Where blood is followed through a network (which bed it came through, what share of it
passed a vessel of some kind), it is mixed at every node in proportion to the flows that
arrive. What a function counts, it counts in the window that it is given or, where it takes
none, in the field without its margin, because a node in the margin may have lost a piece to
the cut.

**Two readings.** The roles of the format say what a vessel was made as (model.md, 12.4). A
reader who does not know them takes a network by lumens and labels: a *capillary by lumen*
is a vessel that is not drawn and thinner than 10 um, whatever its role; a *vessel between
junctions* is a chain of pieces between two nodes at which three or more pieces meet or a
drawn vessel stands, found on the graph and not read from the column `strand`; a
*collecting venule of the deep bed* is a vein between beds of 10 um or more that stands on
a node of the deep bed. The two readings differ where an arteriole or a venule of a bed is
thinner than 10 um, or a capillary wider. A function says which one it takes; those rows
that were measured on networks of several makers read by lumen. A drawn vessel is
*labelled*, an arteriole or a venule to whoever labels the large vessels of an image, when
its lumen is 15 um or more in an eye of average caliber (`labelled`), for which a network
has to say whose eye it is (the traits `caliber` and `vein_to_artery` in its description).

**What a network holds.** A network ends where its field and its margin end, and a
measurement is of a place: a window, a ring or a circle about the fovea, a band about the
avascular zone, the fovea itself. A place that the network does not hold is refused with a
`ValueError` that names the place and the field. No vessel there is not a bed of length 0:
the windows of the sources lie 2 mm nasal and 1 mm temporal of the fovea, and a field of
3 mm at the fovea does not hold the first, which is why the report builds a field of 4 mm
at (0.5, 0) beside it. A length is taken as far as field and margin, where the network has
every piece; nodes are counted as far as the field. Where one entry of a larger answer is
of a ring that the field does not hold, that entry is NaN. A bed label that the format does
not have, a choice of pieces that is not one truth value for each piece, what is no
`Network` and what is no box are refused as well.

**Three definitions in full**, because they differ from what their short names say:

- **Blood is kept (F1)** at a node when what arrives and what leaves differ by no more than
  1e-9 of its throughput. The beds are solved with the stems, and the kept segments carry
  the flow of their tree, which a solve of the beds does not balance; looked at are
  therefore the nodes of the field on which a made piece or a piece of a stem stands and no
  kept segment, and whose pieces are all solved. A node at which one piece ends is looked at
  as any other: blood that runs into a blind end is lost there. Left out is a node whose
  flows add up to no more than 0.004 pL per second, where a difference is the last digit of
  a solver.
- **The pressures (F7)** are those of the trees at the roots: the nodes of kept segments on
  which a piece stands that is no kept segment. By the format a node of a kept segment
  carries the pressure of its tree, and at an arterial root the beds are given a flow, not a
  pressure: the difference between the arterial and the venous roots is what the trees
  leave between them, not what the solve of the beds found. The pressure that the beds need
  at each arterial root is in the description of the network, `meta["flow"]["roots"]`,
  beside that of the tree, and the row reports both.
- **Blood delivered over blood labelled (F2)** counts, tile by tile, what the vessels of
  the solve deliver into the nodes of kept veins on which they stand, over the flow with
  which the vein is labelled at those nodes. The label of a kept vein grows at every row of
  the vein, and the solve delivers only where one of its vessels stands on the vein, so with
  the solve of the package the row cannot read 1 whatever the beds do: it is printed and is
  not read as a finding about the beds.

**What the targets are, and are not.**

- **Sources.** Twenty-four of the 72 name the publication or the dataset in which their
  value was measured, by author and year (`kind` is `"measured"`). Twenty-seven state what
  must or should hold of any network: a count of 0, a share of 1, a ring that is closed
  (`"required"`); such a value is a condition and no measurement of an eye, and a report
  must not print it as one. Twenty-one give a measured or an estimated value without naming
  where it was measured (`"unsourced"`). The references of this document list only the
  sources that were checked for it; the others are named in `TARGETS` as they were given.
- **Three rows are held against numbers from ROSE-O** (section 1): the crossings of an
  artery and a vein in a field of 3 mm at the fovea, 17.2 with a standard deviation of 8.4,
  marked on 39 images (G1 among the labelled vessels and G2 by lumen), and the length of
  the labelled vessels, 4.4 mm per mm^2 for vessels drawn three pixels wide or wider (G7;
  Ma et al. 2021; Hao et al. 2022; doi:10.5281/zenodo.12775880). No image and no label of
  the dataset is in the package, and a test requires the citation beside each number.
- **One row is held against hand tracings of capillaries** (B4, the direction of the
  superficial capillaries to the radius): regions 1 to 30 of a set of tracings, measured
  twice, each time with other code, and not verified since. Regions 31 to 55 of that set,
  the test folders of ROSE-1 and all of OCTA-500 were not read for any number here or of
  the capillary beds; what the numbers of the OCTA instrument rest on is in section 1.
- **Values and tolerances are text** in `TARGETS`, and no function of `capillary_anatomy`
  holds a measurement against its target. The report does: `capillary_report.ROWS` has 209
  numbers of the 72 targets, each with a tolerance that is made of the numbers that stand in
  the text of its target, which a test holds. The test file of the measurements states the
  72 values, tolerances, sources and kinds a second time, so that a slip in one of them
  fails a test.
- **The definition on the side of the real eyes is not tested.** For the anatomy scorecard a
  target and its measurement on the network are one definition, held to each other on
  synthetic trees (3.1). Here each function follows the method of its source as its docstring
  says (loops from wall to wall, as histology traced them; a depth profile at the resolution
  of an instrument), and no real measurement is in the package to hold it against.
- **A target says what its function measures.** F6 is the mean speed in the capillaries of
  the deep bed over that in the capillaries of the beds above it taken together, the labels
  0 to 2: a mean over the vessels of the three labels, not the mean of their three means.
  H5 is the share of the superficial bed in its largest part when the bed is joined through
  the pieces of the field alone, as it was measured; the reading through the whole network
  with its margin stands beside it and is not the row.
- **Three quantities read what the maker of a network reports about its own work**, under
  keys of the description that the format does not fix: what the removal took out and left
  (`meta["removed"]`, H3), the layer without red cells at the wall of a capillary
  (`meta["flow"]["cell_free_layer_um"]`, F3; 0.9 um where a network does not say) and the
  share of arterial roots whose pressure in the tree lies below the one that the beds need
  (`meta["flow"]["roots_below"]`, F7).

**The report** (`vnv_capillary_report`, `capillary_report.evaluate`). In this order: the
measuring functions on networks of another maker, where such networks and the report of a
measurement that was made on them are given (`--networks`, `--measured`); every eye as a
field of 3 mm at the fovea and as one of 4 mm at (0.5, 0), under both rules for what a
network draws of the node table (model.md, 12.6) and with the blood solved; every field a
second time with a halo of 0.6 mm, for the reach of the rules, and the fields of the first
eye a third time with a halo 0.5 mm wider than the default, to see whether the default halo
saves what a wider one saves; the fields away from the fovea (6 mm at the fovea, 4.5 mm on
the nerve head, 3 mm at (-4.24, 4.24), under both rules, and that last field with a critical
thickness two standard deviations above the mean); and pictures of the superficial vessels
and of the deep bed, the
lumens projected by the rule of the masks of a dataset: geometry, no images of an
instrument. A row is read by itself, of the mean over the eyes against the tolerance of its
target: *inside*; *near*, outside by less than the standard deviation between the eyes;
*outside*; *reported*, for a number without a tolerance; *not measured*. Beside it stands
the number of single eyes outside the tolerance. The reading is of the mean alone: a row
can read inside while most single eyes lie outside. The command writes `summary.md`,
`rows.csv`, `values.csv` with every number of every network, `reach_and_cost.csv`,
`report.json`, `refused.json` with what a network did not allow to be measured and why,
`pictures/` and `networks/`, the record from which `--resume` goes on.

**The run of this section.** Eight eyes, the seeds 2001 to 2008, with the defaults of the
package (a halo of 1.5 mm); the far fields of the eyes 2001 and 2002, under both rules; and,
as networks of another maker, the networks that the prototype of the pattern saved
(model.md, 12.13): 3 mm at the fovea of its eyes 6001 to 6008 and 6 mm at the fovea of eye
6001. The seeds 9000 to 9023 are kept for the fit and the calibration of the OCTA instrument,
and no report, panel or check of the capillary model uses them; the networks of the eyes 9000 to
9007 were read once for the instrument, for where their deep bed lies against the top of the
deep slab of `plex_3mm` (section 7.8; model.md, 13.10), and nothing of the model or of a preset
was set on that reading. The run took 75 minutes (5 December 2026, on four cores shared with
other jobs) and measured 45 networks of the package. It is the second run of this section. The
first was made with a halo of 1.0 mm, which a field had until the reach of the rules was
measured with kept segments and stems (model.md, 12.11); its far fields under that rule were
measured beside the command. All 907 rows of the second run are the rows of the first,
number for number: the wider halo changes no network in what it saves, so the tables below
stand as they were. A cell of the tables is the mean ± the standard deviation between the
eyes, then the reading of the mean and the number of single eyes outside the tolerance.
"The prototype's networks" are measured by the same functions of the package; they are not
eyes of the package, and their column is there to show what a row reads on the pattern as
it was built and measured.

**The run and the greatest gap of a seed candidate.** The run is from before the gap of a seed
candidate had a greatest value (`greatest_gap`, 0.5 mm; model.md, 12.8 and 12.11), and the report
was not run again. A network of the run is the network that the package builds of the same eye,
grown with the numbers that the engine had then ([model.md](model.md), section 4.2), where the
clash of the seed candidates of its built box decides no candidate otherwise with the gaps held;
and with `greatest_gap` 0 every network of those eyes is what it was. What that means for the
numbers below was counted on the seed candidates of the eight eyes, with no bed grown, and built
where the count left it open:

- *Tables 1 to 3, the fields at the fovea of the eight eyes.* No built box of the eight
  fields of 3 mm holds a candidate with a gap above 0.5 mm (the widest has 0.37 mm), and of
  the eight fields of 4 mm at (0.5, 0) one does, that of eye 2008, with one candidate of the
  intermediate bed of 0.55 mm that decides no other. The candidates and their gaps follow
  from the length that is asked of a bed, which is the same under both rules for what a
  network draws. So the seeds of those sixteen fields are what they were under either rule,
  their networks with them, and every number of the three tables stands as it was measured.
- *Table 4, the fields away from the fovea of the eyes 2001 and 2002.* Each of the six built
  boxes holds candidates of the intermediate bed with a gap above 0.5 mm, 2 to 9 of them, the
  widest 1.92 mm. In three boxes the held gap decides no candidate otherwise (6 mm at the
  fovea and 3 mm at (-4.24, 4.24) of eye 2001, 4.5 mm on the nerve head of eye 2002). In the
  three others it lets one candidate stay that a wide gap took out, in none of them within
  0.3 mm of what the field saves; these three were built with the package as it was then and with
  `greatest_gap` 0, under both rules, and each of the six pairs saves the same pieces, to
  the lumen and the strand (482,510 and 493,216 pieces of the field of 6 mm of eye 2002,
  203,009 and 209,225 of the field on the nerve head of eye 2001, 93,787 and 96,142 of the
  far field of eye 2002). The field of the last two rows, 3 mm at (-4.24, 4.24) of eye 2001
  on layers with a thicker critical thickness, holds the two wide candidates that it holds
  on the layers of the eye, neither of which decides another; built both ways under both
  rules it saves the same pieces as well (78,831 and 80,193). So the rows of table 4 stand
  as they were measured.
- *What the rows would read away from the fovea in other eyes* is not known from this run,
  which built those fields for two eyes. Counted for all eight, under the default rule: the
  held gap decides a seed otherwise inside what the field saves in four of the eight fields
  of 3 mm at (-4.24, 4.24) (the eyes 2004, 2005, 2007 and 2008: one or two seeds each), in
  one of the eight of 4.5 mm on the nerve head (eye 2006) and in none of 6 mm at the fovea.
  Such a field is another field now than with `greatest_gap` 0. None of them was built; in
  the one field that was, of another eye, such seeds changed the intermediate and the deep
  bed about them, 0.6 % of the pieces (model.md, 12.11).
- *The reach* of model.md, 12.11, was measured in this run by building every field a second
  time with a halo of 0.6 mm, and the fields of eye 2001 a third time with 2.0 mm. Counted
  the same way: the smaller boxes of the sixteen fields at the fovea hold no candidate with
  a gap above 0.5 mm, those of the six fields away from the fovea hold none that the held
  gap decides otherwise, and neither do the wider boxes of the two fields at the fovea of
  eye 2001. So those builds have the seeds that they had, and the reach that the run
  measured from the smaller halo stands as it was measured, for these fields. The wider
  boxes of the three fields away from the fovea of eye 2001 hold one, two and no candidate
  that is decided otherwise (6 mm at the fovea, the nerve head, (-4.24, 4.24)); built with
  the package as it is, under both rules, each of the three saves with 2.0 mm what it saves
  with the default halo, to the lumen and the strand. What growth and the rules after it
  read beyond a box in another field is still measured and not proven.

The eyes of section 7.8 are not among those that were counted.

*Table 1: 3 mm at the fovea, the rows with a tolerance.*

| Row | Number | Tolerance | Kept segments and stems | Every row drawn | The prototype's networks |
|---|---|---|---|---|---|
| A6 | share of junctions of four or more | at most 0.1 | 0.0342 ± 0.00493 (inside; 0 of 8) | 0.0408 ± 0.00484 (inside; 0 of 8) | 0.0431 ± 0.00564 (inside; 0 of 8) |
| A7 | length over chord | at least 1.1 | 1.15 ± 0.00995 (inside; 0 of 8) | 1.16 ± 0.0117 (inside; 0 of 8) | 1.16 ± 0.00856 (inside; 0 of 8) |
| B1 | superficial bed, 0 to 45 um, mm per mm^2 | 28 to 37 | 32.7 ± 2.43 (inside; 1 of 8) | 32.8 ± 2.97 (inside; 0 of 8) | 33.6 ± 2.46 (inside; 1 of 8) |
| B2 | first 200 um over the plateau | 0.7 to 0.86 | 0.858 ± 0.0598 (inside; 3 of 8) | 0.917 ± 0.0554 (outside; 7 of 8) | 0.914 ± 0.069 (near; 7 of 8) |
| B3 | 300 to 400 um, mm per mm^2 | 28 to 42 | 42.9 ± 8.81 (near; 5 of 8) | 43.8 ± 8.28 (near; 3 of 8) | 34 ± 9.4 (inside; 3 of 8) |
| B3 | 400 to 800 um, mm per mm^2 | 36.8 to 55.2 | 48.3 ± 7.22 (inside; 1 of 8) | 47.5 ± 6.24 (inside; 1 of 8) | 48.3 ± 2.96 (inside; 0 of 8) |
| C1 | first maximum, um | 55 to 79 | 78 ± 18.5 (inside; 2 of 8) | 81.9 ± 20 (near; 3 of 8) | 75.4 ± 21 (inside; 2 of 8) |
| C1 | second maximum, um | 103 to 127 | 121 ± 10.7 (inside; 2 of 8) | 121.5 ± 11.4 (inside; 3 of 8) | 115.2 ± 12.2 (inside; 2 of 8) |
| C1 | third maximum, um | 145 to 169 | 156.1 ± 7.54 (inside; 0 of 8) | 156.2 ± 7.07 (inside; 0 of 8) | 152.5 ± 7.48 (inside; 1 of 8) |
| C2 | bed 1 to bed 2, um | 40 to 56 | 52.7 ± 4.09 (inside; 2 of 8) | 57.2 ± 4.97 (near; 5 of 8) | 53.6 ± 3.74 (inside; 2 of 8) |
| C2 | bed 2 to bed 3, um | 34 to 50 | 40 ± 1.66 (inside; 0 of 8) | 39.5 ± 2.35 (inside; 0 of 8) | 38.8 ± 3.17 (inside; 0 of 8) |
| D1 | mean area, mm^2 | 0.253 to 0.303 | 0.259 (inside; 0 of 300) | 0.259 (inside; 0 of 300) | not measured |
| D1 | standard deviation of the area, mm^2 | 0.08 to 0.12 | 0.104 (inside; 0 of 300) | 0.104 (inside; 0 of 300) | not measured |
| D2 | acircularity at 10 um | 1.1 to 1.22 | 1.08 ± 0.027 (near; 6 of 8) | 1.08 ± 0.027 (near; 6 of 8) | 1.1 ± 0.0221 (near; 4 of 8) |
| D2 | axis ratio | 1.12 to 1.24 | 1.14 ± 0.106 (inside; 7 of 8) | 1.14 ± 0.106 (inside; 7 of 8) | 1.19 ± 0.0852 (inside; 5 of 8) |
| D2 | interquartile range of the long axis, degrees | 40 to 56 | 32.4 (outside; 0 of 8) | 32.4 (outside; 0 of 8) | 56.6 (outside; 0 of 8) |
| D3 | deepest point inside the outline, um | at most 3 | 0.17 ± 0.133 (inside; 0 of 8) | 0.153 ± 0.111 (inside; 0 of 8) | 1.21 ± 2.25 (inside; 2 of 8) |
| D4 | inner retina at the ring, um | 62 to 72 | 65.6 ± 9.12 (inside; 4 of 8) | 65.5 ± 9.29 (inside; 4 of 8) | 71 ± 6.63 (inside; 5 of 8) |
| D5 | bed 1, um | 395 to 635 | 412 ± 63.1 (inside; 3 of 8) | 412 ± 63.1 (inside; 3 of 8) | 497.5 ± 81.3 (inside; 1 of 8) |
| D5 | bed 2, um | 402 to 642 | 515.9 ± 70.1 (inside; 1 of 8) | 519.6 ± 66.3 (inside; 1 of 8) | 590.1 ± 73.9 (inside; 2 of 8) |
| D5 | bed 3, um | 620 to 860 | 648.7 ± 67.9 (inside; 3 of 8) | 640 ± 67.6 (inside; 3 of 8) | 728.6 ± 99.8 (inside; 2 of 8) |
| D6 | eyes with a closed chain (1 is yes) | at least 1 | 1 ± 0 (inside; 0 of 8) | 1 ± 0 (inside; 0 of 8) | 1 ± 0 (inside; 0 of 8) |
| E1 | bare terminals | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| E2 | superficial first, % | 72 to 86 | 63.5 ± 7.93 (outside; 7 of 8) | 75.4 ± 2.74 (inside; 0 of 8) | 78.2 ± 6.97 (inside; 3 of 8) |
| E2 | intermediate first, % | 14 to 28 | 36.5 ± 7.93 (outside; 7 of 8) | 24.6 ± 2.74 (inside; 0 of 8) | 21.6 ± 7.14 (inside; 3 of 8) |
| E2 | deep first, % | -7 to 7 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0.169 ± 0.478 (inside; 0 of 8) |
| E3 | inlets not from the intermediate bed, % | at most 1 | 0.0477 ± 0.135 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0.452 ± 0.719 (inside; 2 of 8) |
| E4 | collecting venules, per mm^2 | 3 to 5 | 2.84 ± 0.515 (near; 5 of 8) | 3.86 ± 0.395 (inside; 0 of 8) | 4.33 ± 0.695 (inside; 1 of 8) |
| E4 | their lumen, um | 15 to 21 | 19.3 ± 0.765 (inside; 0 of 8) | 19.4 ± 0.762 (inside; 0 of 8) | 19.2 ± 1.07 (inside; 1 of 8) |
| E5 | venous pathways with deep blood, % | 28 to 46 | 44 ± 6.62 (inside; 4 of 8) | 40.6 ± 6.71 (inside; 2 of 8) | 43.7 ± 11.8 (inside; 6 of 8) |
| E6 | feeding pathways, per mm^2 | 7 to 13 | 5.96 ± 0.954 (outside; 7 of 8) | 6.63 ± 1.28 (near; 5 of 8) | 6.4 ± 0.985 (near; 6 of 8) |
| E6 | draining pathways, per mm^2 | 7 to 13 | 6.31 ± 1.09 (near; 6 of 8) | 6.93 ± 1.08 (near; 4 of 8) | 6.03 ± 0.901 (outside; 7 of 8) |
| F1 | nodes out of balance | at most 0 | 0.125 ± 0.354 (near; 1 of 8) | 0.125 ± 0.354 (near; 1 of 8) | 0.25 ± 0.707 (near; 1 of 8) |
| F2 | least of the tiles | 0.9 to 1.1 | 1.1 ± 0.327 (inside; 8 of 8) | 1.56 ± 0.139 (outside; 8 of 8) | 1.64 ± 0.102 (outside; 8 of 8) |
| F2 | most of the tiles | 0.9 to 1.1 | 3.09 ± 0.987 (outside; 8 of 8) | 2.87 ± 0.353 (outside; 8 of 8) | 2.87 ± 0.273 (outside; 8 of 8) |
| F3 | flow per capillary, pL per s | 14.92 to 24.88 | 28.4 ± 7.98 (near; 6 of 8) | 17 ± 4.09 (inside; 1 of 8) | 14.8 ± 3.41 (near; 4 of 8) |
| F3 | speed of red cells, mm per s | 1 to 1.6 | 1.61 ± 0.344 (near; 5 of 8) | 0.99 ± 0.179 (near; 3 of 8) | 0.887 ± 0.235 (near; 6 of 8) |
| F4 | bed 1 | at most 0.9 | 1.35 ± 0.148 (outside; 8 of 8) | 1.47 ± 0.0886 (outside; 8 of 8) | 1.43 ± 0.127 (outside; 8 of 8) |
| F4 | bed 2 | at most 0.9 | 1.2 ± 0.0633 (outside; 8 of 8) | 1.21 ± 0.0667 (outside; 8 of 8) | 1.18 ± 0.0496 (outside; 8 of 8) |
| F4 | bed 3 | at most 0.95 | 1.13 ± 0.0581 (outside; 8 of 8) | 1.1 ± 0.0419 (outside; 8 of 8) | 1.14 ± 0.0481 (outside; 8 of 8) |
| F5 | bed 1, % | at most 6 | 14.2 ± 1.45 (outside; 8 of 8) | 15.2 ± 1.3 (outside; 8 of 8) | 14.4 ± 1.25 (outside; 8 of 8) |
| F5 | bed 2, % | at most 6 | 11.4 ± 0.73 (outside; 8 of 8) | 11.5 ± 0.912 (outside; 8 of 8) | 11.4 ± 0.685 (outside; 8 of 8) |
| F5 | bed 3, % | at most 6 | 11.5 ± 1.12 (outside; 8 of 8) | 11.7 ± 1.46 (outside; 8 of 8) | 11.8 ± 1.11 (outside; 8 of 8) |
| F6 | deep over upper | 0.55 to 0.85 | 1.27 ± 0.113 (outside; 8 of 8) | 0.738 ± 0.0599 (inside; 0 of 8) | 0.7 ± 0.0649 (inside; 0 of 8) |
| F8 | venous roots that give blood, % | at most 1 | 0.524 ± 1 (inside; 2 of 8) | 4.28 ± 1.01 (outside; 8 of 8) | 4.46 ± 1.65 (outside; 8 of 8) |
| F9 | ring over plateau | at least 0.6 | 0.713 ± 0.342 (inside; 4 of 8) | 0.213 ± 0.0866 (outside; 8 of 8) | 0.342 ± 0.253 (outside; 7 of 8) |
| G1 | crossings among labelled vessels | 10 to 28 | 7.62 ± 4.03 (near; 5 of 8) | 20.2 ± 5.01 (inside; 1 of 8) | 20.4 ± 4.9 (inside; 0 of 8) |
| G2 | crossings of 15 um and more | 10 to 28 | 11.5 ± 5.95 (inside; 4 of 8) | 30.1 ± 9.8 (near; 4 of 8) | 22.6 ± 6.07 (inside; 2 of 8) |
| G4 | pairs with overlapping lumens | at most 0 | 0.125 ± 0.354 (near; 1 of 8) | 0.5 ± 1.07 (near; 2 of 8) | 0.75 ± 1.16 (near; 3 of 8) |
| G5 | segments not whole | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | not measured |
| G5 | wide pieces of stems | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | not measured |
| G6 | crossings of drawn pieces of one kind | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H1 | crossings at one depth, per mm^2 | at most 0 | 4.19 ± 1.77 (outside; 8 of 8) | 10.7 ± 3.72 (outside; 8 of 8) | 14.2 ± 4.8 (outside; 8 of 8) |
| H1 | length inside a drawn lumen, mm per mm^2 | at most 0 | 0.0967 ± 0.0379 (outside; 8 of 8) | 0.194 ± 0.0558 (outside; 8 of 8) | 0.253 ± 0.0784 (outside; 8 of 8) |
| H2 | drawn length with its wall below, mm | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H3 | length taken out, % | at most 0.5 | 0.551 ± 0.057 (near; 6 of 8) | 0.484 ± 0.0769 (inside; 2 of 8) | 0.445 ± 0.141 (inside; 2 of 8) |
| H3 | pieces left standing | at most 0 | 0 ± 0 (inside; 0 of 8) | 19.5 ± 55.2 (near; 1 of 8) | 0 ± 0 (inside; 0 of 8) |
| H5 | largest part of bed 1, joined in the field alone | at least 0.95 | 0.901 ± 0.184 (near; 2 of 8) | 0.928 ± 0.0592 (near; 3 of 8) | 0.948 ± 0.0221 (near; 4 of 8) |
| H6 | crossings within a bed | at most 10 | 5.5 ± 4.17 (inside; 1 of 8) | 5 ± 5.71 (inside; 1 of 8) | 4.5 ± 3.85 (inside; 0 of 8) |
| H7 | superficial with intermediate | at most 0 | 6 ± 3.02 (outside; 8 of 8) | 5.75 ± 5.18 (outside; 8 of 8) | 8.88 ± 5.87 (outside; 8 of 8) |
| H7 | intermediate with deep | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H7 | superficial with deep | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H8 | bed 1 | at most 0 | 9.12 ± 3.4 (outside; 8 of 8) | 12.6 ± 5.13 (outside; 8 of 8) | 16.8 ± 7.55 (outside; 8 of 8) |
| H8 | bed 2 | at most 0 | 33.9 ± 10.6 (outside; 8 of 8) | 40.2 ± 8.41 (outside; 8 of 8) | 33.2 ± 9.65 (outside; 8 of 8) |
| H8 | bed 3 | at most 0 | 22.6 ± 9.56 (outside; 8 of 8) | 27.9 ± 13.3 (outside; 8 of 8) | 24.9 ± 5.64 (outside; 8 of 8) |
| H9 | blind ends | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H9 | islands | at most 0 | 0 ± 0 (inside; 0 of 8) | 0.125 ± 0.354 (near; 1 of 8) | 0 ± 0 (inside; 0 of 8) |
| H9 | on no way | at most 0 | 0 ± 0 (inside; 0 of 8) | 1.88 ± 5.3 (near; 1 of 8) | 0 ± 0 (inside; 0 of 8) |
| H9 | arteries only | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H9 | veins only | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| H9 | neither | at most 0 | 0 ± 0 (inside; 0 of 8) | 0.125 ± 0.354 (near; 1 of 8) | 0 ± 0 (inside; 0 of 8) |
| I1 | arteries of 20 to 70 um | at most 0.1 | 0.0309 ± 0.0169 (inside; 0 of 8) | 0.0324 ± 0.0199 (inside; 0 of 8) | 0.0398 ± 0.0247 (inside; 0 of 8) |
| I2 | arteries of 20-30 um, um | 25 to 45 | 37.8 ± 4.37 (inside; 0 of 8) | 29.5 ± 5.41 (inside; 2 of 8) | 30.2 ± 3.6 (inside; 0 of 8) |
| I2 | arteries of 30-45 um, um | 25 to 45 | 39.4 ± 2.31 (inside; 0 of 8) | 31 ± 1.94 (inside; 0 of 5) | 26 (inside; 0 of 1) |
| I2 | spread between the classes, um | at most 8 | 4.48 ± 2.71 (inside; 1 of 8) | 2.59 ± 1.13 (inside; 0 of 5) | 0.00938 (inside; 0 of 1) |
| I3 | arterial twigs under 15 um, um | at most 5 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| I4 | kept veins under 45 um, um | at most 5 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| M1 | length with its centre outside | at most 0 | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) | 0 ± 0 (inside; 0 of 8) |
| M1 | length with its lumen outside | at most 0 | 0.00306 ± 0.00143 (outside; 8 of 8) | 0.00349 ± 0.00165 (outside; 8 of 8) | 0.0026 ± 0.00241 (outside; 8 of 8) |

D1 is read on eyes that are not grown (below). *Table 2: the same fields, what is reported
without a tolerance.*

| Row | Number | Kept segments and stems | Every row drawn | The prototype's networks |
|---|---|---|---|---|
| A6 | length between junctions, um | 78.6 ± 4.23 | 78.3 ± 4.32 | 80.1 ± 3.72 |
| A8 | bed 1, spread between the eyes | 0.174 | 0.195 | 0.101 |
| A8 | bed 2, spread between the eyes | 0.0688 | 0.064 | 0.0563 |
| A8 | bed 3, spread between the eyes | 0.0771 | 0.0867 | 0.078 |
| A8 | the three together, spread between the eyes | 0.106 | 0.112 | 0.0685 |
| A9 | intermediate over superficial | 0.924 ± 0.101 | 0.985 ± 0.122 | 0.925 ± 0.0758 |
| B4 | 30 to 300 um outside the zone, cos^2 | 0.47 ± 0.0276 | 0.445 ± 0.0534 | 0.454 ± 0.0283 |
| B4 | 10 to 30 um, cos^2 | 0.522 ± 0.0955 | 0.469 ± 0.132 | 0.433 ± 0.0851 |
| B4 | 30 to 60 um, cos^2 | 0.467 ± 0.0928 | 0.431 ± 0.0659 | 0.422 ± 0.0552 |
| B4 | 60 to 100 um, cos^2 | 0.421 ± 0.0595 | 0.403 ± 0.0739 | 0.387 ± 0.0551 |
| B4 | 100 to 150 um, cos^2 | 0.431 ± 0.0517 | 0.41 ± 0.0549 | 0.416 ± 0.0369 |
| D6 | pieces of the role off the chain, pieces | 36.6 ± 43.4 | 36.6 ± 46.6 | 6 ± 11.3 |
| D7 | measured over declared area | 0.993 ± 0.00115 | 0.993 ± 0.00115 | 0.983 ± 0.0209 |
| E7 | draining places per collecting venule | 1.46 ± 0.152 | 1.54 ± 0.166 | 1.56 ± 0.226 |
| E7 | collecting venules with one near | 0.859 ± 0.0817 | 0.86 ± 0.0568 | 0.868 ± 0.105 |
| E8 | 15 to 50 um from a foot, cos^2 | 0.674 ± 0.05 | 0.691 ± 0.0534 | 0.667 ± 0.0721 |
| E8 | 50 to 100 um from a foot, cos^2 | 0.64 ± 0.0157 | 0.637 ± 0.013 | 0.636 ± 0.024 |
| E8 | 100 to 150 um from a foot, cos^2 | 0.634 ± 0.0117 | 0.635 ± 0.0123 | 0.631 ± 0.0161 |
| E8 | 150 to 250 um from a foot, cos^2 | 0.633 ± 0.0083 | 0.625 ± 0.0119 | 0.621 ± 0.00714 |
| F7 | between the roots of the trees, mmHg | 26.1 ± 3.29 | 21.1 ± 4.41 | 17.6 ± 6.48 |
| F7 | arterial roots below the solve | 0.937 ± 0.0305 | 0.578 ± 0.118 | 0.584 ± 0.242 |
| F7 | highest pressure of a node, mmHg | 148.8 ± 33.2 | 536.9 ± 277.3 | 384.4 ± 234.6 |
| G3 | labelled arteries | 7.88 ± 1.46 | 13.8 ± 2.49 | 14.2 ± 1.04 |
| G3 | labelled veins | 8.88 ± 1.13 | 15 ± 2.2 | 13.4 ± 1.92 |
| G7 | labelled length, mm per mm^2 | 2.71 ± 0.356 | 3.97 ± 0.334 | 4.12 ± 0.173 |
| G8 | drawn pieces of 20 um and more | 13.8 ± 2.05 | 18.8 ± 3.37 | 16.9 ± 2.7 |
| G8 | drawn pieces under 20 um | 5.88 ± 1.81 | 29.2 ± 5.01 | 31.1 ± 4.49 |
| L1 | bed 1, cos^2 | 0.704 ± 0.0122 | 0.662 ± 0.00865 | 0.66 ± 0.00369 |
| L1 | bed 2, cos^2 | 0.558 ± 0.00852 | 0.548 ± 0.00681 | 0.551 ± 0.00469 |
| L1 | bed 3, cos^2 | 0.521 ± 0.011 | 0.51 ± 0.00588 | 0.509 ± 0.00966 |
| L2 | bed 1 | 0.166 ± 0.0201 | 0.0943 ± 0.0177 | 0.0895 ± 0.0129 |
| L2 | bed 2 | 0.00154 ± 0.00938 | -0.00292 ± 0.00748 | -0.00318 ± 0.00646 |
| L2 | bed 3 | 0.09 ± 0.0103 | 0.0871 ± 0.0191 | 0.0776 ± 0.0107 |
| L3 | bed 1, um | 241.1 ± 26.1 | 200.8 ± 17.7 | 193 ± 15.1 |
| L3 | bed 2, um | 221.9 ± 14.8 | 217.3 ± 10.8 | 215.4 ± 11.7 |
| L3 | bed 3, um | 247.3 ± 16.5 | 242.4 ± 11.6 | 237.2 ± 12.1 |
| M2 | bed 1, degrees | 17.3 ± 1.21 | 22.6 ± 1.46 | 22.1 ± 1.41 |
| M2 | bed 2, degrees | 17.9 ± 0.999 | 18.1 ± 1.15 | 17.1 ± 1.08 |
| M2 | bed 3, degrees | 4.19 ± 0.184 | 4.18 ± 0.221 | 4.18 ± 0.247 |

*Table 3: 4 mm at (0.5, 0), which holds the window of 1 mm at 2 mm nasal of the fovea. The
prototype's network is the 6 mm field of its eye 6001 alone, a dense eye (its density trait
is 1.16), and is not held against a target of the mean.*

| Row | Number | Tolerance | Kept segments and stems | Every row drawn | The prototype's network of eye 6001 |
|---|---|---|---|---|---|
| A1 | bed 0, mm per mm^2 | 18.48 to 23.52 | 17.9 ± 3.29 (near; 5 of 8) | 19.6 ± 3.5 (inside; 7 of 8) | 30.2 (outside; 1 of 1) |
| A1 | bed 1, mm per mm^2 | 23.67 to 30.13 | 26.8 ± 4.56 (inside; 3 of 8) | 24.5 ± 5.29 (inside; 7 of 8) | 30.8 (outside; 1 of 1) |
| A1 | bed 2, mm per mm^2 | 20.77 to 26.43 | 25.9 ± 1.48 (inside; 3 of 8) | 26.3 ± 1.49 (inside; 4 of 8) | 26.1 (inside; 0 of 1) |
| A1 | bed 3, mm per mm^2 | 19.1 to 24.3 | 25.1 ± 1.9 (near; 6 of 8) | 25 ± 2.06 (near; 5 of 8) | 26.6 (outside; 1 of 1) |
| A2 | layer 0, mm per mm^2 | 18.48 to 23.52 | 16.6 ± 3.1 (near; 5 of 8) | 17.1 ± 3.14 (near; 5 of 8) | 26.4 (outside; 1 of 1) |
| A2 | layer 1, mm per mm^2 | 23.67 to 30.13 | 28.3 ± 4.58 (inside; 5 of 8) | 27.3 ± 5.45 (inside; 4 of 8) | 34.8 (outside; 1 of 1) |
| A2 | layer 2, mm per mm^2 | 20.77 to 26.43 | 27 ± 1.45 (near; 6 of 8) | 27.3 ± 1.37 (near; 7 of 8) | 27 (outside; 1 of 1) |
| A2 | layer 3, mm per mm^2 | 19.1 to 24.3 | 26.1 ± 1.9 (near; 6 of 8) | 26.1 ± 1.97 (near; 6 of 8) | 27.5 (outside; 1 of 1) |
| A3 | bed 0, um^2 | 3705 to 6175 | 3702 ± 1906 (near; 6 of 8) | 5825 ± 1776 (inside; 4 of 8) | 5433 (inside; 0 of 1) |
| A3 | bed 1, um^2 | 2966 to 4942 | 3834 ± 812.1 (inside; 2 of 8) | 3704 ± 904.6 (inside; 2 of 8) | 2833 (outside; 1 of 1) |
| A3 | bed 2, um^2 | 4068 to 6780 | 7036 ± 1087 (near; 4 of 8) | 6778 ± 1068 (inside; 3 of 8) | 6622 (inside; 0 of 1) |
| A3 | bed 3, um^2 | 5150 to 8584 | 7817 ± 1420 (inside; 2 of 8) | 7628 ± 1044 (inside; 2 of 8) | 6687 (inside; 0 of 1) |
| A4 | bed 0 | at least 0.6 | 0.0122 ± 0.00855 (outside; 8 of 8) | 0.0598 ± 0.0404 (outside; 8 of 8) | 0.262 (outside; 1 of 1) |
| A4 | bed 1 | at least 0.85 | 0.603 ± 0.131 (outside; 8 of 8) | 0.708 ± 0.0905 (outside; 8 of 8) | 0.786 (outside; 1 of 1) |
| A4 | bed 2 | at least 0.85 | 0.792 ± 0.0922 (near; 5 of 8) | 0.838 ± 0.0432 (near; 4 of 8) | 0.774 (outside; 1 of 1) |
| A4 | bed 3 | at least 0.85 | 0.764 ± 0.0619 (outside; 7 of 8) | 0.792 ± 0.11 (near; 4 of 8) | 0.814 (outside; 1 of 1) |
| A5 | mean, um | 6.1 to 6.9 | 6.58 ± 0.263 (inside; 1 of 8) | 6.57 ± 0.26 (inside; 1 of 8) | 6.39 (inside; 0 of 1) |
| A5 | standard deviation, um | 0.6 to 1.2 | 0.961 ± 0.0568 (inside; 0 of 8) | 0.96 ± 0.0441 (inside; 0 of 8) | 0.932 (inside; 0 of 1) |
| A10 | bed 1, per mm^2 | at most 0 | 27.1 ± 7.86 (outside; 8 of 8) | 50.4 ± 13.3 (outside; 8 of 8) | 80 (outside; 1 of 1) |
| A10 | bed 2, per mm^2 | at most 0 | 8.62 ± 5.6 (outside; 8 of 8) | 7.5 ± 2.78 (outside; 8 of 8) | 6 (outside; 1 of 1) |
| A10 | bed 3, per mm^2 | at most 0 | 10.1 ± 5.54 (outside; 8 of 8) | 10.8 ± 4.13 (outside; 8 of 8) | 8 (outside; 1 of 1) |

Of the loops of the intermediate bed in that window (M3, reported), 0.97 of the window lies
inside closed loops when both levels of the bed are projected together (0.98 with every row
drawn), and less than 0.01 for the upper or the lower level alone: the bed closes its loops
across its two levels and not within one.

*Table 4: the fields away from the fovea, the eyes 2001 and 2002.*

| Field | Row | Number | Tolerance | Kept segments and stems | Every row drawn |
|---|---|---|---|---|---|
| 6 mm at the fovea | E1 | bare terminals | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H2 | drawn length with its wall below, mm | at most 0 | 1.2 ± 1.69 (near; 1 of 2) | 1.2 ± 1.69 (near; 1 of 2) |
| 6 mm at the fovea | H3 | length taken out, % | at most 0.5 | 0.458 ± 0.0113 (inside; 0 of 2) | 0.511 ± 0.0258 (near; 1 of 2) |
| 6 mm at the fovea | H3 | pieces left standing | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H5 | largest part of bed 1, joined in the field alone | at least 0.95 | 0.719 ± 0.385 (near; 1 of 2) | 0.856 ± 0.115 (near; 2 of 2) |
| 6 mm at the fovea | H9 | blind ends | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H9 | islands | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H9 | on no way | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H9 | arteries only | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H9 | veins only | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | H9 | neither | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | I1 | arteries of 20 to 70 um | at most 0.1 | 0.0139 ± 0.00427 (inside; 0 of 2) | 0.0114 ± 0.00487 (inside; 0 of 2) |
| 6 mm at the fovea | I2 | arteries of 20-30 um, um | 25 to 45 | 41.4 ± 2.51 (inside; 0 of 2) | 35.6 ± 0.0954 (inside; 0 of 2) |
| 6 mm at the fovea | I2 | arteries of 30-45 um, um | 25 to 45 | 43 ± 2.71 (inside; 0 of 2) | 36.1 ± 3.5 (inside; 0 of 2) |
| 6 mm at the fovea | I2 | arteries of 45-70 um, um | 25 to 45 | 42.2 ± 1.57 (inside; 0 of 2) | 27 ± 12.7 (inside; 1 of 2) |
| 6 mm at the fovea | I2 | spread between the classes, um | at most 8 | 1.56 ± 0.187 (inside; 0 of 2) | 10.3 ± 10.4 (near; 1 of 2) |
| 6 mm at the fovea | K1 | Optovue | at least 0.95 | 1 ± 0 (inside; 0 of 2) | 1 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | K1 | Topcon | at least 0.95 | 1 ± 0 (inside; 0 of 2) | 1 ± 0 (inside; 0 of 2) |
| 6 mm at the fovea | K1 | Zeiss | at least 0.95 | 1 ± 0.000216 (inside; 0 of 2) | 1 ± 9.99e-05 (inside; 0 of 2) |
| 4.5 mm on the nerve head | C4 | 0.25 mm beyond the disc, um | 30 to 42 | 58 ± 12.1 (outside; 2 of 2) | 57.3 ± 16.5 (near; 2 of 2) |
| 4.5 mm on the nerve head | C4 | 0.5 mm beyond the disc, um | 30 to 42 | 58.1 ± 10.4 (outside; 2 of 2) | 56.1 ± 13.2 (outside; 2 of 2) |
| 4.5 mm on the nerve head | C4 | 0.75 mm beyond the disc, um | 30 to 42 | 56.4 ± 9.04 (outside; 2 of 2) | 53.4 ± 7.47 (outside; 2 of 2) |
| 4.5 mm on the nerve head | C4 | 1 mm beyond the disc, um | 30 to 42 | 59.2 ± 16.8 (outside; 2 of 2) | 54.4 ± 15.6 (near; 2 of 2) |
| 4.5 mm on the nerve head | C5 | share below the layer, % | at most 1 | 2.93 ± 0.427 (outside; 2 of 2) | 5.26 ± 0.512 (outside; 2 of 2) |
| 4.5 mm on the nerve head | C6 | capillaries on the nerve head, mm per mm^2 | at least 5 | 12.7 ± 2.19 (inside; 0 of 2) | 13.1 ± 1.47 (inside; 0 of 2) |
| 4.5 mm on the nerve head | E1 | bare terminals | at most 0 | 25.5 ± 2.12 (outside; 2 of 2) | 20 ± 0 (outside; 2 of 2) |
| 4.5 mm on the nerve head | H2 | drawn length with its wall below, mm | at most 0 | 1.62 ± 1.66 (near; 2 of 2) | 3.02 ± 2.49 (outside; 2 of 2) |
| 4.5 mm on the nerve head | H3 | length taken out, % | at most 0.5 | 0.324 ± 0.12 (inside; 0 of 2) | 0.359 ± 0.232 (inside; 1 of 2) |
| 4.5 mm on the nerve head | H3 | pieces left standing | at most 0 | 0 ± 0 (inside; 0 of 2) | 19 ± 26.9 (near; 1 of 2) |
| 3 mm at (-4.24, 4.24) | C7 | share of the field with the deep bed | at least 0.99 | 0.983 ± 0.00884 (near; 2 of 2) | 0.979 ± 0.0208 (near; 1 of 2) |
| 3 mm at (-4.24, 4.24) | C7 | intermediate bed at the centre, mm per mm^2 |  | 15.9 ± 2.94 | 15.8 ± 1.9 |
| 3 mm at (-4.24, 4.24) | E1 | bare terminals | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| 3 mm at (-4.24, 4.24) | H2 | drawn length with its wall below, mm | at most 0 | 7.76 ± 3.06 (outside; 2 of 2) | 8.5 ± 3.53 (outside; 2 of 2) |
| 3 mm at (-4.24, 4.24) | H3 | length taken out, % | at most 0.5 | 0.548 ± 0.00983 (outside; 2 of 2) | 0.967 ± 0.148 (outside; 2 of 2) |
| 3 mm at (-4.24, 4.24) | H3 | pieces left standing | at most 0 | 0 ± 0 (inside; 0 of 2) | 0 ± 0 (inside; 0 of 2) |
| the same, critical thickness two standard deviations above the mean | C7 | share of the field with the deep bed | at least 0.99 | 0.976 (outside; 1 of 1) | 0.964 (outside; 1 of 1) |
| the same, critical thickness two standard deviations above the mean | C7 | intermediate bed at the centre, mm per mm^2 |  | 18 | 14.5 |

**How the rows read.** Each row stands for itself; what follows names the ones that are
outside or near under the default rule, and what the other rule and the prototype's
networks read there.

- *What the pattern does not meet under either rule, and did not when it was built.* The
  mesh is less closed than a closed mesh of its loop size (A4), and the vessels of a bed
  enclose slivers (A10). Vessels that are not drawn pass through the lumens of drawn ones
  (H1), vessels of the superficial and of the intermediate bed through each other (H7), and
  a vessel of a bed through one between beds (H8); a small share of the intermediate bed
  reaches out of the thickness in which it belongs (M1). The speed is more uneven than
  measured and more of the length is slow (F4, F5). The deep bed is longer at 2 mm nasal
  than measured (A1, A2). Pathways are fewer than the target (E6). The long axes of the
  zones of the eight eyes lie closer together than in real eyes (D2, an interquartile range
  of 32 degrees where 40 to 56 are tolerated), which is a number of eight eyes: over 300
  outlines it is 41 to 46 degrees (below), and the prototype's eight networks read 57.
- *What the rule of kept segments and stems moves.* It draws fewer vessels, and so the
  labelled length (G7, 2.71 against 3.97 mm per mm^2 with every row drawn) and the crossings
  of labelled vessels (G1, 7.6 against 20.2) fall below what graders label, the pathways
  are fewer still (E6), more arterial pathways meet the intermediate bed first (E2) and the
  collecting venules are fewer (E4). The same inflow enters through fewer roots: a
  capillary near the fovea carries more and its red cells run faster (F3), and the deep bed
  runs faster than the beds above it (F6, 1.27 where 0.7 was measured and 0.74 is read with
  every row drawn). Under this rule fewer lumens run through drawn vessels (H1), venous
  roots hardly give blood (F8, 0.5 % of them where every row drawn has 4.3 %; none in six
  of the eight eyes), the terminal ring runs at 0.71 of the speed of the bed beside it where
  every row drawn has 0.21 (F9), the first 200 um outside the zone are in tolerance (B2)
  and the capillary-free zone beside arteries is wider (I2, 38 and 39 um where every row
  drawn has 30 and 31). In one eye of the eight the superficial bed falls into parts in the
  field (H5: 0.45 of its length in the largest part in eye 2001, where 0.95 is asked).
- *Where the eyes of the package read otherwise than the prototype's networks*, by the same
  functions and with every row drawn, as the prototype built: the capillaries 300 to 400 um
  from the foveal centre (B3, 43.8 against 34 mm per mm^2), the first maximum of the depth
  profile (C1, 82 against 75 um), the separation of the superficial and the intermediate
  bed (C2, 57 against 54 um) and the crossings by lumen (G2, 30 against 23) read near where
  the prototype's networks read inside. The superficial bed varies about twice as much
  between the eyes of the package (A8, 0.20 against 0.10). One eye of the eight, seed 2005,
  keeps an island of 156 pieces that the removal left standing with every row drawn (H3,
  H9); none does with stems. The eyes of the package are other eyes than the prototype's:
  the difference is of the eyes, not of the rules, which the reference test holds (model.md,
  12.13).
- *Two rows of the column of the prototype's networks hang on their converter.* D3 and D7
  are read against the outline that a network declares, and the prototype's networks
  declare none: converted to the format, their outline is the polygon that the converter
  draws through the nodes of the ring, and the two rows read 1.21 ± 2.25 um and 0.983 ±
  0.021 on it. Built by the package with the prototype's numbers fed in, the same eight eyes
  declare the chain of their ring and read 0.25 ± 0.04 um (0.19 to 0.30) and 0.994 ± 0.001
  (0.993 to 0.995). The measurement of the pattern itself, 0.96 ± 0.62 um and 1.008 ± 0.002,
  was taken against the outline of the layer model on which the ring was laid; the report
  prints it beside the two rows and carries it over to neither, as it does with L2 and the
  length of H1, which were measured by other definitions (`capillary_report.NOT_CARRIED`).
- *Away from the fovea*, in two eyes: on the nerve head the capillaries of the nerve fibre
  layer are too far apart (C4) and some lie below their layer (C5), 24 and 27 terminals
  have no vessel at them (E1), and wide drawn vessels reach below the inner retina there and
  in the temporal field (H2), where the removal also takes out more than half a per cent
  (H3) and the deep bed does not cover quite all of the field (C7).
- *Vessels on no way* (H9) were read in the field proper of the 3 mm fields of the eight
  eyes and of the 6 mm fields of two of them, the eyes 2001 and 2002. What reads 0 there is
  of those fields: a field of 6 mm about the fovea of a third eye, 2006, held a capillary
  of the nerve fibre layer that closed on one node, 0.26 mm on no way, until such a
  capillary was made none and the last step of a field took closed strands of that bed
  (model.md, 12.9 and 12.10). The tables of this section are of the run before that
  change, and no row was measured again. Of the 45 networks of that run, 44 were built
  again for the change, without their blood, before and after it: 42 are the bytes that
  they were, and two fields of 4 mm at (0.5, 0), that of eye 2006 under the default rule
  and that of eye 2003 with every row drawn, lose 23 and 31 pieces, which lie outside the
  window in which the rows of that field are read.
- *The flow* is that of a treatment (model.md, 12.12). The solve gives every arterial root
  its inflow whatever its vessels can carry, and the pressure that this needs lies above
  that of the tree at 94 % of the arterial roots with stems and at 58 % with every row
  drawn (F7). A speed or a pressure of these rows is a number of the treatment and of the
  rule by which the trees are drawn, not of the eye.

The model document lists what follows from these rows as known differences from real beds
(model.md, section 10), and has the reach of the rules and the cost of a field (12.11).

**The one quantity that needs no network.** D1 is the area of the avascular zone over at
least 200 eyes that are not grown: the outline on which the layer model lays the terminal
ring ([model.md](model.md), section 12.2). Over the seeds 0 to 299, `outline_measures`
gives 0.270 ± 0.102 mm^2, and over the 300 seeds from 2001 on, which the report reads,
0.259 ± 0.104 mm^2, against 0.278 ± 0.101 mm^2 in 350 eyes of 175 people (Linderman et al.
2018): both inside the tolerance (the mean within 0.025 mm^2, the standard deviation
between 0.08 and 0.12). The outlines of the seeds 0 to 299 have 1.13 ± 0.04 times the
perimeter of the circle of their area and an axis ratio of 1.16 ± 0.09, and the direction of
their long axis has an interquartile range of 41 degrees. D2 asks for these three of the
zone of a network, read on its picture, and has 1.13 to 1.19, 1.19 with a standard deviation
of 0.12, and 47.6 degrees; on the eight grown eyes the zone of the network reads 1.08, 1.14
and 32 degrees (table 1), and its area on the graph is 0.993 of the area that the network
declares (D7).

**Tests** (`tests/test_vnv_capillary_anatomy.py`, 105 tests; `tests/test_vnv_capillary_report.py`,
26 tests). The networks of the first file are drawn by hand: a honeycomb, whose length per
area and whose loops follow from the length of its edges; sheets of it at the depths of the
beds; a mesh of squares, a ladder and rows, in which a vessel runs straight on or does not;
rings and circles about the fovea; straight vessels with capillaries at known distances;
rungs whose speeds Poiseuille's law gives; vessels that cross at depths that were chosen;
and small graphs in which the blood, or the way that it cannot take, can be followed with a
pencil. They are written out by the rules of the exchange format, and the format accepts
them. What a measurement should give is computed from the geometry that was drawn, never by
the function that is tested, and every test runs with numpy raising where it would
otherwise warn, as it does in a simulation. The second file runs the command once, on a
field of 1.2 mm of two eyes with one network of another maker beside them: no test asks a
number of a bed to lie anywhere; what is asked is that the report measures what it says,
under both rules and with the blood of every field, reads a row as its words say, adds
nothing up, keeps what it found and goes on where a run was cut.

**Networks that earlier generators made.** One test measures the field of 6 mm at the fovea
of eye 2001 as each of three earlier generators of capillary beds made it (236,000 to
441,000 nodes), and holds 54 numbers of each to what an earlier implementation of the same
definitions gave, to the four digits that it reported. The three generators and their
networks are not in the package (63 MB), and nothing downloads them: the test reads
`capillary_networks/<mesh|units|growth>/fovea6_2001{_nodes.parquet,_segments.parquet,.json}`
from the cache directory of section 1 and is skipped where they are not. The files are those
of a first draft of the format, which the test reads through a small adapter.

**What is not known.** Whether these beds look like those of a retina: no human grader has
judged a picture of them. Their pictures were measured against real scans under one preset
(section 7.8), and six readers, AI vision models, saw one each: none of three called it real
under `plex_3mm`, and two of three did under `plex_3mm_matched` (section 7.9). Such a row or a
call is of the beds and of the instrument together: it cannot say whether the beds or the
instrument are off. Whether eight eyes are enough for a row: the tolerances are said for the
mean of eight eyes, and several rows read inside by their mean with half of the single eyes
outside. What the rows read away from the fovea in more than two eyes. And what a network of the
package reads on another machine: the numbers of this section are of one machine and numerical
library (model.md, 12.13).

**Fields with side trees: no number of this section is of one.** Such a field has side trees of its
drawn vessels, and its beds are laid in lines (model.md, 12.15). It is what `octa_dataset` builds
of the eyes that it grows; `vnv_capillary_report` builds every field without side trees, whatever
the default is, says so, and refuses a network with side trees that it is given. The rows that ask
whether the rules of such a field do what they say, on vessels that run through each other, on the
zone beside arteries and on the avascular zone and its label (H1, H6, H7, I1 to I4, D2, D3 and D7),
and a few that say what the beds have become (D5, E4 and E6), were read on the fields of 3 mm at
the fovea of two such eyes, once, and stand in model.md, 12.15. That is no validation of them, and
two eyes are no sample. The other rows are not reported for such a field, and several would have to
be read otherwise there: they find the drawn vessels or the capillaries by their roles, and a piece
of a side tree or of a crown is neither; and G5 compares a network with the segments of the node
table, beside which the vessels of such a field lie. What the numbers of its side trees and of its
beds were chosen on, and how its pictures stand beside real ones, is in section 7.9: those of its
two deeper beds were chosen by a search over the settings of the deep bed and of the camera
together, on numbers of four published pictures of the deep slab of one device, by readers who put
versions of three eyes in the order of their likeness to these, and by counts of the pairs of a
superficial and a deep picture of one scan; the ways on which its lines are laid by readers alone,
who said which of two versions of an eye is nearer to these pictures; and forty-one numbers of the
vessels anew by readers who saw scans as a device saves them (section 7.12). In the last test of
that slab eight readers, AI vision models that did not know which picture was which, called 25 of
48 scans of the model real and 29 of 48 saved ones; but the three of them who were shown no scan
with the trace of a blink had every picture right. What the tests hold of a field with side trees
is that the code does what its rules say (model.md, 12.15).

## 4. The blind panels

Whether a simulated network looks like a retina was put to judges who did not know which
pictures were real. Four panels were run while the model was built. Sections 4.1 and 4.2 say
how and by whom, 4.3 and 4.4 give the result, and 4.5 onwards give each panel with its table.

**The fourth panel judged an earlier state of the engine.** The calibers of its eyes differed more
from eye to eye (`eye_caliber_sd` 0.07 then, 0.055 now; section 3.7), its template round the fovea
pointed straight at it and its watersheds lay twice as far apart ([model.md](model.md), section
4.2). With the numbers of that time a seed still gives the eye that the panel saw. Where this
section says "the engine of this package" of panel 4, it means that state. The eyes as they are now
have not been judged by a panel; drawings of their macula have been read once, beside those of a
step between (4.9).

### 4.1 Protocol

- **Tiles.** Two sets. "bw": black vessels on white, 8 expert masks of real eyes among the
  simulated ones. "av": arteries red, veins blue and green for what a label leaves unassigned, 5
  real artery/vein labels among the simulated ones. Panel 4 showed 9 and 6, which is all 15
  real eyes, each in one set. Each tile is a working image shown at twice its size. Tiles are
  named by random codes and the proportions of real and simulated are not disclosed.
- **Judges.** Three, each with a different written brief: a *retina specialist* judges the
  anatomy, a *vascular morphologist* the structure of the trees, and a *forensic image analyst*
  asks only whether a tile is real or synthetic, by any cue, and reports cues of the drawing and
  cues of the vessel pattern separately. Each judge rates every tile for realism of the vessel
  pattern from 1 to 10 (10: cannot fault it as a healthy human retina; 7: plausible at a glance
  with identifiable flaws; 4: clearly artificial but retina-like in layout; 1: not a retina),
  calls it real or simulated with a confidence, and names the visual evidence. Then the judge
  groups the tiles believed simulated into families, ranks the families and says what would do
  most to make each pass.
- **Rules.** A judge sees only the tiles and the instructions, may enlarge tiles and run
  measurements on them, and has no access to the answer key or to any generator.
- **Score.** Per source, the mean realism and the share of ratings that called the tile real.
  The real masks are the yardstick: a model passes when its tiles are rated, and called real, as
  often as they are.
- **From panel 2 on**, every simulated eye is drawn through the observation model in the frame
  of a real photograph chosen at random, one field mask (the part of the frame inside the field
  of view of all 15 photographs) is laid over every tile, real or simulated, and a network or a
  real eye is in one set only. From panel 3 on, the simulated tiles of the "av" set are coloured
  by the artery/vein labeller of section 2.4, and the judges are told that the real masks come
  from more than one labelling hand and that the simulated tiles imitate both.
- **In panel 4** every simulated eye is shown once: each family of simulated eyes has seeds of
  its own, and the judges are told that no two tiles show the same eye. Panel 3 had shown ten
  trees twice (section 4.7).
- **Seeds.** Panel 1 showed seeds on which the candidates had been developed (11, 202, 909,
  4242). Panels 2 and 3 showed seeds whose pictures nobody had looked at before (5, 808, 1234,
  2718, 31415; then 7, 4096, 65537, 271828, 161803), and so did panel 4 (for the engine of this
  package 1013, 2237, 4099, 6007 and 65539 in black and white, 31339, 161807 and 271829 with
  arteries and veins).

`vnv_blind_panel` makes such tiles, the instructions of the three briefs and the answer key, and
scores the ratings (section 6.3).

### 4.2 Who the judges were, and what that limits

**The judges were AI vision models: general-purpose multimodal language models that look at
images and can run code on them. They were not ophthalmologists, and not graders trained on
fundus images.** "Retina specialist", "vascular morphologist" and "forensic image analyst" are
the briefs they were given, not their qualifications. This limits what the panels establish:

- The scores are not clinical judgements. What such a judge takes for "a healthy retina" comes
  from whatever images it was trained on and from the real tiles of the same panel, which it was
  told to look through first because they resemble each other.
- The three judges are systems of one kind. Their agreement is not the agreement of three
  independent experts, and it overstates how certain the result is.
- They measure. The forensic judge computed skeleton graphs, vessel areas and pixel statistics
  on the tiles and found, for example, that every simulated tile of panel 3 has a vessel area of
  9.7 to 10.8 %. A human grader at a screen would not, and would see other things.
- They can be wrong about real images: in panel 2 the retina specialist called nine of the 13
  real tiles simulated, and in panel 4 the forensic analyst called ten of the 15: every mask
  drawn in smooth strokes, and none of the five that are painted by hand.
- What they say about the pictures is not a measurement. The judges of panel 3 wrote that real
  vessels taper continuously between branch points; measured on the labels, they do not
  (section 4.7).
- A pass would have shown little: that a model fools these judges does not show that it fools a
  clinician. A fail is easier to read, because the judges say why, and each reason is a
  concrete, checkable property of the pictures (compare
  [vnv/contact_sheet.png](vnv/contact_sheet.png)).

The tiles and ratings of the four panels are not part of this repository; the tables below are
the record. Scores are comparable within a panel. Between panels they can be compared only
through a family shown in both: the engine of panel 1 was rated 6.61 and 6.92 there and 4.72 and
4.92 in panel 2, on other seeds and drawn differently; the best refinement of panel 2 was rated
4.50 and 5.00 there and 5.00 and 5.25 in panel 3, on other seeds and with the same path model;
the two best families of panel 3 were rated 5.89 and 6.17, and 5.83 and 5.58, there and 5.56 and
6.00, and 5.00 and 5.00, in panel 4, on other seeds, with their caliber anchors set again and
drawn by the refined observation model. The yardstick moves as well: the real masks were rated
8.71 and 9.10 in panel 3 and 7.28 and 8.36 in panel 4.

### 4.3 All panels at a glance

One row per panel; the subsections after the standing result give each panel in full.

| Panel | Tiles, real + simulated | Expert masks: realism bw / av; said "real" | Best simulated family: realism bw / av; said "real" | The engine of this package |
|---|---|---|---|---|
| 1 | 13 + 23 | 9.31 / 9.47; 39 of 39 | 6.61 / 6.92; 0 of 15 | its first ancestor is the best family |
| 2 | 13 + 20 | 8.31 / 8.93; 30 of 39 | 4.72 / 4.92; 0 of 15 | not yet built |
| 3 | 13 + 25 | 8.71 / 9.10; 39 of 39 | 5.89 / 6.17; 0 of 15 | the engine it was refined from: 5.83 / 5.58; 0 of 15 |
| 4 | 15 + 18 | 7.28 / 8.36; 31 of 45 | two families level: 5.77 / 5.67; 1 of 24, and 5.56 / 6.00; 0 of 15 | 5.77 / 5.67; 1 of 24, with the caliber spread, the template round the fovea and the watersheds of that time |

### 4.4 The standing result

- **No simulated eye passes for real.** In four panels, 86 simulated tiles received 258 ratings,
  and one of them said "real": in panel 4 the forensic analyst took one artery/vein tile of the
  engine of this package for real, while the other two judges called the same tile simulated.
  It is the first such verdict in four panels. It is one of 24 ratings of that engine, against
  31 of 45 for the real masks beside it, and it came from the judge who took ten of the 15 real
  masks for simulated (section 4.8).
- **The engine of this package is rated 5.7 out of 10** (5.77 bw, 5.67 av; 24 ratings) against
  7.7 for the real masks of the same panel (7.28 and 8.36; 45 ratings). On the scale given to
  the judges, 7 is "plausible at a glance with identifiable flaws" and 4 "clearly artificial but
  retina-like in layout". In that panel it scored 0.7 above the engine it was refined from
  (5.0) and level with the growth model of panel 2 drawn with the path model of panel 3 (5.7).
  The rating is of its eyes as they were then. The eyes that the package grows now have not been
  rated.
- **The judges separated real from simulated less well in panel 4 than in panel 3.** Of 99
  verdicts 84 were right, against 114 of 114. Of 45 ratings of real masks 14 said "simulated"
  (panel 3: none of 39): ten by the forensic analyst and four by the retina specialist. The
  morphologist separated all 33 tiles correctly. The gap in mean realism between the real masks
  and the packaged engine narrowed from 3.1 points to 2.0, and it narrowed because the real
  masks were rated lower (7.7 after 8.9), not because the simulated eyes were rated higher: the
  two best simulated families were rated 6.0 and 5.7 in panel 3 and 5.7 and 5.7 in panel 4.
- **Not established:** how much of that is the simulated eyes coming closer and how much is the
  panel. Panel 3 had helped its judges with trees shown twice, and panel 4 had not; the
  observation model changed between the two; it is one panel of three judges of one kind. Nor
  is it established whether what was changed after the panel, the spread of the calibers, the
  template round the fovea and the watersheds, changes how whole eyes are judged. And nothing is
  established about human graders.

**What a human grader would most likely still notice.** No human has graded these images, so this
is an expectation, drawn from the faults that the judges of panel 4 ranked highest and that are
plain to see in [vnv/contact_sheet.png](vnv/contact_sheet.png): first the optic disc, where the
trunks meet in one point as straight spokes, or leave one smooth bar, instead of forming an
irregular knot beside an empty cup with hair-fine twigs round it; then the macula, whose twigs end
in forks of two equal prongs about a free middle that is too large (4.9), where real eyes show
combs of short twigs facing a horizontal band; strokes of constant width between branch points; an
artery and a vein drawn as rails or on top of each other; and, on a sheet of many eyes, one that
is too sparse or too heavy, which the calibration of section 3.7 has made rarer and not
impossible. The vessel that ran on from the upper into the lower system temporal to the fovea,
which the judges ranked second, should be seldom seen since the watersheds were moved together: no
more labelled vessels cross the raphe now than in real eyes (1.6, and 2.0 with thirty seeds, for
2.4; 3.5). A grader who works with fundus
photographs daily may notice things that no judge named.

### 4.5 Panel 1: which kind of growth model

Four candidate growth algorithms, each built to the same interface, and the earlier particle
model. 36 tiles (22 bw, 14 av), 108 ratings. All simulated networks were drawn at their true
calibers in one fixed frame by one piece of code; the observation model did not exist yet.

| Source | Tiles, bw + av | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|
| Expert masks of real eyes | 8 + 5 | 9.31 | 9.47 | 39 of 39 |
| A capillary plexus remodelled by flow (the ancestor of the engine of this package) | 3 + 2 | 6.61 | 6.92 | 0 of 15 |
| Accretion: vessels added one by one where tissue is unserved | 3 + 2 | 5.44 | 5.42 | 0 of 15 |
| Space colonization | 3 + 2 | 4.06 | 4.17 | 0 of 15 |
| Sink-driven angiogenesis | 3 + 2 | 3.44 | 3.50 | 0 of 15 |
| The particle model (commit 091564c) | 2 + 1 | 1.83 | 1.83 | 0 of 9 |

All three judges ranked the plexus model first of the simulated families. Its global statistics
were already inside the range of the real tiles by the forensic judge's own measurements
(vessel density, caliber distribution, branch points per length, the ratio of vein to artery
calibers, the size of the foveal void), and every one of its tiles was still called simulated.

**What gave it away.** (1) The nerve head: every trunk sprang from a single point, 10 to 15
thick trunks at every clock hour, with almost no fine vessels at the disc. (2) Texture: smooth
ribbons of constant caliber with an even undulation, short blunt twigs with too few generations, side
twigs leaving both sides of a parent at one point. (3) Arcades asymmetric or doubled, vessels
crossing the raphe, arteries and veins as two loosely related trees. (4) The test itself leaked:
constant-width strokes without broken thin vessels, one pixel-identical field mask on every
simulated tile, the fovea at the exact centre of the frame and the disc always on the same
side, and five networks shown in both sets, which the judges matched.

**What was changed.** The plexus model was taken as the base. The leaks of the test became the
observation model and the rules of the panel tool (section 4.1). The model got a nerve head with
tissue sites and prescribed central vessels, a field that lets the plexus leave the disc at its
poles first, calibers by anchors and a path model.

### 4.6 Panel 2: three refinements against the unchanged engine

Three refinements of the plexus model, each with a different growth module and all with a new
path model (a vessel as a string under tension), and the engine of panel 1 unchanged. 33 tiles
(20 bw, 13 av), 99 ratings. All simulated eyes were drawn through the observation model.

| Source | Tiles, bw + av | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|
| Expert masks of real eyes | 8 + 5 | 8.31 | 8.93 | 30 of 39 |
| The engine of panel 1, unchanged | 3 + 2 | 4.72 | 4.92 | 0 of 15 |
| Front limited by supply, nerve head with central vessels | 3 + 2 | 4.50 | 5.00 | 0 of 15 |
| Explicit nerve head, plexus spreading in lobes | 3 + 2 | 4.39 | 4.33 | 0 of 15 |
| Template of nerve-fibre courses, pressure step at the raphe | 3 + 2 | 4.28 | 4.08 | 0 of 15 |

The refinements did not score above the engine they refined. They had fixed the point hub, the
calibers and the branching angles, and brought in new faults that the judges saw at thumbnail
size.

**What the drawing did.** In the bw set the drawing no longer separated real from simulated:
the forensic judge wrote that the layout gave the simulated tiles away and the drawing did not,
and the retina specialist took nine real masks in the smooth labelling style for the best
simulated program. In the av set the drawing still separated them: real labels carried 2.4 to
8.7 % green, simulated ones 1.1 to 1.6 %, only at exact overlaps.

**What gave the simulated tiles away.** (1) The macula: a vessel-free corridor along the
horizontal meridian from the fovea to the edge of the field, with twigs standing on it like the
teeth of a comb (a clean stripe in 11 of the 20 simulated tiles and a weaker elongated void in 5
more; in no real tile), an avascular zone too large, and only hair-thin vessels inside the
arcades. (2) The disc: a trunk or a pair of trunks passing straight through it like a spine or a
ladder. (3) Paths: trunks as polylines, straight runs with a kink at every junction. (4) No
artery-vein couples: 0 to 2 stretches of vessels running in contact per tile against 5 to 11 in
the real tiles of the smooth style. (5) In the unchanged engine: the point hub with about 13
thick trunks leaving in all directions, and trunks that do not taper.

**What was changed.** In the growth model: a watershed of its own for each system instead of one
barrier along the meridian; a smaller avascular zone (0.62 to 0.42 mm); a late field that opens
when it is encircled and stays plastic, so that feeders of the macula merge into larger vessels;
couples of trunks next to the disc; short stems on the nerve head, wide from the start, and thin
branches to its rim. In the path model: a vessel as an elastic rod instead of a string, which
passes a side branch without a notch. In the observation model: the artery/vein labeller, the
hands of the individual labellers and the shortest piece that is drawn. In the instructions: the
judges are told that the real masks come from more than one labelling hand. And the targets of
the scorecard were measured again (section 5).

### 4.7 Panel 3: the engine that this package held first

Five families made of two growth models and their variants and two path models. 38 tiles (23 bw,
15 av), 114 ratings. All simulated eyes were drawn through the observation model as it then
was, with one labeller pooled over the masks of each kind (the package still draws that way
with `observation.pooled_labeller_params(frame)`; section 6.3), artery/vein tiles in the
labeller's colours. Family B is the engine that was packaged after this panel and that the
engine of this package was refined from.

| Source | Growth model | Path model | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|---|
| Expert masks of real eyes | | | 8.71 | 9.10 | 39 of 39 |
| A | front limited by supply (panel 2) | rods | 5.89 | 6.17 | 0 of 15 |
| **B: packaged after this panel** | a watershed for each system, couples of trunks | rods | 5.83 | 5.58 | 0 of 15 |
| C | as B | strings (panel 2) | 5.11 | 5.08 | 0 of 15 |
| D: the best refinement of panel 2, unchanged | front limited by supply (panel 2) | strings (panel 2) | 5.00 | 5.25 | 0 of 15 |
| E | a variant with companion vessels at every caliber | rods | 3.89 | 4.17 | 0 of 15 |

Each family is 3 bw and 2 av tiles. The rod path model is worth 0.5 to 0.9 points on either
growth model (D to A, C to B). The growth model of family B is level with the one it was
derived from (5.7 against 6.0 pooled over both sets, 15 ratings each). It was taken because it
removes the empty corridor along the raphe, which judges still named on tiles of family A, and
is faster; its rule for couples added tracks of two vessels at a constant gap (item 2 below).
Family E put small vessels through the fovea and ran arteries and veins as rails at every
caliber.

**A flaw of this panel.** Families that share a growth model were shown on the same seeds, so
ten trees appear twice, once per path model: A with D, and B with C. All three judges found the
pairs. Since no two eyes share a tree, both members of a pair are simulated, and by the judges'
own account 20 of the 25 simulated verdicts rest largely on that, the five tiles of family B
among them. The judges state that their realism scores do not rest on it. Of their verdicts
without the pairs they say this: the retina specialist would still have called every one
simulated, with a confidence of about 0.85 to 0.9 instead of 0.95; the morphologist wrote that
a single tile of the best group shown alone would be hard to call. Panel 3 therefore
established the realism scores of family B, and did not establish how often its tiles would be
called real in a panel that shows every eye once. Panel 4 showed it that way: none of 15
ratings.

**What the judges found right** in families A and B: the gross plan (disc-fovea distance, two
temporal arcades, a vessel-free centre with converging small vessels), alternation and the ratio
of vein to artery widths; on the morphologist's measurements branch density, spacing of branches
along trunks, junction angles, tortuosity, number of loops and the caliber spectrum could not
be told from real. The drawing, in both labelling hands, was not used against the tiles.

**What gave them away**, most damaging first, by agreement of all three:

1. **The optic disc.** One tidy trunk (a crescent, a spindle of two arcs) lies across the disc
   and every vessel leaves it tangentially from its two poles; nothing emerges from or ends at
   a cup. In the real tiles 8 to 12 vessels of unequal caliber converge on a cup and stop there
   bluntly, with gaps, overlaps and knots, and fine twigs cross the rim all round.
2. **Rails.** An artery and a vein run as twins of equal caliber at a constant gap for hundreds
   of pixels, and bundles of two or three thick vessels leave the disc strictly parallel. Real
   couples run together briefly, with unequal widths, then separate, braid and cross.
3. **Caliber.** Two tiers, thick trunks and hairline twigs, with little between; constant width
   between branch points with a step at each; arcade trunks still thick at the edge of the
   frame. Real vessels taper over a wide range.
4. **The nasal side.** Real: a fan of long, nearly straight radial vessels with few branches.
   Simulated: wavy, forking trees.
5. **The macula.** Too schematic: a starburst of equal spokes, a thin vessel concentric with the
   fovea, or arcades closing into a ring round it.
6. **Regulation.** Every simulated tile has a vessel area of 9.7 to 10.8 % (real 8.9 to 12.1 %),
   veins 10 to 15 % wider than arteries (real 4 to 21 %) and an avascular zone of one size.
7. **Twigs.** Uniform, short, evenly sprinkled, as dense at the edge of the field as in
   mid-periphery, where real labels fade.
8. **Branch points.** The parent runs straight through at 46 to 59 % of medium branch points,
   against 31 to 47 % in real tiles (and 23 to 36 % with the string path model: real lies between
   the two path models).
9. **The drawing**, by measurement only: 19 to 29 isolated fragments per simulated tile against
   0 to 16 in real ones, and crossing marks in artery/vein tiles that are round where real ones
   have the shape of the overlap.

**What was measured before anything was changed.** Each item was first measured on the real
labels, by the code that then measured drawings of the model (nine artery/vein labels at the
resolution of the photographs; the measurements were made while the model was built and are not
part of the package). Two of the judges' statements did not hold as they were made:

- *Real vessels do not taper between branch points* (item 3). Along labelled branches wider
  than 40 um the width changes by 0.2 % per mm in the median, for arteries and for veins
  (quartiles -5 % and +4 %). At a branch point it steps down, and the step is complete within
  about 0.1 mm, in the labels as in the drawings. What the drawings lack is a slow irregularity
  of the width within a branch: 1.8 to 2.0 % in the labels against 0.8 %. The caliber law was
  therefore left as it is.
- *Rails exist in real eyes* (item 2). A stretch of 0.5 mm along which an artery and a vein keep
  their distance within 16 um occurs in the real labels too (0.6 mm per eye, the longest
  0.85 mm). What the model did wrong is that every close couple was such a stretch over its
  whole length: a real couple changes its distance by a quarter of itself over a run of 0.7 mm,
  and its walls touch along 8.5 % of its length, against 2.7 % in the model.

**What was changed.** In the growth model: the nerve head has a cup, the central vessels
surface on its nasal side, every eye has a plan of its own for the vessels on the disc, and the
nerve head has a demand of its own (item 1); a template lets vessels leave the disc radially on
its nasal side (item 4) and converge on the fovea, and the core of the macula matures
irregularly (item 5); the demand of the retina falls towards the edge of the imaged region and
nasal of the disc (item 7); couples of trunks are favoured only close to the disc (item 2); and
an eye has traits of its own: the caliber of its vessels, the ratio of its veins to its
arteries, the size and outline of its avascular zone, the demand of its macula (item 6). In the
path model: the gap between the two vessels of a couple varies along their course (item 2),
forks of comparable daughters are opened (item 8), and on the nerve head every trunk is a
course of its own from where its central vessel surfaces (item 1). In the observation model: a
labeller of its own for every photograph, vessels that are lost in the cup of the nerve head
and let go before the rim of the field, crossing patches in the shape of the overlap, and a
sideways wander of wide strokes (items 1, 7 and 9; section 2). In the panel: every simulated
eye is shown once. [model.md](model.md) describes the rules; section 3.8 says what they did to
the scorecards.

### 4.8 Panel 4: the engine of this package

Three families, every simulated eye shown once: the engine of this package on eight seeds, and
on five seeds each the two best families of panel 3. 33 tiles (20 bw, 13 av), among them all 15
real eyes, and 99 ratings. All simulated eyes were drawn through the observation model as
packaged but for the four differences that section 6.3 lists (the image scale, parameters since
rounded to pixels, the field of view and the rule of the rim). Before the panel, the twig anchor
of the caliber law and the spread of couples were set again for each family, on drawings of four
other eyes through that observation model ([model.md](model.md), sections 5.2 and 5.6). The
eight eyes of the engine of this package were grown with the spread of the caliber trait that it
had then (`eye_caliber_sd` 0.07). The package has 0.055 since (section 3.7), with which these
seeds have caliber factors of 0.91 to 0.98 where the panel saw 0.89 to 0.98; and since its template
round the fovea leans they are other trees as well (the end of this section).

| Source | Growth model | Path model | Tiles, bw + av | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|---|---|
| Expert masks of real eyes | | | 9 + 6 | 7.28 | 8.36 | 31 of 45 |
| **The engine of this package** | as packaged then: the caliber spread of 0.07, a template that points at the fovea, watersheds 0.70 mm from the meridian | as packaged | 5 + 3 | 5.77 | 5.67 | 1 of 24 |
| A of panel 3 | front limited by supply (panel 2) | rods of panel 3 | 3 + 2 | 5.56 | 6.00 | 0 of 15 |
| B of panel 3: the engine packaged before this one | a watershed for each system, couples of trunks | rods of panel 3 | 3 + 2 | 5.00 | 5.00 | 0 of 15 |

Mean realism by judge, bw / av, with the number of tiles that the judge called real:

| Source | Retina specialist | Vascular morphologist | Forensic analyst |
|---|---|---|---|
| Expert masks of real eyes | 7.83 / 8.92; 11 of 15 | 8.00 / 8.67; 15 of 15 | 6.00 / 7.50; 5 of 15 |
| The engine of this package | 5.60 / 5.83; 0 of 8 | 5.90 / 5.00; 0 of 8 | 5.80 / 6.17; 1 of 8 |
| A of panel 3 | 6.00 / 6.50; 0 of 5 | 5.17 / 6.25; 0 of 5 | 5.50 / 5.25; 0 of 5 |
| B of panel 3 | 5.50 / 5.00; 0 of 5 | 5.17 / 5.25; 0 of 5 | 4.33 / 4.75; 0 of 5 |

**What the scores say.** Pooled over both sets, the engine of this package is rated 5.73,
family A 5.74 and family B 5.00. The refinement lifted its base by 0.7 points: in the
black-and-white scores of all three judges and in the artery/vein scores of two. It did not
pass the growth model of panel 2, which again scored at the top with nothing changed since
panel 2 but its path model and its twig anchor. Two judges put the engine of this package first
of the simulated families (the morphologist in black and white, the forensic analyst in both
sets); the retina specialist put family A first. Family B lost most to the refined observation
model: its trunks cross the cup, where the labeller now loses them, and are drawn as stubs with
round ends on either side of a blank gap. The engine of this package was taken because it is
level with the best family of the panel, is the only one with a tile that a judge took for
real, differs from eye to eye, in the median of what was measured, nearly as much as real eyes
do (section 3.7) and came closer to the real labels in what was measured while it was built:
the vessels that cross the rim of the disc, the direction of the nasal vessels and the fall of
vessel density towards the edge of the field ([model.md](model.md), section 4).

**The verdicts.** The forensic analyst called the artery/vein tile of seed 31339 real, with a
realism of 8.5 ("veins thicker than arteries, natural confluences, several tributaries fanning
into one macular venule, and the artery-vein pair overlapping near the disc"). The other two
judges called the same tile simulated and rated it 5.5. It is the first verdict "real" for a
simulated tile in four panels, and it has to be read beside that judge's other verdicts: the
forensic analyst called real the five real tiles whose masks are painted by hand and no other
real tile, took all ten real masks drawn in smooth strokes for simulated, and ranked a group of
eight real tiles as the best simulated program. The simulated tile it took for real was drawn
in the frame and hand of the hand-painted mask 12_h. Its strongest cue, by its own account, was
the stroke: "constant-width polyline strokes" against a hand with "continuously varying
calibre, webbed junctions, tapering twig ends". In this panel that cue separated the two
labelling hands of the real masks, not the real masks from the simulations. The retina
specialist took
four real tiles for simulated and wrote of two simulated tiles that they could be real; they
are one tile of family A and one of family B, rated 7.5 and 8, and none of the engine of this
package, whose tiles that judge rated 5 to 6.5. The morphologist separated all 33 tiles
correctly. Of 99 verdicts 84 were right.

**What the judges found right** in the engine of this package: the arcades, the alternation of
arteries and veins and the marks at their crossings, veins wider than arteries, the raggedness
of the edges and the dashes of thin twigs. The forensic analyst measured vessel density, the
spectrum of widths and the topology of the skeleton on every tile and could not separate real
from simulated by them.

**What gave it away**, most damaging first:

1. **The optic disc.** All trunks meet in one point as straight spokes, a star of 14 to 20
   rays, or leave one smooth bar. Real tiles show a hollow cup beside an irregular, vertically
   elongated knot of overlapping trunks with slits and holes, and hair-fine dotted twigs round
   the disc. The simulated tiles have neither.
2. **A link across the raphe**, new with this engine. Temporal to the fovea a vessel runs on
   from the superior into the inferior system, thinnest mid-way, as if the tip of an arteriole
   were continuous with the tip of a venule, with thin closed meshes and lens-shaped double
   paths beside it; in colour the path changes from red to blue. The morphologist found it on
   all five black-and-white tiles; the retina specialist describes a medium vessel that joins
   the upper and the lower arcade round the temporal side of the macula. In real eyes the tips
   of superior and inferior twigs interdigitate and do not join.
3. **The macula.** A sunburst of forked twigs, brooms and long ruler-straight twigs round a
   round free zone. Every real tile shows horizontal macular arterioles crossed at right angles
   by venules, combs of short parallel unbranched twigs that face a horizontally elongated free
   band, and a fan of dashed twigs between disc and macula.
4. **Strokes.** Constant width between branch points in a few classes of caliber, edges that are
   noisy pixel by pixel, clean junctions without webbing, round ends, long unbranched stretches,
   trunks that kink at junctions, and jumps from thick to hair-thin. Real labels have a caliber
   that varies continuously, webbed junctions, tapering ends, hooks and small spurs. Part of
   this is the vessel model's and part the observation model's (section 2.6).
5. **Eyes too sparse**, new with this engine. Two of its eight eyes (seeds 1013 and 161807) are
   the sparsest tiles of the panel, with a vessel area of about 8 % of the field against 10 to
   12 % and a very large empty macula: the traits of the individual eye overshoot at the low
   end. This is the first item that the package acted on (items 2 and 3 followed, see below): the
   spread of the caliber trait was calibrated (section 3.7). Drawn again with that spread in the
   frames of the panel, before the template leaned, the two eyes covered 8.5 and 8.2 % of the
   field, where with the spread of the panel they covered 8.2 and 7.9 %: less sparse, and still
   below every real mask (8.9 % at least).
6. **Couples** drawn as rails, or exactly on top of each other for 300 pixels.
7. **Crossings without a mark.** Artery/vein tiles drawn in the frames of the labels 01 to 04
   carry no green at crossings, as those four real labels do not. The judges read the absence
   as a sign of a simulation, on the real label 01_h too, which the retina specialist called
   simulated partly on that ground.

Four things have been changed in the engine since panel 4. In response to it, the spread of
the caliber trait was narrowed from 0.07 to 0.055 (item 5; section 3.7), the template round the
fovea leans towards the side of the disc where it pointed straight at the fovea (item 3), and the
watersheds of the two systems lie half as far apart (item 2; both [model.md](model.md), sections
4.2 and 4.6, and 4.9 below). And the closing step of development no longer cuts off a vein that
cannot leave the plexus edge of an artery (section 4.7 there); no eye of the panel had such a
vein. With `eye_caliber_sd` 0.07 and the numbers that section 4.2 there gives for the engine
before, it grows the eyes that were judged. The eyes that it grows by default have not been before a
panel: the scores of this section are not theirs. The list above remains the list of the open
problems, items 2, 3 and 5 included.

### 4.9 Two readings of drawings of the macula

The template round the fovea and the distance of the watersheds were each put to readers before
they were taken. The readers were AI vision models of the kind of the judges (4.2), nine in each
reading, and none read twice. Each saw twelve drawings, one after the other: the square of 5.2 mm
about the fovea, with the disc to the right, of four real eyes (expert masks of section 1) and of
four simulated eyes of either of two versions, drawn by the observation model as an expert labels a
photograph. No reader saw an eye twice, and nobody had looked at the seeds before (3101 to 3112 in
the first reading, 3113 to 3124 in the second). A reader said of each drawing whether it is real or
simulated and how sure that is, from 50 to 100; a drawing that was called simulated with the
certainty c counts as 100 - c.

| Reading | Drawings | Mean certainty that a drawing is real (standard error over the nine readers) | Called real, of 36 |
|---|---|---|---|
| 1 | The template points at the fovea, the watersheds lie 0.70 mm from the meridian: the engine of panel 4 | 33.0 (3.8) | 7 |
| | The template leans, 0.70 mm | 42.9 (4.5) | 13 |
| | Expert masks | 71.7 (4.9) | 31 |
| 2 | The template leans, 0.70 mm | 31.2 (3.6) | 5 |
| | The template leans, 0.35 mm: the engine of this package | 36.5 (5.5) | 10 |
| | Expert masks | 74.4 (2.8) | 34 |

Reader by reader the later version was held the more real by 10.0 (standard error 4.7) in the
first reading and by 5.2 (5.3) in the second. What would be done was set down before the drawings
were made: the lean is taken if its drawings are held the more real by more than one standard
error and are not called real less often; the smaller distance, which counts of real drawings ask
for ([model.md](model.md), section 4.6), is taken unless its drawings are held the less real by
more than one.

The macula of the model stays far from that of a real eye. The readers name forks of two equal
prongs at nearly every tip, vessels that keep their width and then break into threads, the want of
wide vessels, and a free middle that is too large. Counts of 15 real drawings and of twelve of the
model bear out the last two and show one thing more: vessels wider than 50 um make up a fifth of the
length in the square where they make up a third in real ones, the free middle has a mean radius of
0.90 mm for 0.74 mm, and the length of vessel per area varies between drawings of the model with a
standard deviation of 0.60 mm per mm^2, between real ones of 0.25. Free ends and forks are as many
for their area as in the real drawings.

## 5. The lesson about scorecards

Twice in this project numbers that were meant to measure realism were satisfied by pictures
that were not realistic.

**First: a composite score.** The earlier model was tuned, change after change, against a score
of 33 image statistics. A real eye left out of the targets scored 26.4 ± 20.2 on its 19 image terms;
the model's own seed scored 31.9, inside the distribution of real eyes
([comprehensive_review.md](comprehensive_review.md), findings measurement-1 and -2). Panel 1
rated its pictures 1.8 out of 10. The score was made of densities and histograms; none of its
terms could see a trunk that loops, an artery that crosses an artery or a vein through the
macula.

**Second: wrong targets in an anatomy scorecard.** The scorecard written for the new model had
anatomical targets, and some of them were wrong as defined. Two did damage:

- *"No vessel wider than 40 um within 1.36 mm of the fovea."* The 1.36 mm was the radius of the
  largest disc free of such vessels whose centre may lie anywhere within 0.15 DFD of the fovea:
  a statistic of the largest void, not of the macula. From the fovea itself the nearest such
  vessel is 0.23 DFD, about 1.1 mm.
- *"No vessel crosses the horizontal meridian temporal to the fovea."* Real masks average 4.6
  crossings of that line between 0.3 and 1.0 DFD from the fovea, 0.4 of them by vessels wider
  than 40 um. The raphe is not the horizontal of the image (it makes 170 ± 4 degrees with the
  line to the disc; Huang et al. 2014), and what real eyes lack is larger vessels crossing it.

The three refinements of panel 2 were built towards these targets. Against the unchanged engine,
the nearest vessel wider than 40 um moved from 0.82 mm to 1.12, 1.16 and 1.31 mm, and the
crossings of the meridian fell from 6.8 per eye to 5.3, 3.2 and 0.7. The panel named exactly the
consequences as what gave the tiles away: a macula that holds only hair-thin vessels, an
avascular zone too large, and a vessel-free corridor along the meridian with twigs like the
teeth of a comb. The refinement that met both targets best was rated lowest (4.28 and 4.08),
below the unchanged engine (4.72 and 4.92).

Other targets of that scorecard were wrong without doing visible damage: a junction exponent of
2.2 to 2.8 for veins, which mixed up the exponent of flow against diameter across trunks (2.84;
Riva et al. 1985) with the exponent at junctions (1.95 to 2.1; Luo et al. 2017); angles between
daughters of 87 to 90 degrees, read from the centre of a skeleton's junction, which makes a
drawn junction about 5 degrees wider than its centrelines (81 degrees when read along the
branches, in agreement with the literature); a deviation of the main vessel at a side branch of
16 degrees (13); and lengths from pixel chain codes, which are 5.5 % long.

**How it was caught.** Not by the scorecard, which the refinements satisfied better than the
engine they were worse than. It was caught by the blind panel, and then by measuring each target
again on the real labels with the same code that measures the network.

**What exists because of it.**

- *One definition for label and network.* Every target taken from the labels is measured on
  the labels and on the network by one definition, and the tests require a synthetic tree
  drawn as a label to give the numbers of the tree (section 3.1). Each target records its
  source and, where sources disagreed, the choice that was made.
- *Negative controls.* Statistics are held to rejecting images that are not retinas, and to
  accepting a real eye that was left out (section 3.3).
- *No composite score.* `vnv_report` counts quantities off target and prints, at the top of
  every summary, that the numbers are diagnostics. Nothing is summed and nothing is to be
  optimised: a model tuned until its table is clean has been fitted to the table. The
  report on the capillary beds goes a step further and does not count: a row is read by
  itself, and its summary says so in its first lines (section 3.9).
- *The blind panel is the arbiter*, with the limits of section 4.2.

The corrected scorecard is not sufficient either. The faults that the judges of panels 3 and 4
ranked highest (a trunk across the disc, then a star of trunks that meet in one point; rails; a
link across the raphe; a macula of forked twigs) are counted by none of its 49 quantities. And
the refinement between those two panels, which the judges rated 0.7 points above its base,
shows in the scorecard as no improvement (section 3.8).

**A third case, and its repair.** The engine that the package held first made eyes that were
too alike. The remedy was to give every eye a caliber of its own, with the spread that trunk
calibers have between real eyes, and the scorecard confirmed that trunk calibers then varied
as they should. What the same factor does to the twigs at a labeller's visibility threshold
had not been looked at: the amount of vessel in a drawing varied 1.4 times as much as between
real masks, and two of the eight eyes of this engine in panel 4 were the sparsest tiles of the
panel. A number can be right, in its mean and in its spread, for the quantity it was set on
and wrong for one that nobody measured.

**A fourth case: one definition in name only.** The rule that a target is measured on the
labels as on the network was held by tests on synthetic trees, and the trees of the tests had
what a network has: every vessel an artery or a vein, and no caliber within a pixel of the
limit of a class. Real labels have a third colour and brushes of exactly 6 and 10 px. On them
the first version of the corrected scorecard counted an unassigned vessel as an artery and as
a vein, read the width of a vessel on a lattice that never put such a brush above its limit,
and took the blob of a crossing or of a junction for one wide vessel (section 3.1). Two dozen
targets about the disc, the arcades and the raphe were off, by up to 0.6 tolerances (6.3
arteries wider than 52 um where the labels show 6.8; a widest artery of 122 ± 23 um where
they show 118 ± 16; a spacing of arteries and veins of 0.075 DFD where it is 0.080). None of
it changed which quantities are far off. None of it was seen by a test until the test trees
were given what the labels have.

The second version was wrong in its turn, and again where its tests had no example. It read
the stroke under the middle of a run of label on the circle, and where a branch leaves its
vessel along the circle that is the branch. Two real eyes have such a place. One of them
(mask 04) lost 29 um of its venular equivalent and became the outlier of the 15 in the ratio
of the two equivalents, which made the real eyes seem to differ in that ratio by 0.055 where
they differ by 0.041, and in the venular equivalent by 25 um where they differ by 22. The
conclusion about the trunks of the calibrated eyes moved each time: by the first reading the
venular trunks had kept the spread of real ones, by the second they had 0.7 of it like the
arteriolar trunks, and by the present one they have 0.80 to 0.85 of it on drawings and the
arteriolar trunks two thirds (section 3.7). The fault was found by looking at the crossings
on the labels themselves, not by a test. A test of two sides against each other only covers
what its examples contain, and the labels have to be looked at. Looking again found a fault
that was older than both versions: a run of the circle on a thin vein was two crossings
where a pixel of background split it, which counted three veins twice in two real eyes (10.4
veins at the disc where the labels show 10.2; section 3.1).

The repair of the third case is in the package, and it is of the kind that this section warns
about. The spread of the caliber trait was narrowed until the vessel area of drawings varies
as it does between real masks (section 3.7): one parameter fitted to one quantity of a
scorecard. It was fitted on eyes that are not those of the scorecards and confirmed on a second
set, and its price was measured with it: the arteriolar trunks, which the first setting had
nearer to the real spread, now vary about two thirds as much as real ones (0.8 times before),
and the venular trunks 0.80 to 0.85 times as much (0.93 to 0.96). What is not known is how
the calibrated eyes look to a judge. The panel that named the sparse eyes has not seen them.

The template that leans is a fit as well: three angles, two reaches and a gain, chosen so that the
directions of vessels round the fovea come near those of the 15 real labels ([model.md](model.md),
section 4.2, has what still differs), and one distance of the watersheds, chosen by the emptiness of
the band along the raphe. It was chosen by its counts and therefore not taken on them alone: it was
taken after readings of drawings and of pictures of capillary beds, whose rule was set before, had
not spoken against it (4.9 and 7.9). None of the readers was a person, and none saw a whole eye.

## 6. How to repeat each step

Install the package with its development extras (`pip install -e ".[dev]"`). Every command
but that of the capillary beds (6.5) takes a model specification as an optional argument and
uses the default model without one. Times are for a four-core machine shared with other
jobs.

### 6.1 Scorecards

    vnv_report                                    # seeds 101 to 108 of the default model, a minute and a half
    vnv_report --seeds thirty --output-dir out/thirty   # the thirty seeds of section 3.4
    vnv_report MODEL_SPEC --seeds 1,2,3,4,5,6,7,8 --output-dir out/report
    vnv_report --network a.parquet --network b.parquet --output-dir out/eyes

It writes a directory (default `vnv_report/`, which git ignores): `summary.md` with the counts
and the quantities off target, `anatomy_summary.csv` and `structure_summary.csv` with every row
of the tables of sections 3.5 and 3.6 and the source of each target, the values of each network,
`report.json`, the drawings that were measured and the node tables. No HRF data is needed. Fewer
than eight seeds are evaluated but the summary says that their means do not separate a defect of
the model from the luck of a seed.

From Python: `vnv.anatomy.anatomy_card(nodes)` and `anatomy.scorecard(card)` for one eye;
`vnv.structure.rendered_image(nodes, frame, seed)`, `structure.image_statistics(image)` and
`structure.z_table(values)`; `anatomy.targets()` lists every target with its source and choice.
A line that is not a station of the scorecard, as the one of section 3.6, is read with
`anatomy.read_network`, `anatomy.line_crossings` and `anatomy.overlapping_as_one` on a node
table and with `anatomy.hrf_labels`, `anatomy.tree_labels` and `anatomy.tree_crossings` on the
labels of a photograph.

### 6.2 Pictures

    vnv_contact_sheet                             # writes docs/vnv/contact_sheet.png, contact_sheet_av.png, contact_sheet.json
    vnv_contact_sheet MODEL_SPEC --seeds 11,202,909,4242 --frames 03_h,06_h,09_h,14_h --output-dir out
    vnv_growth_gif                                # writes docs/vnv/growth.gif
    vnv_growth_gif MODEL_SPEC -o growth.gif --seed 11 --steps-per-frame 2

Each takes about a minute. The contact sheet shows several seeds above the expert masks of the
photographs whose frames they borrow; it needs the HRF data for its lower row (fetched on first
use) and shows the simulated eyes alone without it. The coloured sheet shows the model's true
arteries and veins, green only where one lies on the other; the expert labels below it show
green for what was left unassigned. Run without arguments from the root of the repository, the
two commands overwrite the figures in `docs/vnv/`, so that a change of the model shows as a
change of the pictures.

### 6.3 A blind panel, with human graders

    vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25 --panel-seed 1 \
        --tiles-dir panel/tiles --key-dir panel_key
    vnv_blind_panel score ratings_*.json --key panel_key -o panel_scores.json

`tiles` grows the eyes (about 8 s each), draws them through the observation model, adds 8 expert
masks to the bw set and 5 expert labels to the av set (the HRF data is fetched on first use,
before any eye is grown) and writes:

- `panel/tiles/bw/tile_<code>.png` and `panel/tiles/av/tile_<code>.png`: what a grader is given;
- `panel/tiles/instructions_clinician.md`, `..._morphologist.md`, `..._forensic.md`: the three
  briefs with the rating scale and the form of the answer;
- `panel_key/key.json`: which tile is what, with the seed and the model of every simulated
  tile, the parameters of every model and the version of the package. It must stay away from
  the graders. The tool refuses to write it inside the tiles directory, and its default place
  (`blind_panel_key/`) is not inside `blind_panel/`, where the tiles go by default: a directory
  that is handed to graders whole does not hold the key.

The command has no default seeds: it stops with a message when a specification is given none.
Several specifications can be compared in one panel (`LABEL=PATH` names each in the scores);
`--seeds` and `--av-seeds` are then given once for each specification, in their order. Saved
node tables can be shown with `--networks LABEL=PATH` and `--av-networks LABEL=PATH`.

`score` reads one JSON file per grader:

    {"judge": "grader_1",
     "ratings": [{"set": "bw", "code": "K7", "realism": 6, "verdict": "simulated",
                  "confidence": 0.8, "tells": "one trunk across the disc"}]}

and prints, per source, the number of tiles and ratings, the mean realism and the share called
real; with `-o` it also writes every rating beside the truth about its tile.

For a panel with people:

- **Graders.** People who read fundus photographs or vessel segmentations: ophthalmologists,
  optometrists, trained graders. Three or more, working alone. Give each the tiles directory
  and one instruction file, or one instruction of your own with the same scale; a spreadsheet
  with the columns of the example above converts to the JSON file.
- **Seeds.** Use seeds that nobody has looked at, and say so in the record. The seeds of the
  figures, of the report and of the earlier panels (section 4) have been looked at.
- **Every eye once.** Show every simulated eye in one tile only. A seed fixes the landmarks and
  the traits of an eye whatever the model, and two specifications that share their growth
  parameters grow the same tree from it, which was the flaw of panel 3. The tool therefore
  refuses two networks of one seed, two with the same vessels and two of the same growth, in
  one panel or across its two sets: give every specification seeds of its own. One growth
  under two geometries is known by its tissue sites and their flows, or, where the two
  geometries draw other vessels of it (another caliber law, another `q_min`), by the flow at
  the roots of the two trees, which is the demand of all the tissue of the eye and the same
  whatever is drawn; saved node tables need not name their seed for that, and are refused
  with one line like the rest. `--same-eye-twice` lifts the refusal for a comparison that
  wants the same eye under two models; judges match such tiles, so their verdicts on them are
  not independent.
- **All real eyes.** `--real-bw 9 --real-av 6` shows all 15 real eyes, as panel 4 did.
- **Say what the judges of panels 3 and 4 were told**: that the real masks come from more than
  one labelling hand, that the simulated tiles imitate both and, when every eye is shown once,
  that no two tiles show the same eye. The instruction files that the tool writes say the
  first two only about the green of the artery/vein labels, and do not say the third.
- **Size.** A family of 3 + 2 tiles and three graders gives 15 ratings: enough to see a gap of
  three points, not to rank families half a point apart.
- **Sparse and heavy eyes.** Some eyes of the default model are still drawn with less or more
  vessel than any real mask: about one drawing in seven lies outside the range of the 15 real
  masks (section 3.7). A grader will see that; it belongs in the record of what was shown, not
  in a choice of seeds.
- **The eyes of panel 4.** To show the eyes that the fourth panel saw, set under
  `retinal_vasculature.plexus` in the specification `eye_caliber_sd` to 0.07 and the six
  parameters that [model.md](model.md), section 4.2, gives for the engine before (`foveal_gain`,
  `foveal_lean`, `foveal_lean_temporal`, `foveal_reach`, `foveal_reach_nasal` and `raphe_sep`). A
  panel of the default model judges eyes that no panel has judged yet.
- **Keep** the tiles, the key, the ratings and the instructions afterwards, and bring them
  together only when the grading is done. The four panels reported here were not kept in the
  repository.

The tiles of panel 4 were drawn by the observation model as it is packaged, with four differences:
an image scale of 5.3 um per pixel, parameters that the package has since rounded to pixels, the
dataset's own masks of the field (`field="real"`; section 1), and the rule of the rim as it was
then, which cut a vessel that was not let go at the round stop of the field, so that no drawing
had a vessel in the orientation tab (section 2.3). Given that scale, those values, that field and
that rule, the packaged code draws the same pictures pixel for pixel (225 drawings compared, in
every one of their images). With the rule as it is now and all else as then, 135 of the 225
drawings gain pixels and none loses one: 1 to 1,733 pixels of the photograph (11 in the median of
the drawings of that panel's eyes), three quarters of them beyond the round stop and the rest
within 7 pixels inside it. At working resolution that is 0 to 104 pixels of a drawing with some
44,000 vessel pixels, and none in 133 of the 225. The packaged engine grows the eyes of that panel
when it is given the caliber spread of that time, `eye_caliber_sd` 0.07, and the numbers of the
engine before ([model.md](model.md), section 4.2; compared for three of its eight seeds, before
the template leaned; the correction of the closing step of development, [model.md](model.md),
section 4.7, changes the vessels of no eye in which no vein had been cut, and none of the eight
had; where that step moves a vein out of a shared edge it now leaves the venous pressures of the
rules of development in the state, which happened in none of the eight). At the shipped scale of
5.2 um per pixel the package draws every length 1.9 % longer in pixels and another realisation of
the labeller's noise: 98 % of its vessel pixels then lie within two working pixels of the panel's
picture enlarged by that factor. With the shipped caliber spread of 0.055 the vessels of those
eight eyes are, besides, 0.4 to 2.6 % wider. The tiles of panel 3 were drawn by the observation
model before its last refinement, which the package draws with
`observation.pooled_labeller_params(frame)`, and those of panel 2 by an earlier version still
(section 4.6 says what was added after it); the engines of panels 1 to 3 are not in the package.
No panel can be reproduced to the pixel with the package as shipped.

### 6.4 The reference measurements

With the expert masks and labels of the HRF eyes cached (any command that shows real masks
fetches them):

    from vivarium_eye_vessels.vnv import anatomy, structure

    structure.derive_reference()      # the 31 statistics and layout maps of the 15 eyes; 21 s
    anatomy.measure_hrf_labels()      # the label measurements behind the anatomy targets; about 3.5 minutes

Both reproduce the packaged files exactly, on any machine: they take the field of view in its
analytic form, and the files record that (`field_of_view`). `structure.write_reference` and
`anatomy.write_hrf_reference` store them. The 17 tests (of 6515) that need the data are skipped
where it is not cached, as on the continuous integration of the repository. Fourteen need the
masks and labels and, where these are cached, compare three of the 15 eyes with the packaged
values. Three compare the analytic field with the dataset's own masks of the field, which no
command fetches (`reference_data.fetch_hrf_fov_masks()` does).

### 6.5 The capillary beds

    vnv_capillary_report                                  # eight eyes, seeds 2001 to 2008 -> vnv_capillary_report/
    vnv_capillary_report --seeds 2001-2004 --no-far-fields --output-dir out/four
    vnv_capillary_report --seeds 11,12 --field 0,0,1.2 --no-far-fields    # one small field of two eyes
    vnv_capillary_report --networks DIRECTORY --measured report.json
    vnv_capillary_report --resume                         # go on where a run was cut

The command grows its eyes with the defaults of the package, builds their fields without side
trees (section 3.9 is of such fields) and takes no model specification. `--field X,Y,SIDE`
(several) puts other fields in the place of the two at the fovea; `--far-eyes N` builds the
fields away from the fovea for the first N eyes and `--no-far-fields` for none; `--no-reach`
leaves out the second build of every field and the third of the fields of the first eye;
`--pictures N` and `--zone-eyes N` set how many eyes are drawn and over how many outlines D1 is
read. It writes the directory that section 3.9 describes (default `vnv_capillary_report/`, which
git ignores). The run of section 3.9, eight eyes with the far fields of two, took 75 minutes; a
field of 3 mm is built in 10 to 15 s, by how busy the machine is, and measured in 40 s.

Before an eye is grown the command refuses, as an error of usage, a field that does not lie
on the fine mesh of an eye, a directory that cannot be made or written to, and a directory
that holds what an earlier run left: without `--resume` nothing is written into an earlier
report. With `--resume` a run goes on with a record only where the record was made with the
same settings, under the same version of the package and by the same code. The version
cannot tell two states of an installation in place apart, so a record carries the SHA-256
of the source of the two measuring modules and of the modules of `retina/`; a record of
other code is built and measured again, and the run says so. The summary says where the
version that it prints is not that of the code that ran.

One field, from Python:

    from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus
    from vivarium_eye_vessels.vnv import capillary_anatomy as ca

    state = plexus.run(2001)
    table = network.vessel_network(state, 2001)
    made = capillaries.network(state, table, (0.0, 0.0), 3.0, flow=True)
    interchange.save("out/eye2001_fovea3mm", *made)

    net = ca.network(*made)                      # or ca.load("out/eye2001_fovea3mm")
    ca.lengths_about_the_zone(net)               # B1 and B2
    ca.labelled_length(net)                      # G7: 3.14 mm per mm^2 in this eye
    ca.capillary_flow(net)["deep_over_upper"]    # F6: 1.22 in this eye
    ca.TARGETS["F6"]                             # the value, the tolerance, the source, the functions

The rows of section 3.9 that are read on the networks of the prototype need the reference
of the beds, which is not distributed (model.md, 12.13). Where it is cached, from the
directory `tests` of the repository:

    python -m reference.convert DIRECTORY        # the reference networks as files of the exchange format
    vnv_capillary_report --networks DIRECTORY --measured ~/.cache/vivarium_eye_vessels/capillary_reference/measurement/report.json

and the reference test itself is `pytest tests/test_retina_capillaries.py -k prototype`,
which builds the three fields in 41 s and is skipped where the reference is not cached.

Where the reference is not cached, most of it can be made again. Its thirteen source files
are kept in the repository, on a branch of working material at commit 552a88cf0022
(`tests/reference/__init__.py` has their paths there); with them in the data directory,
three more commands of the harness, from `tests` as well:

    python -m reference.remake                   # the eyes, the networks and the stage records that are not there
    python -m reference.record_stages            # the stage records alone
    python -m reference.other_environment        # what another numerical environment does to a network

The first writes over nothing and records the checksums of what it made, which are the
recorded ones where numpy computes as it did when the reference was made, but for the
descriptions of the networks. The measurement (`measurement/report.json` and the flows)
cannot be made from the repository, and neither can the three networks of earlier
generators under `capillary_networks/`: the tests that read them are skipped without them.
`tests/reference/__init__.py` says where each file comes from.

The one quantity that needs no network, over 300 eyes that are not grown:

    import numpy as np

    from vivarium_eye_vessels.retina import layers
    from vivarium_eye_vessels.vnv import capillary_anatomy as ca

    areas = [
        ca.outline_measures(layers.Layers.of_seed(seed).zone_outline())["area_mm2"]
        for seed in range(300)
    ]
    print(np.mean(areas), np.std(areas, ddof=1))    # 0.270 and 0.102 mm^2; half a minute

## 7. The OCTA instrument: what is measured, and what is tested

The package holds a model of an OCT angiography (OCTA) instrument ([model.md](model.md), section
13): the chain of an acquisition, the labels of a shot, the truth in depth of a scene (what the
network has in every voxel of a field) and a command that writes scans with their labels and that
truth as a data set. **Nothing in this section validates it against real eyes.** The package makes
the network of a field of an eye ([model.md](model.md), section 12), and the command of the data
sets renders the eyes that it grows and writes the truth in depth of their scenes; one test renders
one small field of one eye and holds of its pictures only that they are there, and of its truth in
depth that it is the rule of the tubes applied to the network of its files (7.5); a second renders
that field of the eye with side trees and holds its truth in depth to the same rule and that the
labels of arteries and of veins of its scan lie over the pieces of the side trees, and nothing of
its pictures; a third writes the data set of the nerve head of another eye at the largest pattern
that a data set takes, in a process of its own, and holds that the run stays within the memory of
the machine and nothing of its pictures; and what the command costs on an eye of the model was
timed ([model.md](model.md), section 13.11). The truth in depth of eyes of the model was counted
once, on eight scenes of the eyes 2001 to 2008: what it holds, and which faults of depth those eyes
have, which the truth shows and counts and does not mend (7.7). That is a count on the model's own
eyes and no validation: nothing of it was held against a real volume. Pictures of eyes of the model
were held against real pictures five times, by scripts outside the package, and no command and no
test repeats any of it. Once with one preset as it stands, on eight eyes without side trees,
against one set of real scans of one device at one site, row by row, with nothing fitted (7.8): a
first reading that says nothing of another preset, device or field. Once while the numbers of
`plex_3mm_matched` and of the side trees were chosen on the published pictures of five articles,
with readers, AI vision models, who were asked which pictures are real and which version of an eye
is nearer to the published ones (7.9): it shows how near the settings came to those pictures, and
nothing about others. Once by the rows of 7.8 again, on eight eyes with side trees under both
presets, with nothing fitted (7.10). Once on twenty eyes with side trees under `plex_3mm_export`,
whose look was first fitted on the medians of those scans (7.11). And once while the vessels were
chosen anew and that preset was fitted again beside 73 of those scans, by readers who put versions
in order and then saw whole pictures of unseen eyes among saved scans (7.12). Outside 7.8 to 7.12,
every picture of which anything else was measured is of a network that stood in for that of an eye,
and every other number of this section is of a stand-in. No preset is fitted on a set of scans and
held against another: where a number is to be fitted, the package holds a start value, but in
`plex_3mm_export`, which is fitted on one set and held against none. No rule of a label is
calibrated. And no human grader has seen a picture of the instrument in a blind test. What exists
is the yardstick for such a comparison and the tests of the parts: the measures of a picture (7.1)
and how they are held (7.2), a bench of straight vessels against published numbers (7.3), a first
check of the chain and what was measured on its steps (7.4), the tests of each module and of what
one module hands another (7.5), how to repeat all of it (7.6), what a validation still needs (7.7),
and what the five readings against real pictures gave (7.8 to 7.12).

### 7.1 The measures of a picture (`vnv/octa_measures.py`, `vnv/octa_continuity.py`)

A picture is a two-dimensional array of grey levels from 0 to 255, with the size of its pixels
in um and a mask of the pixels that belong to it. `measure_scan(pictures, um, valid)` measures
the slabs of one scan: the superficial picture first, then every other slab against the plateau
and the avascular zone of the superficial one. `QUANTITIES` gives the unit and the meaning of
each of its 123 numbers; a superficial picture has 118 of them and a deeper slab 111, without
the measures of wide vessels and with five numbers on its relation to the superficial picture.
Every definition is a fixed rule, and its constants are definitions that nothing overrides.

| What | How it is defined |
|---|---|
| The plateau V | The median grey of the cores of wide vessels. A wide vessel is a connected bright structure (the picture under a Gaussian of 0.7 pixels, above the level half way between the median of the picture and V) that survives an opening with a disc of 35 um, and of no fewer than 3.2 pixels, and whose skeleton is at least 250 um long; its core is the pixels at least half that diameter inside it. Every brightness is given as a share of the V of the superficial picture of the scan, also in a deeper slab |
| The vessel mask | One rule: the picture under a Gaussian of 0.5 pixels, above 0.35 V, without specks of fewer than 4 pixels. The density, the length of the skeleton per area, the distance of background pixels to the nearest vessel and the avascular zone are read from this mask |
| The avascular zone | Its centre is the point of the central part of the picture that lies farthest from the vessel mask, and its inscribed radius R that distance. Its area is the vessel-free region round the centre that a disc of the radius max(30 um, 0.3 R) can reach from it, so that gaps between the bordering capillaries that are narrower than the disc do not let the zone out. A zone is found only if 45 um < R < 600 um. The grey levels of the background are read within 0.6 R of the centre, and the ring round the zone is the pixels between one and two R from it |
| A wide vessel | The mean of the grey profiles across it over 100 um of its course: the width at half height, the width of its edge from 10 to 90 % of the step, the plateau. Its grain is the coefficient of variation of the grey along its centre line, over pieces of 240 um from which a straight line is taken off |
| A capillary ridge | The centre line of a thin bright line: the second derivative across it (a Gaussian derivative of 1 pixel) is below -0.05 V per pixel squared, it is a local maximum across, line-like, at least 60 um long, and away from wide vessels, from the zone and from the border. Its brightness is the mean grey of the pixels nearest to the centre line, its beading the coefficient of variation of the grey along it, and its gap the darkest value within 60 um beside it. Its width is read at half height and, as Mo et al. (2016) read exports, between the steepest points of the picture enlarged eight times |
| The copy of wide vessels in a deeper slab | (deep on the vessel - deep beside it) / (superficial on the vessel - superficial beside it): "on" is the cores of the wide vessels of the superficial picture, "beside" the pixels 40 to 100 um from their outline |
| A line event | A row or a column that is brighter or darker than its neighbours by more than 5 robust standard deviations and by 0.03 V in more than 65 % of its pixels, or a break in the correlation of consecutive lines by more than 6 robust standard deviations and 0.15 (`line_events`) |
| Texture | The autocorrelation at 1 to 3 pixels along rows and along columns, of the whole picture and of the background of the zone; the radial power spectrum in twelve bands up to 60 cycles per mm, and its centroid; the share of the variance that sits in whole rows and in whole columns |

**Known biases of these readings**, which are the same for a real and for a rendered picture
because both have the same grid of pixels: profiles are read with bilinear interpolation, which
for lines at a random phase to the grid acts like a triangle filter with a standard deviation
of one pixel / sqrt 6; the brightness of a ridge is read on pixels that lie up to half a pixel
beside its centre line, 3 to 5 % under the true peak; a skeleton on a grid of pixels is up to
8 % longer than the line it follows; and the grain over pieces of 24 pixels is low for slow
grain. They cancel in a comparison and not in an absolute number, which is why the numbers of
7.3 and 7.4 are read with the same code on every side.

**The rule of a comparison** (`spread`, `near`, `distance`, `rate_near`). The real pictures of a
set are summed up by their median and their robust standard deviation, the quartile range over
1.349. A rendered median is near them when it lies within two of those standard deviations or
within 10 % of the real median, which is two standard deviations where one is taken to be at least
5 % of the median. The rule is meant for the median over the rendered pictures of at least eight
eyes (`LEAST_EYES`). The eight counts of line events (`RATES`) are rates: their centre is the
mean, and a rendered rate is near when it lies within two standard errors of the difference of the
two means. **The rule has been applied twice**, each time with the median taken over the rendered
pictures, three of each eye: to pictures of eight eyes of the model under one preset (7.8), and to
those of a preset that had been fitted on the same real scans (7.11). The rows of 7.10 stand
beside the real medians without it. The numbers are diagnostics, each with its own definition, and
no score is made of them, for the reason of section 5.

**How far the rows of a picture wander** (`line_wander`). In a scan of one volume every row of a
picture is a B-scan, and from one B-scan to the next the eye moves a little. `line_wander(img,
apart, quarters)` holds every row against the mean of the two rows k above and k below it, for
every k of `apart` (1 to 5). In each of four parts of the row by itself it reads the displacement
along the rows and across them that explains the difference best, by least squares from the slopes
of the picture, and it gives what the four have in common: the mean covariance of two parts over
the rows, as its root, in pixels, with a sign where it is below 0. A vessel that bends has such a
displacement as well, but the parts hold separate tissue, and only a row that was read elsewhere
is displaced in all of them. The check is the other axis: the columns of a picture (`img.T`) take
the place of the rows, and no movement between two B-scans displaces a whole column. It is a
measure by itself and none of the 123 of `QUANTITIES`, and the rule of a comparison is not applied
to it.

*At rest* it gives numbers near 0, of either sign, and how near depends on how many scans are
taken. Read by a script on renderings of the model (fields of 3 mm at the fovea of four eyes with
side trees and of two without, under `plex_3mm` and `plex_3mm_matched`, four scans of each without
motion), one scan by itself gives up to 0.105 pixels at any distance as it is exported and up to
0.118 when it is sent through the size of a printed figure (below), and the mean over the four
scans of a field up to 0.046 and 0.053 for k = 1 and 2 and up to 0.082 and 0.094 for k up to 5.
With earlier vessels of the same seeds single scans gave up to 0.116 and 0.130. So
a number of one picture says nothing below 0.13. All of these, and the table below, were read before
the two deeper beds were laid in ways (7.9), and not again since.

*The drift of the eye in `plex_3mm_matched` rests on it* ([model.md](model.md), section 13.3). On
published pictures of a PLEX Elite 9000 at 3 x 3 mm (section 1) the four parts have 0.068 and
0.085 pixels of 10 um in common along the rows for k = 1 and 2, and 0.080, 0.129, 0.127, 0.110 and
0.102 across them for k = 1 to 5, and the columns of the same pictures have nothing in common.
These are root mean squares over four of the five pictures, those of Sacconi, Singer, Terheyden
and Zheng et al., read as they stand, at 300 x 300 pixels. The fifth, that of Kawai et al., is
printed at 234 x 234 pixels, 12.8 um each, and its rows lie about three times as far aside: 0.16
and 0.18 of its pixels along them, and 0.24, 0.30, 0.27, 0.25 and 0.23 across them. Scans differ
in their drift, then, and the numbers of the four are no average of scans. *What pictures of the
preset give* depends on the size at which they are read. On fields of four eyes with side trees
(11, 12, 2001 and 6001; four nominal scans of each, without an event):

| Pixels of 10 um | along, k = 1 | 2 | across, k = 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|
| four published pictures | 0.068 | 0.085 | 0.080 | 0.129 | 0.127 | 0.110 | 0.102 |
| the preset, sent through the size of a printed figure (1,024, then 333, then 300 pixels) | 0.073 | 0.105 | 0.099 | 0.144 | 0.123 | 0.110 | 0.115 |
| the preset, as it is exported | 0.110 | 0.095 | 0.143 | 0.172 | 0.153 | 0.139 | 0.144 |
| the preset at rest, as it is exported | 0.025 | 0.037 | 0.035 | 0.049 | 0.044 | 0.051 | 0.043 |

So across the rows the pictures of the preset lie within 0.019 pixels of the published ones at the
size of a printed figure, and farther aside than they, by 0.026 to 0.063, as they are exported.
Their columns lie within 0.06 of 0. With the steps evened over 0.28 B-scans, as the search had them,
every number of the preset is the same within 0.005, and with 0.5 the first two across the rows fall
to 0.127 and 0.142 in the exports. On a device that merges two volumes a drift shows about half as
large in the rows and in the columns alike. The number depends on the vessels, on the beam and on
the grain of a picture as well as on the drift. No test holds the published pictures and those of
the preset together.

**What the module does not know.** No function takes an argument that says whether a picture is
the export of a device or a rendering, none opens a file, and the mask of a picture is chosen
by whoever calls: `valid_mask(preset, shape)` leaves out the icon of the slab that an AngioVue
stamps into its exports (section 1), for real and rendered pictures alike.

**What it refuses.** The module has three doors, and each refuses what it cannot read with a
`ValueError` that names the argument: `measure_picture` and `measure_scan` (a picture that is
no 2-D array of numbers, a size of a pixel that is not above 0, a mask of another shape than
the picture, a scan without its superficial picture or with slabs of several shapes),
`line_wander` (such a picture, a distance between rows that is no whole number above 0 or for
which the picture has no room, parts of a row that are fewer than two or narrower than eight
pixels), and the phantoms of the bench (a lumen, a field or a spacing that is not above 0, no
vessel, a speed below 0, speeds for another number of vessels). `valid_mask` refuses a name
that it does not know, a bench target a condition that it does not have, and `near` a target
that is no spread of a set. The measuring functions behind the doors trust their caller.

**Beyond one picture.** `label_measures` measures a vessel label, public or rendered, by one
definition: the share of labelled pixels, the length of its centre line per area, and the width
of its stroke. It thins a label with the default method of scikit-image's `skeletonize`, as the
public labels that were measured with it were, and is not to be given another method without
measuring them again; the labels of a shot are thinned with the method "lee"
([model.md](model.md), section 13.4). `wide_vessel_pieces` and `width_slope` give the plateau of
wide vessels against their width over the pictures of a set. `LumenLookup`, `in_situ_rows` and
`in_situ_summary` set what a rendering shows beside the lumen that the network has under it,
which exists for a rendering only: the study of Mo et al. (2016) done inside a simulated eye.
`measure_regions` measures five cut-outs of 91 x 91 pixels as small pictures without a zone and
without wide vessels. No test and no command of the package applies one of these to an eye of
the model. The measurement of 7.8 read one of them beside its rows, the plateau of wide vessels
against their width, which was not checked a second time and decides nothing there; the others
have not been applied to an eye of the model.

**A capillary bed at equal length of line** (`vnv/octa_continuity.py`). How many closed cells a
capillary bed shows at a fixed share of the white of a picture is a switch on brightness: a
picture whose capillaries are a little dimmer shows fewer lines at that cut, and so fewer closed
cells. The measures of this module do not hang on one threshold. They follow the centre lines of
everything line-like in a picture, whatever its brightness, and read the picture at the cut that
leaves a given length of line. `continuity(picture, pixel_um, valid, line_mm_per_mm2)` gives ten
numbers (`QUANTITIES`), at the cut that leaves 15 mm of line per mm2 unless another length is
asked for:

| Number | What it is |
|---|---|
| `W` | the white of the whole picture: the 99th percentile of its grey. A cut c is the grey c W |
| `cut` | the cut at which the line set of the region has the length of line that was asked for. The line set at a cut is the crests that are at least that bright, without twigs of one or two pixels at a junction; a crest is the centre line of anything line-like, a maximum across the line of the picture under a Gaussian of 10 um, thinned to one pixel, with no cut on brightness |
| `line_mm_per_mm2` | the length of the line set per area of the region at that cut |
| `closed_share` | of the dark ground of the whole picture, the pixels below the cut, the share that lies in closed cells of 265 to 66,000 um2 that do not touch the frame |
| `ends_per_mm` | free ends of the line set per mm of its length |
| `run_weighted_um` | the run that holds a random point of the visible line. A run is a stretch of a strand whose brightness stays at or above the cut, and a strand a crest that is followed straight on through junctions and crossings |
| `gap_depth` | the mean brightness of a gap between two runs of a strand over that of the two runs, median over the gaps |
| `largest_piece_share` | the length of the largest connected piece of the line set over that of all its pieces |
| `floor_level` | the level of the gaps between the lines, over W: the median over the region of the 20th percentile of the lightly smoothed picture in windows of 5 x 5 pixels |
| `strand_beading_cv` | the beading along strands of 17 pixels and more that are at least 0.3 W bright: the standard deviation of the brightness less its running mean, over the mean brightness |

W and the closed share are of the whole picture, as a viewer of a tile sees them; the rest is read
inside a region. For a scan that is `parafovea`: the pixels between 0.5 and 1.4 mm from the centre
of the avascular zone, without those beside a wide vessel, the zone and the frame, found on the
superficial picture of the scan for all its slabs; a small cut-out is read whole. `trace` is the
line set at one cut, a quarter of the white, and `tracing_measures` measures any drawing of lines,
a hand tracing among them, as a drawing with one pen. As the measures of a picture, these are not
told whether a picture is the export of a device or a rendering and open no file. Their doors
refuse what they cannot read, pixels of more than 80 um among it and pixels so small that a filter
would take memory without bound; what a picture does not have is NaN and no error. Their known
biases are the same for a real and for a rendered picture: a run is longer and a gap shorter than
the axis by one width of a line, a crest on a grid of pixels is up to 8 % longer than the line it
follows, two parallel lines nearer than about 30 um give one crest, and noise breaks crests where
the picture does not dip. **Pictures that the package made of eyes of the model have been read by
these measures beside the scans of a public set** (7.8, 7.10, 7.11). They depend on the network and
on the instrument together, and one preset alone, `plex_3mm_export`, was fitted on them, in the
first of its two fits and among other rows. What earlier experiments found with them, on networks
that stood in for those of a capillary model, is among the sentences that every data set prints of
itself: rendered capillary beds were too closed where real ones are open ([model.md](model.md),
section 13.10). On eight eyes of the model under `plex_3mm` the closed share of the superficial bed
at equal length of line was larger than in the real scans as well (7.8); on eight with side trees
it still was, under `plex_3mm_matched` it was smaller than in them (7.10), and under
`plex_3mm_export` as large, while that of the deep bed was twice as large and more (7.11).

### 7.2 How the measures are held (`tests/test_vnv_octa_measures.py`, `tests/test_vnv_octa_continuity.py`)

- **Each measure reads what was built into a picture.** A synthetic picture is built
  analytically from straight bands with error-function edges (wide vessels), lines with Gaussian
  profiles (capillaries), a flat background and noise, so that the answer of every measure is
  known. Seventy-four checks in eight groups hold the measures on such pictures: the length of a
  skeleton (5), traced pieces (2), plateau and wide vessels (13), mask, zone and density (10),
  thin vessels (21), texture (11), two slabs (5) and lines (7). Their tolerances allow for the
  biases above.
- **The measures are the ones that real exports were read with.** Forty-two numbers of the
  superficial and twelve of the deep picture of one synthetic scan are held to six digits
  (`REFERENCE_NUMBERS`), with the SHA-256 digests of the two pictures. A change of a definition,
  or of a library under one, moves these numbers, and with them every comparison of a rendered
  picture with a real one: the real pictures then have to be measured again. These digests are
  carried from machine to machine, as a few others of the tests of the instrument are
  ([model.md](model.md), section 13.6). Where one moves and the picture is built as before, a
  library has rounded a pixel to another grey level: the pictures of the two machines are
  compared, and the numbers are then held for each with the tolerance that those pixels need.
- **The detector of lines** finds bright lines and breaks that are planted in a picture. Its
  two thresholds for a bright or a dark line are each decided by a picture: where the rows of a
  picture differ little, 0.03 V decide; where they differ much, the five robust standard
  deviations do, and of two rows that are raised by 4.5 and by 5.5 of them the second alone is
  an event.
- **The wander of the rows** is held against its rule written out a second time, row by row and
  part by part, and on pictures of vessels whose rows are displaced by a walk that the test
  plants: it finds the walk along the axis along which it goes, more of a walk of longer steps,
  and none across it, in the columns or in the picture without a walk. And it reads the drift of
  the eye in rendered scans (7.5).
- **Nothing tells a real picture from a rendered one**: no function has an argument for it, the
  module opens no file and sees no name of one, a picture gives the same numbers whatever kind
  of array holds it, and the measures do not depend on how numpy reports errors (Vivarium sets
  it to raise for a whole process).
- **No picture of a real data set is in the repository** (section 1).
- **The parts beyond one picture**: the rule of a comparison, labels, the plateau against the
  width, the lumen under a rendering, and the phantoms and readings of the bench, each on
  pictures or tables that the test makes. The two bounds of the rule are each held from both
  sides: a rate of events at 1.9 standard errors from the real rate is near and one at 2.5 is
  not. The published numbers of the bench and their tolerances stand a second time in the test
  (`PUBLISHED`) and are compared by equality, so that the table by which a bench target will
  be called met cannot drift.
- **What cannot be read is refused**, argument by argument (7.1): 33 calls with a picture, a
  scan, a label, a phantom or a target that is none, each with the sentence that it has to give.
- **The measures at equal length of line** are held in the same ways
  (`tests/test_vnv_octa_continuity.py`). Fifty-eight checks hold them on synthetic pictures of
  lines with a Gaussian cross-section, 20 um wide at half height, on a flat floor. A planted net
  with meshes of 80 um whose walls have brightnesses of their own has to return what the graph
  of its walls says at the cut for 15 mm of line per mm2. A dimmer bed is more open at a fixed
  cut and not at equal length, and what is read at equal length does not move with the display
  of a picture: that is what the reading is for. Thirty-three numbers of one synthetic scan are
  held as they were when real pictures were read, with the digest of the picture. The limits of
  the measures are held where they are stated: a gap is two free ends in a coarse net and none
  in a bed of real meshes, noise breaks crests, and a smooth line that is turned against the
  grid reads some beading. What the doors cannot read is refused by the name of the argument,
  and the rules of the module are read from its source: no function is told what kind of picture
  it reads, the module opens no file and loads nothing of the instrument, and its constants are
  definitions that nothing overrides.

### 7.3 A bench of straight vessels against published numbers

`octa_measures.BENCH` holds eight published numbers, each with a tolerance of its own, and the
phantoms and readings by which a renderer is held against them: long straight round vessels side
by side, level in a flat retina, as a network of the exchange format (`parallel_vessels`), read
as the study read its pictures. The chain gives, with `angiovue_3mm` unless another device is
named (the lines that give these numbers are in 7.6):

| | What is read | Published | The chain | |
|---|---|---|---|---|
| B1 | The widening of a vessel by the rule of Mo et al. (2016): the width between the steepest points of the picture enlarged eight times, less the lumen, weighted to the lumens of the study (3.6 to 38.7 um, mean 14.2 um) | +5.7 um, within 0.8 | +6.9 um without speckle; +5.9 um with speckle (three seeds, pieces of 100 um); +6.3 um without speckle and without the smoothing of the preset | met with speckle; 0.4 um outside the tolerance without |
| B2 | The slope of that widening against the lumen; the study found none | 0 um per um, within 0.1 | -0.14 without speckle, -0.24 with it, -0.07 without the smoothing | **not met** with the smoothing of the preset: a thin vessel is widened more than a wide one (+10.9 um at 3.6 um and +5.8 um at 38.7 um without speckle; +10.8 um and +3.7 um with it) |
| B3 | The channels of 8, 12, 24 and 32 um of the chip of Su et al. (2016) over its channel of 64 um, at a sampling step of 11.5 um: the mean of the pixels above half of the maximum | 0.768, 0.837, 0.934, 0.945, within 0.05 | 0.713, 0.810, 0.919, 0.949 without the smoothing of a preset; 0.607, 0.714, 0.876, 0.922 with it | without the smoothing the channel of 8 um is 0.005 outside the tolerance and the others are inside; with it only the channel of 32 um is inside |
| B4 | The plateau of the channel of 64 um at sampling steps of 17.4 and 23.0 um over that at 11.5 um | 0.892, 0.838, within 0.05 | 0.984, 0.966 without the smoothing; 0.967, 0.929 with it | **not met**: the plateau of a wide channel falls less with a coarser step than on the chip |
| B5 | The width by Otsu's threshold less the lumen, for lumens of 30 to 75 um at a sampling of 10 um, as Yao et al. (2021) read a PLEX Elite (`plex_3mm`) | +4.7 um, within 1 | +5.8 um without speckle; +4.5 um with speckle and with nothing taken away by the software (`processing` 0); +2.2 um as the preset shows a picture | 0.1 um outside the tolerance without speckle, met with speckle where nothing is taken away, and **not met** as the preset shows a picture: what the software of `plex_3mm` takes away (a local background and the offsets of rows) narrows a wide vessel as this reading takes it, from +3.3 um at 30 um to +0.8 um at 75 um |
| B6, B7 | The mean of the background, and its standard deviation over its mean, by the signal strength of a scan (Gao et al. 2016); read on the superficial pictures of eight scans of a field without vessels | 0.55 to 1.41 of the mean at a strength of 1067, within 0.05; 0.59, 0.39, 0.31, within 0.1 | the mean over that at a strength of 1067: 0.550, 0.594, 0.797, 1.203 and 1.406 at strengths of 767, 917, 992, 1142 and 1217 (published 0.55, 0.59, 0.80, 1.20 and 1.41); the standard deviation over the mean: 1.22 in the pit of the field, where the superficial slab has no thickness, and 0.66 beside it, at every strength | B6 is met, and it is the rule of the instrument read back: the gain of the noise is the line of that paper with its floor ([model.md](model.md), section 13.5). B7 is **not met**, in its level and in its fall: one gain is a factor on the mean and on the spread alike, so their ratio does not fall with the strength as the published one does, and nothing in the chain is built to make it |
| B8 | A vessel whose red cells move at 0, 0.1, 0.3 and 1 mm/s over the same vessel without a speed | 0, 0.54, 0.90, 1.00, within 0.03 | 0.000, 0.537, 0.901, 1.000 | met. This is the rule of the instrument read back through the chain, not a measurement: the rule is 1 - exp(-2 per ms x 5 ms x speed / 1.3 mm/s), whose rate is published and whose speed is assumed ([model.md](model.md), section 13.4) |

What the bench says about the chain. The smoothing of a preset stands for the blur of a living
eye beyond the beam, which a chip does not have: without it the law that was fitted on the chip
gives the channels of the chip, the thinnest a little low. The smoothing also adds to what
widens a thin vessel more than a wide one (a slope of -0.07 without it, -0.14 with it), and it
is a start value that was fitted on real pictures through an earlier form of the chain. Speckle
narrows what the rule of Mo et al. reads of a wide vessel and leaves a thin one as wide, so with
speckle the mean is right and the slope is worse. Nothing was changed in the chain to meet a
number of this table, and the four targets that it does not meet are among what every data set
says of itself (`dataset.KNOWN_MISSES`). And the bench is not a living eye: its vessels have
saturated flow, or the speed that is asked for, and no neighbours. B1 to B5 and B8 are read on
scans that show the noise-free signal or have speckle and nothing else, as they were before the
chain had static noise, tails and motion: the numbers did not move when it got them.

### 7.4 A first check of the chain, and what was measured on its steps

**The core.** `tests/test_octa_acquire.py` holds the core of the chain as a whole on a network
that the test builds: a mesh of capillaries of 6.5 um with three vessels of 60 um in a flat
retina (24,722 pieces, of which 17,374 reach the fine grid of the scene), as `angiovue_3mm`
scans it with speckle and nothing else, with the response to flow off. The superficial picture
of each of the seeds 1 to 4 is measured with the measures of 7.1, and the mean of the four has
to lie in a window:

| Measure | Window | Found |
|---|---|---|
| capillary ridges over the plateau (`ridge_brightness_rel`) | 0.441 to 0.465 V | 0.454 V |
| beading of the ridges (`ridge_beading_cv`) | 0.158 to 0.178 | 0.168 |
| grain of wide vessels (`wide_grain_cv`) | 0.101 to 0.125 | 0.113 |
| width of the ridges at half height (`ridge_fwhm_um`) | 17.7 to 18.9 um | 18.3 um |
| width of wide vessels at half height (`wide_fwhm_um`) | 62.0 to 65.0 um | 63.6 um |

The windows hold the chain where it is, and they say nothing about realism: they were laid
round what the chain gives. By the account of the test, single seeds differ by 0.002, 0.002,
0.004, 0.02 um and 0.2 um (standard deviations over 24 seeds), and the windows are failed by a
speckle 0.10 below or above that of the preset, by an overlap constant of 0.60, by a smoothing
of 0.8 pixels, by one volume in place of two, by half or twice the looks seen, by a beam of 11.8 um
and, only just, by a beam that does not travel along the fast axis; they are not failed by
another correlation of the speckle along the fast axis.

Where they are cached (7.6), three test networks of one field of 3 mm pass the same check with
windows of their own. They are test networks of capillary beds that are not part of the package
(`octa_gate/` in the cache directory), and are read through `scene.legacy_network`, on flat
surfaces and with the response to flow off. In the mean of four seeds their capillary ridges
stand at 0.547 to 0.550 V with a beading of 0.156 to 0.161, the grain of their wide vessels is
0.117 to 0.118, and the median grey of the picture is 0.246 to 0.277 V. The evidence of
`speckle_cv` of `angiovue_3mm` quotes the same three measures for 16 seeds beside their medians
in the 30 scans of the training folder of ROSE-1 (Ma et al. 2021); the numbers stand in that
entry, which the module of the preset holds under its notice (section 1;
`presets.EVIDENCE["angiovue_3mm"]["speckle_cv"]`). That is what the start value of the speckle
was chosen against, and of all that the evidence of the presets sets beside real pictures it is
what the package itself gives again. It is not a result about eyes of the model: the networks
are test networks, the pictures have no static noise, the real medians stand in the evidence
and were not measured again for this document, and the three measures are those that the
speckle was chosen by.

**The steps beside the flow.** Each of the following was measured with the package for this
document, by the test that is named; each says that a step does what its rule says, and none
that a picture looks like the picture of a device.

| Step | What was measured | Found |
|---|---|---|
| static noise (`tests/test_octa_compose.py`) | the noise of a field without vessels in a retina with a pit, over eight scans, against the law of the largest of K values: the mean and the standard deviation of each of the three slabs, in the pit and in the tissue beside it, on `angiovue_3mm`, `triton_3mm` and `plex_3mm` | every mean and every standard deviation within 0.5 % of its law (the test allows 3 %). Where the superficial slab has no thickness, the share of pixels without noise is that of the law, one half to the power of the least cells of the inner zone of the preset: within 0.001 of it on `angiovue_3mm` and within 0.002 on `triton_3mm`. The deep slab is the outer zone alone at every A-scan, over the pit as beside it: the inner zone, which has no thickness there, gives it nothing, and with it the mean of the deep slab over the pit would be more than 5 % higher. At every A-scan the slab of both complexes shows the larger of the two single slabs |
| tails | a vessel of 60 um and a capillary, each alone above a deep slab without a vessel, on `angiovue_3mm`, with the tail weight and the residue of the preset, eight scans | under the wide vessel the deep slab reads the tail weight in V, within 0.002, before the removal of projections and that times the residue of the preset after it; the copy of the capillary is that weight, within 0.002, of what the capillary reads in its own slab; the grain of a copy is not that of its vessel (a correlation below 0.1) |
| removal | a deep capillary right under a vessel of 20 um, eight scans | the capillary is kept at 0.97 of the A-scans on its axis under the nominal tail, and where it does not stand out from what is left of the tail the record marks its flow as removed |
| a tail by the calibre, the form that the two presets for side trees hold | vessels of 28.9, 37.5, 47 and 100 um and a capillary, with a rise over 37.5 um | without the smoothing of the preset the copy over the vessel is 0.546, 0.638, 0.719 and 0.943, and 0.161 under the capillary, for weights of 0.540, 0.636, 0.718, 0.936 and 0.160; with the smoothing 0.544, 0.637, 0.719 and 0.941, and 0.153 |
| the trunks of a wide field (`tests/test_octa_acquire.py`) | a test network of a field of 6 mm with its layer file, where it is cached, in the nominal scan without motion, two scans, with the response to flow off | on `angiovue_6mm_hd`, which removes nothing, the deep picture reads 0.63 V where the superficial one has a wide vessel, a copy of +0.42 (the window of the test: 0.55 to 0.70 V); on `triton_6mm`, which removes projections, the deep picture is over those vessels neither brighter nor darker than beside them, a copy of +0.01 (the window: -0.2 to +0.2). With the speeds that the network has: 0.64 V and +0.44, and +0.06. A deep slab shows of a trunk what its tail is, not the trunk |
| reflectance | a tilt of 1.2 decades over capillaries; a scan that is weaker as a whole | flow is whole down to half a decade below the median scan and lost at one decade, and a weaker scan has less noise and the same flow, as the rules say |
| motion in a picture | scans whose plans the test plants: displaced B-scans, strips, bright and dark lines, blinks | what an A-scan shows is what the eye has at the place that its shift names, to the bit of the whole grid read through the shifts; a line of one of two volumes shows at half weight; the lines of a picture that differ from the scan without motion are those that the record marks |
| labels against pictures (`tests/test_octa_labels.py`) | a cached test network of 87,000 pieces in a field of 3 mm, in the nominal scan without motion: `visible_<slab>`, made once of the network and the record of the first scan, against the pixels that stand above the noise in half of twenty scans or more | a Dice of 0.90 or more in the superficial and in the deep slab, on `angiovue_3mm` and on `plex_3mm`, before the display; in the deep slab of `angiovue_3mm` it is 0.92, where the label marks 0.50 to 0.55 of the pixels, 0.49 to 0.53 stand above the noise in half of the scans, and 9 % of the labelled pixels do not ([model.md](model.md), section 13.7, among the limits). After what the software of a PLEX Elite takes away, 0.83 or more in the superficial slab: the label ends at the composition of a picture. Of the pixels that the label shows more than half over an artery, 95 of 100 or more have the kind of an artery, and so for the veins |
| labels through motion | twenty events and five strips of 30 um, planted in a scan | every label that a picture can be asked about fits the picture of its slab best within a fifth of a pixel of where it lies, in the displaced B-scans and in the others |
| a data set (`tests/test_octa_dataset.py`) | data sets of stand-in networks on a small pattern, and one of an eye that the command grows, on a coarse plexus and the same pattern | two commands with eyes of their own and a closing step give the files of one run, byte for byte but for the seconds; a second run writes nothing; the data dictionary describes every file, column and label and nothing else; the formulas and the lines of code of the README give what they say; the run that grows its eye has the network of the capillary model, a picture of every slab and all labels, and nothing else of its pictures is measured |

The windows and limits of these tests hold the chain where it is. Those of the trunks of a wide
field were set with networks that stood in for an eye; the test names what real pictures of the
two devices show there, from the experiments with which the instrument was designed, and nothing
was measured again on a real picture for this document. What a scene, a scan and its labels cost
is in [model.md](model.md), section 13.11.

### 7.5 The tests of the modules, and of what one hands another

Of the 6515 tests of the package 2720 are of the instrument and its measures.

| File | Tests | What it holds |
|---|---|---|
| `tests/test_octa_presets.py` | 278 | every number of the presets a second time (`SPECIFIED`: three presets in the file, the three that carry a notice in `tests/octa_presets_noncommercial.py`, for `plex_3mm_matched` the numbers that it has in the place of those of `plex_3mm`, `MATCHED`, and for `plex_3mm_export` those in the place of these, `EXPORTED`, with the forms that are off in it; the two tables of [model.md](model.md), section 13.3, are held with them as well); that every number has its evidence, that an `F` or `E` entry names its data set or experiment and its statistic, and that a number that a fit is to set says "start value"; what the evidence of the slab rule of the PLEX Elite presets names (the manual of the sister device and two articles) and what it calls not established, that the bottom of their slab of the whole retina is assumed, what the entries of the grid of `plex_3mm` give as read on the files and as printed, and that the kinds of its numbers and of those of `plex_3mm_matched` are those that [model.md](model.md), section 13.3, counts; what the evidence of `plex_3mm_matched` says of the two searches behind it, on published pictures of the superficial and of the deep slab, and of what was not looked for, of the place at which its superficial slab ends what was counted for it and that it is no finding on the device, that its two noise zones are its two slabs and share one border, as these do, of what the removal of projections takes from its deep slab and from its noise and of the grey that it leaves there that they are numbers of the second of these searches, what was read on pairs of a superficial and a deep picture, what pictures of the model gave beside it, and that it is no finding on the device, of the step of its drift on which of those pictures it was read and at which size, what pictures of the preset give at that size and as they are exported (7.1), and that its two other numbers are assumed, and of the events that it carries that the drift hides them; what the evidence of `plex_3mm_export` says of the fit behind it, and that what is said of it and of its spreads follows from the table of 7.11; that every count of readers in the evidence is that of its row in a table of 7.9, and how many of the breaks that its events leave its drift hides, as [model.md](model.md), section 13.10, has it; the forms, and what the other law of a look computes; what a record refuses, and what is said of a name that is none; the digest of a preset; what a preset must not be taken to claim, with how much of the beds either single slab shows and how far the two overlap of `plex_3mm_matched`, which is held against the table of [model.md](model.md), section 13.10; that importing the package opens no file but its own code |
| `tests/test_octa_presets_noncommercial.py` | 27 | that the three presets under the notice are the presets that they were, by the digests of all presets; where the two data sets behind the notice may be named, in the package and among the tests, with fifteen spellings of a name that are planted in a copy of a source and have to be found (with an accent, with other hyphens, cut in two by quotes or by the end of a line, as the number of a record or of the article); that no number of the three presets whose evidence names one of the two sets stands outside the four files under the notice together with the name of its field, or, where its digits tell it from every other number of the instrument, with the name of its preset, in a source, a test or a document, with sixteen copies that are planted and have to be found; that the notice stands at the head of its module and in the file beside it, and nowhere else in the repository; what a data set says of the notice, made with such presets, with both kinds and without; that the scans of a preset are drawn with the shape of the motion that it brings |
| `tests/test_octa_surfaces.py` | 83 | the depth of every surface at any place against the arrays of a layer grid, computed a second time; the rule of the Zeiss software, with its share counted from the inner surface where that surface does not lie at depth 0, and where it does, on the layer grids of two eyes of the layer model, to the last bit the cut that it was, with the bounds of every slab and noise zone of the four PLEX Elite presets; the bounds of a slab, also in a pit; that two slabs with a border each leave the tissue between them, in a flat retina, in a fovea without inner layers and in the layers of an eye; what is refused |
| `tests/test_octa_uneven.py` | 25 | the share of its signal that every small vessel of the two deeper beds gives, against its rule written out a second time, piece by piece and with whole numbers of Python: the number of a place of the tissue, the pairs of vessels that go on into each other at a node, the walk along a line with its weights, the patches; that every other vessel gives all; that neither the order of the tables nor the names in them matter, that two fields of an eye have the same shares where they overlap, and that another eye has others; the smooth number of the tissue behind the patches and behind the grey ground, against a cubic convolution between hashed corners |
| `tests/test_octa_raster.py` | 105 | the rule of the occupancy on vessels whose cover, cells and looks can be worked out by hand, under both rules of the looks, and the function against the same rule written out one piece and one cell at a time, to the last value; lines and strokes against their rules written out point by point, and drawn for each piece in a window of its own against the drawing of that window by itself |
| `tests/test_octa_scene.py` | 189 | what `check_network` refuses, entry by entry, and a preset by the one field that is wrong; the grids and the depth axis; the cells against one call of the raster; the slabs, also two that have no border in common, with the vessel between them in neither or in both, and one that has no thickness where the inner layers are missing; the flow weights, and that a speed below 0 has none; the share of its own that a small vessel gives beside the weight of its speed, of what of it reaches into the deep slab, and that a network without the seed of an eye has none; counts and notes, a network without a solved flow among them; the node numbers of the pieces; that a role is read by what it is; that no result depends on what a scene keeps, that a scene lets go of what it keeps for beams and of nothing else, that it says how many bytes it keeps for beams, each array once under however many names, and that the description it keeps of its network cannot be written to at any depth; networks of before the exchange format had a version, and that a network of the format is not taken for one |
| `tests/test_octa_randomise.py` | 251 | the record of the settings; the rule of `draw` written out a second time; that the generator ends in the same state whatever is asked; every setting against planted numbers; the numbers a second time (`NUMBERS`); what a preset brings, that the spread of the black of `plex_3mm_matched` follows from that black, its least gain and the shape of its motion from the published pictures, that the gains of its scans lie 0.25 apart, and that the four spreads of `plex_3mm_export` are those of its evidence; that the assumed shape of the motion lies between what open pictures give; the scan of a seed as it is (`THE_SCAN_OF_THE_SEED`) |
| `tests/test_octa_motion.py` | 255 | the plan of a volume against its rule written out a second time; every generator of the module by its stream, its key and the numbers that each call takes; every part of an event, a raise, a blink and a strip against planted numbers; the drift of a volume against its walk written out step by step, with steps that are evened and with a share that is taken back, that its steps are as long as the preset says and that the A-scans, which are displaced by whole fine pixels, read longer ones, by a formula on three patterns and by the numbers of the module on one preset; that it is added to what the events displace and leaves the events, the raises, the blinks and the strips of a seed as they are, and which drifts are refused; that a scan with less motion is the first part of the same scan with more, its drift with it; the one convention of a displacement; the reach, asked of the step that lays the beam; the plan of one seed as it is (`THE_PLAN_OF_THE_SEED`); what is refused |
| `tests/test_octa_compose.py` | 67 | the reflectance and the shadows of floaters place by place; the static noise of an A-scan from the numbers of its zones, in a pit as well, where the deep slab has the noise of the outer zone alone, under two slabs that have no border in common as well, with an outer zone that begins with the deep slab, so that the tissue between has no noise, and with one that holds that tissue, and against its law over scans; the part of a noise that lies in clusters and the part that is common to a row, each with its share of the variance, and that a noise of these two alone is a noise still; the strokes of a noise, whose field is at every A-scan the largest of its means along twelve short lines, against code of the tests' own, what spread and what law they leave, and that the noise of another seed is another; the skew of a normal noise; the factor by which the noise of a slab grows beside its own flow; the grey ground of a slab that holds vessels, which lies in patches of the tissue, is read where the A-scans of a volume read and has the grain of the scan; which slab has the noise of a zone without thickness, by the rules and, where no rule orders two surfaces, by the depths at the place; the weight of a tail; the three cases of the composition number by number, and once more with what a slab loses to the removal of projections; that what the removal takes and what it leaves go in proportion to what the scan shows above; tails and their removal in whole scans; the background against the signal strength of a scan (B6, B7); a fresh process |
| `tests/test_octa_acquire.py` | 224 | what is refused, by `acquire` and in the same words by the check of a scan without a scene, which makes no picture; what a seed fixes, in a fresh process too, with motion; each step of the chain against its rule (the error function for the share of a beam over a vessel, the expected largest of so many looks, the variance of the travel of a beam, the generator of a cell above the inner surface, the bicubic rule of another export grid); the unit V, also with a speckle that is correlated in depth, by either of the two rules for that; the forms, with one shot of each of the six presets without the later forms as it was before a preset had forms; what a plan does to a picture, and that a volume that is mostly displaced reads the maps of the whole fine grid, each A-scan at its place, and has the scene keep nothing; the display; the record, and that a shot is a scan of its own scene and of no other: of another preset or of one number of it, field, eye, pattern, set of vessels or depth of a layer it is refused by what differs; that a vessel between two slabs is in the picture of neither and leaves its copy in the deep one, and that where the inner layers are missing the superficial picture is its noise; the channels of the bench (7.3); the first check and the trunks of a wide field (7.4); what a scan costs, and that thirty drawn scans leave a process as large as three |
| `tests/test_octa_forms.py` | 307 | that one table says of every form where a preset holds it, what it is and with which value it is off, and that the record of a shot and a digest follow it; the twenty-five forms that are off unless a preset has them, each rule worked out a second time with code of the tests' own: what a slab loses of its flow to the removal of projections, and of its noise nothing by that, and the copy of the vessels above that this leaves in it, also by their calibre and by what the slab shows of its own flow about the place, in whole scans of a device of one volume and of one of two that are put together again from their projections, on a deep vessel under another, beside it and without it, with the grain, the gaps and the displacements that the picture above has, and in which slabs, pictures, maps, labels and scans nothing is lost and no copy is left, to the bit; that a copy lies on a deep vessel and in the gap beside it alike, and that the loss and the copy go by one projection of the vessels above; that the noise under a vessel above is less and rougher for a device that takes a level from it, and the same elsewhere; that the noise which the removal leaves is the stronger the more flow of the slab itself is near, in the picture and in what a label expects; that a small vessel which gives a share of its signal is as much fainter in a scan and to a label, and whole in the truth; the grey ground in patches, laid on once the backgrounds are taken, where the A-scans of every volume read, and without the grain of the scan in what a label expects; the speckle that evens out over a wide vessel; a background that takes nothing of what lies below a level; the offset of a row, read about every place of it; and a gain of the scan that moves the white alone, with which a vessel that a scan can show does not go; the background of such a slab in the place of the two of the display; which places are the feet of a slab, that the grey about one is a Gaussian where the A-scans read, displaced ones among them, and nothing ten reaches from it, that it is laid on when the backgrounds have been taken, that a label has it where the A-scans read, and that a shot knows the feet beside its field; the two backgrounds of a picture that is held at a level, with the weights of the Gaussians as matrices; what a scan with a drift reads, B-scan by B-scan where the walk lays it, on a device of one volume and on one of two; the share of the places without a red cell and the gaps of a volume, place by place, in the flow, in its copy in the slab below and in the noise-free map, and in whole scans the gaps of each volume, laid on what its A-scans read where some of them were displaced; that the picture before the removal of projections is displayed with the background that is held at a level; that gaps carry a displacement one line further and no more; that what a label expects with gaps is the mean of sixteen pictures, and the sums over the depth cells behind it against whole maps of every cell, for still and for displaced A-scans; that what it expects of a deep vessel under a wide one, in a slab that loses a share of its flow, is the mean of forty scans, and that the noise that it expects there is whole, or what the removal leaves of it; that a policy which goes by the grey levels of the display counts the grey under a vessel, as faint as it is where the slab shows little of its own, that a deep vessel on a grey is in the label of what a scan can show exactly where its picture shows it brighter than the gap beside it, over seven pairs of a loss and a black, and that neither the white nor, on the grey about a foot, the black hides a vessel; that the labels of a scan with a drift lie where its picture has the vessels; that a vessel which strong gaps leave above the level between them alone is not in the label; that the labels read no gap of a scan and neither of the two backgrounds, and that what a scan could show in depth has no gaps; a form that is off by its share alone leaves every picture, map and label to the bit; a scan with every form in a process of its own; the record of a shot, and that the docstring of a shot names every form of it; the numbers that a form cannot have, in more than a hundred cases, each refused by its name, and the ends of the ranges; the digest of a preset with and without its forms, and the unit V, which follows none |
| `tests/test_octa_forms_exports.py` | 38 | nine forms that no preset but `plex_3mm_export` has, each against its rule written out a second time: what the removal of projections takes, by what the scan shows about a place, what of it comes back as a soft grey, and what it does to the noise; the offset of a row as a factor; the display that bends near the white; a blur and a speckle that are other across the rows than along them |
| `tests/test_octa_sharpness.py` | 11 | the sharpness that differs over a scan: its map from the constant and the three random levels, the flow and the noise-free map spread by it, and the labels that follow, each worked out a second time |
| `tests/test_octa_labels.py` | 168 | every label against its rule on vessels whose answer can be worked out; that a vessel between two slabs is in the labels of neither, and one in a retina without inner layers in none of the superficial slab; what a scan can show against planted answers of the composition, and against pictures (7.4); the level that hides a vessel (one grey level over the display gain, its floor, and that a vessel is seen from that level and not from below); the policies as records, their start values a second time, and that no function names one; what a record chooses on hand-made vessels: a piece and a whole vessel exactly at their level, a level in standard deviations on a slab with a gain, a whole vessel weighed by the lengths of its pieces, and the removal clause for a vessel that lies under another for a third and for two thirds of its length; the labels through displaced B-scans, strips, dark lines, blinks and shadows, with a motion and a reflectance of the tests' own; three shots as their labels were before the labels followed a scan; what is refused, and that nothing is drawn before a record of a shot is refused, the labels that are geometry among it; what the labels cost; and what holds the labels where they were made to stand on less memory: under surfaces that are not level, what the A-scans see of a cell in the slabs of their places, bit for bit against the cells of every slab laid on the fine grid first; the level of an A-scan acting on the fine pixels of that A-scan and on no other; and the piece of every fine pixel found only for the slab of a policy that reads it; that of a displaced B-scan which holds the centre of no pixel of a picture with fewer pixels than A-scans nothing is drawn; that a level vessel along the B-scans keeps its line in every column over 48 scans with a drift, wherever the walk lays the rows, that a break which an event makes stays a break, and that a line does not break with the drift in a picture of more pixels than A-scans; and the labels of a scan in which every B-scan moved, against the drawing of each of its parts by itself, with the strips of the eye between two rows and the way from row to row worked out a second time; that the A-scans of a volume fall into tiles that hold each once with its shift, that a volume read whole gives what it gives read in parts, and that a picture of many parts takes no more calls of the raster than one of few |
| `tests/test_octa_tubes.py` | 30 | the rule of the truth in depth on planted tubes (below): every sample line of a level tube and of one at 45 degrees against "is this point within the radius?" asked every 0.01 um, within one step an end; a tube along the beam and one nearly along it on both sides of the limit; two tubes that cross counted once, with the wider in `piece`; the earlier row among equal radii, with the rows turned round; a round free end, a tube that leaves the field, a vessel in four pieces as the vessel in one, the rounded shoulder of two radii, a piece without length and two nodes 5 nm apart, a tube above the membrane; random tubes against the rule asked point by point, and their volume against their union on lattice points, with a planted branch and a free end for which pi r^2 times the length is wrong; the whole sample lines of a tube along the beam (5, 6 and 4 lines for a lumen of 6 um in three places); a tube between the lines, which is counted and on the centre line; the lines of every pitch; units conserved, on two depth grids and with a chord end at half a step; the centre line of axes planted off edges and of axes through edges; bands of 1, 7 and all rows and a shuffled order, to the byte; a displaced A-scan against a plain reading of the lines; a depth step of 12.5 um; the chords before their rounding against the closed form written out with Python's own numbers (6,763 chords, to the last bit); three stored digests of one planted set of tubes; the exact set of numpy names of the module; what the door refuses, by the smallest row that has it; that the count of the sample lines inside a lumen refuses, before an array is made, a lumen of more than 400 um, lines that lie no distance apart and a lumen that is more than 320 lines across; and that text is no number for the rule, also where it spells one: a pitch, a diameter, a top or a depth step that is given as text, and ends or radii that hold text, truth values or objects; and that a drawing which is asked for the lumen alone gives the lumen of the shares and their count of the pieces that no sample line meets, to the byte, on both numbers of sample lines, on two depth grids, through shifts, in bands, for a choice of pieces and for none, refuses what the shares refuse, and asks for less than 4 bytes a voxel at one time, 2 of them its lumen, where the shares ask for 12 and more |
| `tests/test_octa_truth.py` | 42 | the truth of a scene on a stand-in network with eleven surfaces: the types of a file and the values without a vessel; that the arrays are of one mind, and that `check` names the one that is not; kind, bed and calibre against the segment table; the hard label; the layer of every voxel against the layer file read one A-scan and one surface at a time, also with the inner surface above the zero of depth; the standard axis and how it grows; a stored digest of all arrays; the door at the edge of a network, with a piece planted just outside; the two lines that find the voxel of a node, in a right and in a left eye; the truth drawn again from saved files, byte for byte; the cover against the scene, and the largest cover over a slab against the lumen label of two presets, in a scan that did not move and in one that did; that a shot of another scene says nothing of what was shown; the volume of every kind and bed against the union of its tubes; every number of a row by a second, plain computation, and to the last bit against the nine drawings of the rule that define the numbers of a kind and of a bed, on axes of 64, 80, 96 and 128 cells, with lumen in the first and in the last cell, with pieces that no sample line meets, without a kind and without two beds, with more units of lumen in a group, in a layer and in the truth than 32 bits hold, and for the arrays of a left eye; that the numbers of a row ask for less than 8 bytes a voxel at one time beside the arrays that they are given, where one drawing with its five arrays asks for more than 12, and that less than 1 byte a voxel of it stands when one of their nine drawings begins; `shown` against the two functions of the acquisition, with a blink in one and in two volumes, a reflectance at and below a decade, a dark line that dims and one that takes its B-scans, a beam out of focus and a vessel without flow; the A-scans that read beside the field; a left eye; three planted crossings (depths against the planned order, lumens through each other, one beyond the reach), a crossing on a node, on a face and on the borders of the field; a crossing on a node of one vessel at which the quotient of each piece rounds beyond its end, and on a node that two pieces of either vessel share, with the smaller rows whichever way the table is turned; a crossing at one depth, which is counted; places off the faces of the A-scans and on them in a field whose numbers are not round, from the arrays of an eye and of the same eye as a left eye (off the faces the same A-scan, on a face either neighbour and never another); what a scan could have shown in depth cells beyond the axis of the truth, on a device of one volume and on one of two, against the same scan on an axis that holds every cell of the scene; arrays that are not those of a volume file, refused by name by `measures`, `crossings` and `flipped`; that text is no number, nor a truth value, for the centre or the side of a field, nor text in a column of a table; the scene of a network of before the format, which is refused; lumen planted in layers in which its vessel does not belong, counted by the vessel that has each voxel; vessels planted through each other and inside the lumen of a drawn one, counted on the graph against numbers worked out by hand, with a junction, a pair apart in depth, a crossing beside the field and the first stretch of a vessel that leaves a drawn one, none of which is counted; what the count on the graph refuses, more vessel and more pairs than it looks at among it; that a stem is a drawn vessel of the truth as a kept segment is, on a network whose drawn vessels are stems, in each of the three places where the truth asks the role of a piece: a crossing of which a vessel is a stem has its two pieces and its order, the voxels of a stem stand with the drawn arteries and veins in the table by layer, and a capillary inside the lumen of a stem is counted as one inside a drawn lumen; and a scene of 3 mm in a process of its own, with that count, under 1.0 GB and 60 s of work |
| `tests/test_octa_depth_scan.py` | 27 | the noisy scan in depth on planted vessels: what is expected under a vessel, computed a second time cell by cell; that a copy is as bright as the tissue on which it falls, and that a wide vessel is brighter and leaves more below it; its shadow; the beam; the mean of a scan and its seed; the stripes; what is refused; the numbers of an eye for work in depth, as `README.rst` gives them; and the files of the command; the second device, its tissue, its speckle and the depths to which it moves the beds |
| `tests/test_octa_dataset.py` | 282 | *A run*: the tree of its files; that a second run writes nothing, that a run or a scene which was stopped is taken up again with the same bytes, and that commands with eyes of their own give the files of one run; every scan rendered as the randomiser drew it; fixation and side; the harness folders, with whole eyes on either side of the cut; that no real picture is read and no Vivarium loaded, and that importing the module loads of the modules of the beds the exchange format alone. *Its vessels*: that the eyes are all that a run has to be told, and what it then makes (`plex_3mm_export`, the field about the fovea, an eye with side trees), by the command, by the function and for one scene, with the older bed where the params say `side_trees` 0; one eye of a coarse plexus grown without side trees and once more with them, whose truth files are the rule applied to their networks; networks that are given; that one eye is one retina; what a data set says of side trees, held against [model.md](model.md), sections 12.15 and 13.10, and against 7.9 and 7.12 of this document, and that one without them names them in one column and one entry alone. *Its documents*: the data dictionary against every file, column, picture, label, array and key, with codes and divisors read from its sentences; how much of what the labels call visible is black in the pictures, in the rows and in the README, against the files; the README as it is written, its versions, numbers, formulas and lines of code, for a left and for a right eye, also where every scan moved, with what it says of the steps of a drift, where a field holds no lumen and where a depth axis grew; the known misses, with the numbers of the last against the rows of 7.8; that every entry of evidence that names a real set cites it. *The truth in depth*: a network, a truth and cells for every scene and `shown` for every scan, the same bytes in two runs; the counts of the row of a scene against its files, the faults of depth and the crossings among them; the truth that a scan which moved read, drawn from the shifts of its file, against a plain reading. *The forms of a preset*, which the params turn on, change and take whole or in part, and what the README says of them; *the slabs*, of which it says where two that have no border in common are cut, on what evidence, and that what lies between is in neither. *What is refused*: by the name of the argument, and before an eye is grown or a file written, what the networks, a model of the eye or the chain would refuse; in one sentence what ends a run (a build, a truth, a label, the memory, a full disk); and by the closing step the rows of another run, a data set of other code or of another version, an eye with side trees in some scenes and not in others, and a truth file that was damaged, with the way out. *The memory*: the largest pattern that a data set takes, on a stand-in with three scans and on the nerve head of a grown eye as the command writes it, each in a process of its own; and that neither the order of the scans nor what a scene keeps for beams changes a file |
| `tests/test_octa_package.py` | 108 | what one module hands another: the names by which the measures know a device and a slab, numbers that two modules hold each in its own form, a vessel of the bench drawn and pictured where the bench reads it, slabs cut where a layer file puts its surfaces, the beam of every scan that the randomiser draws inside the fine grid, a displaced B-scan with all of its beam on the grid, every setting of a scan and every number of the motion of a preset acted on, the labels of a scan with much motion on every preset, that the rows of a picture lie aside of each other as the eye drifts in its scan, by the measure of the package, and not in a scan without motion nor in its columns, a data set that holds every scan as it was drawn, that each step of a scan asks a scene to keep its own and nothing else (the acquisition the cells of every volume at the A-scans, what the scan could show nothing of its own, the labels never those cells), that the truth in depth and the measures of the capillary beds count lumens through lumens alike, and that a picture and its labels are made without Vivarium and without the growth engine; and rules of the sources, which are run once more with a copy of the package outside the checkout: the 179 names that the thirteen modules give to others are those of a list (`PUBLIC`), no module takes a name that another marks as its own but for the few of a second list, every function says with type hints what it takes and gives, no source finds a role of the exchange format by its name, and no test file of the instrument loads another |
| `tests/test_vnv_octa_measures.py` | 98 | 7.2 |
| `tests/test_vnv_octa_continuity.py` | 105 | 7.2, and what the doors of a drawing refuse |

Every one of these tests runs with numpy set to raise where it would warn, as Vivarium sets it for a
whole process, so that a file passes alone exactly when it passes with the others. Nine tests run a
scene, its truth, its scans or its labels in a process of their own and hold its time or its memory
(a dense scene under 0.9 GB at 3 mm with 90,000 pieces and under 2 GB at 6 mm with 370,000, with its
scans; the labels of such a scan at 3 mm under 1.2 GB; thirty drawn scans in a process that grows by
less than 50 MB after the third; a scene of 3 mm with its truth, the numbers of its row and its
cells under 1.0 GB and 60 s of work; under 2 GB a stand-in scene of 6 mm with its truth, three
scans and their labels at the largest pattern that a data set takes, on the 128 depth cells that a
volume may have at the most; and under 2 GB the scene of a grown eye at that pattern as the command
writes it, the nerve head of eye 2003 with one scan and its labels on both grids); they are skipped
on a system that does not keep the size of a process. Two
tests more count with tracemalloc, in the process of the tests, what a drawing of the tubes and
the numbers of a row ask for at one time, in bytes a voxel (the lumen alone under 4, the five
arrays of a drawing 12 and more, the numbers of a row under 8), and that less than 1 byte a
voxel of it stands when a drawing of the numbers begins; they are not skipped where a system
does not keep the size of a process. Eighteen tests read networks from the cache directory and
are skipped without them (7.6). The tests of the growth engine hold, as before, that the eye of
a seed is the eye it was: nothing of the instrument draws from the generator of an eye.

**What the planted tubes hold.** The rule of the truth in depth ([model.md](model.md), section
13.12) is held where its answer is known without the code that draws it. A second, plain rule of
the tests asks "is this point within the lumen radius of the line between the two nodes?" every
0.01 um along a sample line and narrows an end by halving: a level tube and a tube at 45 degrees
have its units within one step an end, and random tubes have its shares. The union of tubes is
counted on lattice points 0.5 um apart, each once: the voxels of 90 planted tubes hold 0.997 to
1.003 of it on 4 x 4 lines of 10 um and 0.999 to 1.001 on 8 x 8 lines of 12.5 um (six draws with
a script, one of them the draw of the test, which holds 1 %), where pi r^2 times the length gives
1.04 for a vessel with two branches and 0.72 for four short vessels with free ends. What the rule
cannot give is held as a limit and not mended: a lumen of 6 um along the beam has 5, 6 or 4
sample lines by where it stands; a tube between the lines has no lumen, is counted
(`pieces_without_a_line`) and is on the centre line; of the 116 voxels that nine axes through
edges mark, 2 are only touched, and no voxel that an axis passes is left out (the test holds
fewer than 20). The truth of a scene is held the same way on a stand-in network of 20,008 pieces
in a field of 1 mm, whose nodes are whole numbers of steps of 2^-20 mm, so that a cosine that
differs in its last digit between numerical libraries moves no node: every number of its row is
computed a second time, each kind and bed as the truth of a network that has no other piece.
The faults of depth that a data set counts are planted as well: level vessels in layers in which
they do not belong give the table of the voxels by vessel and layer, and on a graph drawn by hand
a capillary through another, one that leaves a drawn artery and comes back into its lumen, a
junction, a pair apart in depth and a crossing beside the field give the two counts on the graph,
which the measures of the capillary beds give as well on the eye in depth. None of this says that
a network is right: a truth volume shows the network as it is, with its faults, and nothing here
holds a truth volume against a real one.

What these tests do not show: that a picture looks like the picture of a device, or that a label
is what a grader would have drawn. They show that the code does what its rules say, that the
rules give the numbers of 7.3 and 7.4, and that the measures read what is in a picture.

### 7.6 How to repeat it

    pytest tests/test_octa_*.py tests/test_vnv_octa_*.py      # 2720 tests, about 40 minutes
    pytest tests/test_octa_acquire.py -k "first_check or channels_of_the_bench or scan_costs or trunks_of or thirty_drawn"
    pytest tests/test_octa_compose.py -k "without_vessels_follows or in_the_empty_slab or removal_keeps or by_its_calibre or background_of_a_scan"
    pytest tests/test_octa_labels.py -k "labels_of_a_scan_cost"
    pytest tests/test_octa_tubes.py tests/test_octa_truth.py
    pytest tests/test_octa_truth.py -k "process_of_its_own"
    pytest tests/test_octa_dataset.py -k "largest_pattern"

The first line took 38 minutes with the data of every test cached, in one run on four cores that
other jobs shared. The second line takes about three minutes and prints the channels of B3, the
numbers of the first check for each network, the trunks of a wide field, and what a scene and a
scan cost ([model.md](model.md), section 13.11); the third takes half a minute and prints the
static noise against its law, the tails, and B6 and B7; the fourth prints what the labels of a
scan cost, in half a minute. The fifth runs the tests of the truth in depth, in one to two
minutes. The sixth prints what the truth of a scene of 3 mm costs. The seventh runs the two tests
at the largest pattern of a data set and prints the peak of each: of a stand-in with its truth on
the most depth cells, three scans and their labels, about two minutes and 1,495 to 1,540 MB; and
of the nerve head of a grown eye as the command writes it, with side trees, 1,724 to 1,833 MB in
the last four runs and about six minutes beside other jobs (without side trees 1,761 to 1,784 MB in
eight runs). On another machine the megabytes are others: on three hosted machines of the build on
GitHub the two tests printed 1,564 to 1,569 MB and 1,836 to 1,868 MB, one run on each (model.md,
13.8). The sixth and the seventh need a system that keeps the peak of a process.

**The cached networks.** Eighteen tests read test networks from `octa_gate/` in the cache directory
(`~/.cache/vivarium_eye_vessels`, or `$VEV_DATA_DIR`): six networks, each as `NAME_nodes.parquet`,
`NAME_segments.parquet` and `NAME.json`, some with `NAME_layers.npz`. They are not part of the
repository, and the package neither makes nor downloads them; four of the six are held to MD5 sums
that `tests/octa_helpers.py` carries. Without them 18 of the 2720 tests are skipped (8 of the
scene, 5 of the acquisition, 2 of the labels, 2 of the surfaces, 1 of the raster), and with an
empty cache one more, which looks for copies of cached files in the repository. No test of the
instrument needs a real OCTA picture.

**The bench**, from Python (about a minute). The widening by Otsu's threshold takes 0.8 GB above
what the process holds, which then stands at about 1 GB: the reading enlarges a picture to 0.8
um a pixel and takes 0.09 GB for every mm2 of the field, so a field wider than 4.7 mm takes more
than 2 GB.

    import dataclasses

    from vivarium_eye_vessels.octa.acquire import acquire
    from vivarium_eye_vessels.octa.presets import PRESETS, overlap_b, preset
    from vivarium_eye_vessels.octa.randomise import QUIET, Acquisition
    from vivarium_eye_vessels.octa.scene import FLAT_DEPTHS_UM, build_scene
    from vivarium_eye_vessels.octa.surfaces import flat
    from vivarium_eye_vessels.vnv import octa_measures as om

    FLAT = flat(FLAT_DEPTHS_UM)
    CORE = Acquisition(background=0.0, tails=0.0, motion=0.0)   # speckle and nothing else

    def renderer(device, scan, slab):
        """What the loops of the bench take: the pictures of a phantom for a seed."""
        def render(nodes, segments, meta, seed):
            made = build_scene(nodes, segments, meta, FLAT, device(meta))
            shot = acquire(made, seed, scan, [slab])
            return {"picture": shot.images[slab], "linear": shot.linear[slab]}
        return render

    def angiovue(meta):
        return PRESETS["angiovue_3mm"]

    def plex(meta):
        return PRESETS["plex_3mm"]

    def chip(meta, smooth_px=0.0):
        """An AngioVue as the bench study scanned its chip: 96 A-scans a side, one volume."""
        side = meta["field"]["side"]
        return preset("angiovue_3mm", field_mm=side, a_scans=om.SU_SCANS, b_scans=om.SU_SCANS,
                      export_pixels=om.SU_SCANS, volumes=1, smooth_px=smooth_px,
                      overlap_b=overlap_b(1000.0 * side / om.SU_SCANS))

    # B1 and B2: the widening by the rule of Mo et al., without speckle and with it
    rows = om.vessel_tables(renderer(angiovue, QUIET, "all"), om.MO_LUMENS_UM, 3.0,
                            readings=("enlarged",))
    om.as_mo_sample(rows["enlarged"])       # widening_mean_um 6.90, widening_slope_um_per_um -0.143
    rows = om.vessel_tables(renderer(angiovue, CORE, "all"), om.MO_LUMENS_UM, 3.0,
                            seeds=(1, 2, 3), piece_um=100.0, readings=("enlarged",))
    om.as_mo_sample(rows["enlarged"])       # 5.95, -0.244

    # B3 and B4: the channels of the chip, without the smoothing of a preset
    channels = om.su_channels(renderer(chip, QUIET, "superficial"))
    channels["relative_to_widest"]["11.5"]  # 0.713, 0.810, 0.919, 0.949 and 1
    channels["plateau_by_step"]             # 1, 0.984, 0.966

    # B5: the widening by Otsu's threshold, as a PLEX Elite shows a picture
    om.yao_widening(renderer(plex, QUIET, "superficial"))["otsu_widening_all_um"]         # 5.81
    om.yao_widening(renderer(plex, CORE, "superficial"), seed=1)["otsu_widening_all_um"]  # 2.19
    untouched = dataclasses.replace(CORE, processing=0.0)
    om.yao_widening(renderer(plex, untouched, "superficial"), seed=1)["otsu_widening_all_um"]  # 4.53

    # B8: a vessel of 6 um at four speeds over one without a speed
    speeds = [float("nan"), 0.0, 0.1, 0.3, 1.0]
    rows = om.vessel_tables(renderer(angiovue, QUIET, "superficial"), [6.0] * 5, 3.0,
                            speeds=speeds, readings=("linear",))
    om.brightness_relative_to_no_speed(rows["linear"])   # 1, 0, 0.537, 0.901, 1.000

With the smoothing of `angiovue_3mm` in `chip` (its `smooth_px`), the channels read 0.607, 0.714,
0.876 and 0.922 and the plateaus 0.967 and 0.929. B6 and B7 are read by the test of the third
line above, on a field without vessels that the test builds.

**A data set of a stand-in, and one of an eye.** The command renders the networks that it is
given, and grows its eyes where it is given none. The tests make stand-ins for the first, and
so can a reader, with the directory `tests/` of the repository on the Python path:

    from pathlib import Path

    from octa_helpers import as_format, forked_tree
    from vivarium_eye_vessels.retina import interchange

    Path("networks").mkdir()
    interchange.save(Path("networks") / "e00003_ffovea", *as_format(forked_tree()))

and then, with a file `small.yaml` that holds the line `presets: {plex_3mm: {field_mm: 1.0,
a_scans: 100, b_scans: 100, export_pixels: 100}}`:

    octa_dataset scans --eyes 3 --presets plex_3mm --fields fovea --networks networks --params small.yaml

This writes one scan of a tree of vessels in a field of 1 mm, with its 59 labels; the four files
of the network of its scene, its truth volume (100 x 100 A-scans on 64 depth cells), the depth
cells of the instrument and what the scan could show; the four tables, the data dictionary and a
README that says what the pictures and the truth volume are not, and that the networks of the data
set were given to the command, which grew no eye. The section "The truth in depth" of that README
ends with the lines of code that read the volume, and they run from the directory `scans` as they
are written. It is a data set of a stand-in: a tree of arteries with three capillaries, whose
network lists no crossing. Without `--networks networks` the same command grows eye 3 of the model
and makes the network of its scene with the capillary model, with side trees and without a solved
flow. The README of that data set says that its eye was grown by the growth engine of the package
from its number, which is its seed, and the network of its scene made by the capillary model, with
which parameters, and by which rule the network draws the arterioles and venules of the eye; and
the data set holds the network of that scene, its truth volume and the cells of the instrument as
any other does. `octa_dataset scans --eyes 3` alone makes such a data set of 3 mm at the fovea
under `plex_3mm_export`, the default, whose pictures were read in 7.12.

### 7.7 What a validation of the instrument still needs

None of the following is in the package.

- **The eyes of a fit and of a report.** The package makes the network of a field of an eye with
  its capillary beds and their depths, and the command of the data sets renders it. No eye that the
  package makes has been rendered for a calibration or for a report, and for a fit on scans of a
  device only the eyes 2001 to 2008, on which 7.11 fitted one preset by the medians of 79 scans,
  and 459 to 470, on which 7.12 fitted it again on 73 of them, after trials on six others (197 to
  215). 7.8 rendered eight of the eyes that are kept for a fit and 7.10 those of 7.11, and fitted
  nothing on them, and the settings of 7.9 were chosen on the printed pictures of five eyes. But
  for the rows of these five sections every number of a picture in this section is of a stand-in.
  Section 3.9 names the seeds that are kept for a fit and a calibration.
- **The truth in depth on more eyes, and against a real volume.** The rule that draws it is held
  on planted tubes and on stand-ins (7.5). What a truth volume shows of an eye of the model was
  counted once: on eight scenes of the eyes 2001 to 2008 that one run of the command wrote on
  one machine, and for the reach in depth and the crossings on 24 more fields of the same eyes
  ([model.md](model.md), sections 13.7, 13.11 and 13.12, have every number, and its section 10
  the limits). The standard depth axis holds every field of 3 mm and of 6 mm at the fovea and of
  3 mm temporal of it, and no field on the nerve head, where 96 or 112 of the 128 depth cells
  are needed. Of 566 listed crossings of a drawn artery and a drawn vein every one was found,
  521 show the order that the eye planned, and 37 of the 45 others lie on the nerve head. The
  faults of depth are there and are not mended: arteries and veins through each other, most of
  all on the nerve head; the bed of the nerve fibre layer below its layer; wide drawn vessels
  below the inner retina where the retina is thin; and in one field lumen below the pigment
  epithelium. Read back by the lines of code of their README alone, the truth files gave what a
  second, plain computation gave in every voxel that was asked (2,880 of 2,880). None of this is
  a validation. What holds for eight eyes is not shown for another, no second machine has drawn
  the eight scenes, and no truth volume has been held against a real volume: the instrument
  makes no picture in depth to hold one against.
- **A fit of every preset**, on the development part of each set of real pictures (section 1),
  that sets what is a start value now, decides the forms that the evidence has left open, and
  measures again with the package what the evidence quotes of the whole chain. Numbers that a
  fit sets move the bench of 7.3, and a fit has to report the bench beside its own statistics:
  the smoothing of a preset (`smooth_px`) moves B1, B2 and B3, and the local background of
  `plex_3mm` moves B5. What the bench does not meet with the start values (B2, B4 and B7, B3
  once a picture is smoothed, B5 as `plex_3mm` shows a picture) stands until then, and B7 beyond
  it, since no number of a preset moves it.
- **A calibration of the labels.** The numbers of the five policies are to be set on the
  training parts of their label sets (section 1), the four that rest on whole sets among them,
  and the cut and the width curve of the large-vessel label on pictures of this chain and of the
  networks that it will render (`labels.CALIBRATIONS` is empty). How much the labels of the
  policies mark has to be held against the public labels whose graders they imitate.
- **The comparison**: the medians of rendered pictures of at least eight eyes against the real
  pictures of each device, number by number, by the rule of 7.1, with what is not met listed beside
  what is; and the spread between rendered scans against the spread between real ones, which the
  randomiser is to give. 7.8 and 7.10 are readings of that kind for two presets as they stand, with
  nominal scans and one set of real scans; they are not this comparison, and neither is 7.9, whose
  numbers were looked at while the settings were chosen, nor 7.11 and 7.12, which read a preset
  beside the scans on which it was fitted. For that preset the comparison is waiting: 30 more scans
  of the same set are kept back for it.
- **A blind panel with human graders.** The scorecards of the fundus model were passed by eyes that
  no judge took for real (section 5): numbers that are met will not say that a picture of the
  instrument passes for the picture of a device. The readers of 7.9 and 7.12 were AI vision models,
  and beside scans as a device saves them most of them told two kinds of picture apart in both
  slabs, often with the names exchanged (7.12).

### 7.8 A first measurement of pictures of eyes of the model against real pictures

**What was measured, and what it is not.** Pictures that the package made of eyes of the model
have been measured against the scans of a public set once. On 6 December 2026, with scripts that
are not in the repository and with the package as it then stood (commit c761c9f), eight eyes of
the model were grown (the seeds 9000 to 9007, which are kept for the fit of the instrument:
3.9), the field of 3 mm at the fovea of each was built with its capillary beds, without side
trees and without a solved flow, so that every vessel gives its full signal, and scanned three
times as the nominal scan of `plex_3mm` as it stands: 24 nominal scans, each with the pictures
of the slabs `superficial`, `deep` and `retina`. They were measured by
`octa_measures.measure_scan` and `octa_continuity.continuity`, with the same functions, the same
mask and the same region as 79 real scans of 3 mm of one PLEX Elite 9000 at one site: the scans
of the AROMA data set (Szwarcberg et al., Zenodo 2026, doi:10.5281/zenodo.18258095, CC BY 4.0;
section 1) that its graders call Good and that belong to the part of the set which is open for a
fit of the preset. No other scan of the set was read, and nothing here is of another scan. The
real scans are one scan each of 79 eyes, of either side and centred as the device centred them;
the rendered ones are all centred on the fovea, and none is written as a left eye. For one
statement on the beading, one scan more of each eye was taken with the speckle off.

**Nothing was fitted on this measurement**, before it or after it: every number of
`plex_3mm` is what it was. Its start values come from fits and experiments that were made
before it, with other forms of the chain and on other networks
([model.md](model.md), section 13.3), and many of them were set on, or held against,
statistics of pictures of this same set that rows below read again, as their entries in
`presets.EVIDENCE` say: the brightness, the beading and the width of capillary ridges, the
noise of the avascular zone, the share of the variance in whole rows and the breaks along
rows among them. So a row that is near here is no reading on pictures that the preset had
not seen.
The package has no command and no test that makes this
measurement, so nothing here is repeated by the package; no panel has seen one of the
pictures; and what follows is a first reading, row by row, of one preset against one set of
one device and one site. It is no validation, and nothing about the realism of a picture as
a whole follows from it.

The numbers are of that day and of that commit. The networks were those that the package built
then: of the eyes that its seeds gave before the template of the growth engine leaned
([model.md](model.md), section 4.2), before the mend of the capillary of the nerve fibre bed that
closes on one node, and before the 70 % of the slab rule of the PLEX Elite presets were counted
from the inner surface, which moves no slab of these networks ([model.md](model.md), section
13.2). A later measurement that differs in a number does not contradict this one.

**How a row is read.** A row is one number of 7.1 in one slab, or, in two rows of the last
table, the quotient of two: the median over the 24
rendered pictures beside the median of the 79 real scans, their distance in robust standard
deviations of the real scans (the quartile range over 1.349), with its sign, and the word of
the rule of 7.1, *near* where the rendered median lies within two of those standard
deviations or within 10 % of the real median. The rule asks for the median over the rendered
pictures of at least eight eyes: it is taken over the 24 pictures, three of each eye. Five
rows have the other word when the median of the eight eye medians is taken instead, each
within 0.2 standard deviations of the bound. They are told as *at the border*, with both
numbers, and carry no word of the rule. A count of line events is a rate, and is held by the
standard error of the difference of the two means. **No sum of the rows is made, and no
count of how many are near**: the rows are diagnostics in the sense of section 5, several of
them say one thing more than once, and *near* says no more than that one median of the
pictures of eight eyes of the model lies within two standard deviations between real scans,
or within 10 %.

**Which rows are given.** The tables of the groups give a choice of rows: for each group that a
heading names, the measures by which the group is read here, each in every slab in which both
kinds of picture have it (the plateau V is one number of a scan, a pair is of a deeper slab
against the superficial one, and the fixed rule finds no zone in a rendered deep slab). They do
not give every row of the table of the measurement, which is not in the repository. That table
holds further rows for every slab, of these groups and of others, among them the same reading in
another unit, further percentiles of grey, further widths of a ridge and bands of the spectrum,
the autocorrelations of a picture and of its zone, and counts of pixels. Of the rows that the
tables of the groups do not give some are near and some are not. Those that are not near are
said in a sentence beside those tables (the other widths of a ridge in the deep slab, the zone
that the fixed rule does not find there, the breaks between rows of the deep slab, which are its
line events) or are named in a table of their own after the groups, so a row that this section
neither gives nor says is near by the median of the pictures or was not measured.

**Brightness and width of capillary ridges.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| brightness of capillary ridges over the plateau V (`ridge_brightness_rel`) | superficial | 0.47 | 0.51 | -1.3 | near |
| | whole retina | 0.51 | 0.52 | -0.3 | near |
| | deep | 0.40 | 0.38 | +0.6 | near |
| width of capillary ridges at half height, um (`ridge_fwhm_um`) | superficial | 22.2 | 22.5 | -0.3 | near |
| | whole retina | 23.3 | 22.7 | +0.8 | near |
| | deep | 17.8 | 21.3 | -5.0 | not near |

The brightness of a ridge is a number of the instrument only as far as the lumens and the
full signal of the network are right. In the deep slab the other widths of a ridge are
narrower than real as well: its narrowest tenth, its width between the steepest points and
its width as Mo et al. read exports, by 3.9 to 6.5 standard deviations.

**The plateau.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| the plateau V of wide vessels, grey levels (`V`) | superficial | 189.5 | 206.0 | -1.1 | near |

In the rendered pictures the plateau rests on fewer pixels in the cores of wide vessels, 325
against 431 in the median.

**The noise of the avascular zone**, which is tissue without a vessel:

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| mean grey of the background of the zone, grey levels (`zone_mean`) | superficial | 21.4 | 22.2 | -0.2 | near |
| | whole retina | 22.4 | 24.5 | -0.5 | near |
| | deep | 12.4 | 13.0 | -0.2 | near |
| standard deviation of that background over V (`zone_sd_rel`) | superficial | 0.066 | 0.048 | +3.1 | not near |
| | whole retina | 0.060 | 0.042 | +3.5 | not near |
| | deep | 0.047 | 0.043 | +0.6 | near |
| share of that background at grey 0 (`zone_black_share`) | superficial | 0.057 | 0.008 | +4.4 | not near |
| | whole retina | 0.019 | 0.000 | +8.4 | not near |
| | deep | 0.118 | 0.090 | +0.7 | near |
| standard deviation of that background, grey levels (`zone_sd`) | superficial | 12.55 | 9.92 | +1.6 | near |
| | whole retina | 11.39 | 8.59 | +2.00 | at the border: not near by the median of the pictures, near by the median of the eight eye medians (11.36, +1.98) |
| | deep | 8.83 | 8.75 | +0.1 | near |

**The ground between the capillaries.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| the floor between the lines at equal length of line, over W (`floor_level`) | superficial | 0.165 | 0.073 | +6.1 | not near |
| | whole retina | 0.208 | 0.116 | +4.3 | not near |
| | deep | 0.075 | 0.052 | +1.8 | near |
| the gap beside a ridge over V (`ridge_gap_rel`) | superficial | 0.132 | 0.073 | +6.7 | not near |
| | whole retina | 0.165 | 0.102 | +5.1 | not near |
| | deep | 0.047 | 0.037 | +1.7 | near |
| contrast of ridges, (ridge - gap) / ridge (`ridge_contrast`) | superficial | 0.73 | 0.86 | -8.2 | not near |
| | whole retina | 0.68 | 0.81 | -5.6 | not near |
| | deep | 0.88 | 0.90 | -1.3 | near |
| share of the picture at grey 0 (`grey_black_share`) | superficial | 0.063 | 0.200 | -5.9 | not near |
| | whole retina | 0.046 | 0.138 | -4.9 | not near |
| | deep | 0.102 | 0.230 | -4.9 | not near |
| 25th percentile of grey, grey levels (`grey_p25`) | superficial | 22.5 | 7.0 | +4.2 | not near |
| | whole retina | 30.0 | 17.0 | +3.5 | not near |
| | deep | 7.0 | 2.0 | +3.4 | not near |

In the superficial slab and in the whole retina the ground between the capillaries is
brighter in the rendered pictures than in the real ones. That is a property of the network
and of the instrument together, and this measurement cannot part the two (below).

**Density and length.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| vessel pixels by the fixed rule, share of the picture (`density`) | superficial | 0.323 | 0.286 | +0.9 | near |
| | whole retina | 0.407 | 0.323 | +1.8 | near |
| | deep | 0.089 | 0.068 | +0.8 | near |
| length of the skeleton of that mask, mm per mm2 (`skeleton_mm_per_mm2`) | superficial | 14.9 | 12.1 | +1.2 | near |
| | whole retina | 18.9 | 13.7 | +1.99 | near |
| | deep | 4.8 | 2.9 | +1.6 | near |
| length of the capillary ridges, mm per mm2 (`ridge_mm_per_mm2`) | superficial | 7.08 | 7.50 | -0.7 | near |
| | whole retina | 6.69 | 7.42 | -1.5 | near |
| | deep | 6.85 | 5.38 | +1.97 | at the border: near by the median of the pictures, not near by the median of the eight eye medians (6.89, +2.03) |

The density by the fixed rule and the length of the skeleton lie on the high side in every
slab, and near in each. They are of the network and of the instrument together.

**Beading.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| beading along capillary ridges, coefficient of variation (`ridge_beading_cv`) | superficial | 0.151 | 0.171 | -3.3 | not near |
| | whole retina | 0.142 | 0.159 | -2.3 | not near |
| | deep | 0.206 | 0.216 | -1.1 | near |

With the speckle switched off and static noise, motion and display left on, a scan keeps
0.66 of the beading of its superficial ridges in the median of the eight eyes (0.61 to
0.70). More ridges are found without speckle (569 to 654 against 514 to 567), so the two
numbers are of different sets of ridges.

**Rows, and the lines that motion leaves.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| share of the variance that sits in whole rows (`rows_variance_share`) | superficial | 0.00079 | 0.00028 | +6.3 | not near |
| | whole retina | 0.00078 | 0.00016 | +11.3 | not near |
| | deep | 0.00099 | 0.00036 | +6.6 | not near |
| share of the variance that sits in whole columns (`cols_variance_share`) | superficial | 0.0048 | 0.0065 | -1.3 | near |
| | whole retina | 0.0050 | 0.0065 | -0.9 | near |
| | deep | 0.0057 | 0.0056 | +0.1 | near |

| What is read | Slab | Rendered, a picture | Real, a picture | Standard errors apart | By the rule |
|---|---|---|---|---|---|
| line events along rows (`lines_rows_events`) | superficial | 0.750 | 0.608 | +0.7 | near |
| | whole retina | 0.625 | 0.405 | +1.2 | near |
| | deep | 0.375 | 0.076 | +2.3 | not near |
| line events along columns (`lines_cols_events`) | superficial | 0.125 | 0.063 | +0.8 | near |
| | whole retina | 0.000 | 0.076 | -1.5 | near |
| | deep | 0.000 | 0.025 | -0.6 | near |

Every event that was found along rows, in the rendered and in the real pictures, is a break
between two rows; none is a bright or a dark line. The share of the variance in whole rows
also moves with what a picture holds.

**The capillary bed at equal length of line** (15 mm of centre line per mm2, in the region
of `parafovea`):

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| closed share of the dark ground (`closed_share`) | superficial | 0.163 | 0.073 | +3.0 | not near |
| | whole retina | 0.164 | 0.074 | +3.5 | not near |
| | deep | 0.383 | 0.046 | +12.1 | not near |
| free ends per mm of line (`ends_per_mm`) | superficial | 22.3 | 19.4 | +2.2 | not near |
| | whole retina | 22.3 | 21.0 | +0.9 | near |
| | deep | 8.8 | 17.0 | -4.8 | not near |
| brightness of a gap along a strand over that of its two runs (`gap_depth`) | superficial | 0.67 | 0.56 | +4.6 | not near |
| | whole retina | 0.70 | 0.61 | +3.6 | not near |
| | deep | 0.53 | 0.40 | +3.5 | not near |
| run along a strand, um (`run_weighted_um`) | superficial | 165 | 192 | -1.5 | near |
| | whole retina | 158 | 178 | -1.1 | near |
| | deep | 223 | 131 | +6.9 | not near |
| share of the largest piece (`largest_piece_share`) | superficial | 0.122 | 0.098 | +0.6 | near |
| | whole retina | 0.100 | 0.086 | +0.3 | near |
| | deep | 0.491 | 0.056 | +22.5 | not near |

How open a bed is can be said in this form only, at equal length of line, and it is a
property of the network and of the instrument together. The rows of the deep slab are read
in a region whose inner part is empty in the rendered deep slab: they say its dark middle
once more, and little of the deep bed outside it.

**The dark middle.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| the dark middle: distance from its centre to the nearest vessel, um (`zone_inscribed_radius_um`) | superficial | 305 | 233 | +1.1 | near |
| | whole retina | 305 | 234 | +1.1 | near |
| | deep | 801 | 528 | +5.4 | not near |
| area of the avascular zone by the fixed rule, mm2 (`zone_area_mm2`) | superficial | 0.43 | 0.27 | +1.8 | near |
| | whole retina | 0.43 | 0.28 | +1.6 | near |
| distance of the background pixels to the nearest vessel, mean, um (`gap_distance_mean_um`) | superficial | 18.5 | 19.5 | -0.4 | near |
| | whole retina | 15.8 | 17.9 | -1.0 | near |
| | deep | 108 | 41 | +6.2 | not near |
| the same, 90th percentile, um (`gap_distance_p90_um`) | superficial | 31.6 | 31.6 | 0.0 | near |
| | whole retina | 28.3 | 30.0 | -0.7 | near |
| | deep | 357 | 76 | +13.6 | not near |

A real deep slab of this device has a dark middle more than twice as wide as the zone of its
superficial picture, so a wide dark middle of a deep slab is in itself no fault; the
rendered one is wider still. The fixed rule of 7.1 finds an avascular zone in 68 of the 79
real deep slabs (1.31 mm2 in their median) and in none of the 24 rendered ones; it finds a
zone only where the inscribed radius is below 600 um.

By geometry alone, the dark middle of the rendered deep slab is where the top of that slab
lies against the deep bed of the model. This was computed on the networks of the eight eyes
themselves, with nothing rendered (medians over the eight eyes, with the least and the
most). The deep bed begins 363 um (246 to 419) from the centre of the avascular zone, and
out to about 0.9 mm its lumens lie above the top of the deep slab of `plex_3mm`: by 36 um at
0.35 to 0.40 mm, by 19 um at 0.6 mm, by 4 um at 0.8 mm and by 0.3 um at 0.85 to 0.90 mm.
Farther out they lie below it, by 5.9 um at 1.0 mm and by 13.5 um at 1.45 to 1.5 mm. A lumen
above that top is in the superficial slab. So the first lumen that the deep slab holds lies
761 um (677 to 819) from that centre, and half of the length of the capillaries of the deep
bed in a ring of 50 um lies in the slab from 880 um (834 to 934) on. The bed meets the top
at a flat angle: a micrometre of the depth of the top moves that radius by about 20 um
(19.5; 15.9 to 21.7). For two of the eyes a second code, which shares nothing with the
first, gave the same tops, to 0.001 um, and the largest circle without a lumen within 0.8
um. These are numbers of the networks of the model, where its vessels lie; nothing of them
was read from a picture. They do not say whether it is the top of the slab or the depth of
the bed that differs from real eyes. The cut of the preset is the older rule of the Zeiss
software, and which rule cut the real pictures is not established
([model.md](model.md), section 13.3); how far the surface fitted to the pigment epithelium
lies above Bruch's membrane is a share that the layer model assumes
([model.md](model.md), section 12.2); and no number of the preset or of the model was
changed for it. The README of a data set gives this as the last of its known misses
([model.md](model.md), section 13.10).

**Grey levels.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| mean grey of the picture over V (`grey_mean_rel`) | superficial | 0.295 | 0.264 | +1.5 | near |
| | whole retina | 0.3279 | 0.2846 | +2.00 | at the border: not near by the median of the pictures, near by the median of the eight eye medians (0.3241, +1.83) |
| | deep | 0.142 | 0.138 | +0.2 | near |
| median grey of the picture over V (`grey_p50_rel`) | superficial | 0.269 | 0.209 | +2.4 | not near |
| | whole retina | 0.3128 | 0.2489 | +2.09 | at the border: not near by the median of the pictures, near by the median of the eight eye medians (0.3087, +1.95) |
| | deep | 0.084 | 0.093 | -0.6 | near |
| 95th percentile of grey, grey levels (`grey_p95`) | superficial | 140.5 | 162.0 | -1.8 | near |
| | whole retina | 141.5 | 157.0 | -1.4 | near |
| | deep | 91.5 | 91.0 | +0.1 | near |
| standard deviation of the grey of the picture, grey levels (`grey_sd`) | superficial | 42.9 | 53.1 | -2.5 | not near |
| | whole retina | 41.8 | 50.5 | -2.2 | not near |
| | deep | 30.3 | 30.3 | 0.0 | near |

**The spectrum.** The rendered pictures have less of their power between 10 and 25 cycles
per mm, and more below 2; in the superficial slab and in the whole retina they also have
more of it from 2 to 6 cycles per mm, where the deep slab is near (those two bands are in
the table of the rows that are in no table of a group, below):

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| share of the power from 0 to 2 cycles per mm (`spectrum_band_0_2`) | superficial | 0.218 | 0.110 | +2.7 | not near |
| | whole retina | 0.265 | 0.144 | +2.9 | not near |
| | deep | 0.393 | 0.189 | +4.6 | not near |
| from 10 to 12.5 cycles per mm (`spectrum_band_10_12.5`) | superficial | 0.083 | 0.114 | -2.8 | not near |
| | whole retina | 0.077 | 0.108 | -3.2 | not near |
| | deep | 0.055 | 0.095 | -4.5 | not near |
| from 12.5 to 15 cycles per mm (`spectrum_band_12.5_15`) | superficial | 0.075 | 0.116 | -4.4 | not near |
| | whole retina | 0.070 | 0.112 | -4.5 | not near |
| | deep | 0.052 | 0.098 | -4.7 | not near |
| from 15 to 20 cycles per mm (`spectrum_band_15_20`) | superficial | 0.127 | 0.185 | -4.9 | not near |
| | whole retina | 0.118 | 0.178 | -4.7 | not near |
| | deep | 0.098 | 0.173 | -4.8 | not near |
| from 20 to 25 cycles per mm (`spectrum_band_20_25`) | superficial | 0.092 | 0.120 | -2.3 | not near |
| | whole retina | 0.087 | 0.120 | -2.9 | not near |
| | deep | 0.078 | 0.118 | -3.9 | not near |

**The deep slab and the whole retina against the superficial slab.**

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| correlation of the slab with the superficial picture, outside the zone (`pair_correlation`) | whole retina | 0.910 | 0.909 | 0.0 | near |
| | deep | 0.042 | -0.016 | +7.9 | not near |
| grey of the slab on the cores of the wide superficial vessels, grey levels (`pair_deep_on_wide`) | whole retina | 188.7 | 202.7 | -1.0 | near |
| | deep | 21.4 | 27.5 | -1.3 | near |
| grey of the slab beside those vessels, grey levels (`pair_deep_beside_wide`) | whole retina | 59.6 | 57.3 | +0.4 | near |
| | deep | 29.9 | 31.0 | -0.3 | near |
| copy of the wide superficial vessels in the slab (`pair_copy_of_wide_vessels`) | whole retina | 0.921 | 0.944 | -2.1 | near, by the 10 % of the rule alone |
| | deep | -0.062 | -0.018 | -1.97 | at the border: near by the median of the pictures, not near by the median of the eight eye medians (-0.065, -2.12) |
| brightness of the capillary ridges of the slab over that of the superficial slab of the same scan | deep | 0.82 | 0.75 | +1.6 | near |
| | whole retina | 1.07 | 1.01 | +4.3 | near, by the 10 % of the rule alone |

The correlation of the deep with the superficial slab is weakly positive in the rendered
scans and weakly negative in the real ones, which is 7.9 standard deviations of a narrow
real spread. The last row is 4.3 standard deviations of a narrow real spread from the real
median and near by the 10 % of the rule alone, as is the copy of the wide vessels in the
whole retina at 2.1: such a row is said with both numbers.

**Not near, and in no table above.** The rows that follow are not near by the median of the
pictures and stand in none of the tables above and in no sentence beside them. They are named so
that no row of the measurement that is not near goes unsaid; several say once more, in another
unit, at another lag or by another percentile, what a table above says.

| What is read | Slab | Rendered | Real | Distance | By the rule |
|---|---|---|---|---|---|
| share of the ring between one and two inscribed radii of the zone at grey 0 (`ring_black_share`) | superficial | 0.065 | 0.231 | -4.4 | not near |
| | whole retina | 0.049 | 0.158 | -3.0 | not near |
| 5th percentile of grey, grey levels (`grey_p05`) | whole retina | 1 | 0 | none: the real scans have no spread | not near |
| the same over V (`grey_p05_rel`) | whole retina | 0.005 | 0.000 | none: the real scans have no spread | not near |
| 10th percentile of grey, grey levels (`grey_p10`) | superficial | 6 | 0 | none: the real scans have no spread | not near |
| | whole retina | 10 | 0 | +28.8 | not near |
| 25th percentile of grey over V (`grey_p25_rel`) | superficial | 0.117 | 0.036 | +5.3 | not near |
| | whole retina | 0.160 | 0.082 | +3.6 | not near |
| | deep | 0.036 | 0.010 | +3.1 | not near |
| capillary ridges that were found (`ridges`) | deep | 543.5 | 432.0 | +2.1 | not near |
| beading: autocorrelation at 1 px along a ridge (`ridge_beading_r1`) | superficial | 0.031 | 0.136 | -3.9 | not near |
| | whole retina | 0.020 | 0.107 | -3.1 | not near |
| beading along strands at equal length of line (`strand_beading_cv`) | whole retina | 0.173 | 0.197 | -2.3 | not near |
| | deep | 0.254 | 0.327 | -3.6 | not near |
| autocorrelation of the picture at 3 px along rows (`acf_x3`) | superficial | 0.217 | 0.096 | +2.6 | not near |
| | whole retina | 0.224 | 0.086 | +2.9 | not near |
| | deep | 0.111 | 0.041 | +3.4 | not near |
| at 2 px along columns (`acf_y2`) | deep | 0.261 | 0.183 | +2.3 | not near |
| at 3 px along columns (`acf_y3`) | deep | 0.126 | 0.015 | +4.9 | not near |
| share of the power from 2 to 4 cycles per mm (`spectrum_band_2_4`) | superficial | 0.045 | 0.027 | +3.6 | not near |
| | whole retina | 0.041 | 0.022 | +4.0 | not near |
| from 4 to 6 cycles per mm (`spectrum_band_4_6`) | superficial | 0.059 | 0.039 | +2.4 | not near |
| | whole retina | 0.054 | 0.033 | +2.5 | not near |
| from 40 to 60 cycles per mm (`spectrum_band_40_60`) | superficial | 0.034 | 0.025 | +2.4 | not near |
| centroid of the radial power spectrum, cycles per mm (`spectrum_centroid_cyc_per_mm`) | whole retina | 12.5 | 15.4 | -2.2 | not near |
| | deep | 12.1 | 15.2 | -3.2 | not near |

A low percentile of grey is 0 in a picture as long as that share of its pixels is black, so the
rows of the 5th and of the 10th percentile say the share of black pixels once more: the real
median is 0 in each, where the real scans have no spread a row has no distance, and the distance
of the 10th percentile of the whole retina is counted in a real spread of 0.35 grey levels. The
25th percentile over V is that of the table of the ground in another unit.

**Wide vessels: no word of the rule.** The width, the edge, the plateau and the grain of wide
vessels carry none. In a field of 3 mm only seven of the eight eyes have a piece of a wide
vessel to measure, and six a piece that is long enough for the grain: fewer than the eight
eyes that the rule asks for.

**What may not be said of this measurement.**

- How many rows are near, or what share of them. No sum and no count is made. The table of
  the measurement also holds rows that are no statistic of a picture (the size of a pixel,
  the place of the zone, the V of a scan again in every slab) and rows that say one thing
  several times.
- Anything about realism as a whole, or that the preset matches real pictures, is validated
  or is fitted.
- That the rendered deep slab stands far from the real one in nearly every row: its
  brightness of ridges, the noise of its zone, the mean and the standard deviation of its
  grey, its density, the length of its skeleton and its beading along ridges are near. Of
  the rows that are given here, not near are those that say its dark middle, with the rows
  at equal length of line, the widths of its ridges, its share of black pixels and the 25th
  percentile of its grey, the share of its variance in whole rows, its line events along rows,
  its correlation with the superficial slab, bands of its spectrum and its centroid, the beading
  along its strands, the number of its ridges and the autocorrelation of the picture at 2 and 3
  px.
- That the capillary bed of the model is too full, or that the instrument leaves the ground
  too bright. The floor, the gap beside a ridge, the share of black pixels, the closed share
  and the median grey move the same way under both, and this measurement cannot part them.
  That the density by the fixed rule is near while those rows are not is a hint and no
  more.
- Where the vessels of the model lie along depth, or anything about a volume, from this
  measurement: only en face pictures were measured. The geometry above is of the networks.
- That the rule of the deep slab of the preset is the rule of the real pictures, or that it
  is not.
- A word of the rule for the five rows at the border.
- That the rates of line events are equal. With 24 rendered pictures the standard error is
  about 0.2 events a picture, and the detector found 0.75 events a picture along rows where
  1.29 a scan were drawn.
- That the speckle of the preset is right or wrong, or that the beading without speckle is
  that of the network alone: static noise, motion and display stayed on, and the ridges that
  are found are others.
- Anything about wide vessels. Fewer than eight eyes carry them, and the plateau of wide
  vessels against their width, which was read beside the rows and not checked a second time,
  differs between rendered and real pictures by 1.6 joint standard errors, which decides
  nothing.
- Anything about the scans of the set that were not read, about scans of 6 mm, about another
  preset or another device, about eyes with disease, or about what a fit would reach.
- That a row whose real standard deviation is 0 is far by so many standard deviations, or
  that a row which is near by the 10 % of the rule is close in standard deviations.
- That the spread between the rendered eyes can be held against the spread between the real
  scans: the real spread mixes people, eyes and acquisitions, and the rendered scans are
  nominal scans.
- That the grades of the real scans are right: they were taken as the set gives them.

### 7.9 Pictures of the new beds beside published pictures

The numbers of the side trees and of the beds of a field with side trees ([model.md](model.md),
section 12.15) and those of the preset `plex_3mm_matched` (section 13.3 there) were set together
against pictures, outside the package, from 22 to 29 December 2026. This section says which
pictures these were, what was measured on them, and what readers said who did not know which
picture was which. No command and no test of the package repeats any of it. Forty-one numbers of
the vessels and two rules were changed after that, against saved scans of the device (7.12): *the
bed of 28 December* is that of the package as it was on that day, and *now* is said of the package
as it is.

**The real pictures.** Five published pictures of the superficial slab of healthy eyes, scans of 3
x 3 mm with a ZEISS PLEX Elite 9000, one eye each: Sacconi et al. 2020, Singer et al. 2020,
Terheyden et al. 2020, Zheng et al. 2026 and Kawai et al. 2021; and the pictures of the deep slab
that the first four articles show of the same scans (section 1 has the articles, each under CC BY
4.0). They were cut out of the figures of the articles and resized to 300 x 300 pixels. The
package has numbers of them and no picture. The picture of Kawai et al. was measured, and no reader
of the tests below saw it.

**The simulated pictures** are of fields of 3 mm, their centres up to 0.3 mm beside the fovea, of
eyes with side trees and the layers that belong to them: both slabs of one scan for an eye, grown
and scanned by the package under `plex_3mm_matched`. A printed figure is softer than the export of
a device, so each picture was resized to 1,024, then to 333, then to 300 pixels, which gives it the
fall of power of the printed ones towards the finest detail, and was cut up to half a pixel inside
its border, as one that is cut out of a figure is. The tables are of a nominal scan of each of nine
eyes (the seeds 355, 357, 369, 377, 382, 384, 387, 393 and 399). The tests of scans as the package
draws them are of a scan with the signal, the gain, the black, the speckle, the noise and the
motion that the package draws for the seed of the eye, and without a blink, a shadow, a defocus or
a tilt, since pictures are chosen for an article without them. The last four of these tests, two
for each slab, are of nine eyes each of which nobody had seen a picture: those of 28 December of
the eyes 400, 403, 406, 407, 416, 417, 423, 424 and 431, those of 29 December of 432, 433, 435,
438, 439, 440, 449, 457 and 458. The eyes of the tables are the first nine from 340 on, and those
of these tests the first nine from 400 and the next nine, whose dark middle of the deep slab would
have 1.07 to 1.34 mm^2, as those of the four published pictures have, by what the traits of an eye
foretell before anything is grown; none was left out after a look, and no number was set after one.
A size that differs would part the two kinds by itself. Of the eyes 0 to 199 the same traits
foretold such a size for 44, a smaller one for 138 and a larger one for 18. **So nothing here is
said of the other eyes, about four in five.**

**How the numbers were set.** By searches over the settings of vessels, lines and camera, by
counts of single features, by a comparison of the deep picture with the superficial one of the
same scan ([model.md](model.md), section 13.3), and by readers, in turns. The camera was searched
on nominal scans of nine other eyes (the seeds 197, 198, 201, 203, 205, 206, 207, 212 and 215).
**So likeness to these pictures is what the numbers were chosen for, and it proves nothing about
other pictures.**

**The numbers of the pictures**, the lowest and the highest, of the published ones and of nominal
scans of the nine eyes, by the package of 28 December and by the package as it is. *The superficial
slab*, away from the dark middle:

| What is read | Published, five | Simulated, nine, 28 December | The same nine, now |
|---|---|---|---|
| how far a fine vessel can be followed, median, um | 312 to 624 | 496 to 616 | 528 to 632 |
| brightness 80 um further along a fine vessel, as a share of that of the place itself, both counted from the mean of the net | 0.15 to 0.28 | 0.25 to 0.31 | 0.18 to 0.26 |
| fine vessels 30 to 34 um beside a fine vessel that run with it, for one that chance gives | 0.47 to 0.76 | 0.48 to 0.81 | 0.64 to 1.20 |
| the same 46 to 50 um beside it | 1.37 to 1.53 | 1.28 to 1.47 | 1.37 to 1.61 |
| dark places into which a circle of 27 um radius fits, per mm^2 | 10.9 to 25.2 | 9.6 to 15.5 | 6.0 to 13.2 |
| closed meshes of the bright part of the net, per mm^2 | 21 to 43 | 32 to 40 | 38 to 59 |
| how far a place lies from the nearest branch that is 1.75 times as bright as the mean, mean over the field, um (four pictures; written anew) | 119 to 135 | 107 to 155 | 141 to 193 |
| fine vessels 70 to 260 um from such a branch, 0.5 mm and more outside the dark middle: whether they run across from it (1) or along it (-1) (four pictures; written anew) | 0.03 to 0.06 | 0.02 to 0.05 | 0.01 to 0.06 |
| the same: whether they run round the fovea (1) or towards it (-1) (written anew) | 0.05 to 0.07 | 0.03 to 0.06 | 0.03 to 0.07 |
| fine vessels 1.4 times as bright as the mean and more: share of their length that hangs on a larger vessel (four pictures) | 0.27 to 0.31 | 0.26 to 0.34 | 0.22 to 0.30 |
| outline of the dark middle: how far it strays from an ellipse, um (four pictures) | 17 to 24 | 14 to 30 | 12 to 36 |
| larger vessels: share of their length that runs within 30 degrees of the way to the fovea (by chance a third) | 0.25 to 0.46 | 0.26 to 0.47 | 0.20 to 0.48 |
| larger vessels 0.5 to 1.45 mm above and below the fovea: lean from the upright, mean of the two halves, degrees; of the published pictures to whichever side it is, of the model towards the disc (four pictures; written anew) | 24 to 40 | 9 to 53 | 4 to 61 |
| larger vessels: share of their length with another one 40 to 130 um beside it that runs with it | 0.00 to 0.06 | 0.03 to 0.15 | 0.08 to 0.14 |
| larger vessels: how far the straighter way turns at a branch, median, degrees | 18.7 to 24.4 | 18.9 to 26.3 | 18.8 to 25.7 |
| axis of the vessels of 26 to 36 um in the picture: share of it that is white (four pictures) | 0.39 to 0.60 | 0.31 to 0.42 | 0.33 to 0.43 |
| the same of the wider ones (four pictures) | 0.34 to 0.96 | 0.53 to 0.64 | 0.56 to 0.63 |
| displacement of a row against its two neighbours that four quarters of it share, across the rows, um | 0.6 to 2.2 | 0.6 to 1.1 | 0.8 to 1.2 |

The first scripts of the four rows marked *written anew* are lost. Their simulated columns are by a
script that was chosen because it gives all eight published ends of them. What hangs on a larger
vessel is read by a relative of the first script, which gives the published pictures 0.29 to 0.31.
Four of the published pictures were read again and gave what they had given. How the fifth was cut
out of its figure is not known any more, and the ends that the four do not reach are its own, as
they were read at first: 0.15, 0.47, 25.2, 0.46, 0.00, 18.7 and 2.2.

*By these counts the net of now lies farther from the printed pictures than that of 28 December.*
Its lines are nearer together: in the mean 45 closed meshes per mm^2 for 36, 9.2 dark places for
12, and at 30 to 34 um from a fine vessel as many that run with it as chance gives, 1.00 for 0.64.
A place lies 166 um from the next bright branch for 125. Along a fine vessel the brightness is lost
as it is in the published pictures, 0.23 for 0.28. In one row both versions lie beside them: 0.11
of the length of the larger vessels has another one beside it in the mean, where no published
picture has more than 0.06. The vessels of now were chosen by readers beside saved scans of the
device, where they come before those of 28 December in every order; beside these printed pictures
they come before them in 19 of 32 (7.12).

*The deep slab*, where a ridge is a bright line of the picture and the rim that of the dark middle:

| What is read | Published, four | Simulated, nine, 28 December | The same nine, now |
|---|---|---|---|
| dark middle: width, mm | 1.46 to 1.78 | 1.34 to 1.70 | 1.60 to 1.94 |
| dark middle: height, mm | 1.13 to 1.38 | 1.06 to 1.30 | 1.29 to 1.50 |
| ridges up to 80 um inside the rim, mm per mm^2 | 1.0 to 1.3 | 0.4 to 0.9 | 0.7 to 1.6 |
| ridges up to 60 um outside the rim | 9.7 to 11.1 | 9.5 to 11.7 | 8.9 to 11.4 |
| ridges 150 to 300 um outside | 12.1 to 13.1 | 12.0 to 13.5 | 9.8 to 12.1 |
| ridges 500 to 900 um outside | 13.0 to 13.7 | 13.0 to 13.9 | 12.2 to 13.2 |
| brightness of the ridges up to 60 um outside the rim, over the mean of the field | 1.22 to 1.46 | 1.32 to 1.57 | 1.26 to 1.46 |
| the same 500 to 900 um outside | 1.60 to 1.79 | 1.61 to 1.70 | 1.63 to 1.86 |
| turn of a ridge over 60 um, median, 0.4 mm and more from the rim, degrees | 11.9 to 13.6 | 12.4 to 14.6 | 12.7 to 14.9 |
| ridges 500 to 900 um outside: whether they run with the rim (1) or across it (-1) | 0.19 to 0.31 | 0.04 to 0.21 | 0.09 to 0.26 |
| share of the places on a ridge from which it goes on for 200 um without a break | 0.33 to 0.41 | 0.36 to 0.48 | 0.39 to 0.43 |
| places where ridges gather, per mm^2 | 0.8 to 1.5 | 1.1 to 2.1 | 1.2 to 2.5 |
| the strongest of these places: how well the ridges about it run to one point (1 all of them, 0 by chance) | 0.35 to 0.40 | 0.34 to 0.44 | 0.35 to 0.46 |
| the eighth of them by that strength | 0.28 to 0.31 | 0.25 to 0.31 | 0.27 to 0.35 |
| ridges 50 to 80 um from such a place: how far they run towards it (1 all of them, 0 by chance) | 0.24 to 0.32 | 0.19 to 0.39 | 0.30 to 0.41 |
| the same 80 to 120 um from it | 0.30 to 0.37 | 0.31 to 0.38 | 0.26 to 0.37 |
| ridges that a circle of 50 um about such a place crosses | 3.2 to 4.2 | 3.7 to 4.3 | 2.8 to 4.2 |
| the same, a circle of 110 um | 7.3 to 9.0 | 7.2 to 8.8 | 6.0 to 8.5 |
| the same, a circle of 200 um | 10.0 to 13.0 | 11.0 to 13.8 | 9.3 to 11.3 |
| spread of the grey of the tissue 0.15 mm and more from the rim under a Gaussian of 0.3 mm, over its mean | 0.045 to 0.106 | 0.025 to 0.039 | 0.067 to 0.114 |
| likeness of the finest structure to that of the superficial picture, inside the dark middle, a correlation | -0.02 to 0.09 | -0.04 to 0.09 | -0.01 to 0.06 |
| grains of the dark middle above the 80th percentile of its greys: length over width | 1.74 to 1.86 | 1.72 to 1.83 | 1.76 to 1.90 |
| the same grains, per mm^2 | 360 to 393 | 360 to 400 | 323 to 360 |

Most of these rows were looked at while the settings were chosen up to 28 December, so the tables
are no test of them, and no sum of their rows is made. For the vessels of now they were not looked
at. In the mean of the nine eyes the grey is as uneven over the field as in the published pictures
or more, 0.087 of its mean for 0.065, where that of 28 December was half as uneven, 0.031. As many
ridges reach inside the rim, 1.07 mm per mm^2 for 1.13, where there were 0.73. The dark middle is
larger, 1.79 x 1.41 mm for 1.59 x 1.23, though the eyes are those that had been picked for the size
of the published ones: the lines beside it are thinner now and lie farther out. Fewer ridges run
150 to 300 um outside the rim, 11.2 for 12.4 mm per mm^2. And there are more places where ridges
gather, 1.8 per mm^2 for 1.2, with ridges that run more towards them near by, 0.35 for 0.27. (The
fifth superficial picture is read here resized to 300 x 300 pixels; as it is printed its rows lie
3.1 um aside, 7.1.)

**How a blind test is read.** The readers were AI vision models, not graders and not
ophthalmologists: a new session for every reading, and all of one test sessions of one and the same
model. So their agreement is not that of independent readers. Every picture was turned and mirrored
at random, enlarged three times, had a black square over one corner and kept the greys that it has.
A reader saw the four published pictures of a slab and as many of the model, or in tests of two or
three versions of it four or three of each; was told that each is either a published scan of a
healthy eye or a simulation, and not how many were of which kind; and said of each what it is and
how sure they were. Two things are read from that. *How often the pictures of either kind were
called real* says whether readers know which kind is the real one. *How far the two kinds are told
apart* says whether they see that there are two: for every reader the share of the pairs of a
published and a simulated picture in which the simulated one is held the more real, the distance of
that share from one half, times two, and the mean of it over the readers. It is 0 where readers see
no difference and 1 where all part the two kinds every time, under the right names or under the
wrong ones; eight readers who guess give about 0.35, and 0.5 or more in one test of twenty.

**Several pictures of the model beside the four published ones**, from 27 to 29 December, eight
new readers for every row. The first four rows are of the superficial bed as it was before its net
was filled (below), the fifth of the deep bed and its camera as they were before 27 December, and
all rows of the deep slab but the last two of the bed as it was before its lines were ways on which
it drains (below):

| Slab | Pictures of the model | Eyes | Called real | Published ones called real | Told apart |
|---|---|---|---|---|---|
| superficial | nominal scans | the nine of the search | 16 of 32 | 20 of 32 | 0.68 |
| superficial | nominal scans | nine others | 15 of 32 | 17 of 32 | 0.98 |
| superficial | each in the look of one of the published pairs | nine others again | 20 of 32 | 14 of 32 | 0.66 |
| superficial | scans as the package draws them | nine more (302 to 339) | 21 of 32 | 16 of 32 | 0.70 |
| deep | nominal scans, the bed of before 27 December | the nine of the search | 4 of 32 | 28 of 32 | 1.00 |
| deep | nominal scans | the nine of the search | 15 of 32 | 21 of 32 | 0.66 |
| deep | nominal scans | nine others | 1 of 32 | 30 of 32 | 1.00 |
| deep | nominal scans | the same nine others | 7 of 24 | 29 of 32 | 0.94 |
| deep | each in the look of one of the published pairs | nine others again | 19 of 32 | 26 of 32 | 0.63 |
| deep | scans as the package draws them | the same nine (302 to 339) | 20 of 32 | 16 of 32 | 0.77 |
| superficial | scans as the package draws them, the net filled | the nine of the tables | 19 of 32 | 20 of 32 | 0.59 |
| deep | scans as the package draws them | the nine of the tables | 5 of 32 | 31 of 32 | 0.84 |
| superficial | scans as the package draws them, the deeper beds of 28 December | nine more (400 to 431) | 22 of 32 | 18 of 32 | 0.75 |
| deep | scans as the package draws them, the bed of 28 December | the same nine (400 to 431) | 1 of 32 | 29 of 32 | 0.97 |
| superficial | scans as the package draws them, the vessels and the camera of 29 December | nine more (432 to 458) | 20 of 32 | 17 of 32 | 0.52 |
| deep | scans as the package draws them, the vessels and the camera of 29 December | the same nine (432 to 458) | 9 of 32 | 24 of 32 | 1.00 |

In three rows pictures of other versions lay beside these: in the third of one that was called real
18 times of 32, in the eighth of the deep bed of before 27 December (none of 24) and of one with
steadier directions (4 of 24), in the ninth of one that was called real 3 times of 32. The eight
rows of scans as the package draws them were to be written down whatever they gave, and no other
was made of any of these versions. The camera of the last two rows is the one that the preset has
now. Their vessels are not: forty-one numbers and two rules of them were changed after these tests,
beside saved scans of the device (7.12), and readers have seen whole pictures of the package as it
is beside saved scans only.

*One look gave the model away.* A nominal scan has the same settings for every eye. Seven of the
eight readers of the second row wrote that four of their eight pictures share one contrast and one
grain while the four others differ among themselves, and several that this decided their calls. A
count bears that out. The mean grey of the tissue has a standard deviation of 15.4 levels over the
four published superficial pictures (9.0 without the brightest) and of 2.3 over nine nominal scans,
and of 19.0 (5.7) and 1.0 in the deep slab, while what is of the vessels, the area of the dark
middle, the branches, the unevenness from region to region, differs from eye to eye as much as
between the published pictures. So the settings of a scan, its gain, black, speckle and noise, were
looked for with which the model comes nearest to one of the four published pairs, for every pair by
itself. In the third and the ninth row each of the four pictures of a reader had the settings of
another pair. The spread of the four gains and of the four speckles is what the preset draws the
scans with. After these tests two things were added: no gain is lower than the least of the four,
and the motion of drawn scans is about as uneven as that of the five published superficial
pictures, of which one drawn scan in 160 moves more than any ([model.md](model.md), section 13.6).
The scans of the six last rows were drawn with both, those of the eyes 302 to 339 with neither. The
least gain brings drawn scans closer together: the mean grey of forty of one eye (2003, the seeds 0
to 39) strays by 14.4 levels in the superficial slab and by 8.8 in the deep one, and by 19.7 and
12.1 with the same draws where nothing holds the gain from below. The scans that readers see have
no blink, no shadow, no defocus and no tilt besides, and are more alike still in two of three sets:
the mean greys of the nine of the tables stray by 9.3 and 4.7, those of the eyes 400 to 431 by 9.4
and 6.2, and those of 432 to 458 by 16.0 and 11.1.

**With scans as the package draws them readers do not know which kind of superficial picture is the
real one.** Over four sets of nine eyes they called 21, 19, 22 and 20 of 32 pictures of the model
real, and 16, 20, 18 and 17 of 32 published ones; 27, 33, 28 and 29 of their 64 calls were right,
where guessing gives half. *They still see that there are two kinds.* They told them apart by 0.70,
0.59, 0.75 and 0.52, which readers who guess reach three times in ten thousand tests, seven times
in a thousand, once in a hundred thousand and three times in a hundred. In the test of 28 December
two of the eight put every published picture before every one of the model, and three every one of
the model before every published one; in the last test one did the second, and none the first.

**Of the deep slab they do know it.** With the bed of 28 December they called 1 of 32 pictures of
the model real and 29 of 32 published ones, and six of the eight put every published picture before
every one of the model. With the vessels and the camera of 29 December it was 9 of 32 and 24 of 32,
but that is no such gain as it looks: eight of the nine calls are of two readers who saw the same
two kinds and had them the wrong way round, with none of their eight calls right. The six others
put every published picture before every one of the model, so that all eight parted the two kinds
without a miss, and of the 24 pictures of the model that these six saw one was called real. With
the bed of before 28 December it hung on the test. On the nine eyes 302 to 339 readers called 20 of
32 real, for 16 of 32 published ones; on the nine eyes after these, with the same bed and the same
camera, 5 of 32 and 31 of 32. The later scans happen to be more alike in their brightness, and the
two tests cannot part that from the eyes and from the readers. Over the six tests of that bed 67 of
184 of its pictures were called real and 153 of 192 published ones, and the two kinds were told
apart by 0.63 to 1.00. *So the ways on which the bed drains, which readers held nearer to the
published pictures than the bed of before in 46 of 48 orders, and the steps after them, each of
which was put before the last one (below), have not made a deep picture that is taken for one of
the published ones.* Which of two versions is the nearer one and whether either passes are two
questions, and the answers to the first do not add up to one to the second. The filled net above is
not the cause: the deep pictures of eight eyes (2001 to 2008) with the net of before and with the
filled one had the same numbers, read with the deep bed of before.

*In squares they hardly told the deep pictures apart*, those of the bed of before. Eight new
readers saw the pictures of the nine eyes of the tables cut into squares, turned and mirrored at
random: of either kind eight squares of 1 mm from the outer field, eight of 1 mm with a part of the
rim of the dark middle, and four of 0.7 mm from inside it. Of those of the model they called 39 of
64, 37 of 64 and 23 of 32 real, and of the published ones 53 of 64, 49 of 64 and 18 of 32. They
told the two kinds apart by 0.30, 0.38 and 0.30, where readers who guess give 0.24, 0.24 and 0.35
in the mean, and 0.35, 0.35 and 0.50 or more in one test of twenty. So what gave a deep picture of
the model away was less its single vessels than how things are spread over the whole field. A count
goes with that: under a Gaussian of 0.3 mm the grey of the tissue 0.15 mm and more from the rim
strays from place to place by 0.045 to 0.106 of its mean in the four published deep pictures, by
0.032 to 0.042 in nine of the bed of before, by 0.025 to 0.039 in the same nine with the bed of 28
December, and by 0.067 to 0.114 with the bed and the camera of now.

**How the net of the superficial bed was filled.** Readers of the pictures of before had named
black holes in the net first, places of 0.1 to 0.2 mm without a vessel, away from the dark middle. A
count bore that out: farther than 0.5 mm from the rim there were 2.8 places per mm^2 from which the
next vessel is 35 um and more away (1.6 to 4.3 in seven eyes), and 0.3, 0.7, 0.7 and 1.7 in the
four published pictures. They lay where the lines lie far apart, beside crowds of branches. So
such gaps are crossed now by fine capillaries, and the ends of the drawn vessels run on farther
([model.md](model.md), section 12.15). How far to go with it was asked of readers on 27 December, on
eyes of which no test above has a picture (2001 to 2008): a reader saw the four published pictures
as references and versions of the same eyes in the same scans, and put the versions of each eye in
the order of their likeness to the references. *Orders of five or six versions that are nearly alike
were no guide.* The version that differs from the rest took the first or the last places: a net
that is filled densely was first in 18 of 18 orders among five that were filled in part, and behind
one of these in 15 of 18 among other dense ones. So two versions were compared at a time, by eight
new readers on five eyes:

| The one version | The other | First in 40 orders |
|---|---|---|
| gaps crossed in part | crossed densely | 32 to 8 |
| the bed of before | the first candidate, with more vessels that reach the rim and thinner lines there | 23 to 17 |
| the bed of before | a candidate with the rim of before | 14 to 26 |
| the bed of before | the bed of 28 December | 5 to 35 |
| the bed of 28 December | with more vessels that reach the rim | 20 to 20 |

The first candidate had the better net and the worse rim. Readers gave marks from 1 to 7 as well:
in the mean it had 4.88 for the outer field, where the bed of before had 4.35, and 3.62 for the
rim, for 4.30. The bed of 28 December has 4.97 for the outer field where that of before has 3.88,
4.30 for how vessels gather (3.67), 4.33 for the ground between them (3.27), 3.98 for the rim
(3.95) and 4.55 for the lines (3.88). It has 0.7 of the places named above per mm^2 (0.2 to 2.2 in
six eyes). Thinner ends of the branches were not taken: all six readers of one order put them
behind, the more so the thinner they were.

**How the deep bed got its ways.** All rows of the deep slab above but the last two are of a bed
whose lines were the middles of the ridges of a noise, steered towards the feet of its venules.
Readers wrote of it that its vessels gather in small stars of short straight arms and make a web
elsewhere. So since 28 December its lines are laid as ways on which the bed drains to these feet,
and fine vessels join one after another as they come near ([model.md](model.md), section 12.15).
Whether that is nearer to the published pictures was asked of readers alone, since by counts one
could not tell. Eight new readers for every row of this table saw the four published deep pictures
as references and beside them two versions of the same eye, the same nominal scan of either, turned
and mirrored at random, for six eyes (197, 201, 203, 205, 207 and 215), and said which of the two
is nearer to the references:

| The one version | The other | First in 48 orders |
|---|---|---|
| the bed of before | the same with lumens that differ over longer distances, and with no collecting venule beside the rim | 31 to 17 |
| the bed of before | the first bed of ways | 2 to 46 |
| the first bed of ways | the second: fewer and shorter arms at a foot, crowns less alike, lines that begin earlier | 19 to 29 |
| the second | with smaller crowns, and lumens that follow less from what drains | 32 to 16 |
| the second | the same with crowns and lumens that are still less alike | 33 to 15 |
| the second | with ways within 0.25 mm of a crown alone, and lines that stray more beyond | 31 to 17 |
| the second | with lumens that differ more, from what drains and from line to line | 32 to 16 |
| the second | with lines at uneven distances | 43 to 5 |
| the second | with the three last changes together, the distances less uneven | 36 to 12 |
| the second | the bed of 28 December: the same with ways that end at a branch | 7 to 41 |

The other version of the first row met more of the counts above than the bed of before, and was
not taken. In the second row readers gave the ways 4.96 of 7 for the outer field, 5.29 for how
vessels gather, 4.94 for the ground between them, 4.73 for the rim and 5.10 for the lines, and the
bed of before 3.42, 3.38, 4.19, 4.48 and 3.35.

*The last row is of a fault.* The ways of all versions before it ended two cells of 5 um before a
branch, and there a line that is cut at a vessel could stop beside the branch, not on it. In six
eyes 377 to 546 lines stood on the crowns of a field, and 147 to 235 ended within 20 um of one and
left the plane. With ways that end one cell before a branch it is 459 to 679 and 79 to 132, and the
length of the lines is nearly the same. Readers marked how vessels gather 5.12, for 4.25 of the
version before, and the four other things within 0.1 of it. Of the 336 orders of the last seven
rows readers called 8 clear, 175 fairly clear and 153 nearly a guess. The search ended there.
*These rows say which version is the nearer one, not whether a picture is taken for real*, and
they are of eyes on which the camera had been searched.

**From that bed to the bed and the camera of 29 December.** On 28 and 29 December twenty more
comparisons were made with the same six eyes in the same way, but with three to six versions at a
time: eight new readers for each saw the four published pictures as references and put the versions
of every eye in the order of their likeness to them. What was first became the base of the next. A
row says in how many of the 48 orders of a comparison the one version stands before the other (47
in the second row; one order was lost). *What was taken*, of the deep slab:

| The one version | The other | First in 48 orders |
|---|---|---|
| gaps between the lines that stay open near the inner edge, lines that begin there where 2.5 times as much drains, and a way round the fovea for 0.75 of the cost of one towards it | the bed of 28 December | 41 to 7 |
| vessels along the inner edge: no foot of a venule nearer to it than 0.15 mm, no branch of a crown nearer than 0.06 mm, and a way round the fovea for 0.45 of the cost of one towards it | for 0.75 of it, and feet and crowns up to the edge | 31 to 16 |
| a brightness of its own for every small vessel between two junctions | one for all of a lumen | 39 to 9 |
| least lumen of a line 4.5 um | 3 um | 43 to 5 |
| no copy of the vessels above in the deep picture | with it | 32 to 16 |
| a speckle that is alike along a row as the light of a beam overlaps | as a chain hands it on | 28 to 20 |
| least lumen of a line 6 um | 4.5 um | 38 to 10 |
| `gaps.looks` 0.4 | 0.578 | 38 to 10 |
| the grain of the dark middle as fine as that of the published pictures | that of the search on the camera | 32 to 16 |
| the display of the deep slab brighter by a fifth | as it was | 38 to 10 |
| the small vessels of one patch of the tissue brighter than those of the next | no patches | 47 to 1 |
| the signal of the deep slab raised | its display brighter by as much | 48 to 0 |
| a wider spread of the brightness from vessel to vessel, 0.2 with the power 1.8 | 0.3 with the power 1 | 47 to 1 |
| a brightness for every vessel between two junctions | for every line that runs on through them | 45 to 3 |
| a brightness that fades along a line within some 0.1 mm | one between two junctions | 47 to 1 |
| a grey ground in patches, 0.035 V | none | 44 to 4 |
| a still wider spread, 0.1 with the power 2.3, now that it fades along a line | 0.2 with the power 1.8 | 44 to 4 |
| a brightness that fades within 130 um | within 250 um | 37 to 11 |
| lines that stray by 14 degrees | by 26 degrees | 38 to 10 |
| shares for the part of the intermediate bed in the deep slab as well | for the deep bed alone | 48 to 0 |

A brightness of its own, a grey ground, a speckle and a grain are numbers of the preset
([model.md](model.md), section 13.3), the others are of the bed (section 12.15 there). Of these the
least lumen is another since, 5.5 um (7.12). *What was tried and not taken*, of the deep slab:

| The one version | The other | First in 48 orders |
|---|---|---|
| a freer course of the ways | the bed of 28 December | 0 to 48 |
| fewer feet at less even distances | the bed of 28 December | 9 to 39 |
| ways that are smoothed for longer | the bed of 28 December | 18 to 30 |
| more of the intermediate bed in the deep picture | as much as the surfaces give | 2 to 46 |
| lumens that change along a line | a brightness that does not | 1 to 47 |
| a few strong feet among weak ones, by the plan | feet as they are | 9 to 39 |
| feet 0.3 mm and more from the inner edge | 0.15 mm | 20 to 28 |
| a weave of lines away from the feet | ways alone | 25 to 23 |
| lumens less uneven from patch to patch | as they are | 22 to 26 |
| more links between lines near the rim and in patches | as many as before | 18 to 30 |
| a map of the tissue that makes the lines wind | none | 1 to 47 |
| a soft grey at a third of the feet | at none | 27 to 21 |
| a weak soft grey at the feet | none | 12 to 36 |
| stronger patches, 0.3 for the capillaries and 0.6 for the venules | 0.55 for both | 18 to 30 |
| the small venules of 0.7 to 1 | of 0.3 to 1 | 3 to 45 |
| a grain of the dark middle that is fainter by a third | as it is | 7 to 41 |
| a grey ground of 0.02 V | of 0.035 V | 8 to 40 |
| a milder spread of the brightness | 0.2 with the power 1.8 | 0 to 48 |
| a grey ground of 0.055 V | of 0.035 V | 0 to 48 |
| a grey in patches of 0.2 mm, 0.03 V | of 0.35 mm, 0.035 V | 22 to 26 |
| a still wider spread, 0.05 with the power 2.8 | 0.1 with the power 2.3 | 3 to 45 |
| lines that stray by 22 degrees in longer waves | by 14 degrees | 13 to 35 |
| lines that stray by 10 degrees in longer waves and are steered more | by 14 degrees | 11 to 37 |
| lines that stray by 22 degrees more away from the feet | by 14 degrees everywhere | 19 to 29 |
| a mild map of the tissue that makes the lines wind | none | 9 to 39 |
| a picture smoothed over 0.48 of a pixel | over 0.571 of a pixel | 23 to 25 |

A speckle of the deep slab 1.3 or 1.5 times as strong came behind that of now in all 48 orders, one
that was weaker by a fifth in 35 and one weaker by two fifths in 37. Of the 959 orders readers
called 43 clear, 615 fairly clear and 301 nearly a guess.

*Of the superficial slab* readers saw the versions beside the published pictures of that slab:

| The one version | The other | First in 48 orders |
|---|---|---|
| the vessels of the table above and the camera of now, without shares above the deep slab | the package of 28 December | 42 to 6 |
| the same | the same vessels under the camera of 28 December | 43 to 5 |
| the same | with shares for all of the two deeper beds | 42 to 6 |
| the same | with weaker shares above the deep slab, 0.5 with the power 1 | 36 to 12 |
| lines of the superficial bed that wind more | as they are | 26 to 22 |

So those vessels and the new camera are nearer to the published pictures there too, and the
brightness of its own for every small vessel is a gain in the one slab and a loss in the other. It
is taken from the top of the deep slab down for that reason alone ([model.md](model.md), section
13.4).

*What readers ask for in words is no guide*, here as above. Lines that wind, more links near the
rim, less even feet, a fainter grain of the dark middle and a haze at the feet were made because
readers of earlier comparisons had asked for them, and none was put before what it was to replace
in more than 27 of 48 orders. Seven of the eight readers of one comparison asked for the fainter
grain, and in the next it came behind in 41 of 48.

*A fault of the drawing.* In the comparison of the signal, the wider spread and the weak soft grey,
and for the lines that run on through junctions, the grey at the feet of one version stood in all
versions of three of the six eyes. It changed the mean of a picture by 0.3 grey levels at the most.
On the three other eyes alone the four rows are 24 to 0, 23 to 1, 9 to 15 and 23 to 1.

*What was mended after the tests of 302 to 339.* A review of the code found that nothing held the
lumens of the two deeper beds, so that some vessels were less than 1 um or more than 30 um wide;
that the trunk of a weak crown was wider than that of a strong one; and that two pieces between
the same two nodes, of which a network keeps one, counted both for what drains through a vessel
and for where a strand ends ([model.md](model.md), section 12.15). These nine eyes were then built
and scanned again with the same settings. Their superficial pictures go with those that the
readers saw by a correlation of 0.999 and their deep ones by 0.992, and differ from them by 0.5
and 1.7 grey levels in the mean; two scans of one eye with the same settings have about 0.6 and
0.5, for their speckle, their noise and the drift are others. So the two rows are taken for those
of the mended beds, but no reader has seen a picture of these nine eyes with them.

*One test of eight readers has a wide error.* The same deep bed under the same camera was told
apart by 0.66 on nine eyes and by 1.00 on nine others. So a row says little by
itself, and rows of different tests are compared with care.

**One picture among four.** On 26 and 27 December a new reader each saw the four published
pictures of a slab and a single simulated one, a nominal scan of one of the nine eyes of the
search. With the superficial slab as it was before its net was filled 4 of 16 readers held the
simulated picture the least real of the five, where chance gives 3.2, and 6 the most real; they
called it real 10 times of 16, and published ones 46 times of 64. With the deep slab as it was
before 27 December it was 4 of 16 as well, and it was called real 5 times of 16, for 32 of 64.
Nobody was asked this of either slab as it is now. A single picture shows less than several side
by side: every reader of several pictures parted that deep slab from the published ones (the fifth
row).

**A web or small trees.** Nine readers marked how the finest vessels of three superficial pictures
of each kind look to them, from 1, a spider's web, to 7, tiny arteries and veins. Beds without
side trees had 1.1 in the mean, the side trees of 26 December 4.0, trees with more small branches
and lines that keep to the ways between the vessels 4.8, and published pictures 5.1. The last two
differ by 0.3 with a standard error of 0.24, which is no proof that there is no difference. The
trees and lines of now came out of those of the 4.8 by the steps that this section and 7.12 tell,
and 7.12 has what other readers mark of them, beside saved scans. Of the pictures with 4.0
readers wrote that they are evenly spaced strokes of one width, most of which hang on no larger
vessel, where in the published ones fine vessels leave the larger ones at a slant, run side by
side across the gap to the next one, fork and thin out; and a count bore out that they hung
loosely.

**One picture alone.** On 23 December 30 readers saw one superficial picture each. Real ones were
called real by 5 of 6 readers, those with side trees and lines of the last two stages of that day
by 10 of 14, those of an earlier stage and those with side trees under `plex_3mm` by 2 of 2 each,
those without side trees by 2 of 3 under `plex_3mm_matched` and by none of 3 under `plex_3mm`.

**What a count is worth.** Counts found faults that no reader had named: a net too dark beside the
large vessels, a wide vessel that bent after a thin branch, larger vessels that stood upright
above and below the fovea where real ones lean, and the one look of all pictures. But a version
that comes nearer by counts need not look nearer. Twice such a version was built and read. On 26
December one of the superficial slab, with lumens more alike, straighter wide vessels and fewer
small branches, was held the least real of five by 6 of 8 readers. On 27 December one of both
slabs was built on how often bright lines run beside each other and on where vessels gather: of
its deep pictures 3 of 32 were called real, for 19 of 32 of the version that it was to replace.
Both were taken back. **So counts name what to look at, and readers decide.**

*What put a version of the deep slab behind others*, in fifteen tests of 25 December with eight
readers each: a dark middle whose noise stands as crisp dots right up to the vessels or lies along
the rows; flat bands under the vessels above; lines so wide that every one shows at its full
brightness; lumens that change by much from place to place, which leave clots and holes; and
crowns with a wide, bright trunk or with arms of nearly one strength, although these count as the
published ones do.

**What still differs**, as the readers of the two tests of 29 December name it. *In the superficial
slab* three of the eight had six or seven of their eight calls right. They wrote of the pictures of
the model:

1. the fine net: threads side by side at one distance over 0.1 to 0.5 mm like combed hair, of one
   width and one white;
2. the outline of the dark middle: closed and even, a polygon with straight sides of 0.3 to 0.5 mm;
3. the larger vessels: joined tip to tip or in rings, four or five of them meeting at one point,
   with side branches as straight as a ruler and edges that are too clean;
4. the grain of the dark middle: as strong at the rim as in the middle, and none in the black gaps
   just outside it, as if it had been laid into a mask (two readers with few calls right say so
   too).

The five others had none to four calls right. Of the sixteen pictures that they called simulated
thirteen are published ones. What made them hold a picture of the model for real were the steps of
a moving eye, ragged edges, a dark strip beside some of the vessels and twigs of every size that
are lost in the net. So such words are no sure sign of the model.

*In the deep slab* all eight describe the same two kinds, two of them under the wrong names. Of the
pictures of the model they say:

1. seven to thirteen places where vessels gather, alike and evenly spaced, some of them in a ring
   about the dark middle: stars whose arms grow wider and brighter into a white knot. The published
   pictures have one to four clear ones at the most, and no vessel brightens there;
2. vessels that are broken into dashes with blunt ends, where the published ones run on for 0.3 to
   0.7 mm;
3. hardly a closed loop, where the published pictures have loops, hooks and bends like an S from
   the rim to the corners, one labyrinth;
4. combs of three to eight lines side by side, and strokes that point inwards at the rim;
5. too wide a spread of width and of brightness from vessel to vessel, where most vessels of a
   published picture have one width and nearly one brightness;
6. round grey clouds beside the stars, and black gaps between the vessels.

The wide spread of brightness and the grey in patches are what readers of pairs had chosen in the
hours before, one step at a time (above). The changes of 7.12 were made after these tests and
answer to the first, the second and the fourth of the deep list and to the empty places at the rim
of the superficial slab.

What readers name is not always what they go by: changes that they had asked for in words came
last or next to last when they were made. And it is not always a sign of the model: readers who
took the published deep pictures for the simulated ones wrote of them that their vessels are too
smooth and too long, their stars too perfect and their ground too clean.

**What this does not show.** Nothing about the eyes whose dark middle has another size; nothing
about scans with a blink, a shadow, a defocus or a tilt; nothing about the breaks that the events
of motion leave, most of which the drift of the preset hides ([model.md](model.md), section
13.10); nothing about fields away from the fovea, about fields of 6 mm, about the flow or about
other devices; and nothing about how useful the pictures are for training a method. No human
grader has seen them in a blind test. And it is not the comparison that 7.7 asks for: the real
pictures are printed figures, there are four or five of them, the numbers were chosen on them, and
none was kept back.

### 7.10 The rows of 7.8 on the beds with side trees

**What was measured.** On 29 December 2026 the rows of 7.8 were read again, on pictures of the
beds with side trees as they are now: the fields of 3 mm at the fovea of the eyes 2001 to 2008,
three nominal scans of each under `plex_3mm`, as in 7.8, and three under `plex_3mm_matched`, by
the same functions with the same mask and the same region. The medians of the 79 real scans are
those of 7.8; no scan of the set was read again. The seeds 9000 to 9007 of 7.8 were left alone, as
they are kept for the fit (3.9). That was done by a script outside the package, and no test holds
it.

**Nothing was set by this table, but the vessels were chosen on scans of this set.** Forty-one
numbers of the vessels were set by readers who saw them beside scans of it, after measures of 73 of
the 79 had said where to look (7.12). The numbers of `plex_3mm_matched` were set by printed
pictures of five articles and by readers (7.9), and those of `plex_3mm` by neither. So the table
says what two cameras that were set elsewhere make of such vessels, and no likeness in it is a
finding. The camera that was fitted to the scans is that of `plex_3mm_export` (7.11, 7.12).

The table has every row of the tables of the groups of 7.8 for the superficial and the deep slab,
but for the line events, which the drift of `plex_3mm_matched` hides ([model.md](model.md), section
13.10). It gives medians and no word of the rule, and no count of rows is made.

| What is read | Slab | Older beds, `plex_3mm` (7.8) | New beds, `plex_3mm` | New beds, `plex_3mm_matched` | 79 real scans |
|---|---|---|---|---|---|
| brightness of capillary ridges over the plateau V (`ridge_brightness_rel`) | superficial | 0.47 | 0.52 | 0.67 | 0.51 |
| | deep | 0.40 | 0.45 | 0.56 | 0.38 |
| width of capillary ridges at half height, um (`ridge_fwhm_um`) | superficial | 22.2 | 20.7 | 18.2 | 22.5 |
| | deep | 17.8 | 18.4 | 17.2 | 21.3 |
| the plateau V of wide vessels, grey levels (`V`) | superficial | 189.5 | 187.5 | 255.0 | 206.0 |
| mean grey of the background of the zone, grey levels (`zone_mean`) | superficial | 21.4 | 22.0 | 11.3 | 22.2 |
| | deep | 12.4 | 12.9 | 7.1 | 13.0 |
| standard deviation of that background over V (`zone_sd_rel`) | superficial | 0.066 | 0.067 | 0.062 | 0.048 |
| | deep | 0.047 | 0.047 | 0.055 | 0.043 |
| share of that background at grey 0 (`zone_black_share`) | superficial | 0.057 | 0.055 | 0.575 | 0.008 |
| | deep | 0.118 | 0.114 | 0.704 | 0.090 |
| standard deviation of that background, grey levels (`zone_sd`) | superficial | 12.55 | 12.74 | 15.94 | 9.92 |
| | deep | 8.83 | 8.80 | 14.00 | 8.75 |
| the floor between the lines at equal length of line, over W (`floor_level`) | superficial | 0.165 | 0.138 | 0.069 | 0.073 |
| | deep | 0.075 | 0.076 | 0.017 | 0.052 |
| the gap beside a ridge over V (`ridge_gap_rel`) | superficial | 0.132 | 0.117 | 0.059 | 0.073 |
| | deep | 0.047 | 0.061 | 0.023 | 0.037 |
| contrast of ridges, (ridge - gap) / ridge (`ridge_contrast`) | superficial | 0.73 | 0.78 | 0.91 | 0.86 |
| | deep | 0.88 | 0.86 | 0.96 | 0.90 |
| share of the picture at grey 0 (`grey_black_share`) | superficial | 0.063 | 0.080 | 0.401 | 0.200 |
| | deep | 0.102 | 0.107 | 0.542 | 0.230 |
| 25th percentile of grey, grey levels (`grey_p25`) | superficial | 22.5 | 19.0 | 0.0 | 7.0 |
| | deep | 7.0 | 8.0 | 0.0 | 2.0 |
| vessel pixels by the fixed rule, share of the picture (`density`) | superficial | 0.323 | 0.376 | 0.404 | 0.286 |
| | deep | 0.089 | 0.151 | 0.150 | 0.068 |
| length of the skeleton of that mask, mm per mm2 (`skeleton_mm_per_mm2`) | superficial | 14.9 | 18.2 | 21.6 | 12.1 |
| | deep | 4.8 | 8.3 | 7.7 | 2.9 |
| length of the capillary ridges, mm per mm2 (`ridge_mm_per_mm2`) | superficial | 7.08 | 8.70 | 9.74 | 7.50 |
| | deep | 6.85 | 7.15 | 6.72 | 5.38 |
| beading along capillary ridges, coefficient of variation (`ridge_beading_cv`) | superficial | 0.151 | 0.159 | 0.188 | 0.171 |
| | deep | 0.206 | 0.192 | 0.253 | 0.216 |
| share of the variance that sits in whole rows (`rows_variance_share`) | superficial | 0.00079 | 0.00081 | 0.00619 | 0.00028 |
| | deep | 0.00099 | 0.00095 | 0.00684 | 0.00036 |
| share of the variance that sits in whole columns (`cols_variance_share`) | superficial | 0.0048 | 0.0058 | 0.0064 | 0.0065 |
| | deep | 0.0057 | 0.0055 | 0.0049 | 0.0056 |
| closed share of the dark ground (`closed_share`) | superficial | 0.163 | 0.212 | 0.049 | 0.073 |
| | deep | 0.383 | 0.331 | 0.054 | 0.046 |
| free ends per mm of line (`ends_per_mm`) | superficial | 22.3 | 20.4 | 30.1 | 19.4 |
| | deep | 8.8 | 9.3 | 23.4 | 17.0 |
| brightness of a gap along a strand over that of its two runs (`gap_depth`) | superficial | 0.67 | 0.66 | 0.61 | 0.56 |
| | deep | 0.53 | 0.50 | 0.25 | 0.40 |
| run along a strand, um (`run_weighted_um`) | superficial | 165 | 180 | 156 | 192 |
| | deep | 223 | 176 | 114 | 131 |
| share of the largest piece (`largest_piece_share`) | superficial | 0.122 | 0.135 | 0.051 | 0.098 |
| | deep | 0.491 | 0.252 | 0.046 | 0.056 |
| the dark middle: distance from its centre to the nearest vessel, um (`zone_inscribed_radius_um`) | superficial | 305 | 248 | 242 | 233 |
| | deep | 801 | 719 | 545 | 528 |
| area of the avascular zone by the fixed rule, mm2 (`zone_area_mm2`) | superficial | 0.43 | 0.28 | 0.26 | 0.27 |
| distance of the background pixels to the nearest vessel, mean, um (`gap_distance_mean_um`) | superficial | 18.5 | 16.7 | 13.7 | 19.5 |
| | deep | 108 | 94 | 25 | 41 |
| the same, 90th percentile, um (`gap_distance_p90_um`) | superficial | 31.6 | 29.1 | 21.2 | 31.6 |
| | deep | 357 | 323 | 50 | 76 |
| mean grey of the picture over V (`grey_mean_rel`) | superficial | 0.295 | 0.316 | 0.312 | 0.264 |
| | deep | 0.142 | 0.177 | 0.159 | 0.138 |
| median grey of the picture over V (`grey_p50_rel`) | superficial | 0.269 | 0.277 | 0.237 | 0.209 |
| | deep | 0.084 | 0.102 | 0.000 | 0.093 |
| 95th percentile of grey, grey levels (`grey_p95`) | superficial | 140.5 | 151.5 | 252.5 | 162.0 |
| | deep | 91.5 | 104.0 | 177.0 | 91.0 |
| standard deviation of the grey of the picture, grey levels (`grey_sd`) | superficial | 42.9 | 47.1 | 83.7 | 53.1 |
| | deep | 30.3 | 34.3 | 61.3 | 30.3 |
| share of the power from 0 to 2 cycles per mm (`spectrum_band_0_2`) | superficial | 0.218 | 0.176 | 0.129 | 0.110 |
| | deep | 0.393 | 0.505 | 0.308 | 0.189 |
| from 10 to 12.5 cycles per mm (`spectrum_band_10_12.5`) | superficial | 0.083 | 0.084 | 0.065 | 0.114 |
| | deep | 0.055 | 0.040 | 0.042 | 0.095 |
| from 12.5 to 15 cycles per mm (`spectrum_band_12.5_15`) | superficial | 0.075 | 0.086 | 0.078 | 0.116 |
| | deep | 0.052 | 0.044 | 0.050 | 0.098 |
| from 15 to 20 cycles per mm (`spectrum_band_15_20`) | superficial | 0.127 | 0.155 | 0.171 | 0.185 |
| | deep | 0.098 | 0.091 | 0.120 | 0.173 |
| from 20 to 25 cycles per mm (`spectrum_band_20_25`) | superficial | 0.092 | 0.114 | 0.153 | 0.120 |
| | deep | 0.078 | 0.077 | 0.115 | 0.118 |
| correlation of the slab with the superficial picture, outside the zone (`pair_correlation`) | deep | 0.042 | 0.002 | -0.109 | -0.016 |
| grey of the slab on the cores of the wide superficial vessels, grey levels (`pair_deep_on_wide`) | deep | 21.4 | 19.2 | 25.4 | 27.5 |
| grey of the slab beside those vessels, grey levels (`pair_deep_beside_wide`) | deep | 29.9 | 40.1 | 48.8 | 31.0 |
| copy of the wide superficial vessels in the slab (`pair_copy_of_wide_vessels`) | deep | -0.062 | -0.152 | -0.126 | -0.018 |

**The dark middle has the size of the real one.** Its radius is 242 and 545 um in the two slabs
under `plex_3mm_matched`, for 233 and 528 in the real scans, where the older beds had 305 and 801.
For the superficial slab that is the eyes and their beds: `plex_3mm` gives 248 as well. For the
deep slab it is the place at which the two slabs meet. With the cut of `plex_3mm`, the published
rule of the device, the radius is 719 um; `plex_3mm_matched` cuts 16 um higher, which four
published deep pictures asked for ([model.md](model.md), section 13.3), and `plex_3mm_export` 23 um
higher, which these scans asked for (7.12).

**The net of the capillaries is as open as the real one, under the forms of the matched preset.**
At equal length of line it closes round 5 % of the dark ground in either slab, for 7 and 5 % in the
real scans and 21 and 33 % under `plex_3mm`; its largest piece is small, as the real one is. So it
is the instrument, its speckle and its gaps of thin vessels, that opens the net, and not the beds
alone. It goes too far: strands have more free ends and shorter runs than in the real scans, in
both slabs about alike.

**Its display is harder than that of the real scans.** Wide vessels are shown at the white, two
fifths of the superficial picture and half of the deep one are black, for a fifth, and the grey
varies half as much again as in the real scans or more. The printed pictures by which the preset
was set look like that; the exports of the device that this set holds do not. In one trial, on the
vessels of before the two deeper beds got their ways (7.9), the display alone was set back, with
its white at 1 V, no gamma and a local background of 0.35 over 60 um as its only one, and nothing
else was changed (two scans of each of the eight eyes). The superficial pictures then have their
wide vessels at 202 grey levels, 19 % of black pixels, 47.8 levels as the standard deviation of
the grey, and ridges 22.2 um wide with a contrast of 0.84 above a floor of 0.074, which are close
to the real medians; but the closed share is then 0.19, the noise of the dark middle a third of
the real one, and the deep pictures are far too dark. That is a trial and no preset. It says that
the printed pictures and the exports of this set differ above all in their display, and that
whoever wants pictures like these exports has to fit a display on them, for either slab.

**What is near under neither preset.** The ridges of the deep slab are narrower than the real ones;
by the fixed rule more of either picture is vessel, and its skeleton is longer; the background of
the dark middle varies more in the superficial slab; and more of the variance sits in whole rows,
under `plex_3mm_matched` some twenty times as much, for its noise has a part that all A-scans of a
row have in common, which was set on printed pictures. And under the wide vessels of the
superficial slab the deep picture is half as bright as beside them, 19 grey levels for 40 under the
one preset and 25 for 49 under the other, where the real scans have 28 for 31.

What may not be said of the measurement of 7.8 may not be said of this one.

### 7.11 A preset fitted on scans as the device exports them

**What was done.** Section 7.10 found that printed pictures and the exports of a device differ
above all in their display. On 27 December 2026 the numbers of the camera were therefore fitted on
exports. The result is the preset `plex_3mm_export`, which is made of `plex_3mm_matched` and is for
the same vessels. Thirty numbers were fitted together: of the display, of the static noise of both
zones, of the speckle, the beam and the smoothing, of the gaps of thin vessels, and of what the
removal of projections takes from the deep slab and leaves there.

**How.** A script outside the package took six steps of least squares, each from how every row had
changed with every number, on one nominal scan of each of the eyes 2001 to 2008 with side trees.
It asked for 82 of the 90 rows that 7.8 has for the superficial and for the deep slab beside its
line events, each as its distance from the real median in robust standard deviations between the
real scans. Not asked for were the size of the dark middle (its inscribed radius in both slabs,
and its area), of the superficial slab the 10th percentile of its grey and its power from 40 to 60
cycles per mm, and of the deep slab the number of its ridges, their brightness over that of the
superficial ones and the centroid of its power; nor was any row of the slab of the whole retina.
No real scan was read for the fit: the medians and the distances are those that 7.8 gives. Another
30 scans of 3 mm of that set are kept back for a check of a fitted preset, and the fit did not
read them. Start values that rest on all 109 scans of 3 mm graded Good did, and this preset
carries three of those, on its events of motion.

*The numbers and the vessels are others since.* On 28 and 29 December the camera was fitted a
second time, on 73 of these scans themselves and by measures of its own (7.12). Four numbers of the
first fit are left, those of the gaps of thin vessels. The vessels are those that readers chose
meanwhile. All that follows is of the preset and of the vessels as they are now, but for the
readings of readers and for what is said to be of before. The second fit asked for no row of the
table, though many of its measures read the same things in another way.

**The table** has every row of the tables of 7.8 but the line events, which follow it. The first
two columns are medians over nominal scans, three of an eye: of the eight eyes of the first fit,
and of twelve others (11, 12 and 6001, and the nine eyes of the tables of 7.9, 355 to 399, which
were picked for a dark middle as large as that of the published pictures). None is an eye of the
second fit. The last two columns say how far scans lie apart, as a robust standard deviation:
between scans that are drawn as the package draws them, four of each of eleven eyes (2001 to 2008,
11, 12 and 6001), and between the real ones. That last column is worked back from the rounded
numbers of 7.8. Where the distance there is small it can be wrong by a third and more, and where it
is a quarter of a standard deviation or less there is a dash. The distance then still gives a least
spread.

| What is read | Slab | Eyes 2001 to 2008 | Twelve others | 79 real scans | Spread, drawn scans | Spread, real scans |
|---|---|---|---|---|---|---|
| brightness of capillary ridges over the plateau V (`ridge_brightness_rel`) | superficial | 0.52 | 0.52 | 0.51 | 0.026 | 0.031 |
|  | whole retina | 0.53 | 0.53 | 0.52 | 0.025 | 0.033 |
|  | deep | 0.42 | 0.42 | 0.38 | 0.014 | 0.033 |
| width of capillary ridges at half height, um (`ridge_fwhm_um`) | superficial | 22.4 | 22.3 | 22.5 | 0.36 | 1.00 |
|  | whole retina | 23.1 | 23.0 | 22.7 | 0.28 | 0.75 |
|  | deep | 21.8 | 21.7 | 21.3 | 0.29 | 0.70 |
| the plateau V of wide vessels, grey levels (`V`) | superficial | 198.5 | 196.5 | 206.0 | 22.98 | 15.00 |
| mean grey of the background of the zone, grey levels (`zone_mean`) | superficial | 22.7 | 21.7 | 22.2 | 3.57 | - |
|  | whole retina | 24.7 | 24.0 | 24.5 | 3.65 | 4.20 |
|  | deep | 16.5 | 16.7 | 13.0 | 3.14 | - |
| standard deviation of that background over V (`zone_sd_rel`) | superficial | 0.050 | 0.048 | 0.048 | 0.0026 | 0.0058 |
|  | whole retina | 0.047 | 0.046 | 0.042 | 0.0035 | 0.0051 |
|  | deep | 0.050 | 0.051 | 0.043 | 0.0024 | 0.0067 |
| share of that background at grey 0 (`zone_black_share`) | superficial | 0.010 | 0.010 | 0.008 | 0.0097 | 0.0111 |
|  | whole retina | 0.003 | 0.002 | 0.000 | 0.0043 | 0.0023 |
|  | deep | 0.046 | 0.048 | 0.090 | 0.0264 | 0.0400 |
| standard deviation of that background, grey levels (`zone_sd`) | superficial | 9.87 | 9.49 | 9.92 | 0.868 | 1.644 |
|  | whole retina | 9.33 | 9.03 | 8.59 | 0.675 | 1.400 |
|  | deep | 9.74 | 9.96 | 8.75 | 1.189 | - |
| the floor between the lines at equal length of line, over W (`floor_level`) | superficial | 0.057 | 0.055 | 0.073 | 0.0118 | 0.0151 |
|  | whole retina | 0.114 | 0.105 | 0.116 | 0.0284 | 0.0214 |
|  | deep | 0.053 | 0.050 | 0.052 | 0.0077 | 0.0128 |
| the gap beside a ridge over V (`ridge_gap_rel`) | superficial | 0.059 | 0.060 | 0.073 | 0.0094 | 0.0088 |
|  | whole retina | 0.094 | 0.094 | 0.102 | 0.0147 | 0.0124 |
|  | deep | 0.045 | 0.042 | 0.037 | 0.0062 | 0.0059 |
| contrast of ridges, (ridge - gap) / ridge (`ridge_contrast`) | superficial | 0.89 | 0.89 | 0.86 | 0.016 | 0.016 |
|  | whole retina | 0.82 | 0.83 | 0.81 | 0.025 | 0.023 |
|  | deep | 0.89 | 0.89 | 0.90 | 0.013 | 0.015 |
| share of the picture at grey 0 (`grey_black_share`) | superficial | 0.253 | 0.246 | 0.200 | 0.0163 | 0.0232 |
|  | whole retina | 0.170 | 0.173 | 0.138 | 0.0233 | 0.0188 |
|  | deep | 0.245 | 0.236 | 0.230 | 0.0293 | 0.0261 |
| 25th percentile of grey, grey levels (`grey_p25`) | superficial | 1.0 | 1.5 | 7.0 | 2.22 | 3.69 |
|  | whole retina | 17.0 | 15.5 | 17.0 | 4.45 | 3.71 |
|  | deep | 1.0 | 2.0 | 2.0 | 2.97 | 1.47 |
| vessel pixels by the fixed rule, share of the picture (`density`) | superficial | 0.286 | 0.287 | 0.286 | 0.0305 | 0.0411 |
|  | whole retina | 0.327 | 0.331 | 0.323 | 0.0325 | 0.0467 |
|  | deep | 0.118 | 0.107 | 0.068 | 0.0181 | 0.0262 |
| length of the skeleton of that mask, mm per mm2 (`skeleton_mm_per_mm2`) | superficial | 11.8 | 11.8 | 12.1 | 1.36 | 2.33 |
|  | whole retina | 13.8 | 13.9 | 13.7 | 1.78 | 2.61 |
|  | deep | 5.1 | 4.6 | 2.9 | 0.80 | 1.19 |
| length of the capillary ridges, mm per mm2 (`ridge_mm_per_mm2`) | superficial | 7.74 | 7.62 | 7.50 | 0.343 | 0.600 |
|  | whole retina | 7.16 | 7.21 | 7.42 | 0.384 | 0.487 |
|  | deep | 6.03 | 5.78 | 5.38 | 0.346 | 0.746 |
| beading along capillary ridges, coefficient of variation (`ridge_beading_cv`) | superficial | 0.185 | 0.186 | 0.171 | 0.0072 | 0.0061 |
|  | whole retina | 0.176 | 0.175 | 0.159 | 0.0065 | 0.0074 |
|  | deep | 0.215 | 0.216 | 0.216 | 0.0092 | 0.0091 |
| share of the variance that sits in whole rows (`rows_variance_share`) | superficial | 0.00053 | 0.00051 | 0.00028 | 0.000109 | 0.000081 |
|  | whole retina | 0.00034 | 0.00036 | 0.00016 | 0.000078 | 0.000055 |
|  | deep | 0.00062 | 0.00054 | 0.00036 | 0.000109 | 0.000095 |
| share of the variance that sits in whole columns (`cols_variance_share`) | superficial | 0.0071 | 0.0069 | 0.0065 | 0.00140 | 0.00131 |
|  | whole retina | 0.0074 | 0.0068 | 0.0065 | 0.00157 | 0.00167 |
|  | deep | 0.0059 | 0.0057 | 0.0056 | 0.00107 | - |
| closed share of the dark ground (`closed_share`) | superficial | 0.068 | 0.073 | 0.073 | 0.0276 | 0.0300 |
|  | whole retina | 0.052 | 0.059 | 0.074 | 0.0264 | 0.0257 |
|  | deep | 0.100 | 0.170 | 0.046 | 0.0373 | 0.0279 |
| free ends per mm of line (`ends_per_mm`) | superficial | 18.4 | 18.3 | 19.4 | 0.82 | 1.32 |
|  | whole retina | 20.5 | 20.3 | 21.0 | 1.06 | 1.44 |
|  | deep | 15.1 | 15.1 | 17.0 | 1.41 | 1.71 |
| brightness of a gap along a strand over that of its two runs (`gap_depth`) | superficial | 0.55 | 0.55 | 0.56 | 0.020 | 0.024 |
|  | whole retina | 0.61 | 0.60 | 0.61 | 0.018 | 0.025 |
|  | deep | 0.42 | 0.40 | 0.40 | 0.037 | 0.037 |
| run along a strand, um (`run_weighted_um`) | superficial | 191 | 194 | 192 | 18.6 | 18.0 |
|  | whole retina | 168 | 174 | 178 | 16.9 | 18.2 |
|  | deep | 135 | 145 | 131 | 11.5 | 13.3 |
| share of the largest piece (`largest_piece_share`) | superficial | 0.079 | 0.088 | 0.098 | 0.0278 | 0.0400 |
|  | whole retina | 0.069 | 0.069 | 0.086 | 0.0313 | 0.0467 |
|  | deep | 0.103 | 0.123 | 0.056 | 0.0233 | 0.0193 |
| the dark middle: distance from its centre to the nearest vessel, um (`zone_inscribed_radius_um`) | superficial | 245 | 331 | 233 | 47.6 | 65.5 |
|  | whole retina | 245 | 330 | 234 | 47.6 | 64.5 |
|  | deep | 512 | 568 | 528 | 41.4 | 50.6 |
| area of the avascular zone by the fixed rule, mm2 (`zone_area_mm2`) | superficial | 0.28 | 0.46 | 0.27 | 0.076 | 0.089 |
|  | whole retina | 0.28 | 0.46 | 0.28 | 0.074 | 0.094 |
| distance of the background pixels to the nearest vessel, mean, um (`gap_distance_mean_um`) | superficial | 19.1 | 18.9 | 19.5 | 1.74 | 2.50 |
|  | whole retina | 16.9 | 16.9 | 17.9 | 1.24 | 2.10 |
|  | deep | 29 | 32 | 41 | 3.2 | 10.8 |
| the same, 90th percentile, um (`gap_distance_p90_um`) | superficial | 31.6 | 31.6 | 31.6 | 3.29 | - |
|  | whole retina | 30.0 | 30.0 | 30.0 | 1.27 | 2.43 |
|  | deep | 54 | 60 | 76 | 6.1 | 20.7 |
| mean grey of the picture over V (`grey_mean_rel`) | superficial | 0.261 | 0.263 | 0.264 | 0.0142 | 0.0207 |
|  | whole retina | 0.2896 | 0.2912 | 0.2846 | 0.01595 | 0.02165 |
|  | deep | 0.168 | 0.157 | 0.138 | 0.0130 | - |
| median grey of the picture over V (`grey_p50_rel`) | superficial | 0.202 | 0.199 | 0.209 | 0.0281 | 0.0250 |
|  | whole retina | 0.2597 | 0.2506 | 0.2489 | 0.02107 | 0.03057 |
|  | deep | 0.115 | 0.102 | 0.093 | 0.0157 | 0.0150 |
| 95th percentile of grey, grey levels (`grey_p95`) | superficial | 159.0 | 159.0 | 162.0 | 16.49 | 11.94 |
|  | whole retina | 154.5 | 155.5 | 157.0 | 16.49 | 11.07 |
|  | deep | 99.5 | 97.0 | 91.0 | 9.08 | - |
| standard deviation of the grey of the picture, grey levels (`grey_sd`) | superficial | 52.5 | 52.1 | 53.1 | 5.03 | 4.08 |
|  | whole retina | 49.4 | 49.4 | 50.5 | 5.02 | 3.95 |
|  | deep | 33.9 | 32.8 | 30.3 | 2.92 | - |
| share of the power from 0 to 2 cycles per mm (`spectrum_band_0_2`) | superficial | 0.083 | 0.133 | 0.110 | 0.0185 | 0.0400 |
|  | whole retina | 0.122 | 0.171 | 0.144 | 0.0192 | 0.0417 |
|  | deep | 0.259 | 0.279 | 0.189 | 0.0333 | 0.0443 |
| from 10 to 12.5 cycles per mm (`spectrum_band_10_12.5`) | superficial | 0.119 | 0.108 | 0.114 | 0.0098 | 0.0111 |
|  | whole retina | 0.112 | 0.100 | 0.108 | 0.0102 | 0.0097 |
|  | deep | 0.076 | 0.073 | 0.095 | 0.0081 | 0.0089 |
| from 12.5 to 15 cycles per mm (`spectrum_band_12.5_15`) | superficial | 0.125 | 0.115 | 0.116 | 0.0063 | 0.0093 |
|  | whole retina | 0.120 | 0.109 | 0.112 | 0.0065 | 0.0093 |
|  | deep | 0.083 | 0.081 | 0.098 | 0.0061 | 0.0098 |
| from 15 to 20 cycles per mm (`spectrum_band_15_20`) | superficial | 0.204 | 0.198 | 0.185 | 0.0057 | 0.0118 |
|  | whole retina | 0.200 | 0.191 | 0.178 | 0.0070 | 0.0128 |
|  | deep | 0.158 | 0.152 | 0.173 | 0.0100 | 0.0156 |
| from 20 to 25 cycles per mm (`spectrum_band_20_25`) | superficial | 0.131 | 0.124 | 0.120 | 0.0094 | 0.0122 |
|  | whole retina | 0.127 | 0.121 | 0.120 | 0.0073 | 0.0114 |
|  | deep | 0.108 | 0.105 | 0.118 | 0.0070 | 0.0103 |
| correlation of the slab with the superficial picture, outside the zone (`pair_correlation`) | whole retina | 0.892 | 0.904 | 0.909 | 0.0105 | - |
|  | deep | -0.087 | -0.079 | -0.016 | 0.0166 | 0.0073 |
| grey of the slab on the cores of the wide superficial vessels, grey levels (`pair_deep_on_wide`) | whole retina | 194.2 | 193.7 | 202.7 | 22.91 | 14.00 |
|  | deep | 30.1 | 30.8 | 27.5 | 4.18 | 4.69 |
| grey of the slab beside those vessels, grey levels (`pair_deep_beside_wide`) | whole retina | 54.9 | 55.7 | 57.3 | 6.61 | 5.75 |
|  | deep | 37.7 | 35.6 | 31.0 | 4.80 | 3.67 |
| copy of the wide superficial vessels in the slab (`pair_copy_of_wide_vessels`) | whole retina | 0.923 | 0.930 | 0.944 | 0.0127 | 0.0110 |
|  | deep | -0.053 | -0.032 | -0.018 | 0.0323 | 0.0223 |
| brightness of the capillary ridges of the slab over that of the superficial slab of the same scan | deep | 0.83 | 0.80 | 0.75 | 0.016 | 0.044 |
|  | whole retina | 1.02 | 1.02 | 1.01 | 0.013 | 0.014 |
| share of the ring between one and two inscribed radii of the zone at grey 0 (`ring_black_share`) | superficial | 0.273 | 0.268 | 0.231 | 0.0206 | 0.0377 |
|  | whole retina | 0.259 | 0.249 | 0.158 | 0.0179 | 0.0363 |
| 5th percentile of grey, grey levels (`grey_p05`) | whole retina | 0 | 0 | 0 | 0.0 | - |
| the same over V (`grey_p05_rel`) | whole retina | 0.000 | 0.000 | 0.000 | 0.0000 | - |
| 10th percentile of grey, grey levels (`grey_p10`) | superficial | 0 | 0 | 0 | 0.0 | - |
|  | whole retina | 0 | 0 | 0 | 0.0 | 0.3 |
| 25th percentile of grey over V (`grey_p25_rel`) | superficial | 0.005 | 0.007 | 0.036 | 0.0114 | 0.0153 |
|  | whole retina | 0.084 | 0.079 | 0.082 | 0.0246 | 0.0217 |
|  | deep | 0.005 | 0.010 | 0.010 | 0.0150 | 0.0084 |
| capillary ridges that were found (`ridges`) | deep | 469.0 | 442.5 | 432.0 | 28.54 | 53.10 |
| beading: autocorrelation at 1 px along a ridge (`ridge_beading_r1`) | superficial | 0.086 | 0.083 | 0.136 | 0.0250 | 0.0269 |
|  | whole retina | 0.060 | 0.060 | 0.107 | 0.0212 | 0.0281 |
| beading along strands at equal length of line (`strand_beading_cv`) | whole retina | 0.224 | 0.226 | 0.197 | 0.0079 | 0.0104 |
|  | deep | 0.316 | 0.321 | 0.327 | 0.0163 | 0.0203 |
| autocorrelation of the picture at 3 px along rows (`acf_x3`) | superficial | 0.078 | 0.073 | 0.096 | 0.0372 | 0.0465 |
|  | whole retina | 0.061 | 0.069 | 0.086 | 0.0339 | 0.0476 |
|  | deep | 0.053 | 0.062 | 0.041 | 0.0152 | 0.0206 |
| at 2 px along columns (`acf_y2`) | deep | 0.215 | 0.218 | 0.183 | 0.0232 | 0.0339 |
| at 3 px along columns (`acf_y3`) | deep | 0.049 | 0.054 | 0.015 | 0.0172 | 0.0227 |
| share of the power from 2 to 4 cycles per mm (`spectrum_band_2_4`) | superficial | 0.021 | 0.019 | 0.027 | 0.0025 | 0.0050 |
|  | whole retina | 0.018 | 0.017 | 0.022 | 0.0024 | 0.0048 |
| from 4 to 6 cycles per mm (`spectrum_band_4_6`) | superficial | 0.034 | 0.034 | 0.039 | 0.0037 | 0.0083 |
|  | whole retina | 0.030 | 0.029 | 0.033 | 0.0041 | 0.0084 |
| from 40 to 60 cycles per mm (`spectrum_band_40_60`) | superficial | 0.025 | 0.024 | 0.025 | 0.0035 | 0.0038 |
| centroid of the radial power spectrum, cycles per mm (`spectrum_centroid_cyc_per_mm`) | whole retina | 15.4 | 14.8 | 15.4 | 0.55 | 1.32 |
|  | deep | 14.1 | 13.8 | 15.2 | 0.86 | 0.97 |

**What is not near.** By the rule of 7.1 these rows are not near on the eyes 2001 to 2008.

- *Whole rows.* The share of the variance that sits in whole rows of a picture is twice that of the
  real scans, small as it is: 0.00053 for 0.00028 in the superficial slab, 0.00034 for 0.00016 in
  that of the whole retina and 0.00062 for 0.00036 in the deep one.
- *Black.* Of the superficial picture 0.253 is at grey 0, for 0.200, and the 25th percentile of its
  grey is 0.005 of V, for 0.036. In the slab of the whole retina 0.259 of the ring about the dark
  middle is black, for 0.158.
- *Beading.* In the slab of the whole retina the brightness varies more along a capillary ridge,
  0.176 of its mean for 0.159, and along a strand, 0.224 for 0.197.
- *The deep slab.* Its largest connected piece has 0.103 of the length of the lines, for 0.056, and
  the band from 10 cycles per mm 0.076 of its power, for 0.095. Outside the dark middle the picture
  runs against the superficial one, with a correlation of -0.087, for -0.016.

Six rows are near by little, 1.8 to 1.9 standard deviations off. Five are of the deep slab, whose
picture is fuller than the real ones: its share of vessel pixels by the fixed rule (0.118 for
0.068), the length of their skeleton (5.1 mm per mm2 for 2.9), its share of closed cells (0.100 for
0.046), its grey beside the wide superficial vessels (37.7 for 31.0) and the brightness of its
ridges over that of the superficial ones (0.83 for 0.75). The sixth is the likeness of neighbouring
points along a superficial ridge (0.086 for 0.136). Four more rows of the deep slab are off by more
than a tenth, and how far real scans lie apart in them is not known here: the mean and the standard
deviation of the grey of its dark middle (16.5 and 9.74 grey levels for 13.0 and 8.75) and those of
the whole picture (0.168 for 0.138 of V, and 33.9 for 30.3). Near by the 10 % of the rule alone is
the beading of the superficial ridges (0.185 for 0.171).

On the twelve other eyes the same rows are not near, but for the black of the superficial picture
and the whole rows of the deep one, which are near by little. Three more are not. Closed cells hold
0.170 of the dark ground of the deep slab, for 0.046; 0.279 of its power lies below 2 cycles per
mm, for 0.189; and the dark middle of the superficial slab has 0.46 mm2, for 0.27, for which nine
of the twelve were picked.

*Line events*, a picture, over the 60 nominal scans of the table: along the rows 0.60, 0.47 and
0.10 in the superficial slab, in that of the whole retina and in the deep one, for 0.61, 0.41 and
0.08 in the real scans, and along the columns 0.10, 0.08 and 0.00, for 0.06, 0.08 and 0.03. The
eyes differ in that by chance: the superficial slab has 0.33 along the rows in the 24 scans of the
eyes 2001 to 2008 and 0.78 in the 36 others. The preset has a drift of 1.7 um from one B-scan to
the next, which hides some of the breaks of its events: along the rows of the superficial pictures
of 88 other nominal scans, eight of each of eleven eyes with 99 events in all, the detector found
99 breaks, 1.12 a picture, 116 with a drift of 1.0 um and 140 without one. The 60 scans of the
table have 46 events, by chance fewer than the 57 that the rate of the preset gives in the mean.

**The deep picture is walled in.** At equal length of line 10 to 17 % of its dark ground lies in
closed cells, for 5 % in the real scans. The same networks have 5 % under `plex_3mm_matched` (7.10;
the eyes 2001 to 2008), so it is this camera that closes the cells; which of its rules does was not
parted. The superficial picture is as open as the real ones, 7 % for 7 %. With the numbers of the
first fit and the vessels of 28 December it had 14 to 15 %. The five published superficial pictures
have 1, 2, 3, 4 and 8 %, read in the same way at 300 x 300 pixels, whatever their contrast.

*How the deep lines run together.* How parallel different lines of a block of 0.15 mm are
(`alignment` of `vnv/octa_continuity.py`, 0 without order) is 0.23 in the mean in the four
published deep pictures, at 11 mm of line per mm2, and 0.12 in the 73 saved scans of 7.12, a tenth
of them below -0.11 and a tenth above 0.27. Of the eyes 2001 to 2008, one nominal scan of each, it
is 0.10 under `plex_3mm_matched` (from -0.16 to 0.27 by eye) and 0.00 under this preset (from -0.20
to 0.16). Without what the display takes away it is -0.25 and -0.20: lines that lie close then seem
to cross, and the backgrounds of the display part them.

**The bench.** One number of 7.3 is of a PLEX Elite, B5, the width of a wide vessel by Otsu's
threshold less its lumen. As this preset shows a picture it is +2.1 um, for +4.7 published and
within 1 of it asked: not met, as with the +2.2 um of `plex_3mm`. Without speckle it is +16.0 um
and with speckle and nothing taken away +13.0 um, so the curve of the display widens a vessel and
the local background narrows it again. The other numbers of the bench are of another device or of a
rule that every preset has.

**How far two scans lie apart.** With the spreads of the randomiser itself the share of black
pixels and the ground between the vessels varied two to five times as much from scan to scan as in
the real scans, most of all because of the signal strength; so it was read with the first numbers.
All the real scans were graded Good. The preset brings smaller spreads (model.md, 13.6), which were
tried beside either fit. Between the drawn scans of the table the spread is 0.78 of that between
the real ones in the median over the 81 rows of the two single slabs for which the table has both.
It was aimed at, so it is no test, and it does not hold row by row. How the deep picture goes with
the superficial one varies 2.3 times as much as in the real scans, the 25th percentile of its grey
2.0 times and the plateau V 1.5 times; how far its dark places lie from the nearest vessel varies
0.3 times as much, and the width of its ridges and of the superficial ones 0.4 times.

**What readers made of the first pictures.** On 27 December, with the numbers of the first fit and
the vessels as they were then, two tests were made as the last two of 7.9, with sixteen new
readers, AI vision models, eight for either slab. Each saw four scans of nine eyes picked in the
same way (302 to 339), drawn as the package draws them but without a blink, a shadow, a defocus or
a tilt, beside the four published pictures. In both slabs every reader told the two kinds apart
without a miss. In the superficial slab six of the eight took the scans of the model for the real
eyes: 24 of 32 scans of the model were called real and 8 of 32 published pictures. In the deep slab
none did: 0 of 32 and 32 of 32. The published pictures are printed with a harder contrast, black
between the vessels and separate dots in the dark middle, where the exports and this preset have an
even grey. So the tests say which look a reader takes for real, and not how much of the difference
is the contrast and how much the vessels. What readers made of the preset and the vessels as they
are now, beside scans as the device saves them, is in 7.12.

**What may not be said.** The first numbers were fitted on the medians of these scans and the last
on 73 of the scans themselves, and the vessels were chosen beside the same (7.12), so that a row is
near is no finding. The scans are of one device at one site. The slab of the whole retina was in
neither fit, and none of the eyes of the table was in the second. Nothing is said of scans that
were in no fit, of another field, of 6 mm or of another device. The numbers belong to the vessels
with side trees. No human grader has seen the pictures.

### 7.12 Both capillary layers beside saved scans of the device

**What for.** The numbers of the side trees, of the lines and of `plex_3mm_matched` were chosen
against nine published pictures (7.9), four of them of the deep slab. Those are prints, with a
harder contrast than the files that a device writes, and in the deep slab the steps that readers
of pairs had preferred did not bring whole pictures nearer to being taken for real. On 28 and 29
December 2026 the vessels of such fields and the camera of `plex_3mm_export` were therefore held
against saved scans, first by measures and then by readers.

**The scans** are 73 of the 79 scans of 3 mm of 7.8 (AROMA, doi:10.5281/zenodo.18258095, CC BY
4.0), the superficial and the deep slab as the device saves them, 300 x 300 pixels of 10 um. They
are of one device at one site, of eyes without a disease of the macula by the record of the set.
The six others and the 30 scans that are kept back for a check were not opened for this; start
values of the preset for the events of motion rest on all 109 (7.11).

**The readers** were AI vision models, as in 7.9: for every test and every comparison of what
follows eight new sessions of one and the same model, each by itself. So an error between them says
how far the answers of that model scatter, and not what another model or a person would answer.
They judged by eye, without a program, saw no key and did not know what had been changed. Their
sessions showed them headings of the work, which say that pictures are being made to look like real
scans, and not which picture is which. No human grader has seen the pictures.

**First by measures.** A script outside the package finds the lines of a picture as the ridges of
its grey, in real and drawn pictures alike, and reads what they do. Two faults of the bed of 28
December came out of that, and two rules of the package are what was done about them.

- *The lines of the deep slab pointed at the places where they gather from too far.* The mean of
  cos 2a, with a the angle between a line and the way to such a place, is 1 for lines that all
  point there and 0 for lines without an order. In the real scans it is 0.11 at 180 to 250 um from
  the place, and with the bed of 28 December it was 0.32. A foot now holds the lines over a length
  of its own, from 0.03 to 0.30 mm, and beyond it they have a direction that no foot sets
  ([model.md](model.md), 12.15). It was 0.14 with that.
- *The superficial slab had empty places.* Some lay beside the dark middle, where the network held
  nearly as much vessel as farther out, but too thin to be seen: the lines and the terminal ring
  are wider there since (`line_edge_lumen`, `side_tree_ring_lumen`). The others were round places
  in the open, about 0.2 mm wide, where a branch of a side tree had stood that fed nothing and was
  taken out after the lines had been laid. Gaps of that kind are crossed now.

The measures were used to see where to look. They are no score, and that drawn scans are near in
what was aimed at is no test.

**Whole pictures, three times.** Eight readers a slab were shown twelve pictures each, one after
the other, and said of each whether it is a scan of an eye or a simulation. In the first two tests
six were saved scans and three each were of two versions: the package as it was at the end of 28
December, and the one of that hour. In the third all six simulated ones were of the newest version.

| Test, of 29 December | Slab | Eyes | Called real: 28 December | Newest | Saved scans | Right |
|---|---|---|---|---|---|---|
| first | superficial | 459 to 470 | 15 of 24 | 15 of 24 | 19 of 48 | 37 of 96 |
| first | deep | 459 to 470 | 0 of 24 | 0 of 24 | 48 of 48 | 96 of 96 |
| second | superficial | 471 to 482 | 21 of 24 | 23 of 24 | 8 of 48 | 12 of 96 |
| second | deep | 471 to 482 | 0 of 24 | 22 of 24 | 48 of 48 | 74 of 96 |
| third, the newest alone | deep | 483 to 494 | - | 0 of 48 | 47 of 48 | 95 of 96 |

The second test misled. In its deep slab the older pictures stood out so much that the newest ones
passed beside them; alone among saved scans, in the third, none did. And a slab in which readers
call the simulated pictures real and the real ones simulated is not one in which they cannot tell:
in the superficial slab seven of eight parted the two kinds nearly without a fault, the wrong way
round. So a version is judged here only alone beside saved scans, and what counts is how well the
two kinds are told apart, whichever is called real.

**Chosen by readers beside saved scans.** After the third test every change of the vessels was
taken by readers alone. Eight of them saw two eyes each in up to eight versions, all with one
camera, with six of the 73 scans beside them as known examples, and put the versions of an eye in
the order of their likeness to these: sixteen orders a comparison, on the eyes 459 and 460, in D4
on 459 to 462. The changes were kept in eight steps, which set forty-one numbers of the vessels
anew. The comments of `retina/bed_params.py` name the step with every number that it changed.

| Step | What became another | First of the two |
|---|---|---|
| S1 | The drawn vessels wind more and in longer waves; their side branches leave them more squarely and end thicker; the lines between them lie a quarter nearer together and at even distances, and are wavier and wider: 0.9 capillary lumens in the open (0.76 before) and 1.35 at the edge of the dark middle (1.25) | 15 of 16, both versions with a camera whose speckle evens out over wide vessels; 7 of 16 with the camera of before |
| S2 | Only wide gaps between the lines are crossed, and the capillaries that cross them have the full width of a line | 13 of 16 |
| S3 | The innermost capillaries are less taut and more are missing; the gaps that the removal of dead branches opens are crossed; every line has a lumen of its own | 14, 14 and 11 of 16, each alone; all three before the first alone 14 of 16 |
| S4 | The smaller drawn vessels steer the lines too, and the lines lean on them more and from farther away | 12 of 16; in the next set of eight versions it came first in all 16 |
| D1 | The lines of the deep bed are thinner beside the dark middle, where they were wider; they waver more; the intermediate bed has half as many | 10 of 16 |
| D2 | None of the deep lines is left out, fewer end on another, they are wider, their lumens differ less, and the least is 5.5 um (6 before) | 14 of 16 |
| D3 | The edge of the dark middle of the deep bed is rougher, in shorter waves | 16 of 16 |
| D4 | Every open end of a deep line goes on to a line within 0.06 mm, and lines that together stand on arteries alone, or on veins alone, are tied to their neighbours | 12 of 16 |

Not taken were, of the superficial bed, lines farther apart, still nearer together or uneven in
distance, gaps crossed from a smaller size on, more or fewer side branches or thinner ends of
theirs, a slow change of the lumens along a line, and a narrower strip without capillaries beside
arteries; of the deep bed a third of the lines left out, fewer lines, half as many feet, unequal
feet, a bed without ways, a least lumen of 3 um and of 6.5 um, hardly any intermediate bed, and in
the place of D4 open ends that go on by up to 0.10 mm, which came first in 8 of its 16 orders, for
four of the eight readers, and last for the other four. Twice two changes that had each come first
were taken together and fell behind (15 and 16 of 16 orders against them), so no sum of steps was
taken without a comparison of its own. A brightness of its own that the camera gave to every
capillary came last in both slabs. Small networks that had been trained to tell saved from drawn
scans were tried as a guide before the readers were asked. Of six versions the one that they held
for the nearest had the last mean place with the readers, and the one that they were to replace
came first in 16 of 16 orders. They chose nothing.

**The version taken, on four other eyes.** The eyes 463 to 466 had shaped no vessel; they were
among the eight of the last fit of the camera (below). Eight readers saw two of them each, beside
six saved scans, in the version taken, in the one of the tests above and in that of 28 December,
the last with its own numbers of the camera. The version taken came before the one of the tests in
15 of 16 orders in the superficial slab and in 14 of 16 in the deep one, and before that of 28
December in all 16 of either.

**The camera was fitted to these scans as well.** The first fit of `plex_3mm_export` (7.11) went by
the medians of 7.8 and was made with vessels of before. The second read the pictures of the 73
scans themselves. A script outside the package took steps of damped least squares on one nominal
scan of each of eight eyes with side trees (459 to 466; its first step on 459 to 470, after trials
on six other eyes). Thirty-one numbers of the camera, and later thirty, were set together by 223
measures of the two slabs, in the first step by fewer, each as its distance from the median of the
scans in robust standard deviations between them: the greys and the black of the lines, of the gaps
and of the dark middle, the grain of either, how wide the lines are, how unlike the regions of a
picture are, and the power at every scale. After the strict tests below three more steps were
taken, with one number and eight measures more. What the numbers are and what each rests on is in
[model.md](model.md), section 13.3. The vessels were chosen in pictures of earlier steps of this
fit, and its last seven steps were taken on the vessels as they are.

Seven rules of the chain were chosen each by one look at what it is for, and held while the numbers
were fitted; the last was chosen after the vessels. No other preset has the first, the third, the
fourth and the two last of them. The looks were read again with the last numbers. Medians over the
scans, nominal ones of the eight eyes, and for the last rule four drawn ones of each eye:

| What was read | Slab | Saved scans | With the rule | Without it |
|---|---|---|---|---|
| bright dots per mm^2, above 2.1 times the median grey of the lines: a look follows a Weibull law, or a log-normal one | deep | 9.4 | 12.4 | 21.7 |
| how alike the greys between the lines are two A-scans apart: speckle of beams that overlap, or a chain | deep | 0.228 | 0.232 | 0.261 |
| the grain along the crest of a wide vessel, spread over mean: speckle evens out over wide vessels | superficial | 0.071 | 0.070 | 0.129 |
| power along the rows at one cycle in 3 mm, over that at eight to twenty: the offset of a row is read about every place of it, or once for the row | superficial | 0.32 | 0.37 | 1.03 |
| the same | deep | 0.36 | 0.37 | 1.16 |
| how unlike the squares of 0.6 mm of a picture are, the spread of their 95th percentiles over the mean: brighter and fainter patches of vessels | deep | 0.067 | 0.066 | 0.038 |
| share of the dark middle that is black: the local background reads what lies above plain noise alone, or all | deep | 0.148 | 0.091 | 0.983 |
| how the grey of the dark middle goes with that of the lines from scan to scan, rank correlation: the gain of a scan moves the white of its display, or the whole picture | deep | 0.60 | 0.35 | 0.76 |

The two single slabs meet 23 um above the place that the published rule of the device gives, 7 um
higher than in `plex_3mm_matched`. At 250 to 300 um outside the rim of the superficial dark middle
55 % of the places of a saved scan lie outside the deep one, in the median; with that cut it is 43
% in the scans of the model, and with the cut of the other preset 20 %. The deep dark middle has
0.88 mm^2 in the saved scans and 1.29 mm^2 in those of the model, whose eyes were not picked for
it.

*How far two scans lie apart* was tried in three steps. With the spreads that the preset brings
([model.md](model.md), section 13.6) the robust standard deviation between drawn scans, four of
each of the eight eyes, is 0.75 of that between the saved ones in the median of the measures of the
deep slab and 0.84 of it in that of the superficial one. From measure to measure it goes from 0.49
to 1.09 in the deep slab and from 0.53 to 1.19 in the superficial one (the tenth and the ninetieth
of a hundred).

**What the published pictures say of it.** The vessels are one for all presets, and
`plex_3mm_matched` was not changed. Whole pictures of the version taken were not shown beside the
published ones. Versions were put in order: with that preset, beside the four published pictures of
a slab (7.9), the same four eyes, by eight readers, 32 orders a comparison. In the superficial slab
the version taken came before that of 28 December in 19 of 32 orders and before the one of the
tests in 16: no difference is shown. In the deep slab it came before that of 28 December in 20 of
32, and before the one of the tests in 11 of 32 in one set and in 20 of 32 in another, which is
none either.

The two kinds of real picture disagree on the edge of the deep dark middle. In the 73 saved scans
the lines within 60 um of it have 0.76 of the brightness of the lines of the whole picture, in the
median; in the published ones they are the brightest. Three versions that differ in nothing but the
lumens there were shown beside both. Beside the saved scans the one with the thinnest came first
(before the widest in 13 of 16 orders, before the middle one in 12), and its lines there have 0.79
of the brightness of all; beside the published pictures it came last (behind the widest in 28 of 32
orders, behind the middle one in 27). It was taken, because there are 73 of the one kind and four
of the other, and because a print has been through more hands. Whoever wants the look of a print
sets `deep_rim_wider` 0.35 and `deep_line_edge_lumen` 0.

**The version taken, alone beside saved scans.** Both slabs were shown on twelve eyes that nobody
had looked at (495 to 506). Each was scanned once with settings that the randomiser draws, but
without a blink, a shadow, a defocus or a tilt, by the preset as it stood before the three last
steps of its fit (below). Eight readers a slab saw twelve pictures each, six of them saved scans.

| Slab | Simulated ones called real | Saved scans called real | Right | Of all pairs of the two kinds that a reader saw: the saved scan is held the more real |
|---|---|---|---|---|
| superficial | 48 of 48 | 5 of 48 | 5 of 96 | 0 % |
| deep | 3 of 48 | 46 of 48 | 91 of 96 | 96 % |

*Neither slab passes.* Readers who cannot tell would give half of such pairs the one way and half
the other. In the deep slab six of eight made no mistake in the order. In the superficial slab all
eight parted the two kinds without a mistake and took the simulated ones for the real ones: they
see a difference every time, and what a device saves is not what they expect of an eye.

What the readers name is what is left to do.

- *Deep slab.* Six to ten places where vessels gather, all alike, with spokes from all sides that
  meet in one point; in the saved scans these are fewer and unequal, often one-sided, and three to
  six curved arms join a short trunk one after another (all eight readers). Short beaded pieces of
  one brightness farther out, where a line of a saved scan can be followed for 0.2 to 0.6 mm and
  bright ones lie beside faint ones (seven). The same sharpness and brightness from corner to
  corner (seven). No grey bands 0.08 to 0.13 mm wide under the wide vessels of the superficial
  slab, only roundish hazy patches (six). A dark middle that is large, with a grain that has no
  direction (five).
- *Superficial slab.* A joined net, where the saved scans show separate short dashes, evenly bright
  and dense right up to the walls of the vessels (all eight). One thin closed rim about the dark
  middle, where theirs is open and frayed (all eight). Wide vessels that are notched from row to
  row, where theirs are smooth tubes (all eight). Bright specks and stripes along the rows in the
  dark middle, where theirs has a fine even grain (seven). Dark seams beside the wide vessels
  (five). No wide, smooth, grey vessel of 0.06 to 0.1 mm at the border of the picture, which theirs
  often have (five).

**What was changed after them.** Two of the signs of the superficial slab lay in numbers of the
camera that no measure of the fit had read. The specks came from the lean of its noise to bright
values (`noise.0.skew`), which the fit had moved to 0.53, and the stripes from how much of the
offset of a row the display takes away (`display.row_offset_removal`). Eight measures of the dark
middle and of the rows were added, and the fit took three more steps. In the dark middle of a drawn
superficial scan the specks above 0.45 of the grey of the lines went from 102 to 38 per mm^2, for
29 in the saved scans, the skew of its greys from 0.88 to 0.28, for 0.25, and the mean of its
darkest row from 0.49 to 0.61 of the middle one, for 0.64. Of 34 numbers that were read of the
rows, the columns and the dark middle in either slab none lies now farther than 1.3 standard
deviations between the saved scans from their median. The vessels were left as they are, and so
were the notches of the wide vessels, which are the speckle of the preset: rounder grains that
mended them took the power of the picture along its rows away from that of the saved scans. A
review of the code then found that a capillary which crosses a gap that the removal had opened left
the depth of its vessel at once, in one place by 46 um within one short piece; it comes to the
depth of the bed as a line does since ([model.md](model.md), 12.15).

**The last test, of the package as it is.** It was made on twelve more eyes that nobody had looked
at (507 to 518), with their scans as `octa_dataset OUT --eyes 507-518` writes them: with all that
the randomiser draws, so two of the twelve with a blink and one with the shadow of a floater. Eight
new readers a slab saw twelve pictures each, six of them saved scans. So each of the twelve scans
of the model was seen by four readers of a slab, and each of 48 saved ones by one.

| Slab | Simulated ones called real | Saved scans called real | Right | Of all pairs of the two kinds that a reader saw: the saved scan is held the more real (an equal pair counts half) |
|---|---|---|---|---|
| superficial | 47 of 48 | 13 of 48 | 14 of 96 | 13 % |
| deep | 25 of 48 | 29 of 48 | 52 of 96 | 55 % |

*Neither slab passes.* In the deep slab the counts lie near one half, but that is most likely the
work of the two scans with a blink and not of the vessels. The question had told the readers that
some scans of real eyes show traces of eye movement, and not that the simulation draws them.

- *The five who were shown one of these scans, or both,* all took the band of lost lines or the
  empty strip for the mark of a real one. They called 25 of 30 simulated scans real and 11 of 30
  saved ones. Three of them held every simulated scan for more real than every saved one, and two
  of these three name the trace among their first reasons; one had the two kinds mixed; and one had
  them right but for the two scans with a blink.
- *The three who saw neither* had every pair right and called none of 18 simulated scans real, much
  as in the test before, which had no blinks.

So seven of eight told two kinds of picture apart, and they did not agree which is the real one.
Six of the eight, the one who had them mixed among them, wrote that they might have the two
exchanged. In the superficial slab four readers held every simulated scan for the more real, and
the four others leaned that way. The blinks did not decide it there: one of the four had seen none.

The share of pairs in the table is a mean over the readers, in which those who have the two kinds
the right way round and those who have them exchanged cancel. How far the two kinds were told
apart, as 7.9 defines it, is 0.89 in the deep slab, for 0.93 in the test before, and 0.75 in the
superficial one, for 1.00. Eight readers who guess give about 0.28 with six pictures of either
kind, and 0.40 or more in one test of twenty. Why the superficial pictures were told apart less
often than before is not known: the last steps of the camera, the mended depths, the traces in the
scans and other eyes came together.

What the readers name is, but for the specks, what they named before.

- *Deep slab*, in the words of the four who had the kinds the right way round. Seven to twelve
  places where vessels gather, too many, too even in distance and too complete, with spokes from
  all sides (all four; three of them give the number). Short kinked pieces, where a capillary of a
  saved scan can be followed farther, by their estimates for 0.15 to 1 mm (all four). The same
  density, brightness and sharpness from corner to corner (all four). No soft grey bands where a
  wide vessel lies above, by their estimates 0.05 to 0.17 mm wide (all four). A dark middle that is
  large (three) and always a long oval (two). The three who had them exchanged took the long smooth
  lines and the closed rings of the saved scans for drawn ones, and one of them the grey haze there
  for something laid on.
- *Superficial slab*. What they took for a simulation in the saved scans: separate short strokes
  with free ends (seven; the eighth names separate hairs, many of which run across to the next
  larger vessel); a rim about the dark middle that is frayed, broken or blurred (six); arcs and
  closed polygons of larger vessels (six); larger vessels with smooth edges and an even brightness
  (five); and side branches in stars or combs (five). What they took for a sign of an eye in those
  of the model: a joined net; one closed, scalloped rim with small loops; vessels that fork and
  grow thinner, so that every width is there from a trunk to a capillary; grain and notches along
  the wider ones; dark margins beside some of them; and faint streaks along the rows in the dark
  middle.

**The deep slab once more, without a blink.** Because the counts of the deep slab hung on two
scans, it was read again on twelve more eyes that nobody had looked at (531 to 542), two scans of
each under `plex_3mm_export`, with all that the randomiser draws but the blinks. Sixteen new
readers, AI vision models, saw eight pictures each, four of them saved scans, beside three more
that they were told are real. *They told every picture right:* they called none of 64 simulated
scans real and all of 64 saved ones. So the 25 of 48 above say nothing for the vessels. That was
the package as it was until 31 December 2026.

**The deep beds of two eyes, and the camera set once more.** On that day the package was given two
changes: 30 numbers of the deep bed are drawn anew for every eye, one of two values each
([model.md](model.md), section 12.15), and 39 numbers of `plex_3mm_export` were set anew (section
13.3 there). Before that a trial of both outside the package had been read by sixteen readers on
the same twelve eyes, in the same way. They called 11 of its 64 deep scans real and 59 of 64 saved
ones. On the eyes on which it had been chosen, as the best of many, it had been 36 of 96. The rule
set before that test asked for twelve more of 64 than the package had, and it was one short; the
owner of the project took it nevertheless. Then the scans of the package itself were read, by new
readers:

| Slab | Readers | The package, called real | Saved scans, called real |
|---|---|---|---|
| deep, as it was | 16 | 0 of 64 | 64 of 64 |
| deep, with both changes | 16 | 12 of 64 | 59 of 64 |
| superficial, as it was | 8 | 10 of 32 | 30 of 32 |
| superficial, with both changes | 8 | 11 of 32 | 25 of 32 |

*Neither slab passes.* A deep scan is now taken for a real one about once in five times, where it
never was, and nothing is shown to have changed in the superficial slab. Nobody had chosen
anything on these twelve eyes, but the four rows are of the same eyes, so that they say how the
versions compare and little of how eyes differ. The two changes were read together: which of them
does what is not known. After the test the numbers of the camera were rounded to three digits, and
the gain of the superficial slab, 1.013, was left at 1. For the superficial slab readers of this test knew three real pictures
before they began, those of the test above none; so the 47 of 48 above and the 11 of 32 here are
of two questions. What gave the deep scans away, as these readers name it: short kinked pieces,
bright beads along the vessels, and grain in the gaps; the saved ones have smooth vessels of an
even width that can be followed farther.

**A freer course of the deep vessels, tried and not taken.** On 1 January 2027 a last change of the
deep bed was tried outside the package. Beyond the hold of a foot its lines still run towards the
nearest branches of a crown, up to 0.9 mm away; in the trial they followed a field of directions
of the tissue instead, and were wider and less wavy. By the measures it was nearer. At 230 to 310
um about a gathering place the mean of cos 2a is 0.050 in the saved scans, 0.080 in the package
and 0.049 in the trial (the eyes 507 to 514, which had been looked at). The readers saw no gain.
Thirty-two new ones, AI vision models, saw twelve eyes that nobody had looked at (545 to 556), in
the same way as the twelve above:

| Deep slab, two scans an eye | Readers | The model, called real | Saved scans, called real |
|---|---|---|---|
| the package | 16 | 14 of 64 | 56 of 64 |
| the trial | 16 | 11 of 64 | 57 of 64 |

The rule set before the test asked for twelve more of 64, so nothing was taken. The package was
read at 12 of 64 on the other twelve eyes, and 14 here. What readers name first is no longer the
places where vessels gather, but beads and bright dots of 10 to 30 um. They are there: specks of
one to three pixels are 151 a mm^2 in the saved scans, 202 in the package and 179 in the trial, in
the median. A softer grain of the camera took them away, but the strongest ones with them, and
took the superficial slab farther from its saved scans; it was not given to readers.

**A web or small trees, asked again.** Eight other readers a slab marked how the finest vessels
look to them, from 1, a spider's web, to 7, tiny arteries and veins, as in 7.9. Each saw twelve
pictures, three of every kind, and was not told where they come from. Those of the model are all of
the eyes of the last test. The mean of the eight readers, with its standard error:

| Pictures | Superficial slab | Deep slab |
|---|---|---|
| saved scans | 5.2 ± 0.16 | 4.1 ± 0.32 |
| the package as it is, under `plex_3mm_export` | 5.2 ± 0.12 | 4.6 ± 0.32 |
| beds without side trees, under the same preset | 2.1 ± 0.08 | 2.8 ± 0.13 |
| beds without side trees, under `plex_3mm` | 1.3 ± 0.05 | 3.5 ± 0.17 |

In either slab every reader gave the package as it is a higher mark than the beds without side
trees under the same preset, and no difference to the saved scans is shown: 0.0 with a standard
error of 0.23 in the superficial slab, 0.6 with one of 0.51 in the deep one. In the deep slab that
says little: the beds without side trees under `plex_3mm` are not shown to differ from the saved
scans either, 0.6 lower with a standard error of 0.36. The question said what the ends of the scale
are: 1 for threads of one width that close into cells or run from knot to knot, much the same
everywhere, with no beginning and no end, and 7 for fine vessels that leave larger ones, fork, grow
thinner and feed or drain the space about them. The readers give the reasons for their marks in
nearly these words, so they are no finding of their own. Three of the eight of the deep slab add
that its finest vessels hardly grow thinner in any picture. The mark is of one property of a
picture and no test of whether it passes for a real one.

**What may not be said.** The vessels and the camera were set against these 73 scans, so no
likeness to them is a finding, and nothing is said of the scans that are kept back, of another
device or of another field. Sixteen orders of eight readers on two eyes are a small sample, and an
order says which of two versions is nearer, not that either is near. The versions that readers
preferred hold other lengths of vessel than histology finds. In the fields of the eyes 459 to 466
the superficial bed holds 0.98 to 1.07 times what the layer model asks of it there, the
intermediate one 0.62 to 0.74 times and the deep one 1.48 to 1.75 times, in the plane and without
the drawn vessels: about what is asked, less, and more ([model.md](model.md), 12.15).

### 7.13 One real eye in depth

A raw volume of one healthy fovea, from a research system at 1040 nm (Jie, Ruiz Lopera, Bouma and
Uribe-Patarroyo 2026, doi:10.6084/m9.figshare.30334420.v1), was read in depth. Only numbers were
taken from it. Depth is given as the share of the way from the inner limiting membrane to the
ellipsoid zone.

| Quantity | The real eye | The model as shipped | With `depth_scan.IN_DEPTH` |
|---|---|---|---|
| the three beds, 0.8 to 1.0 mm from the fovea | .22, .42, .58 | .21, .40, .53 | not read |
| the same, 0.45 to 0.6 mm (range of twelve eyes) | .24, .38, .50 | .09-.18, .25-.34, .38-.48 | not read |
| wide vessels near the fovea (lumens of 25 to 45 um in the model) | .15-.30 | .08-.10 | .15-.26 |

**How the fine vessels run.** The brightest voxel of three slabs was read between 0.75 and 1.35 mm
from the fovea, wide vessels left out, by one code for the real volume and for scans of the model
in depth. *Direction kept* is the coherence of the gradient (0 for none, 1 for one direction) over
40 and over 160 um, *distance* the mean wave length of the pattern, *contrast* the standard
deviation of its logarithm. The model has the range of three eyes (532, 536 and 540).

| Slab | Quantity | The real eye | The model as shipped | With `depth_scan.IN_DEPTH` |
|---|---|---|---|---|
| .14 to .30 | direction kept, 40 and 160 um | .37, .22 | .35-.39, .17-.21 | .35-.39, .18-.21 |
| .14 to .30 | distance; contrast | 68 um; .46 | 55-58 um; .42 | 56-58 um; .43-.45 |
| .34 to .46 | direction kept, 40 and 160 um | .34, .19 | .30-.31, .17-.22 | .31-.33, .13-.18 |
| .34 to .46 | distance; contrast | 66 um; .42 | 58-60 um; .32-.33 | 58-60 um; .41-.43 |
| .48 to .64 | direction kept, 40 and 160 um | .36, .23 | .28-.32, .12-.16 | .30-.33, .14-.19 |
| .48 to .64 | distance; contrast | 64 um; .40 | 58-62 um; .38-.42 | 61-62 um; .45-.46 |

The numbers of the beds in `IN_DEPTH` were chosen on the eye 532 by this table. They mend the
contrast of the middle slab and a little of the course of the deep one, whose contrast becomes too
high. The distance stays too small in every slab. The scans of the table had no shadow yet; a scan of
a fourth eye (534) with it lies within .03 and 1 um of the ranges. A beam of 13 um in place
of 7.7 gave that scan 59, 62 and 65 um from the upper slab to the deep one: the sharpness of the scan
explains the distance of the deep vessels, half of that of the middle ones and a quarter of the
upper.

**Shadows.** Under the vessels of the upper slab that are the brightest 2, the next 3 and the next 5
in a hundred A-scans (0.6 to 1.3 mm from the fovea) still tissue at the ellipsoid zone gave .43, .56
and .71 of the light beside them. The scan of the model takes one length for that, 33 um of lumen.

**Bright lines.** Small networks that were trained on scans without the lines `depth_scan.LINES`
marked vessels in the real eye where none of the retina lie, just above the ellipsoid zone. They
marked nothing there in simulated scans. The light of that eye, read in steps of 2 um, has a line that
begins at the zone and reaches 1,700 times the noise 10 um below it; the tissue above it has 3 times.
The share of still tissue that seems to move is 0.05 at the peak, the number that the scan had
already. With the lines, and with no number fitted, the moving power .98 of the way down has a median
of 4.8 to 5.1 in scans of the eyes 531, 533, 534 and 535 (4.1 to 4.3 without them; 5.0 in the real
eye), and four of those networks mark 13 to 17 in a hundred voxels of the last twentieth under the wide
vessels of the eye 531 and 4 to 7 beside them (8 to 11 and 5 to 8 in the real eye). Nearly all of it
lies in the last sheet of the volume, which ends .5 in a hundred of the way above the zone. Two
networks that saw this sheet in every other window of their training marked 0.7 and 1.9 in a hundred
of its voxels in four simulated eyes, two that saw it in one of 31 marked 11 and 12; in the real eye
the numbers are 9 and 10 against 19 and 20 (0.6 to 1.2 mm from the fovea). Half of the fault is left there.

The scan in depth of [model.md](model.md), 13.13, was fitted to the same eye: its false copies and
its still tissue are read on it, so likeness to it is no finding.

**Pictures of these depths.** Eight readers a kit, AI vision models, saw pictures of either version
of the twelve eyes 531 to 542 beside saved scans, as in 7.12, by the camera of `plex_3mm_export`.
Before the last two kits it was written down that the new depths would become the default if their
superficial pictures were called real at the most 6 times of 64 less often. The new version had the
layers of `IN_DEPTH` and, of the beds, `middle_line_amount` 0.7 and `middle_level_um` 7 alone; no
reader has seen the numbers that `IN_DEPTH` has for the beds now.

| Slab | New depths, called real | As shipped | Saved scans beside either |
|---|---|---|---|
| deep, two kits each | 11 of 64 | 12 of 64 | 61 and 59 of 64 |
| superficial, two kits each | 14 of 64 | 25 of 64 | 56 and 53 of 64 |

They were called real 11 times less often, so the shipped depths stay. The readers named no fault
that the depths would explain, and one eye cannot say how far healthy eyes differ.

### 7.14 Practice on pictures of the package, then real labels

**The question** is whether a small network marks the vessels of real scans better when it has first
been trained on pictures that the package makes. The questions, the arms and what counts as a gain
were written down before any training, and the results were read once, on 1 January 2027. The
scripts are outside the package.

- *Real scans.* The regions 1 to 30 of Giarratano et al. 2020 (section 1): superficial pictures, 91 x 91
  pixels, 11 scans, every visible vessel traced by one rater. The regions 31 to 55 were not used.
- *Practice.* 2,000 steps on 180 pictures each of: the package as shipped (`octa_dataset`, 60 eyes,
  three scans each, `plex_3mm_export`); the same eyes with `side_trees` 0; the eyes of the first
  under the preset for the device of the real scans; and random bright curves without anatomy. One
  arm had no practice. A U-Net of 118,305 parameters, three trainings an arm.
- *Labels for practice.* The pixels whose share of lumen is above one cut, set so that as many are
  marked as the rater marked in the regions 1 to 21, 43 in a hundred.
- *Real labels.* One picture, five, or all of the three other parts (22 or 23) of four parts that
  hold whole scans; the score is of the part that was left out.

Dice against the rater, mean over the 11 scans and three trainings:

| Practice | no real label | one picture | five | 22 or 23 |
|---|---|---|---|---|
| none | - | .793 | .876 | .886 |
| random curves | .821 | .787 | .875 | .888 |
| the package, `side_trees` 0 | .823 | .792 | .880 | .887 |
| the package as shipped | .831 | .816 | .878 | .886 |
| the package, preset for that device | .859 | .802 | .872 | .887 |
| a vesselness filter, no network | .851 | | | |

A gain had to be .01 at least with a 95 % range over the scans that does not hold 0.

- *With one labelled picture* the pictures of the package as shipped are a gain: .023 (.008 to .041)
  over no practice, .029 (.011 to .048) over random curves, .024 (.004 to .047) over `side_trees` 0.
- *With five or more* no practice is a gain over none; every difference from none is .005 at the most.
- *Without a real label* the shipped pictures are .021 worse than the filter (.011 to .028), and no
  gain over random curves. The preset for the device scored .859 there; its difference from
  the filter was no question that had been written down. The filter had its numbers fitted on the
  labels of the regions 1 to 21, which flatters it.
- One labelled picture gave less than none in every arm that had practised. Nothing was done to
  hold what had been learned, and other ways of training were not tried.

So pictures of the package saved very few labels here. It is one small network on small
superficial pictures, where a filter does nearly as well; it says nothing of the deep slab or of depth.

**What came out beside it.** `policy_all`, with the start values that it had then, marked 73 in a
hundred pixels of the superficial pictures of these eyes under `plex_3mm_export`, where the rater
marks 43 in the regions of another device. Its numbers have been chosen anew since
([model.md](model.md), 13.7); no network has practised on the new labels. The network that
practised on the old ones scored .701 without a real label, against .831 with the labels cut to the
share of the rater.

### 7.15 Practice in depth, then real scans in depth

**The question** is whether a network that has only seen simulated scans in depth marks the vessels of
the two deeper layers in real ones, and not the false copies that the vessels above throw on them
([model.md](model.md), 13.13). No real scan of the living eye with every capillary labelled in depth
was found, so the score needs none. The scripts are outside the package; read on 1 January 2027.

- *Real scans.* The flow and structure cubes of a PLEX Elite 9000, 3 x 3 mm at the fovea, 300 x 300
  A-scans, of two healthy people (Kaggle, `cnzakimuena/retinal-oct-and-octa-data-4`; CC BY 4.0). Both eyes of
  the first person, three scans each, gave the numbers of the simulated scan and the way in which the
  surfaces are found. Both eyes of the second person, two scans each, were the test. They were opened
  after everything was fixed, and read once.
- *Practice.* Twelve eyes of the model (`depth_scan.IN_DEPTH`), two scans each, 3,000 steps, the U-Net of 7.14 in three
  dimensions, two trainings an arm: scans fitted to the first person, false copies with them; the same
  without false copies; and `depth_scan` with its first device.
- *No practice.* The grey itself, and the grey less 0.9 of the brightest grey above it, fading with depth,
  two numbers that were chosen on simulated eyes with the truth known.
- *The score.* Every method marks 6 in a hundred voxels between .36 and .68 of the way from the inner
  limiting membrane to the ellipsoid zone, .6 to 1.5 mm from the fovea. The marks in one scan, as a
  map for each of the two layers, are correlated with what the *other* scan of that eye shows there
  once all that its upper vessels explain is taken out. Copies do not correlate, and cost.

**The score was changed twice before the real test.** A score had to put the five methods in
the order of the truth on simulated eyes. The first failed there, and so did the second, on four fresh
eyes. The third was the one of 13 that followed the truth best on the ten eyes seen by then. It was checked
on four more, and had the order of the truth in each. Only then were the scans of the second person
opened.

| Method | four simulated eyes: overlap with the truth | the score there | the score on the real eyes of the second person |
|---|---|---|---|
| practice with false copies, fitted | .792 | .437 | .410 (.433, .388) |
| grey less the grey above | .702 | .395 | .384 (.403, .364) |
| practice on the first device of `depth_scan` | .603 | .361 | .354 (.383, .325) |
| practice without false copies | .519 | .275 | .270 (.293, .247) |
| grey | .330 | .170 | .183 (.196, .171) |

The overlap is Dice with one voxel of tolerance; in brackets the two eyes. The first row is ahead of each
of the others in both eyes, by .027 (.021 to .031), .056 (.032 to .077), .140 (.119 to .158) and .227
(.211 to .243); the ranges are of blocks of .5 mm drawn again. Its marks correlate with the upper
vessels at .09, those of the network without false copies at .38.

By the second score the first row is ahead of all others as well. By the first, which had failed its
check, it is .013 behind the network of the first device.

**What this says and what not.** False copies in the simulated scan are what makes the difference
between marking vessels and marking copies. The gain over a rule with two numbers is small. It is
two eyes of one person on one device. The score says which method follows better what a
second scan shows; it is no share of vessels found, and the other scan can hold what no upper vessel
explains and is no vessel. The fitted scan also has its beds at the depths and its noise as in the first
person, so its lead over the first device is not of the false copies alone. The package has held the
fitted numbers since, as the device `plex` of `depth_scan` ([model.md](model.md), 13.13).

## 8. References

Only sources whose statements were checked against the publication or its abstract are cited.
The numbers of the presets, of the randomiser and of the label rules of the OCTA instrument have
their sources in `octa/presets.py`, `octa/presets_noncommercial.py`, `octa/randomise.py`
(`EVIDENCE`) and `octa/labels.py` (`POLICY_EVIDENCE`); of those sources the ones that this
document quotes are listed here, and the others were not checked again for it. Four sets of
real data have no publication that is cited here and are named by the DOI of their record in
section 1: AROMA (doi:10.5281/zenodo.18258095), UT-FSOCTA (doi:10.5281/zenodo.6476639), the
control eyes of a study on Edmond (doi:10.17617/3.06MNJD) and the raw volume of one research
system (doi:10.6084/m9.figshare.30334420.v1). The terms of OCTAGON, AROMA and UT-FSOCTA were
read on their records; those of the Edmond record are given as the evidence of the presets has
them, and of the raw volume section 1 says what the registry entry of its record named on the
day that it was read, and no more. Giarratano et al. and Li et al. are cited for their label
sets; which part of a set is kept for testing (section 1) is a rule of this project and no
statement of theirs.

- Budai A, Bock R, Maier A, Hornegger J, Michelson G. 2013. Robust vessel segmentation in fundus
  images. Int J Biomed Imaging 2013:154860. doi:10.1155/2013/154860. The HRF database:
  https://www5.cs.fau.de/research/data/fundus-images/
- Díaz M et al. 2019. PLoS One 14(2):e0212364. doi:10.1371/journal.pone.0212364. The OCTAGON
  data set: doi:10.5281/zenodo.24341401
- Gao SS et al. 2016. Invest Ophthalmol Vis Sci 57:4485-92. doi:10.1167/iovs.16-20080
- Giarratano Y, Bianchi E, Gray C, Morris A, MacGillivray T, Dhillon B, Bernabeu MO. 2020.
  Automated segmentation of optical coherence tomography angiography images: benchmark data
  and clinically relevant metrics. Transl Vis Sci Technol 9(13):5. doi:10.1167/tvst.9.13.5.
  The data: doi:10.7488/ds/2729
- Hao J, Shen T, Zhu X, Liu Y, Behera A, Zhang D, Chen B, Liu J, Zhang J, Zhao Y. 2022. Retinal
  structure detection in OCTA image via voting-based multitask learning. IEEE Trans Med Imaging
  41:3969-80. doi:10.1109/TMI.2022.3202183. The ROSE-O dataset:
  https://imed.nimte.ac.cn/ROSE-O.html
- Hemelings R, Elen B, Stalmans I, Van Keer K, De Boever P, Blaschko MB. 2019. Artery-vein
  segmentation in fundus images using a fully convolutional network. Comput Med Imaging Graph
  76:101636. doi:10.1016/j.compmedimag.2019.05.004
- Huang G, Gast TJ, Burns SA. 2014. Invest Ophthalmol Vis Sci 55:5952-61.
  doi:10.1167/iovs.14-14893
- Jonas JB, Gusek GC, Naumann GO. 1988. Invest Ophthalmol Vis Sci 29:1151-8.
- Jonas RA et al. 2015a. PLoS One 10(9):e0138701. doi:10.1371/journal.pone.0138701
- Jonas RA et al. 2015b. PLoS One 10(11):e0141771. doi:10.1371/journal.pone.0141771
- Li M et al. 2024. OCTA-500: a retinal dataset for optical coherence tomography angiography
  study. Med Image Anal 93:103092. doi:10.1016/j.media.2024.103092
- Linderman RE et al. 2018. Transl Vis Sci Technol 7(5):20. doi:10.1167/tvst.7.5.20
- Luo T et al. 2017. Invest Ophthalmol Vis Sci 58:2685-94. doi:10.1167/iovs.17-21653
- Ma Y, Hao H, Xie J, Fu H, Zhang J, Yang J, Wang Z, Liu J, Zheng Y, Zhao Y. 2021. ROSE: a
  retinal OCT-angiography vessel segmentation dataset and new model. IEEE Trans Med Imaging
  40:928-39. doi:10.1109/TMI.2020.3042802. The ROSE dataset:
  https://imed.nimte.ac.cn/dataofrose.html and doi:10.5281/zenodo.12775880
- Mo S et al. 2016. Invest Ophthalmol Vis Sci 57:OCT130-40. doi:10.1167/iovs.15-18932
- Panda-Jonas S et al. 1994. Ophthalmology 101:519-23. doi:10.1016/s0161-6420(94)31305-4
- Riva CE et al. 1985. Invest Ophthalmol Vis Sci 26:1124-32.
- Stanton AV et al. 1995. J Hypertens 13:1724-8.
- Su JP et al. 2016. J Biomed Opt 21(8):086015. doi:10.1117/1.JBO.21.8.086015
- Yao X et al. 2021. Br J Ophthalmol 105:426-31. doi:10.1136/bjophthalmol-2020-316111
