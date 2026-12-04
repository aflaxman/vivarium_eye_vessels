# The raw OCT volume of the fovea (figshare 30334420): licence and citation, corrected

Written 20:32 UTC, 3 December 2026 from a fresh read of the record and of the preprint's metadata.

- The figshare record (https://api.figshare.com/v2/articles/30334420, HTTP 200): title "OCTA mini-dataset: phase-unstable fovea";
  authors Tianhui Jie, Sebastian Ruiz Lopera, Brett E. Bouma, Néstor Uribe-Patarroyo (our earlier notes left out the first author);
  published 28 April 2026; one file, SampleData.zip, 1,949,110,409 bytes, md5 6117227a5ea08506c24bf45f6182ddb9.
- **Licence: the record states none** (its licence object is empty: value, name and url are null). The entry "MIT" in
  inventory_checked.md (lines 47 and 126) is NOT confirmed by the record; it probably belongs to the code of the method, not to
  the data. Until the authors state a licence, treat the volume as readable and not redistributable:
  numbers measured on it may be reported with its citation; no image, array or file derived from it goes into the repository, the
  package, a dataset or anything public.
- The record's description: "a cropped reconstructed OCT tomogram of the fovea using the entire spectrum (tomRaw.mat) and its
  respective background measurement (tomDark.mat)". It gives no acquisition parameters.
- The preprint: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. "Phase-noise tolerant fully-coherent optical coherence tomography
  angiography for high-contrast 3D microvasculature mapping." bioRxiv, 2 October 2026, doi:10.64898/2026.09.30.755749 (preprint
  licence CC BY-NC-ND). Title, authors and abstract were read through the bioRxiv API; the full text could not be opened
  (HTTP 429 twice at bioRxiv; HTTP 500 at Europe PMC, id PPR1333049, which lists no full text).
- So the scan geometry that the raw-data experiment assumed (5.35 um per A-line, 11.4 um per place; 9.2 degrees) is still an
  assumption from the file's shape and the size of the avascular zone, not a statement of the authors.

Added 21:26 UTC: one more attempt at the preprint's full text (the source XML, the full page, the PDF at bioRxiv: HTTP 429
each, with a wait of about 90 s asked for; Europe PMC full text: HTTP 500 twice). Left for another day: the requests
came in quick succession, which keeps the limit up. A single request after a pause of several minutes is the thing to try.

## Added 22:00 UTC: the preprint read (the owner supplied the PDF; it is kept under octa/data/_user_supplied/, which is never copied anywhere)

Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo, bioRxiv, posted 2 October 2026, doi:10.64898/2026.09.30.755749 (CC BY-NC-ND 4.0), sections 4.1 to 4.3 and the data statement:
- System: a custom wavelength-swept OCT (described in its reference 16, Braaf et al.), MEMS-VCSEL source with a bandwidth of 100 nm centred at 1040 nm (printed as "1040 um") and an A-line rate of 100 kHz, a polarisation-diverse receiver, 2048 wavenumber samples per A-line, the ophthalmic interface of a Spectralis OCT2 with eye tracking. Axial resolution: e^-2 diameter 8.1 um in air (FWHM 4.8 um in air, about 3.5 um in tissue). Lateral: diffraction-limited e^-2 diameter of 13 um for an eye of 16.7 mm focal length, "considering the double-pass confocal effect" (FWHM 7.7 um).
- The fovea data: 4 repetitions per B-scan location, 512 A-lines per B-scan, 240 locations, 2048 depth samples, 4.92 s (= 960 B-scans of 5.12 ms: the time between repeats is 5.12 ms), "Nyquist sampled in plane, half Nyquist sampled out of plane", field of view 9.2 x 9.2 degrees, "estimated at 5.5 x 5.5 mm2 for a 16.7 mm focal-length eye".
- THE TWO STATEMENTS OF THE FIELD DIFFER BY A FACTOR OF TWO: 9.2 degrees at 16.7 mm is 2.68 mm, not 5.5 mm. With 2.68 mm an A-line is 5.24 um and a location 11.2 um, which is Nyquist in plane and half Nyquist out of plane for a spot of 13 um, as the text says (and the optic-nerve-head data, 480 locations over the same angle, 5.6 um, "Nyquist sample both in-plane and out-of-plane"). With 5.5 mm an A-line would be 10.7 um and a location 22.9 um, which is neither. The raw-data experiment had taken 5.35 um and 11.4 um from the file's shape and the size of the pit and the avascular zone: 2 % above 5.24 and 11.2. So its assumption stands, now with the authors' angle and sampling statement behind it; lengths in its reports are at most 2 % long.
- Their split-spectrum comparison used 11 spectral bins of normalised bandwidth 0.28 (an effective averaging kernel of 6.2 voxels), the numbers of Gao et al.
- Data statement: "Data may be obtained from the authors upon reasonable request. Sample processing and test data are available at Code 1, Ref. [51] and Dataset 1, Ref. [52]" (52 is the figshare record). NO LICENCE is named for the data. The rule above stands: numbers with citation, nothing derived from the volume passed on.

## Added 22:41 UTC: the record read once more, as raw JSON

`https://api.figshare.com/v2/articles/30334420` answered HTTP 200; its field `license` is `{"value": null, "name": null, "url": null}`.
How the first inventory and its check came to read "MIT" for the item on 2 December is not known. The entries for the volume in
`inventory.md`, `_logs/inventory_head.md`, `_logs/final_table.md` and `_scripts/build_inventory.py` were corrected today (licence: none
stated; no picture and no redistribution). `inventory.json` was not regenerated and still holds the first entry: this note supersedes it.
