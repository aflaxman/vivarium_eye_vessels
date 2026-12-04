# Note from the coordinator, 23:29 UTC, 3 December: a disclosure for the test part of ROSE-1

The check of the trainings on simulated data (round2/judging/transfer/verify.md) found a file by its name:
`restricted/_sheets/rose1_test_01_05_08.png`, written on 2 December at 19:28 UTC, about an hour before the harness
and its splits existed. By its name it is a sheet of three images of the ROSE-1 TEST folder (01, 05 and 08). No log
says who made it; the time fits the first look at the archive when it arrived. The checker did not open it.

What this means for the protocol:
- The statement "the test folder of ROSE-1 was never opened" does not hold for these three images: they were drawn
  into one sheet, and an AI vision model may have looked at it once, before any split, rule or number existed.
- No record, fit, rule or training used them: the check found no test identifier in any of the 54 records, and the
  label rules were set on the training parts only.
- The final comparison on the test folder of ROSE-1 has to say this in one sentence, and should give its score with
  and without the images 01, 05 and 08.
- The sheet was moved to `restricted/_sheets/_test_part_do_not_open/` at the time of this note. Nobody opens it.

The same check discloses a slip of its own: it listed the 50 files of the OCTA-500 test folder for their format
(mode, size, data type); no pixel value was read.
