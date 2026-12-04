
**Version 3: which picture goes with which label** (D21 to D23; 3.9 has the slabs).

- A harness folder has **the slab of its test's pictures**. For `octa500_3m`, whose pictures are
  projections of the whole inner retina, that is the folder `<preset>__inner_retina` with the slab `all`,
  as the table has it (transfer check: trained on that slab instead of the superficial one, +11.8 (+8.6
  to +16.0) points in the rows and +3.5 (+2.5 to +4.9) at the graders' fraction, in every one of 16
  pairings; +0.9 with both marking equally much). A `__svc` folder carries no `labels/large`.
- `device` in `meta.json` is the name by which the harness knows the device of the preset
  (`Preset.device`); `labels` holds for each label folder one sentence with the record of its policy,
  its tag, and for `large` the state of its calibration: for which preset, slab and pixel size the cut
  was calibrated, on which state of the renderer (the digest of the preset with its forms, the version
  of the package) and on which eyes, or "not calibrated for these pictures: the cut is the start value
  of the specification" (6.7).
