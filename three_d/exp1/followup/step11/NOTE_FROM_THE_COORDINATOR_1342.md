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

## Added 15:51 UTC, 5 December 2026: for the second check of the one test more (the stage step11:check-again)

The worker of the session was restarted at 15:46 UTC and cut the first attempt at this stage three and a half minutes
after it began. What it left lies in followup/step11/check_again: names_in_the_digest_file.txt,
names_in_the_copy.txt, my_diff_of_the_test_file.diff, planted_faults_again_part_1.log and a folder work/ with a copy
of the tree. A RUN OF PLANTED FAULTS WAS CUT IN THAT FOLDER: a fault MAY STILL STAND in check_again/work/tree. Vouch
for nothing under check_again/work, move and delete nothing there, and make your own work copy in a new folder
(check_again/second) from followup/step11/tree. No process of the first attempt runs any more.
At 15:48 UTC the mended copy (followup/step11/tree/harness) had the 50 digests of digests_of_the_mend.txt (its own
SHA-256 dab947152a1af74ded7bbf6ba46ba4a59d4207a2f9463d3d0a9af28fc4dd2ecd) and the harness the 49 of
digests_before.txt. The training queue was not disturbed and runs. Say in your result that you were the second at
this stage and what of the first attempt you kept.

## Added 16:16 UTC, 5 December 2026: one test more, with runs of 4,000 steps in the made-up record; the last one

The second check (followup/step11/check_again.json, 16:13 UTC) gave the positive verdict and named one thing that its
rule did not ask: no made-up trained_out.json of the copy's test file has an at_4000 part, which the real file has
as soon as an arm was trained again, the only case in which the mend changes a run; two faults of its own making
that read at_4000 pass every test. The mend itself has neither fault. Decided:
6. The test that the second check wrote and tried (check_again/second/candidate) goes into the test file of the copy,
   and DEPARTURES.md of the copy gets a dated paragraph that names the two tests added since the_mend.diff. No line
   of code changes. Someone who added nothing checks it.
7. It is the LAST test added to the copy. A further planted fault that no test notices is listed and accepted in
   writing in the amendment that fixes the digests, unless it shows that the mend itself does something that the
   texts do not ask on a record that the queue can write.
The section above (15:51) was for an earlier stage. The folders check, check_again, one_test_more and
before_one_test_more are those of earlier stages: read, not changed.
