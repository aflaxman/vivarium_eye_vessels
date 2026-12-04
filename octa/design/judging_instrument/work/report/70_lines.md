## 7. Line artifacts (item 6)

### 7.1 The detector

`measures.line_events` looks at whole rows and, separately, at whole columns. For every line it takes the mean
difference to the median of the two lines before and the two after. A line is bright if that difference is above
5 robust SDs of the picture and above 0.03 V and more than 65 % of its pixels are above their neighbours; dark is
the mirror image. A break is a place where the correlation between consecutive lines falls below its running
median (13 lines) by more than 6 robust SDs and by more than 0.15, and the pairs before and after do not share
half of the fall. Lines next to each other are one event; a break beside a bright or dark line is not counted
again. A bright run next to a dark run is one event, so the three kinds can add up to more than the events.
Rows are the B-scans of one merged volume and columns of the other on an AngioVue; on Triton and PLEX Elite only
rows are B-scans.

### 7.2 Validation on planted lines

Three checks (`lines_validation.py`).

Lines that I planted on renderings made without eye motion (bright lines: a row raised towards the plateau by a
share of the way, with a texture, as bulk motion does; breaks: all rows from one on displaced along the row), and
what the detector reports on those renderings before anything is planted:

@LINES_MINE_TABLE@

Events that the prototypes planted themselves in their nominal renderings (from their own records), and how many
the detector found:

@LINES_THEIRS_TABLE@

- A bright line is found always from a share of 0.2 to 0.4 on, in part at 0.1, never below; a break of 2 px and
  more is found in 8 or 9 of 10 cases (fewer at 6 mm), a break of 1 px in 1 of 10.
- On renderings without motion the detector reports nothing in the export prototype and in the thin-volume
  AngioVue and Triton presets (0 to 0.17 per picture). In the thin-volume PLEX preset it reports 0.5 per picture
  along rows and along columns: these are the preset's own row offsets, which are in the picture.
- Of the events planted by the prototypes, strong lines are found 16 of 16, 8 of 8, 40 of 40 and 20 of 20
  (export), lines of a share of 0.1 to 0.3 in 42 of 56, 10 of 10 (thin volume, AngioVue and Triton 3 mm) and 8 of
  34 (export, AngioVue). Of the export prototype's 218 planted breaks 90 are under one pixel and none of
  those is found; of its breaks of a pixel and more 30 of 128 are found. So the rates below are rates of events
  that leave a visible trace, the same for real and rendered pictures.

### 7.3 Rates per picture, nominal acquisition

All nominal pictures of each prototype, stand-ins included (superficial slab). The standard error of a rendered
rate treats the events as counts.

@LINES_RATE_TABLE@

- Real pictures hold line events on every device: 0.3 per picture along rows and along columns on AngioVue
  3 mm (mostly breaks), 0.3 and 0.5 on AngioVue HD 6 mm, 1.0 and 1.3 along rows on Triton 3 and 6 mm (mostly
  bright lines), 0.5 to 0.6 along rows on PLEX Elite (breaks only, no bright line in 204 pictures).
- Thin volume: right on AngioVue rows (0.44 against 0.31) and on AngioVue HD (0.33 and 0.67 against 0.34 and
  0.51), three times too many along AngioVue 3 mm columns (1.00 against 0.33), a third of the real rate on
  Triton (0.31 and 0.33 against 0.97 and 1.31). Its events are bright lines where real AngioVue pictures show
  breaks. On PLEX 3 mm it has the real rate (0.58), but 0.5 per picture are there without any motion.
- Export: near on AngioVue (0.19 and 0.24 against 0.31 and 0.33; 0.17 and 0.33 against 0.34 and 0.51 at 6 mm),
  1.7 times too many on Triton (1.69 and 2.17 against 0.97 and 1.31, with more breaks than real: 0.45 against
  0.17 at 3 mm), too few on PLEX Elite (0.17 and 0.08 against 0.58 and 0.54). It also draws dark runs along
  AngioVue columns (0.33 and 0.58 per picture) that real pictures do not have (0.00).
- Neither prototype has the real mix of kinds on all three devices. Of the twelve rates (six devices, rows and
  columns) the thin volume is within two standard errors of the real one in 9 (not along AngioVue 3 mm columns
  and Triton rows) and the export prototype in 8 (not along Triton 3 mm rows and on PLEX Elite).
