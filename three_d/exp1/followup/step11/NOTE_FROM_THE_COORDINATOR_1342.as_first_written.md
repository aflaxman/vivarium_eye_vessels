# Note from the coordinator, 13:42 UTC, 5 December 2026: a mend of step 11, prepared in a copy

Found today by four hands apart from each other (two readers of the format of the reading, both makers of the
reading), and read in the code by the coordinator (run_queue.steps_of_the_three_seeds; DEPARTURES.md, point 66):
step 11 as built trains seeds 3 and 4 of an arm with 4,000 steps where the arm was trained again for ANY of its
readings. A row whose own arms were all trained out is read at 2,000 steps (protocol 4.2; queue, step 7b). If such
a row calls seeds 3 and 4 while one of its arms was trained again for another row, the runs it needs are never made,
and the row cannot be read on five seeds as the protocol asks (section 5; addendum 1, A.15, point 3; addendum 2,
section 4, point 4).

Decided:
1. The harness under harness/ is NOT changed while the queue runs, by anybody.
2. Step 11 is mended in a copy (followup/step11/harness_mended) so that seeds 3 and 4 of an arm are trained and
   scored at the steps at which each row that called them is read. Nothing else changes: steps 1 to 10 stay the code
   they were.
3. Someone who did not build the mend checks it. Its files are fixed by SHA-256 in an amendment BEFORE any score of
   a test eye has been read by anybody.
4. The coordinator puts the mended files in the harness's place only if a row needs them (a row read at 2,000 steps
   calls seeds 3 and 4 and one of its arms was trained again), and only when no process of the harness runs. If no
   row needs them, the harness stays as it was gated.
5. Until then the reading says of such a row that its seeds 3 and 4 cannot be trained at the steps of the row as the
   queue was built; the amendment on the format of the reading (A26) has the words.
