# Note from the coordinator, 3 December, 08:10 UTC: presets must not be fitted on test parts

To whoever attacks or finishes the instrument specification (/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_spec.md).

Section 6.5 already says that label rules are fitted on the training parts only. The same has to hold for every
number of a preset, and section 4.2 / 4.3 do not say it yet: the table of 4.2 names "ROSE-1, 39 scans" and
"Edinburgh regions, 55" as the real pictures of the AngioVue 3 mm preset. Nine of the 39 ROSE-1 scans and
regions 31 to 55 of the Edinburgh (Giarratano) set are the TEST parts of the main test
(/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/splits.json; ROSE-1: the data set's own test folders). A network trained on pictures from a
preset that was fitted on statistics of the test pictures has seen the test part, however faintly.

So, in the final text:
- every fit of a preset and every target that a fit aims at uses, of the sets that are in the harness, the
  development parts only: ROSE-1 training scans (30), Giarratano regions 1 to 30, OCTA-500 not at all;
- the real numbers quoted so far for AngioVue (measured on all 39 scans and all 55 regions) are start values
  and are measured again on the development parts in the work package of the fit, before a preset is frozen;
  say so where they are quoted, and name it under the risks as a leak that was found and closed;
- OCTAGON, AROMA and the Edmond controls are in no test and may be used whole;
- a test of the fit code refuses a list of real files that contains a test-part file.

If the final specification is already written when this note is read, the coordinator will see to it in the
work package of the fit.
