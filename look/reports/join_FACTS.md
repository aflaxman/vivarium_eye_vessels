# Facts for the documents: how the new beds and the seventh preset were chosen, and what was measured on their pictures

All of this was done outside the package, on 22 and 23 December 2026. No command and no test of the package repeats it. The pictures are of the superficial slab of fields of 3 mm at the fovea, nominal scans without events
(the setting `motion` 0, but with the drift of the eye), under the numbers of `plex_3mm_matched`, of eyes built with side trees and the layers that belong to them (the defaults of the package now).

## The real pictures

Five published pictures of ZEISS PLEX Elite 9000 scans of healthy eyes, 3 x 3 mm, superficial slab, one eye each, cut out of the figures of articles and resized to 300 x 300 pixels, all under CC BY 4.0. Numbers of them alone are in the package, no picture:
Sacconi et al. 2020 (Scientific Reports, doi:10.1038/s41598-019-57034-1), Singer et al. 2020 (PLOS ONE 15(9): e0233871, doi:10.1371/journal.pone.0233871), Terheyden et al. 2020 (PLOS ONE 15(3): e0230260,
doi:10.1371/journal.pone.0230260), Zheng et al. 2026 (IOVS 67(10):16, doi:10.1167/iovs.67.10.16), Kawai et al. 2021 (TVST 10(13):16, doi:10.1167/tvst.10.13.16; the last was measured only and shown to nobody in the tests below).
They are the five of the evidence of `plex_3mm_matched`. A printed figure is softer than an export: the simulated pictures were resized to 1,024, then to 333, then to 300 pixels, which gives them the same fall of power towards the finest detail.

## How the numbers were set

By searches over the settings of vessels, net and camera together (runs of random settings about a centre, a linear answer of about a hundred numbers of a picture to the settings, the settings nearest to the numbers of the real pictures), by counts of single features, and by what readers named (below), in turns, over two days.
The last search was over the camera alone on the vessels as they are now: 22 settings, 201 runs on six eyes, 74 % of the spread of the numbers explained (left one out). It returned the drift of the eye, which was read on the real pictures by itself as 2.0 um a B-scan, as 1.97.
So likeness of these numbers to the five pictures is what the numbers were chosen for, and proves nothing about other pictures.

## The numbers of the pictures now (four real pictures; nine eyes, seeds 6001, 11, 12, 2003 to 2008; the bed without side trees under `plex_3mm`, three eyes, 6001, 12, 2006): lowest and highest

| Of the net away from wide vessels and the dark centre, but where it says otherwise | real | with side trees, `plex_3mm_matched` | without, `plex_3mm` |
|---|---|---|---|
| ridges of the picture, mm per mm2 | 23.7 to 24.5 | 24.2 to 25.4 | 23.7 to 24.2 |
| places where ridges meet, per mm2 | 451 to 461 | 446 to 474 | 409 to 420 |
| how far neighbouring ridges run one way: coherence of direction in windows of 70 um, median (0 none, 1 all) | 0.20 to 0.24 | 0.21 to 0.24 | 0.15 to 0.17 |
| the same in windows of 110 um | 0.18 to 0.20 | 0.18 to 0.20 | 0.11 to 0.14 |
| dark places into which a circle of 22 um radius fits, per mm2 | 46 to 54 | 31 to 57 | 97 to 100 |
| spread of the brightness from ridge to ridge, over its mean | 0.32 to 0.35 | 0.30 to 0.32 | 0.36 |
| displacement of a row against its two neighbours that four quarters of it share, across the rows, um (one picture each) | 0.6 to 1.2 | 0.84 in the mean of nine | none |
| vessels of middle size, mm per mm2 | 2.55 to 2.86 | 2.58 to 3.20 | 2.51 to 3.13 |
| their ends in the open, per mm2 | 6.5 to 10.3 | 8.0 to 12.5 | 6.2 to 8.0 |
| larger vessels: change of width along the vessel, median, um per mm | 5.3 to 14.3 | 10.8 to 25.4 | 9.2 to 19.0 |
| larger vessels: unevenness of the width at waves of 60 to 150 um, um rms | 1.65 to 1.85 | 1.95 to 2.37 | 1.99 to 2.11 |

Read as numbers that were looked at while the settings were chosen. The last four rows are those that still differ.

## Blind readings

The readers are AI vision models, a new one for every reading, not graders and not ophthalmologists. They were told that a picture is either a published scan of a healthy eye or a simulation, and not how many are of which kind. All pictures had one distribution of greys outside the dark centre, were turned and mirrored at random, enlarged three times, and had a black square over one corner.

**Ten pictures side by side** (four real ones and six of the nine simulated eyes, six readers a test). Five tests with earlier stages: every one of the 300 calls was right. Then three tests with the last three stages, the last of them with exactly the vessels and the camera that are in the package now: 40 of 60 calls right in each, and each time in the same way: four readers had all ten right, two had all ten wrong.
So 18 of 18 readers saw two kinds of picture, and 6 of 18 took the simulated kind for the real one. The two kinds are still told apart side by side.

**One picture alone** (30 readers, one picture each): called real were 5 of 6 real pictures; 10 of 14 of the last two stages (3 of 6 of the version that is in the package now); 2 of 2 of an earlier stage; 2 of 2 with side trees under `plex_3mm`; 2 of 3 without side trees under `plex_3mm_matched`; and 0 of 3 without side trees under `plex_3mm`.
The certainty that readers gave was 80 to 84 of 100 for these last three, and 57 to 80 for all others. One real picture was called simulated for a net that lies combed in one direction, which is the sign that readers name first against the simulated ones.

**What readers name against the pictures side by side**, most often first: fine vessels as short strokes of one brightness that lie parallel over 0.3 to 0.5 mm; larger vessels that thin steadily towards the fovea with small kinks and rough walls, where the real ones keep their width over 0.5 to 1 mm, and no vessel as wide as the widest of real pictures; too many branches of middle size, some of which end in the open;
a rim of the dark centre that is too bright and angular and stands off the net; larger vessels that come in from all sides alike, where in real pictures most come from two opposite sides; the same grain in every dark centre.

## What this does not say

Nothing about the deeper slabs of the preset (nobody looked at them), about fields away from the fovea, about 6 mm fields, about the flow, about other devices, or about how useful the pictures are for training. No human grader has seen them in a blind test. Five pictures of five eyes are few.
