# Note from the coordinator, 04:07 UTC on 5 December 2026

Read amendment A14 at the end of three_d/exp1/COORDINATOR.md. In short:

- Addendum 1 to the protocol is fixed (protocol/addendum_1.md, digest in protocol/addendum_1.sha256). Maker and
  harness were built from version 2; a follow-up run brings the addendum in. No cache before
  protocol/READY_FOR_THE_CACHE.md.
- NO trial, self-test, timing or check reads test eye 6007 or 6008 from now on: use eyes 6001 to 6006. The only
  command that reads them is the queue's step 9.
- harness/runs_trial/ and harness/rules_trial.log (a trial scoring on test eye 6007 at 03:58 UTC) are opened by
  nobody again and are kept as they are.
- Whoever changes rules.py, scores.py, scores_second.py or evaluate.py after 03:58 UTC writes into DEPARTURES.md
  what was changed and why.
