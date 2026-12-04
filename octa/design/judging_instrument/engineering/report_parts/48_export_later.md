### 4.8 Room for later

Same trials (`out/later_export.json`).

- **Another device.** A square Spectralis-like pattern (512 x 512 over 2.9 mm) ran and its labels fit. A Cirrus-like pattern (245 A-scans exported at 1024 px) ran, but the picture is 1024 x 1024 and the labels are 245 x 245 (980 on the fine grid): for every device whose export grid is not its acquisition grid (Zeiss exports 1024 px) the labels have to be resampled by the user. A new device needs, beyond the pattern, 24 background numbers, a display, speckle and smoothing fitted on its real exports; without real pictures there is nothing to start from, because the background is fitted, not derived.
- **A pattern with other numbers of A-scans and B-scans, unequal spacing, mean projection:** cannot be written down. The preset has one number `pixels`; the maximum over layers is written into `render`.
- **Another field.** One number. Outside the fovea the slab assignment by axis fails (section 4.1), and the pit profile is tied to the outline of the avascular zone.
- **Disease.**
  - Capillaries without flow: with the presets as fitted nothing changes (signal in the patch 0.366 before and after): `alpha0_per_ms` is `None` in all six, so speeds are not read and a lumen without flow is drawn at full brightness. With `alpha0_per_ms = 2` the signal in the patch falls from 0.33 to 0.17 and the visible label from 0.50 to 0.20 of the patch; the lumen label stays (0.252), and so does `policy_rose_thin` (0.106 before and after), which picks capillaries by width whatever the picture shows. There is no label "lumen without flow".
  - Slow flow (speeds x 0.2): no change as fitted; with `alpha0_per_ms = 2` the mean signal goes from 0.358 to 0.285. Switching the response on also changes the healthy picture (0.388 to 0.358), so the presets would have to be fitted again with it.
  - A microaneurysm as a segment of no length: drawn as a disc (signal 0.35 to 0.95), in the lumen label (0.94) and visible.
  - Oedema, thinning: would need the layer interface that is missing.
- **A volume as output.** None exists and none can be made: every step works on pictures of layers in the plane of the en face image. Slabs other than the three it knows (superficial, deep complex, both) need new layers and new fitted backgrounds.
