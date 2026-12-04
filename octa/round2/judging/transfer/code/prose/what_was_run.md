## What was run

The harness's command as it stands, development mode, U-Net, 2,000 steps, one thread, one training at a time
and never beside another (`code/run_queue.py`; `logs/queue.log`): `evaluate_simulated.py --set SET --tag SET
--nets unet --dev --seeds S --tests TEST`, the tag being the name of the set. Sets: the 26 of
`round2/judging/sets/`, unchanged (their checksums before and after: `out/check_untouched.json`).

| block | trainings | what |
|---|---|---|
| Q1, the slab | 8 per seed | `r2_<design>_loss_inner` and `r2_<design>_loss_svc` on `octa500_3m`, all four designs |
| Q2, the pattern | 8 per seed | `r2_<design>_loss_svc` on `rose1_svc` and on `giarratano` (the inner sets on OCTA-500 are those of Q1) |
| Q3, the form | 6 per seed | `r2_{units,sprouts}_all_inner` on `octa500_3m`; `r2_{units,sprouts}_all_svc` on `rose1_svc` and `giarratano` |
| Q4, the label | 2 per seed | `r2_{units,sprouts}_loss_inner_large2` on `octa500_3m` |
| Q5, the renderer | 1 per seed | `r2_units_all_svc` on `octa500_3m`: the form nearest to the pilot's instruments on the slab the pilot trained on; everything else of Q5 is in Q1 to Q3 and Q6 |
| Q6, the deep slab | 4, seed 0 only | `r2_<design>_loss_dvc` on `rose1_dvc` |

Order (`code/run_queue.py`, `jobs()`; the log says when and why it was changed): the Q1 pairs of units and
sprouts with seed 0, the second training of the Q1 pair of units, then within each seed OCTA-500 first (the
test that says most about a simulator), ROSE-1 superficial second and Giarratano third; the deep sets after the
second seed on OCTA-500; last the six trainings that the answers need least (the superficial sets of lobules
and fitted on OCTA-500, and the one set that only Q5 needs). This departs from "seed 0 first for all, then seed
1" so that a stop on the way would still have answered the first questions with two trainings.

Two people ran it. The first (16:29 to 18:44 UTC) wrote the queue, the readings and the report and got 8
trainings through in 130 minutes, because the queue waited for a load average of 4 or less on a machine that
other experiments kept at 5 to 9. The second took over at 18:45 with the rule changed by the coordinator (no
wait for the load; this test first) and ran the rest back to back. State when this was written:
[[R['queue']['trainings_with_a_record']]] of [[R['queue']['trainings_planned']]] trainings have a record;
[[len(R['queue']['failed'])]] failed; [[R['queue']['cpu_min']|.0f]] minutes of CPU for the trainings
([[R['queue']['wall_min']|.0f]] of wall time), [[R['queue']['post_steps_cpu_min']|.0f]] minutes for reading the
networks again; largest process [[R['queue']['largest_process_mb']|.0f]] MB. Every record was made from the set
it names as that set is now, by 2,000 steps on 87 pictures with the threshold from 9, and scored on exactly the
development part of its test (`code/check_records.py`, `out/check_records.json`).

The bar beside every set is the harness's own (`eval/results_dev.md`): the best of two tuned filters, the null
set (random curves without anatomy), the earlier public simulator (Kreitner et al. 2024) and, on OCTA-500, the
earlier simulator's pictures with stroke labels. No new training was made for the bar; its saved networks were
read again like the others. The pilot's rows of round 1 units (`pilot_units_*`) stand in the tables for Q5.
