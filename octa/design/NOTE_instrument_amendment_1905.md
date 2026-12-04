# What the raw-volume experiment (E22) lets into the instrument specification, 3 December, 19:05 UTC

Sources: `octa/rawlaw/raw_answer.md` (measurement, 20 rows) and `octa/rawlaw/verify/raw_verify.md` (independent
check). One eye, one research system (1040 nm swept source, 8 to 13 dB in the inner retina): forms carry over,
numbers do not. Everything below is the check's wording of what may and may not go in.

## May go in
- **The law of one look (replaces the log-normal law of D4).** A Weibull variate, or the mean of two or three,
  at the estimator's CV. Per A-scan, multiplying the flow signal, before the maximum over the cells of a slab:
  all kept. It holds at the model's cell (5 um of depth at one A-scan) as well.
- **The CV of a look is a number of the preset's estimator, fitted**, with these ranges from raw data: one pair
  with a split spectrum 0.37 to 0.77 by the number of bands the split is worth (0.56 for four bands of a
  quarter, 0.46 for eleven overlapping); a ratio of intensities or amplitudes with four repeats 0.25 to 0.39;
  a complex difference with four repeats 0.41 to 0.46. State which pairs of the repeats a preset stands for
  (three neighbouring pairs are worth 2.0 to 2.3 independent pairs, all six 2.7 to 3.4).
- **A correlation of the looks along depth for split-spectrum presets** (`speckle_depth_um`): real, set by the
  band (18.8 um for bands of a quarter, 13.8 for a third, 9.4 for a half, 4.2 without a split); the same in
  the lumen, the tail and static tissue.
- **The tail under a vessel**: keeps its own grain (as D8 has it); its weight becomes a function of calibre
  (start: 0.47, 0.48, 0.61, 0.71 over the whole vessel at 19, 29, 37.5, 47 um; the present 0.61 is what
  vessels of 30 to 40 um do); at most a quarter of its excess under a capillary.
- **The flow response is saturated at 5 ms** in wide lumens and in the capillaries that can be seen (D6 kept).

## Must be fitted together, on en face pictures (not one at a time)
`speckle_cv`, `looks_max`, `overlap_b` and `speckle_depth_um`. With the Weibull law at 0.60 and 8 looks
the plateau gain is 1.96 (specification 1.74); with 11 um of correlation along depth 1.72; with 18 um 1.56.
Capillary over plateau: 0.71 to 0.79 with the looks of D17, 0.58 to 0.62 with those of I1.

## Open (the raw volume does not decide)
- **How many looks a capillary has: D17 (one and one more per 5 um) or I1 (one per 5 um, at least one).** The
  largest value over a stretch of depth depends on the length of the stretch alone, whatever the vessel; a
  capillary's count is I1's at the height of its lumen and D17's at the 9 to 16 um over which its signal
  stands. By a synthetic of the check (a hypothesis) a thin lumen reads 0.75 to 0.79 of the plateau when blood
  is five times as bright as tissue and 0.57 to 0.67 when it is as bright; so the answer may differ by
  wavelength and device.
- **There is no limit of eight looks in the light**: under a vessel of 19 um or more a normalised estimate
  stays at the lumen's level down to the pigment epithelium, and the number of independent draws a wide
  vessel gives a projection is set by the depth of the slab under the vessel's top and by the band, not by
  the lumen. `looks_max` models the device's output, not the light. A form that follows the light (looks
  along lumen and tail down to the slab's lower border, a length per look of the band) is a candidate to be
  held against the present one on pictures.
- **`scale_per_um`** (the renderer update's number): static tissue alone does not give it; a mask on weak
  signal or a black point does (1.3 to 1.9 times with a mask at 10 dB). Keep it until the model's own mask and
  black point have been tried with it at 0.
- **Red-cell trains (I3)**: nothing at the voxel needs them; along a capillary nothing could be measured.
- **The published ratio 2.1** of frame-to-frame variation (capillary against large vessel): may be a number
  counted from the level between capillaries; unchecked.

## Before any of it is written into the specification
Read the preprint for the scan geometry (the lateral scale, on which every calibre here depends, is an
assumption: 5.35 um per A-line fits the pit's shape and so does twice that), and check the licence field of
the data record (it came back empty from the repository's interface; the inventory records MIT).

## Added 20:33 UTC 3 Dec: how the raw volume is cited, and what may be shown of it
- The figshare record of the raw volume (10.6084/m9.figshare.30334420.v1; Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo, 2026) states NO licence; the "MIT" of our inventory was the licence of the authors' code. In the specification, the package and its documents: numbers measured on the volume with this citation and with the preprint (Jie et al., bioRxiv 2026, doi:10.64898/2026.09.30.755749); no image, array or file derived from the volume anywhere in the repository, the package, a dataset or a public figure.
- The preprint's full text could not be opened (three attempts on 3 Dec): the scan geometry (5.35 um per A-line, 11.4 um per place) remains an assumption from the data; say so wherever a number depends on it.
- Record: octa/data/_logs/mgh_raw_volume_licence_and_citation_2032.md.

## Added 22:00 UTC 3 Dec: the preprint of the raw volume was read (the owner supplied the PDF)
- Scan geometry by the authors: 9.2 x 9.2 degrees, 512 A-lines per B-scan, 240 places, four repeats 5.12 ms apart, spot 13 um (e^-2 diameter; FWHM 7.7 um), axial e^-2 diameter 8.1 um in air; "Nyquist sampled in plane, half Nyquist out of plane". That is 5.24 um per A-line and 11.2 um per place: the 5.35 and 11.4 um that the raw-data experiment assumed hold to 2 %. The paper's "5.5 x 5.5 mm" contradicts its own angle and is not followed. The earlier line of this note ("the scan geometry remains an assumption") is superseded: it is now the authors' statement, with that one inconsistency named.
- Their split-spectrum comparison: 11 bins of normalised bandwidth 0.28 (the optimum of Gao et al.); the raw-data experiment's "eleven overlapping bands" is that choice.
- No licence is named for the data in the paper either ("from the authors upon reasonable request"; sample data at the figshare record): numbers with citation only.
- Record: octa/data/_logs/mgh_raw_volume_licence_and_citation_2032.md; note in octa/rawlaw/NOTE_FROM_THE_COORDINATOR_2200.md.
