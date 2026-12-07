# Experiment 3D-1: what the coordinator decided of the judge's plan (written 00:34 UTC, 5 December 2026)

The plan is the judge's (three_d/results_from_journal.json, key "judge:plan": verdict, the_plan, steps,
decisions_for_the_owner, not_settled, both lists of weaknesses). It is adopted for its steps 2 to 5 (decision D28
of the experiment log) with the amendments below. Where an amendment and the plan differ, the amendment holds.
The owner has not answered any of the plan's ten questions yet: every default of the plan ("if you do not
answer") is in force.

A1. THE POSITIVE CLASS OF THE LUMEN SCORES. The plan's score L counts "voxels that are at least half lumen by
    volume". On voxels of about 10 x 10 x 12.5 um that leaves out every capillary: a centred lumen of 6 um
    fills 23 % of such a voxel (pi d^2 / (4 a c)), and half is reached only from about 9 um. A 3D test whose
    main score has no capillary in it would repeat in depth what the owner found too narrow in 2D. The
    protocol states the positive class so that capillaries are in it, shows by a count on simulated fields
    which share of the capillary length and of each bed has positive voxels under the definition chosen and
    under at least two others, and reports wide vessels and capillaries apart wherever a score mixes them.
A2. THE EYES. Stage S uses the eight prototype eyes 6001 to 6008 (3 mm at the fovea; files
    octa/round3/combined/networks/eye600N_3mm_fovea*, read through scene.legacy_network). They are the round 3
    prototype's networks, not the package's (the port is not merged), and their flow is not solved (no speed).
    Every report says so where a number stands.
A3. THE NOTICE. The preset angiovue_3mm is one of three under a non-commercial notice of its own (decision
    D26). Numbers made with it may be reported. No picture, array or label rendered with it goes into anything
    meant for the owner or for the public; a picture for the owner is made with a preset that is not under
    the notice (plex_3mm, plex_6mm, angiovue_6mm_hd).
A4. NO TRAINING QUEUE IS STARTED by the run that builds and gates. The coordinator starts stage S after the
    gate, when the processors are free.
A5. REAL DATA. Stage S reads nothing real: no picture, array, profile or label of any real data set. The
    stage R part of the protocol is written from what pages say (key "verify:sources" of the results file)
    and marks every assumption about the files of OCTA-500 as "to settle on arrival", with a procedure that is
    fixed now and looks at named training eyes only (never 10451 to 10500). Nothing of OCTA-500 fits or sets
    a number of the simulation (decision D18 of the instrument's specification).
A6. THE FAULTS OF DEPTH IN THE EYES. A voxel label carries as truth what the network holds, faults included
    (capillaries_spec_v3.md, 9.0, entry 14, last bullet: a drawn vessel with its wall below the inner retina
    away from the fovea; a share of the nerve fibre bed below its layer on the nerve head; a share of the
    intermediate bed outside its thickness; superficial and intermediate capillaries through each other).
    Whoever draws the truth counts them in the eight fields (voxels claimed by two vessels, lumen outside the
    layers its bed belongs to, joints a few nanometres apart) and reports the counts. Nothing is mended here.
A7. THE ARM WITHOUT ANATOMY (random tubes) uses nothing of any real data and nothing of an eye's network but
    the distributions the protocol names (calibres, depths, length per volume).
A8. DISK AND MACHINE. The whole experiment stays under 0.5 GB. Four processors are shared with three other
    runs: compute under nice 15, at most two threads, changed code and large fields under
    ( ulimit -v 6000000; timeout 300 ... ) or a stated longer timeout. Nothing is killed that is not one's own.
A9. THE SOURCE. The instrument is read from three_d/exp1/src_octa (a read-only snapshot of the branch
    wip/octa-instrument at f02855b; PYTHONPATH=.../three_d/exp1/src_octa/src; python /opt/vev/bin/python). It
    is not changed. PyTorch is in octa/eval/venv/bin/python (2.15, processor only); volumes are passed to it
    as arrays in files.

## Added 01:20 UTC, 5 December 2026, after the last 2D experiment (E35) was read and checked

A10. WHAT E35 TAUGHT ABOUT TRAINING FROM SCRATCH (octa/eval/FOR_THE_FINAL_COMPARISON.md, items 19 to 30; they are
    words about method, and hold no score of a test part). In E35 a comparison of a pre-trained start with training
    from scratch could not be read, because the from-scratch arm was not trained out and its best rate differed with
    the size of the network. So, wherever a reading of 3D-1 holds a start from a trained network against training
    from scratch (stage R, reading R3) or holds two arms against each other after training:
    - the from-scratch arm has a rate and a number of steps of its own, fixed by a rule that is written now and that
      reads the training side only (the loss on the volumes it is trained on, never a score on validation or test
      eyes), and more than one initialisation;
    - 'trained out' is asked of EVERY arm from which a difference is read, the pre-trained ones too (the same arm with
      twice the steps beside it), at every rate that is read, with the line fixed now;
    - a difference between two kinds of start is read at each rate, and gets one word only where the rates agree;
      otherwise the word is 'it depends on the rate', with both numbers;
    - beside every word that rests on draws of the labelled volumes stands the word without each draw, and beside
      'no difference shown' what would have been caught nine times in ten by the spread that was measured;
    - a rule that holds one mean against a fraction of another gives the second its own interval;
    - kinds of training data that are compared are matched in the number of volumes, the label rule and the grid
      before a difference is called a difference of anatomy (arm N against arm R).
    The reader who attacks the protocol holds it against this list; its author answers each point.
A11. WHO RAN BESIDE A JOB. Every process of this experiment that loads PyTorch appends one line (time by the clock,
    process number, what it is) to three_d/exp1/torch_processes.log before it computes, so that the reader of a
    queue can tell what ran beside a job. In E35 a neighbour beside one training could be traced by nobody.

## Added 02:11 UTC, 5 December 2026: the raw research volume reads three assumed ranges otherwise (not yet verified)

A12. THE RANGES OF THE FAMILIES ARE PARAMETERS, AND ADDENDA HOLD. A measurement on the one raw research volume
    (three_d/depth_forms/measure/depth_forms.md; numbers only; data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N, figshare 2026, doi:10.6084/m9.figshare.30334420.v1; a custom 1040 nm system, not a clinical device; its
    second, independent derivation is running and nothing of it is settled yet) reads three of the protocol's assumed
    ranges otherwise:
    - the tail under a vessel, divided by the structure signal, hardly fades in the first 100 um: fade length 340 to
      620 um under vessels of 15 to 35 um and 0.8 to 1.6 mm or none under wider ones (the protocol: 15 to 400 um, or
      none with probability 0.2; the fixed family 100 um);
    - the noise of static tissue is NOT new from one depth sample of 12.5 um to the next for a spectrum split in four,
      the family of the first planned device: rank correlation 0.53 to 0.83 inside a zone, falling with distance (from 0.67 to 0.13 over one to four samples), where the families draw every sample anew and check C2 allows at most
      0.5 (the stack as built has 0.86 to 0.99);
    - the signal of a capillary along depth is about 32 um wide for a spectrum split in four on this system (its
      band is 22 um; the protocol: 9 to 27 um); 12 to 21 um for the other kinds of angiography value.
    So, for whoever builds the volume maker, the harness and the gate:
    (1) every range and every bound of a family and of the checks C1 to C4 stands in ONE table of the volume maker
        (a file of numbers that the code reads), with the protocol's numbers as they are fixed; no number of a family
        is written into the code a second time;
    (2) the noise of a family has one more parameter, the correlation of its pattern between neighbouring depth
        samples, with a length over which it falls; 0 is the protocol's noise (every sample drawn anew) and is the
        value in the table until an addendum says otherwise; the largest value over a zone keeps the chain's law at
        every value of it;
    (3) addenda to the protocol lie beside it as addendum_1.md, addendum_2.md ... each with its own digest file.
        Whoever builds, makes the cache of volumes or gates reads them after the protocol, in order; where an
        addendum and the protocol differ, the addendum holds; the cache of volumes is made only after the
        coordinator has said in three_d/exp1/protocol/READY_FOR_THE_CACHE.md which addenda are in force (the file
        names them with their digests; while it is absent, build and test on a few volumes and make no cache);
    (4) nothing of the raw volume but the numbers above is used, and they set ranges of assumed forms only: no
        number of a preset of the instrument moves (decision D20 of its specification).

## Added 03:41 UTC, 5 December 2026: the volume maker is built; what it found in the checks, and which noise rule is built

A13. TO THE STAGE THAT FIXES ADDENDUM 1, TO WHOEVER BUILDS THE HARNESS, AND TO THE GATE. The second builder of the
    volume maker returned at 03:33 UTC (its account: three_d/exp1/volumes/DEPARTURES.md and README.md; its result
    in full: three_d/exp1/volumes_result_from_journal.json; the writer's result for the draft of addendum 1:
    three_d/exp1/protocol/addendum_work/write_result_from_journal.json). It built from version 2 of the protocol;
    no addendum was in force. Four things of it need the protocol's word, and addendum 1 gives it:
    (1) C3 DOES NOT FAIL THE STACK AS BUILT ON THIS GRID, though 2.7 has the gate ask that 'as built' fails C1 to
        C4, and the draft of addendum 1 repeats that demand (its B.6 and E.3). As worded, 'as built' passes C3 in 7
        of 8 eyes at scan 0, the gate's eye 6006 among them (0.322 against 0.120; volumes/as_built_c3.py and
        as_built_c3_eight_eyes_q0.json): the 16 samples end at 200 um and the outer noise zone ends at 183 to 212 um,
        so no whole sample is without noise. Voxel by voxel the fault is there: below the zones 95 to 97 % of the
        voxels have a noise of exactly 0 as built and none in the formed families. DECIDED: C3 gets a second half
        that reads the voxels below the zones (the share with a noise of exactly 0; the check prints it already),
        and the gate asks 'as built' to fail C3 by that half. The addendum sets the limit and says on what it rests.
        A check that 'as built' cannot fail on this grid is not left in the gate's list as if it could.
    (2) C1 AS WORDED LETS THE STACK AS BUILT PASS IN ONE EYE (6007, scan 0: 0.942 against 0.95), because every pair
        of samples there holds voxels with a new source; in the gate's eye 6006 it fails as asked (1.000). Where the
        tail stands above the flow in both samples the grain correlates 0.997 or more as built in all eight eyes
        and 0.31 to 0.88 in the formed families. DECIDED: the addendum restates C1 on those voxels (or says, with a
        measurement, why the worded form is kept), so that the check reads the same in every eye.
    (3) C1 HAS LITTLE ROOM AT THE LONG END OF THE GRAIN: with G = 40 um the worded C1 reads 0.913 to 0.943 against
        0.95 in the random and the held family (eye 6001; volumes/corners.py, corners_eye6001_q0.json). The draft
        leaves G's range at 5 to 40 um, so nothing crosses the limit today. The addendum says what C1 reads at
        that corner in the form it fixes, and that a family whose draw fails a check is a fault of the range, not
        of the draw.
    (4) THREE READINGS OF THE CHECKS ARE THE BUILDER'S, and the addendum confirms or corrects each: C3's 'fullest
        sample of the inner zone' read as the fullest of the samples whose centre lies in the inner zone at more
        than half of the A-scans; C4 read in two forms that must both pass, with 'added to a threshold' read as 'a
        marked voxel is not called lumen, the level searched again'; the noise-free tail t taken as the mean of
        the two volumes, smoothed like T.
    THE NOISE ALONG DEPTH: the rule of the draft's B.5 is the one to build (two numbers r and p of a scan, the
    correlation r^(d^p) of the normal numbers of two samples d apart, the largest over a zone equal to the chain's
    zone noise A-scan by A-scan). The shared-window form that the volume maker's table holds under noise_corr and
    noise_corr_length_um is not built: it keeps the zone's law too and never makes samples opposed, but it makes a
    single sample's noise much brighter (the share above 0 from 0.43 to 0.71 at the measured correlation, against
    0.47 by B.5), and no measurement says how bright one sample's noise is, so the rule that moves an unmeasured
    thing least is taken. Its price is declared with it: samples three and four apart come out slightly opposed
    (-0.02 to -0.13 at the fixed family's numbers) where real noise has +0.04 to +0.17. If the reader of the draft
    shows that B.5 breaks a reading, the stage that fixes decides between a mended B.5 and the window form and
    says why; either way the table of the volume maker gets ONE form, and the other key is removed.
    FOR THE HARNESS AND THE GATE: until three_d/exp1/protocol/addendum_1.md stands with its digest file, version 2
    is what is built and tested, on a few volumes, and no cache is made (A12). Once it stands, a follow-up run
    brings its numbers into the maker's table and its rows into the harness, and the gate runs after that.

## Added 04:07 UTC, 5 December 2026: addendum 1 is fixed; the test eyes were read once in a trial; what holds from here

A14. ADDENDUM 1 IS IN FORCE AS A TEXT, AND THE TEST EYES ARE READ BY ONE COMMAND ONLY.
    (1) protocol/addendum_1.md was fixed at 04:02:22 UTC (SHA-256
        be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e; digest file protocol/addendum_1.sha256;
        it belongs to protocol.md 6350e127...df6ba4). Its section E is what a builder works from. Maker and harness
        were built from version 2 and do not hold it yet; a follow-up run brings it in. No cache of volumes is
        made before protocol/READY_FOR_THE_CACHE.md stands, which only the coordinator writes, and it is written
        only when maker and harness hold the addendum and a reader who built neither has said so.
    (2) THE TEST EYES WERE READ IN A TRIAL. By three_d/exp1/torch_processes.log the builder of the harness scored a
        network of 20 steps (evaluate.py test runs_trial/R_s0_20 --fields 6007 --scans 0 --main-only, 03:58:07 UTC)
        and the rules (rules.py test --fields 6007 --scans 0, 03:58:46 UTC) on scan 0 of test eye 6007, to try its
        code. The protocol reads the test eyes once, after all trainings (section 2.2, section 6 step 9). A network
        of 20 steps says nothing, and the rules have no number left to set once their levels stand on eye 6006;
        but the rule is a rule of form, so:
        - NOBODY OPENS harness/runs_trial/ OR harness/rules_trial.log AGAIN, the gate and every later builder and
          reader included; they are kept as they are, for the record, and named in the report;
        - from now on NO trial, self-test, timing or check reads eye 6007 or 6008 in any family: trials use eyes
          6001 to 6006. The only command that reads them is the queue's step 9;
        - the gate looks through torch_processes.log and the harness's scripts for every read of a test eye and
          lists each in gate/gate.json; a read other than the two above and the queue's step 9 is a fault;
        - whoever changes rules.py, scores.py, scores_second.py or evaluate.py after 03:58 UTC says in DEPARTURES.md
          what was changed and why, so that a reader can see that no change follows a number of the trial;
        - the report of the experiment says all of this in its section on what was not as planned
          (three_d/exp1/DISCLOSURES.md, item 1).
    (3) The noise rule, C1, C2 and C3 as the addendum has them were computed on no made volume yet (the addendum's
        own list of what was not checked). The follow-up run computes them on made volumes of eyes 6001 to 6006,
        and the gate again on eye 6006; a family that fails a check there is a fault of a range and is settled by
        addendum 2 BEFORE the cache, never by drawing again.
    (4) One wording fault is known in the fixed text (B.3, row 'm, random': the two numbers given for m = 0.3 hold
        for c from 37.5 to 100 um, not over the whole range of c). It changes no range and no rule; it is listed
        in DISCLOSURES.md, item 2, and goes into an addendum 2 if one is written for another reason.

## Added 04:42 UTC, 5 December 2026: the harness is built; the disk bound, the priority of the trainings

A15. (1) THE EXPERIMENT MAY HOLD 1.0 GB, not the 0.5 GB of A8. The harness's builder counted 500 to 620 MB for the
        cache of 222 volumes (about 335 MB), the answers of every run (95 to 207 MB), the rules' answers (24 MB),
        the weights (12 MB) and what is there (37 MB at 04:39 UTC). Nothing is dropped to fit. The queue's guard
        (it stopped before a job at 470 MB) reads its bound from ONE place and stops at 950 MB; the copies
        volumes_before_addendum_1 and harness_before_addendum_1 count towards it, so they hold code and number
        files only. The machine's own floor stands: 8 GB of disk stay free; whoever is about to write more than
        50 MB looks with df first and stops if less than 8.3 GB are free, and says so.
    (2) THE TRAININGS RUN AT NICE 5 WITH TWO THREADS, every other job of the experiment at nice 15. The protocol's
        'nice 15' (section 6) says how the machine is shared and no result depends on it; DISCLOSURES.md, item 6,
        names it. One training at a time, as the protocol has it.
    (3) THE HARNESS ALREADY HOLDS PARTS OF ADDENDUM 1: its builder read parts A, C, D and E while it built and
        brought in arm R0, the 222 volumes, the kind loss over shown class voxels, the rate e and U in bands by
        both scorers, the prior by sample, the commoner kind, the floors of P, the cuts with R0 and budget.txt
        (harness/DEPARTURES.md, parts 0a, 0b and C; its result in full: three_d/exp1/harness_result_from_journal.json).
        It did not read part B, F or G, and holds nothing of the volume maker's side (E.2, E.3, the family
        random_notail). The second pass holds what it did against E.4 to E.6 line by line and finishes the rest.
    (4) THE HOURS. By the harness's own timing a 3D step costs 0.33 s on a machine at load 4 and 1.9 s at load 6.6:
        the queue is 7 hours on a quiet machine and 36 hours under the load of this night. The queue is started
        when the other runs of the project have ended or are few, and no budget is written (nothing is cut)
        unless the coordinator writes harness/budget.txt before the start.
    (5) THE READING OF THE SCORES IS NOT PART OF THE HARNESS (S1 to S5, the words, what a 'no' would have caught,
        the report). It is written twice by separate code while the queue runs, from section 5 of the protocol as
        the addendum has it, and tried on planted records; it sees no score before the freeze of section 6.

## Added 05:45 UTC, 5 December 2026: the draft of addendum 2 asks five things of the coordinator

A16. TO WHOEVER READS THE DRAFT OF ADDENDUM 2 AND TO WHOEVER FIXES IT (the draft: protocol/addendum_work2/
    addendum_2_draft.md; its writer's result in full: followup/addendum2_draft.json, key not_settled). Decided by
    what the protocol's sections intend; no score exists and none was looked at:
    (1) THE RATE e OF S3 IS CORRECTED as the draft's 6.3 has it. Its writer showed that the second part of e, as
        addendum 1 words it, is the rims of vessels and not empty voxels (eye 6006, held scan 0: inside the mask
        of 3.4 all 4,463 such voxels lie beside a class voxel and 95 % hold lumen), so that the word 'shortcut'
        could be earned by thinner marks alone. The corrected rate (voxels with no class voxel within two voxels;
        for U the first part inside the mask and the second in the whole volume) is the one that decides the word;
        the rate as addendum 1 worded it keeps a name of its own and is printed beside. The word is a claim
        against the control arm and for the project's story, so the form that is harder to earn is the rule.
    (2) K2 WITHOUT THE LARGEST VESSEL is as the draft's 1.5 rules it (the pixels of the first form less every
        pixel whose A-scan holds a voxel of the largest artery run or the largest vein run of its eye), against
        the reading as built. Both scorers change, and the numbers worked by hand in the self-tests are worked
        again by someone who does not look at what the code gives.
    (3) THE WORD 'ANATOMY' NEEDS BOTH COUNTS inside the 10 % of section 2.8: the mean over the tube fields 7001 to
        7006 and the mean over the five that train arm N (7001 to 7005), each against the mean of the five
        training eyes, counted by the gate in the truth files of the whole cache before any training. THE RULE BY
        WHICH TUBE FIELDS ARE DRAWN (2.8: length in eight groups) IS NOT CHANGED, although one field is known to
        lie 10.6 % above: a field is not drawn again because a count fell on the wrong side of a bound. If either
        count lies outside, the report says 'tubes with so many more lumen voxels' wherever it would say
        'anatomy', as 2.8 has it.
    (4) NOBODY READS A SCORE ON THE THRESHOLD FIELDS BEFORE THE FREEZE (the draft's section 4, point 5): taken.
        The queue sets its thresholds there by itself; what a person may see before the freeze is that a job ran,
        its time, its loss on the training side and the word 'trained out'.
    (5) C2 (c) AND THE MEND OF THE CUT SAMPLE. Addendum 1 says in B.5 that the largest noise over a zone is the
        chain's zone noise, A-scan by A-scan, at every r and p; one of its three late mends (the sample that the
        lower border cuts has one count and takes part in the zone with it) may have broken that for C2 (c) as it
        is read (the writer's later probe: 0.87 to 0.91 of the chain's mean in one case). THE IDENTITY IS THE
        RULE: the samples over which the zone's largest Y is taken and the samples over which C2 (c) reads the
        largest are one and the same set, by construction. Addendum 2 says which set, in the way that changes the
        fewest sentences of B.5 and B.6, and the maker is built to it. Which reading lets a made volume pass
        decides nothing; with the identity held by construction a formed family outside the 10 % of (c) is a fault
        of the code.
    (6) THE LENGTH. Addendum 2 is cut to what a builder and a reader of the report need: a rule in a sentence or
        two, the reason in one more; reasons that harness/DEPARTURES.md already holds are named by their point,
        not repeated. What follows a disagreement of the two scorers or of the two makings of the reading stays
        the coordinator's written decision at that time; no budget of hours is written.

## Added 06:16 UTC, 5 December 2026: the maker holds addendum 1; what its second pass asks, and A16 point 5 taken back

A17. TO WHOEVER READS THE CODE, READS OR FIXES ADDENDUM 2, MENDS, AND GATES. The maker's second pass returned at
    06:05 UTC (in full: followup/maker.json; key for_the_coordinator, ten points). On made volumes of eyes 6001 to
    6006 the formed families and the scans without tails pass C1 to C4 in every scan, and the stack as built fails
    C1, C2, C3 (by its second half) and C4 in every scan. Decided:
    (1) A16, POINT 5, IS TAKEN BACK. I asked for one set of samples before I knew what the maker met. In addendum 1
        as fixed there are two sets and both have a reason: a zone's largest value is taken over the samples that
        take part in the zone (any overlap, and the sample that the lower border cuts), and there the identity of
        B.5 holds to the last bit (a test of the maker); C2 (c) reads the composed noise, one value a voxel, over
        the samples whose centre lies in the zone, which is what a user of the volume has, and reads 0.937 to
        0.975 of the chain's mean for the outer zone and 1.017 to 1.038 for the inner (22 fixed and random scans
        with r above 0, and the corner r = 0.9, p = 1.75 on eye 6001), inside its 10 %. NEITHER THE RULE NOR THE
        CHECK CHANGES. Addendum 2 says in two or three sentences what each set is, why they differ (a sample at a
        border holds the larger of two parts; the outer zone's largest part lies in a sample centred outside the
        zone in 5 to 12 % of the A-scans), and the numbers. Before it is fixed, the corner r = 0.9, p = 1.75 is
        also made on eyes 6002 to 6005 (one scan each, fixed numbers otherwise) and C2 (c) read there: the reader
        of the code or the stage that mends does it and writes the four numbers into its result. If one lies
        outside the 10 %, nothing is tuned and nothing drawn again: addendum 2 then bounds what C2 (c) asks of a
        scan outside the gate's eye by what the border geometry gives, with the count that shows it.
    (2) A SCAN WITH r = 0 IS VERSION 2'S RULE ITSELF, to the byte of the old maker (as built, and a test holds it):
        one value a voxel from the zone of its centre, the border sample with its own zone's part, no value of the
        inner zone where it has no thickness. Addendum 2 says so in one sentence and names what that leaves (the
        pit's A-scans, 0 to 292 a field, carry no inner noise in such a scan).
    (3) AN ERRATUM for addendum 2: B.5's '1.38 a full sample' for the count below the zone on eye 6006 is 1.328 by
        the rule as written (median thickness 84.53 um). No range and no bound depends on it.
    (4) THE GATE ALSO READS A SCAN WITH r = 0. The gate's eye 6006 draws none, though a fifth of all random and
        held scans have it. Addendum 2 adds to the gate: C1 to C4 on the first random and on the first held scan
        with r = 0 in the order of the cache's list among eyes 6001 to 6005.
    (5) THE SCANS WITHOUT TAILS teach arm R0 a tail label of 0 in every voxel (their tail bits are all 0): as
        built, and addendum 2 says it in one sentence.
    (6) PRINTED, WITH NO RULE: in the fixed family 0.22 to 0.24 of the gathered signal lies in sources that throw
        no tail (0.11 with version 2's narrower shape; 0.02 to 0.24 in the random family). The gate prints it and
        the report names it among the limits of the assumed forms. Nothing changes.
    (7) THE ORDER BEFORE THE CACHE: the maker's table names every addendum in force; then the gate; then the
        coordinator's READY_FOR_THE_CACHE.md; then the cache. Naming an addendum changes the maker's digest, which
        every volume carries.

## Added 06:50 UTC, 5 December 2026: the harness holds addendum 1; what its second pass asks

A18. TO WHOEVER READS THE CODE, READS OR FIXES ADDENDUM 2, BRINGS IT IN, AND GATES. The harness's second pass
    returned at 06:48 UTC (in full: followup/harness.json; key for_the_coordinator, nine points). Its gate on a few
    volumes passes all fourteen steps, the step with C1 to C5 and the tie to the cache among them. Decided:
    (1) THE THREE CHANGES OF SCORES that the draft of addendum 2 and amendment A16 name (the corrected rate e of S3;
        K2 without the largest vessel; equal answers as one step in the score without a threshold) are built by
        the stage that brings addendum 2 in, once it is fixed, in BOTH scorers and in the numbers worked by hand,
        and nowhere before. First a copy of every scoring file as it stands with its SHA-256 (the harness's pass
        left the digests in followup/work/harness_pass); then the change, each with its line in
        harness/DEPARTURES.md. The gate then plants cases of its own for exactly these three and holds both
        scorers against numbers that it works by hand.
    (2) WHEN THE TWO SCORERS DISAGREE: 'one has a number where the other has none' counts both ways (the harness
        as built counts it one way). Addendum 2 says so in one sentence and the stage that brings it in builds it.
    (3) THE SCANS WITHOUT TAILS ARE PRINTED AND NOT ASKED in the gate's checks, as built: their noise is that of
        the random scan to the bit, so C2 and C3 are asked there, and C1 and C4 have no tail to read. Addendum 2
        says it in one sentence.
    (4) THE READING: the command that prints scores refuses unless harness/reading.sha256 stands, and the freeze
        takes that digest; both are built with addendum 2. Step 11 (seeds 3 and 4) stays the coordinator's, by the
        queue's own commands, as the draft has it.
    (5) THE WORD 'ANATOMY' will probably not be earned (tube fields 7001 and 7006 lie 10.6 and 11.4 % above the
        eyes' mean). A16, point 3, stands: the fields are not drawn again; the gate counts all six on the whole
        cache and the report takes the words of section 2.8.
    (6) THE DISK. I keep at least 10 GB free before the cache is made, by clearing old scratch of merged work that
        is none of this experiment's (2.8 GB went at 06:49 UTC). harness/cache_few_version_2 (version 2's five
        volumes, read by nothing) may be removed by whoever next changes the harness, with a line saying so.

## Added 07:21 UTC, 5 December 2026: the reader of the draft of addendum 2 has spoken; the coordinator's choices

A19. TO WHOEVER FIXES ADDENDUM 2, BRINGS IT IN, AND GATES. The reader of the draft returned at 07:19 UTC (in full:
    followup/addendum2_attack.json; 16 findings, 7 of them 'weakens a reading', none 'breaks a reading'). It read
    C2 (c) at the corner r = 0.9, p = 1.75 on eyes 6002 to 6005 (0.9328 to 0.9645, inside the 10 %), which answers
    A17, point 1, for the eyes. Its fixes are taken as it proposes them unless a point below says otherwise.
    Chosen, each by what makes a word that the project hopes for harder to earn, and none by a score:
    (1) THE 2D REFERENCES ARE TAUGHT THEIR PROJECTED LABELS AT EVERY PIXEL (finding 3, its first way): the answers
        'large' and 'capillary' of a reference are also held against their 2D labels at every pixel, by the loss
        the reader names. A reference that is taught less than it is scored on makes S5 easier for the project's
        arm; the stronger reference is the rule. The stage that brings addendum 2 in builds it in the training of
        the two references, with tests, and shows 'twice the same' for a reference again.
    (2) 'CUT TO 30 TO 600 um' STAYS A CLIP, as built (finding 4). In the protocol's own use 'cut' is a clip (the cut
        at zero), the builder read it so before any count existed, and the other reading (draw again until inside)
        would give fewer and longer tubes and so move the count that decides the word 'anatomy' after that count
        was seen to lie outside. The rule is not changed for that. Addendum 2 says what the clip does (18 % of the
        drawn lengths are 30 um; 24 % of the tubes of field 7001 after the shortening in depth), and the report
        gives beside S4 the number of tubes a field and the share at 30 um, and says that a pass of S4 is a pass
        against short random tubes.
    (3) THE READING IS FIXED BEFORE THE TEST EYES ARE READ (finding 5): harness/reading.sha256 stands before the
        first job of step 9 starts, the queue refuses that job without it, and the freeze takes its digest. The
        two makings of the reading are therefore written and tried on made-up records while steps 1 to 8 run.
    (4) A DIFFERENCE BETWEEN THE TWO MAKINGS IS DECIDED BLIND (finding 6), as the reader words it: first only
        whether the two agree, row by row; where they differ, the coordinator decides in writing from the names of
        what differs and from made-up records, before any score or word is printed.
    (5) NO CUT BY HAND (finding 7): the queue writes at its first start whether harness/budget.txt stood, and its
        number; a budget that appears or changes later is refused; the option to cut by hand goes. No budget will
        be written (A15), so nothing is cut; a queue that cannot end in one go is stopped after a job and started
        again.
    (6) THE TWO SCORERS ARE HELD AGAINST EACH OTHER ON THE THRESHOLD FIELDS BEFORE STEP 9 (finding 9), and the
        queue does not read the test eyes while they disagree. 'One has a number where the other has none' is
        worded as finding 8 has it, and the harness gives the runs of K beside a 2D answer too.
    (7) 'HARDER' IS SAID ONCE, as finding 10 has it, with its second sentence: where two readings give 'fail' and
        'not decided', the word is 'not decided' and the report gives both. The arms of a reading (finding 11) and
        what counts as a read of a test eye (finding 12) are taken as proposed.
    (8) THE RATE e IS COUNTED SAMPLE BY SAMPLE (finding 1), and C2 (c) IS ASKED OF THE SCANS THAT THE GATE READS
        and printed, not asked, in a tube field, with the geometry that explains it (finding 2: one drawn training
        scan of arm N reads 0.8975 because the flat lower border of the outer zone lies 1.1 um into the last
        sample). Neither the noise rule nor a range changes, and no scan is drawn again.

## Added 07:51 UTC, 5 December 2026: the reader of the code has spoken; what is the coordinator's of its findings

A20. TO WHOEVER MENDS, FIXES ADDENDUM 2, BRINGS IT IN, AND GATES. The reader of the code returned at 07:45 UTC (in
    full: followup/reader.json): maker and harness hold section E of addendum 1 as far as stage S is made and
    trained; nothing breaks a reading; 13 findings, 2 of them 'weakens a reading' and both settled by A19 (no cut
    by hand; C2 (c) in a tube field), 11 wording or housekeeping; every one of its nine planted faults was noticed.
    Its list 'for_whoever_fixes_addendum_2' is taken as it stands. Decided where it leaves a choice:
    (1) WHEN AN ADDENDUM IS IN FORCE (finding 4): from the moment its digest file stands; builders and the gate take
        it up then. THE CACHE MAY BE MADE only when protocol/READY_FOR_THE_CACHE.md names exactly the addenda that
        have digest files, each with its digest, and the digest of the protocol; the cache maker and the gate read
        those digests out of the file and refuse where they are not exactly those of the digest files and of the
        maker's table. The stage that brings addendum 2 in builds it, with a planted case.
    (2) THE COUNT OF 2.7 THAT THE GATE DOES NOT PRINT (finding 10: the voxels with a noise-free cell signal of half
        of free flow or more, and how many of them are class voxels) IS BUILT, not dropped.
    (3) THE GATE RUNS THE TESTS THAT LOAD PYTORCH AS A STEP (finding 11), asks of fixed, random and held that C1 and
        C2 (a), (b) read at least one pair in every scan of eye 6006 (finding 13), and says in step 6b that it
        reads the record of PyTorch processes and names the reads of test eyes that DISCLOSURES.md lists as known.
    (4) THE CHECKS ARE PRINTED FOR EVERY FORMED TRAINING SCAN, AND ASKED OF THE GATE'S SCANS ONLY. The reader found
        less room for C1 than addendum 1 says (0.002 to 0.015 at a point inside the ranges; the fixed text says
        0.01 to 0.03), and 56 of the 90 formed training scans of the eyes have been read by nobody. On the whole
        cache the gate therefore prints C1 to C4 for every formed scan of eyes 6001 to 6005 and for one scan of
        every tube field, and the drawn numbers of all 222 scans from stream 0 (which opens no file of an eye).
        They are printed and not asked: the gate's verdict stays that of the six scans of eye 6006 and of the two
        scans with r = 0, as the protocol and A17 have it. The report gives the least room of each check over the
        training scans and names every scan that lies outside a bound; no scan is drawn again and no range is
        moved for it. Addendum 2 says so in two sentences.
    (5) THE MAKER'S TABLE: its texts name their keys or a test reads the numbers out of the texts (finding 6), and
        one test changes every bound in a copy of the table and sees the verdict of its check follow (finding 7):
        both by the stage that mends or the stage that brings addendum 2 in, before the table next changes.
    (6) THE THREE EARLIER READS OF A TEST EYE (finding 8) go into DISCLOSURES.md as item 12, and addendum 2 corrects
        the sentence of addendum 1, A.17, that said no volume of these eyes existed.

## Added 09:54 UTC, 5 December 2026: addendum 2 is in the code; one check more before the test eyes are read

A21. The stage that brought addendum 2 into the maker and the harness returned at 09:45 UTC (in full:
    followup/hold2.json): every row of addendum 2's section 9 that says 'change' is built with a test, but for the
    two makings of the reading, which a run of their own writes while the queue trains. Maker 109 tests, harness
    126 and 15 with PyTorch, the gate on a few volumes passes its 16 steps; the maker's digest is now
    da11a0aee90f98a8e08533f9c7507b0446be797f8a5a3f377f65213bbb7a3a2c. Its readings are taken as built, with one
    thing added and three things said:
    (1) THE NUMBERS BY WHICH THE RULES WERE CHOSEN ARE HELD AGAINST BOTH SCORERS BEFORE STEP 9. Addendum 2,
        section 2, holds the two scorers against each other 'on the answers of the threshold fields before the
        first job of step 9'. As built that covers the saved answers of the networks; the search of the seven rules
        saves no answers on eye 6006 and chooses by counts of its own (rules.four_numbers), which a test ties to
        the first scorer on a made volume and which nothing holds against a scorer on the volumes of eye 6006
        themselves. A fault there would leave the best rule weaker than it is, and S1 easier to pass. So one job
        more stands before the first job of step 9: for every rule, the marks of its chosen numbers on every scan
        of eye 6006 in the test family are made again with rules.marks, scored by scores.py and by
        scores_second.py, and held against the four numbers that the search wrote into rules.json: the search with
        the first scorer and the first scorer with the second, each to 1e-6. It prints the names and sizes of what
        differs and no score, reads eye 6006 only, and writes a file that says whether they agree; the queue refuses
        the first job of step 9 while that file is missing or says that they differ. What follows a disagreement is
        addendum 2, section 2, as it stands (the coordinator decides in writing; numbers of rules that a faulty
        number set are set again before the test eyes are read). rules.py, scores.py, scores_second.py and
        evaluate.py are NOT changed for it: the job is a script of its own and a job of the queue. It is built and
        read by someone who did not build it before READY_FOR_THE_CACHE.md is written. This is the harder of two
        readings of section 2 and changes no reading of section 5.
    (2) harness/cache_few_version_2 stays where it is: a safeguard refused its removal, and nothing reads it.
    (3) The few volumes for building (harness/cache_few: eyes 6001 to 6006 and tube fields 7001 and 7006, no test
        eye) were made again under the maker's new digest; DISCLOSURES.md, item 14, says so.
    (4) Step 11 is started by the coordinator with the readings that the fixed makings of the reading call for,
        named on the command line, as built.

## Added 10:24 UTC, 5 December 2026: the second gate has spoken; what is the coordinator's of its faults

A22. The gate of the follow-up run returned at 10:23 UTC (in full: gate/gate_result.json): 'the cache may be made
    and the trainings may start after it'; it mended nothing, found no departure that changes a reading, and says
    that nothing needs the protocol's word. Its eight faults are taken as it states them. Decided:
    (1) THE RULES ON THE THRESHOLD EYE (its third fault; point 65 of harness/DEPARTURES.md): amendment A21, point 1,
        stands: a job of its own before the first job of step 9, no change to rules.py. The gate's own check (308
        numbers of the search agree with the second scorer on one scan) is noted; the job holds every rule on
        every scan, at the run itself.
    (2) THE MAKINGS ARE HELD AGAINST harness/reading.sha256 BY THE HARNESS, NOT BY A PERSON (its second fault). The
        file names every file of both makings and of the made-up records, one line a file: its SHA-256 and its
        path below three_d/exp1; and two lines that say which file is run as the first making and which as the
        second. A making is run as: python -B <its file> --runs <the queue's folder> --out <a file>, and writes a
        JSON object with one entry a row of the reading. The command that prints scores takes no result file given
        by hand any more: it computes the SHA-256 of every named file again and refuses where one differs, runs
        both makings itself on the records, holds the two against each other blind as addendum 2, section 4, point
        5, says, and only then prints. The queue's refusal before step 9 asks the same form of the file and that
        every named file stands with its digest. Built now, on made-up makings, before READY_FOR_THE_CACHE.md is
        written; the two makers of the reading are told this form.
    (3) THE BYTES OF THE CACHE ARE HELD AGAIN (its fifth fault): the start of the queue and the freeze take the
        SHA-256 of every file of the cache against the cache's own list (digests.json) and refuse where one
        differs. Built now.
    (4) ROOM (its fourth fault): the copies that earlier steps kept of files as they were (harness_before_addendum_1,
        volumes_before_addendum_1, the folders 'before' under followup, followup/hold2/cache_few_by_the_maker_of_before)
        are moved, not removed, to three_d/exp1_kept before the queue starts, each with a line at its old place
        that says where it went. harness/cache_few_version_2 stays (A21, point 2). The bound of 1.0 GB and the
        queue's guard of 950 MB are not raised again.
    (5) NOBODY RUNS THE SCORING COMMANDS OF THE TEST EYES BY HAND (evaluate.py test, rules.py test), not even to see
        them refused (its sixth fault): the line that such a try leaves in torch_processes.log reads as a read of
        a test eye. The gate caught its own planned try before it ran; DISCLOSURES.md, item 15, says so.
    (6) HOUSEKEEPING (its eighth fault): harness/DEPARTURES.md gets a line each for the label of the family in the
        record of a threshold set of 2D-P, for the borders of the filters of rules 2, 3 and 7 (mirrored) and for
        the rounding of a volume's bytes (halves to the even number). No code changes for them. The plan file of
        the queue is written anew by its start.
    The order from here: the build for A21 and A22 with its independent check; then READY_FOR_THE_CACHE.md, the
    cache, the harness's own gate on the whole cache, the queue. The two makings of the reading are written while
    steps 1 to 8 run.

## Added 10:38 UTC, 5 December 2026: what the second gate added after it had read A21 and A22

A23. The gate wrote its result a second time at 10:33 UTC (gate/gate_result.json; the file as the coordinator first
    read it is gate/second_gate_result_as_read_at_1024.json, and the gate lists what it added). No check, no number
    and none of its first eight faults changed; the verdict is the same and is of the code as it stood, before the
    build for A21 and A22. Taken from what it added:
    (1) ITS NINTH FAULT: volumes_before_addendum_1 STAYS WHERE IT IS. Three tests of the maker load the old maker
        from it (two of them hold 'a scan with r = 0 is version 2's rule' against the old maker's bytes), and with
        the folder moved they would be skipped, unseen. A22, point 4, is changed in this: what moves to
        three_d/exp1_kept is followup/hold2/cache_few_by_the_maker_of_before, followup/mend/before,
        followup/hold2/before, harness_before_addendum_1, the gate's own copy of the instrument under gate/second
        (it can be made again from src_octa), and harness/cache_few_version_2 (moved whole, nothing of it removed;
        A21, point 2, said it stays, and a move keeps it). Each move leaves a line at the old place. Before a
        folder moves, the named scripts and tests of the maker and the harness are searched for its name; after
        the moves the maker's tests are run once and give 109 passed.
    (2) THE COMMAND THAT PRINTS SCORES REFUSES BEFORE IT RUNS A MAKING: without QUEUE_ENDED, where the freeze does
        not say that the scorers agree, and where a file that reading.sha256 names has another digest or is
        missing. A making is code from outside the harness that is handed the folder with the scores of the test
        eyes. One function reads the form of reading.sha256 for the queue's refusal before step 9, for the freeze
        and for the command that prints.
    (3) WHOEVER CHECKS THE BUILD for A21 and A22 takes the gate's list (gate/gate_result.json, key
        amendments_a21_and_a22, entry for_whoever_checks_the_build) as part of the task, and holds the files first
        against gate/second/digests_of_the_code_as_gated.json: what has another digest is what the build changed.

## Added 11:31 UTC, 5 December 2026: the build for A21 to A23 has returned; what it leaves to the coordinator

A24. The build returned at 11:26 UTC (in full: followup/a21/build.json): 'built with the departures I list'; the four
    scoring files and the maker have the digests they had; 146 tests and 15 with PyTorch pass, the gate on a few
    volumes passes its 16 steps; on the held scan 0 of eye 6006 the job ran as the queue runs it and the three
    agree (84 numbers for the seven rules, largest difference 0). Someone who did not build it is reading it now.
    Its departures are taken as built. Decided where it asks:
    (1) THE START OF THE QUEUE DOES NOT OPEN A FILE OF A TEST EYE. A22, point 3, said 'every file of the cache';
        addendum 2, section 7, names the processes that may open a file of eye 6007 or 6008, and the start of the
        queue is none of them. The fixed text holds, as the builder read it: at the start the files of the test
        eyes are looked for by name and not opened, and the freeze, which section 7 names, takes the SHA-256 of
        all. A file of a test eye that changed between the gate and step 9 keeps the freeze from ending the queue,
        so no score of it is printed.
    (2) DRAWN CHOICES OF THE SEARCH ARE HELD AGAINST THE SECOND SCORER ON THE WHOLE CACHE, ONCE, BEFORE THE QUEUE
        STARTS. The job of A21 holds the choices that the search chose. A fault that lowers the number of a choice
        that it did not choose, so that a better choice is missed, is not seen by it. The second gate held 77
        drawn choices of the seven rules against the second scorer on the held scan 0 of eye 6006 of the few
        volumes (308 numbers, largest difference 0; gate/second/rules_search_against_the_second_scorer.py). That
        check is run again by the coordinator on all six held scans of eye 6006 of the whole cache, with twice the
        drawn choices, after the harness's gate on the cache and before the queue starts. It prints how many
        numbers were compared and the largest difference, and no value of a score; its file lies beside the
        gate's. The queue is not started while it shows a difference. No file of the harness changes for it.
    (3) THE PLACE OF THE JOB STAYS after the thresholds. A fault that it finds costs the search of the rules again
        and no training, because no training reads a rule.
    (4) The counts files of the tube fields, which the cache's list does not name, are read by the gate alone;
        nothing is added for them.

## Added 12:05 UTC, 5 December 2026: the build for A21 to A23 was read by someone who did not build it

A25. The check returned at 12:02 UTC (in full: followup/a21/check.json): 'the job does what the amendment asks and
    nothing else changed'. It mended nothing. The four scoring files, the maker and the three fixed texts have
    their digests; of the 57 files that the second gate listed, the eleven that the builder names changed and
    nothing in them is unasked; 146 tests and 15 with PyTorch pass, the maker's 109, the gate on a few volumes its
    16 steps; its own trial on the held scans 1 and 2 of eye 6006 agrees (140 numbers, largest difference 0); of
    16 faults that it planted, 14 are noticed. Its eleven findings are taken as it states them. Decided:
    (1) THE HARNESS STAYS AS IT WAS CHECKED. Nothing is changed in it before the queue starts: not the queue's
        refusal for the job's file (findings 1 and 2), not the command that prints (finding 3), not the wording of
        a log line (finding 9). The check's own test that all seven rules are held is kept where it lies
        (followup/a21/check/test_by_the_check.py) and is not put into the harness: the job holds all seven as
        built, and its file does not change again.
    (2) WHAT A MAKING MAY TOUCH (finding 3). A making that changed the other making's file or a record while it
        ran would be printed from. The harness is not changed for it. Instead: the stage that fixes the reading
        shows by a test that each making leaves every file of the records folder and of both makings with the
        bytes they had, and the coordinator holds scores.json (and the scores of step 11) against the digests in
        the freeze's file once more right after the command that prints has run, and says the outcome in the
        report.
    (3) THE DRAWN CHOICES OF A24, POINT 2, COVER EVERY VARIANT OF EVERY RULE (finding 4, which shows by a planted
        fault what the job of A21 cannot see): at least two choices of every variant of every rule, and in rule 7
        of every variant with and without a high level, on each of the six held scans of eye 6006.
    (4) The makers of the reading are told what finding 8 lists beside the README's paragraph. The maker's tests
        are run with the absolute path after the folders move (finding 10).
    (5) ROOM: the check's folder (followup/a21/check, with the scratch of its test runs) and the build's copies
        (followup/a21/before, followup/a21/on_the_code_of_before) move to three_d/exp1_kept with the folders of
        A23, point 1; nothing is removed.
    (6) The two volumes that the check made for its trial are item 16 of DISCLOSURES.md.
    The order from here stands: the moves; the tests of maker and harness once; READY_FOR_THE_CACHE.md; the cache;
    the harness's gate on the whole cache; the coordinator's check of drawn choices; the queue. The two makings of
    the reading are written while steps 1 to 8 run.

## Added 13:06 UTC, 5 December 2026: what stood when the queue was started (a record, no amendment)

    - The cache: made 12:09:51 to 12:24:53 UTC by make_cache.py (exit 0): 222 volumes, 14 truth files, 48
      pictures, six tube fields, 345.5 MB (harness/make_cache.log).
    - The harness's gate on the whole cache: 12:25:07 to 12:44:27 UTC, all 16 steps pass, 'THE GATE PASSES'
      (gate/gate.json, gate/report.md, harness/gate.log). Its step 7: the tube fields are NOT matched (10.6 % more
      class voxels in fields 7001 to 7005 than in the five training eyes, 10.8 % with field 7006; the bound is
      10 %), so the word 'anatomy' may not be used for R against N; the report says 'tubes with more vessel
      voxels'.
    - The check of A24, point 2, and A25, point 3 (gate/before_start/): on all six held scans of eye 6006, for
      every rule, two drawn choices of every variant with the first, the last and the best choices, the four
      numbers of the rules' search were held against the second scorer. 12:49:14 to 12:57:21 UTC: 3,668 numbers
      compared, largest difference 0.0, none apart (all_scans.log). Because that line would read the same if every
      pair were two missing numbers, it was run a second time with counts and one planted fault a rule
      (12:57:49 to 13:05 UTC; all_scans_counted.log): 3,668 pairs of two numbers, all above 0, no pair of two
      missing numbers, none apart, and the planted fault noticed for 7 rules of 7. Neither run prints a score.
      That it ran twice where A24 says once is item 18 of DISCLOSURES.md.
    - THE QUEUE WAS STARTED AT 13:05:19 UTC with ./start_queue.sh (process 19618). No harness/budget.txt stood:
      nothing is cut. From here the queue is looked at through progress.py only.
    - The reading: its written format came back at 12:45 UTC (reading/records/FORMAT.md) with twenty silences
      (reading/records/SILENCES.md). Since 12:54 UTC two readers who wrote none of it hold the format and the
      twenty against the fixed texts, and a third tries to refute what they find (reading/read_of_the_format/).
      The coordinator decides each of the twenty and every finding that stands in an amendment BEFORE the stage
      that fixes the reading writes harness/reading.sha256.

## Added 13:55 UTC, 5 December 2026: the format of the reading and its silences, decided before the reading is fixed

A26. The first stage of the run that makes the reading wrote its format and twenty silences at 12:45 UTC
    (reading/records/FORMAT.md, SHA-256 fabc172d...948edf; SILENCES.md, d88163b4...832c7). Two readers who wrote
    none of it held both against the three fixed texts, apart from each other (reading/read_of_the_format/
    letter.json: 159 places, 16 findings; silences.json: 87 places, 15 findings), and a third tried to refute what
    they found (refute.json; for_the_coordinator.md, the file that this amendment decides on, cited below by its
    points a1 to e7). What they held: every margin, bound, 'either', 'both', 'all four' and 'in that one score' of
    the format's table is the text's; all 649 quotes are in their files; three made-up cases worked by hand agree
    with their answers. Of 31 findings 30 stand whole or in the main. WHEN THIS IS WRITTEN NO SCORE EXISTS FOR
    ANYBODY TO READ: the queue is at its ninth training of at least 32 (N, seed 0), no test eye has been read
    since the queue started, and nobody has opened its records. Decided, each point with the words of
    for_the_coordinator.md unless other words stand here:

    WHAT LET A HOPED-FOR WORD BE EARNED TOO EASILY (all four are closed)
    (1) a1. THE FOUR PLACES OF FORMAT 2.8 STAY TIES (within_ends, within_size, S2_fail_without_ceiling,
        S5_fail_K2_first_form): each other reading is one that a careful reader can take from the words. So:
        a row does not call seeds 3 and 4 where 'fail' is its word on seeds 0, 1 and 2 by another reading of a
        place of 2.8, by one place or by within_ends and within_size together; the pair is listed in
        two_readings where only both together change the word. Words: a1 (FORMAT 2.7, 2.8; SILENCES 21). The
        three cases of a1 are added.
    (2) a2. S4-K ON FIVE SEEDS: THE HARDER WORD, HALF BY HALF. A half calls by itself. Where the row is called
        and trained, the half that called takes its word from five seeds; a half that did not call keeps its
        word of three seeds only where five seeds give the same word, and is 'not decided' where they differ,
        with both words shown. Words: a2 (FORMAT 2.7; the sentence name S4-K.a_half_that_did_not_call_reads_
        otherwise_on_five_seeds in 2.9; SILENCES 11 and 22). Two cases on five seeds, one for each direction.
    (3) a3. S2: THE DIFFERENCE H LESS R OF A SCORE THAT IS 'not read: H is no ceiling' DOES NOT CALL. Words: a3
        (FORMAT 2.7; SILENCES 11 (f)). Its case on three and on five seeds.
    (4) a4. NO TEST ON TWO OR FOUR d_i: every test of a comparison is false unless it has three d_i that are
        numbers on three seeds or five on five (protocol, 12.7). Words: a4 (FORMAT 2.2 and 2.3). Its case.

    STEP 11 AND THE STEPS OF A ROW
    (5) b1. THE FORMAT STANDS: a row has five seeds where every arm of the row has seeds 3 and 4 at the steps
        the row is read at. That is the protocol (section 5; 4.2). What does not do it is the queue's step 11 as
        built (DEPARTURES, point 66; run_queue.steps_of_the_three_seeds, read by the coordinator at 13:40 UTC): it
        trains seeds 3 and 4 of an arm at 4,000 steps wherever the arm was trained again for any reading, so a
        row read at 2,000 steps could not get them. Decided at 13:42 UTC (followup/step11/
        NOTE_FROM_THE_COORDINATOR_1342.md): the harness is not changed while the queue runs; step 11 is mended in
        a copy so that an arm is trained at the steps of the row that called it, checked by someone who did not
        build it, and fixed by SHA-256 in an amendment of its own before any score is read; the mended files are
        put in the harness's place only if a row needs them and only when no process of the harness runs. If the
        mend is not in place when a row needs it, step 11 is not started for that row, the row stays 'not
        decided', and the report says why.
        NOT TAKEN from b1: the sentence seeds_3_and_4_cannot_be_trained_at_the_steps_of_the_row, and its words
        for FORMAT 1.7 and SILENCES 23: with the mend they would say what is not so. IN THEIR PLACE: FORMAT 1.7
        gets the item 'Seeds 3 and 4 of an arm that was trained again for another row. A making reads seeds 3
        and 4 at the steps of the row and never runs of other steps. Whether the queue made them at those steps
        is the queue's (COORDINATOR.md, A26, point 5): the report says for every row that called whether its
        seeds were trained at its steps.' SILENCES gets the place 23 with the two readings of b1 and 'Taken: (b):
        steps are never mixed; the queue is mended to make the runs that the row needs.' The case
        S4_calls_and_R_was_trained_again is added in three states: before step 11 (called, not trained); after a
        step 11 that made R at 4,000 steps only (called, not trained: runs of other steps are not read as the
        row's); after one that made R at 2,000 steps (five seeds).

    SILENCES THAT ARE LISTED NOW, AND WHAT IS TAKEN
    (6) b2 (S2x with X cut), c1 (the bound and 'stays' of X less Z and of the capillary rows of S1: the format's
        harder way stands), c2 (whose twin of 8,000 steps: every arm's of the row that was trained again), c5
        (the sign against 2D-P is that of the twelve main scans), c6 (a third arithmetic, not taken), c10 (which
        guard word comes first; a row that called while step 11 ran for another row only), e1, e2, e3 (3, 6 (a),
        17 and 20 are no silences: the text decides): the words of for_the_coordinator.md go into SILENCES.md
        and, for c1, the line below the table of FORMAT 2.4. No rule of the format changes by them.
    (7) c7. THE SCORER AT AN EDGE. scores.json stays the file that the reading reads; a test that holds by both
        scorers' numbers is in no text and is not built. Words for SILENCES 1 as in c7. And this is the
        report's, fixed here: a comparison LIES AT AN EDGE where one of these is at most 0.00001 (1e-5, ten
        times what the two scorers may differ by): a d_i and 0; a d_i and +b or -b; the mean and +m or -m; the
        mean (or, for the test at -m, minus the mean) less twice the standard deviation; b less (the mean plus
        twice the standard deviation), and b less (the size of the mean plus twice the standard deviation). The
        report lists every comparison that lies at an edge, from the numbers that the makings give, and where a
        word of a row rests on one it gives the word that the other side of the edge would give beside it.
    (8) c8. 'TUBES TEACH MORE' IS SAID WHEREVER N COUNTS ABOVE R (counts at -0.02 in L or in U), BESIDE A PASS
        OF S4 TOO: reading (b) of c8 is taken, with its words (FORMAT 2.6 and 2.9; SILENCES 14) and its case. A
        pass of S4 that is earned in one score while the tubes win in the other does not stand without that
        sentence.
    (9) c9. A COMPARISON WITH 2D-P READS R AS THE ROW READS IT (at read_at_steps), and 2D-P at 4,000 steps where
        2D-P is 'not trained out' at 2,000 in trained_out.json (the queue then trains it again), else at 2,000
        steps; on seeds 0, 1, 2 only; R's own-family differences against 2D-P likewise. Reading (b) of c9, with
        its words (FORMAT 2.4; SILENCES 8) and its case. With it, d6: the rows S4-K and S5 carry the entry of
        2D-P in trained_out after their arms, and the sentence 2D-P_is_not_trained_out where the word of 2D-P at
        the steps its runs are read at (at_2000, or at_4000 where its runs of 4,000 steps are read) is another
        than 'trained out'.
    (10) c4. S2x AND 'within': NOT BUILT INTO THE MAKINGS. two_readings stays [] for S2x. SILENCES 4 and 5 say
        that the sentence of S2x is said by the reading taken, and the report says, from the d_i, mean and
        standard deviation that the makings give for R less X, whether the other reading of 'within' would say
        it. No case.

    NAMES OF SENTENCES THAT THE TEXTS ASK AND THE FORMAT DID NOT HAVE
    (11) d1: S4-K.wiring.words_by_the_gate (S4-K, always). d2: S5.on_about_32_vessels_of_two_eyes (S5, always),
        and extra of S5 gains runs and largest_run_share as S4-K has them. d3:
        U.what_it_is_made_of_and_the_share_of_each_band (S1, S2, S2x, S3, S4, always); the shares are the
        report's. d4: S2.rules_were_set_in_the_held_family (S2, always). d5:
        S3.X_less_Z_counts.X_was_taught_a_hard_physics (X less Z counts in L or in U and the word is not pass).
        d7: one line in FORMAT 1.7 for what is the report's alone. e4: a line in FORMAT 2.4: the margins, bounds
        and tests of comparisons that no rule reads are the format's own, and the report prints no 'counts' or
        'within' for them as if a rule had read them. e5: a line in FORMAT 2.4: the own-family differences of
        K2 stand in the row S5 and belong beside the depth half of S4-K as well. Words as in d1 to d7, e4, e5.
    (12) A ROW THAT CANNOT BE READ AT ALL (the two makers each gave it a form of their own; the format had
        none): it has exactly two keys, word: null, and not_read_because with one of these three sentences, to
        the letter: 'scores.json does not stand or holds no runs'; 'test_eyes_begun.json does not stand or its
        cut is no number from 0 to 6'; 'a record has a form that the harness does not write'. The other rows are
        given. A file that is missing where a rule of the format says what follows (no trained_out.json: 'trained
        out: not checked') follows that rule.

    WHAT FELL OR IS LEFT (for_the_coordinator.md, section f, and e6): rows_disagree_in_sign stays carried under
    a word of the guard; no second word is owed for a seed without a number; 'the last six' of FORMAT 2.9 stays.

    WHAT THE REPORT HAS TO DO BY THIS AMENDMENT, BESIDE WHAT THE MAKINGS GIVE: the word 'anatomy' is the gate's
    (it said 'not matched': 10.6 % more class voxels in the fields that train N), so S4 and the wiring half of
    S4-K name N as tubes with that percentage more class voxels (d8); the share of each band of U (d3); the
    comparisons at an edge (7); the other reading of 'within' for S2x (10); whether each row that called had
    its seeds trained at its steps (5); what FORMAT 1.7 lists (in how many volumes a score was no number, the
    tubes a field and the share at 30 um, the 0.43, five-seed numbers of one arm, and the line of d7).

    HOW IT IS BROUGHT IN. The run that makes the reading is stopped after its first comparison and goes on
    with one stage more: the keeper of the records brings this amendment into FORMAT.md, SILENCES.md, the cases
    and their answers (a copy of the records as they stood is kept; reading/records/CHANGED_BY_A26.md lists
    every change); both makers then bring their makings to it, each from its own list and that file; the
    comparison holds both against the texts, against this amendment, against each other and against planted
    faults until they agree; only then is the reading fixed by digests. Nothing of the harness changes by this
    amendment. Where a word of FORMAT.md as amended and this amendment differ, this amendment holds, and whoever
    finds such a place says so in their result.

    A26, CONTINUED AT 14:20 UTC, 5 DECEMBER 2026 (still before any score exists: the queue is at its eleventh
    training; nobody has opened its records). The first comparison of the two makings returned at 14:19 UTC
    (reading/compare/round1.json): on the 52 cases of the records the two agree in every name and both give
    every answer by construction; 13 cases were added for planted faults that no case noticed; and it left four
    places to the coordinator that the points above do not decide. Decided, each the harder way:
    (13) AFTER A CUT OF SEEDS 1 AND 2 OF AN ARM, THE ROWS THAT READ THAT ARM ARE 'not decided', WHATEVER RUNS
        STAND (protocol, section 6: 'seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2 of N (S4
        likewise)'): from cut 5 that is S3; from cut 6 also S4 and the wiring half of S4-K (the depth half reads
        R and 2D-V and is read as it is). This holds also where the arm was not trained out and the queue then
        trained three seeds of it with 4,000 steps: those runs are given beside and earn no pass and no fail.
        Such a row calls no seeds 3 and 4 (the queue refuses them as well). Both makings read this the easier
        way; both change. No budget file stood when the queue started, so no cut is in force in this run: this
        is a rule to have right, not a state that can arise now.
    (14) UNDER A WORD OF THE GUARD 'trained out' NO KEY OF THE ROW HOLDS A WORD OF THE READING: word,
        word_on_three_seeds, word_on_five_seeds and, in extra, wiring, depth and
        word_with_thresholds_from_eye_6006 hold the guard's word. A row that is given no word shows no 'pass'
        anywhere.
    (15) THE HELPER protocol/power_of_the_rule.py IS NAMED IN harness/reading.sha256 with its SHA-256, so that
        the harness computes it again before it runs a making. A making calls the helper as it stands and holds
        no digest of its own.
    (16) THE RECALL OF A RULE beside a difference that has no seeds is the rule's one number (FORMAT 2.3, to the
        letter). not_decided of a difference on which no test can be made is true, and its stays and within are
        null where it has no bound and false where it has one (both makers took this; it stands).
    The keeper of the records holds the 13 cases of the first comparison against this amendment with the old
    ones, adds a way for a made-up record to lack a file (for point 12), and adds cases for points 13 and 14
    where none shows them.

    A26, POINT 17, ADDED AT 14:23 UTC, 5 DECEMBER 2026 (no score exists; the builder of the mend of step 11
    returned at 14:21 UTC, followup/step11/build.json, and its check is running):
    (17) THE RUNS OF STEP 11 IN THE FORMAT (1.6). With step 11 mended (point 5) an arm can stand in
        scores_step_11.json at BOTH steps: R_s3 and R_s4 for a row that reads R at 2,000 steps, and R_s3_4000 and
        R_s4_4000 for a row that reads it at 4,000, where both rows called. FORMAT 1.6 says so in the place of
        'or with _4000 where the arm's three seeds were scored at 4,000 steps': a run of step 11 has the steps of
        the row that called it, and one arm may have runs of both. For each row a making takes the runs of seeds
        3 and 4 at the steps that row is read at (2.7), and no others. A case shows it: two rows call that read
        R at different steps (H late: S1 at 4,000 steps and S4 at 2,000), and each row finds its own five seeds.

    A26, POINT 18, ADDED AT 15:05 UTC, 5 DECEMBER 2026 (no score exists; the queue is at the twins of 4,000 steps
    and nobody has opened its records). The keeper of the records brought points 1 to 16 into FORMAT.md,
    SILENCES.md, the cases and the answers at 14:56 UTC (reading/amend.json; records/CHANGED_BY_A26.md: 28 places
    of the format, 33 silences, 93 cases, 24 tests) and chose in ten places where this amendment does not speak
    (CHANGED_BY_A26.md, part 4; SILENCES 27 to 30 and 33).
    (18) THE KEEPER'S TEN CHOICES STAND AS THE RECORDS HAVE THEM: without rules/rules.json S1 and S2 cannot be
        read and have no word; after cut 6 the word of S4 with the thresholds of eye 6006 is 'not decided' as
        well; where a cut of seeds and a guard hold together the guard's word stays; word_on_five_seeds holds
        the guard's word where the row has five seeds and is null where it has none; passes_on, stays_on and
        tubes_teach_more are read from the differences under the guard too, and their sentences are not carried
        there (the report gives no summary word of a row under the guard, only its differences as numbers);
        2D-P_is_not_trained_out is said also where trained_out.json has no entry for 2D-P and under a word of the
        guard; S3.X_less_Z_counts.X_was_taught_a_hard_physics is not carried under a word of the guard; in
        comparisons_at_2000_steps a comparison with 2D-P reads R at 2,000 steps and 2D-P as in comparisons; the
        place of the seven new names in the order of 2.9 is the keeper's.
        TWO THINGS ARE STILL TO COME INTO THE RECORDS, by whoever next changes them (the comparison of round 2
        may, by its task): point 17 (FORMAT 1.6: an arm may have runs of step 11 at both steps; the case with
        two rows that read R at different steps), which was written after the keeper had begun; and the
        records' test that holds run_queue.steps_of_the_three_seeds('R') at 4,000 must not rest on that function,
        which the mend of step 11 replaces: it holds what a making reads from a made-up record, not what the
        queue's code is.

    A26, POINT 19, ADDED AT 15:39 UTC, 5 DECEMBER 2026 (no score exists; the queue is at the twins of 4,000 steps
    and nobody has opened its records). The first making was brought to this amendment at 15:36 UTC
    (reading/mend_a_round1.json) and asks four things that no text decides (its SILENCES A7 and B1 to B3). None of
    the four states can be written by the queue; they are decided so that two makings cannot part on them.
    (19) (a) A BEST RULE WITHOUT A SCORE. Where rules/rules.json names a best rule for a number that a row reads
        and scores.json has no entry for that rule, or no number, under rules -> main, the row is read as where
        rules.json names no best rule for that number (FORMAT 2.11; point 18): S1 and S2 cannot be read, with
        'word: null' and the third sentence of point 12. A 'not decided' of S1 says that S1 has not failed, and
        no score bears that out.
        (b) FEWER d_i THAN WERE ASKED. A test is made on three d_i that are numbers where three seeds are asked
        and on five where five are asked, and on nothing else (point 4): a difference asked on five seeds that
        has three d_i (seeds 0, 3 and 4) gets no test, and its not_decided, stays and within are those of a
        difference on which no test can be made (point 16).
        (c) THE CUT IS A WHOLE NUMBER WRITTEN AS ONE: a JSON number without a point and without an exponent,
        from 0 to 6. A cut written 2.0, a truth value, a text or a number outside 0 to 6 is no number of cuts:
        no row is read, with the second sentence of point 12.
        (d) A HELPER THAT CANNOT BE LOADED (protocol/power_of_the_rule.py): the making ends with an error (an
        exit code that is not 0) and writes no reading. Under the harness this cannot arise (point 15).
        The first making does (b), (c) and (d) as it stands and reads (a) the other way; the comparison of the
        next round holds both makings against this point.

    A26, POINT 20, ADDED AT 15:49 UTC, 5 DECEMBER 2026 (no score exists; nobody has opened the queue's records). The
    second making was brought to this amendment at 15:38 UTC (reading/mend_b_round1.json) and names the places
    that no text decides (its SILENCES B9 to B18). Three need a word; the others are as points 18 and 19 have them.
    (20) (a) 2D-P NOT TRAINED OUT AT 2,000 STEPS AND WITHOUT RUNS OF 4,000 STEPS: its differences have no seeds, and
        its runs of 2,000 steps are not read in their place (a 2D-P that is known not to be trained out is the
        weaker opponent, and a difference against it the easier one to win); the sentence
        2D-P_is_not_trained_out is said. This arises only in a record that the queue has not finished.
        (b) A ROW THAT CANNOT BE READ AND STANDS UNDER A WORD OF THE GUARD AS WELL (no best rule, and an arm
        without its twin): it cannot be read. It has the two keys of point 12 and no word of the guard.
        (c) word_on_five_seeds UNDER THE GUARD is as point 18 has it: the guard's word where the row has five
        seeds, null where it has none. Point 14 does not speak of a row without five seeds.
        (d) BOTH MAKINGS read point 19 (a) the other way when they were brought to this amendment (d_i null and
        'not decided' for a best rule without a score): each brings it to point 19 (a) in the next round. A cut
        written 3.0 and what a 'no' would have caught for three d_i among five seeds (null) are in both as
        point 19 (c) and (b) have them.

    A RECORD, NO AMENDMENT (written 15:49 UTC, 5 December 2026): the worker of the session was restarted at 15:46
    UTC and cut four stages in mid-work: the comparison of round 2 of the reading (begun 15:40, after point 19
    stood), the second check of the mend of step 11, the mend of the instrument's merge and the port's fix. The
    training queue runs detached and went on (process 19618, its group at nice -10; the training of Z with
    4,000 steps was not disturbed). The harness's 49 files have the digests of followup/step11/digests_before.txt
    and the mended copy's 50 those of digests_of_the_mend.txt (both held at 15:48 UTC). Nothing on disk was lost
    and no score was read. Each cut stage is begun again by someone who finds what the first left.

    A26, POINT 21, ADDED AT 16:38 UTC, 5 DECEMBER 2026 (no score exists; nobody has opened the queue's records). The
    comparison of round 2 returned at 16:25 UTC (reading/compare/round2.json). On the 93 cases that stood the two
    makings agree in every name and give every answer; it brought points 17, 19 and 20 into the records (106
    cases, 41 silences, 26 tests; CHANGED_BY_A26.md, part 6) and on the new cases making A has two points to change
    and making B three, none on a record that the queue can write. It made three choices and asks one thing.
    (21) (a) POINT 19 (a) IS READ ROW BY ROW, as the comparison read it with FORMAT 2.11: the rows that read the
        number whose best rule has no score cannot be read; a row that does not read that number is read as
        ever (in the case best_rule_without_a_number S1 cannot be read and S2 is read). The words 'S1 and S2
        cannot be read' of point 19 (a) name the rows that can be touched, not both in every case.
        (b) AN EMPTY TEXT AS A BEST RULE names no rule: the rows that read that number cannot be read.
        (c) A MAKING THAT CANNOT LOAD THE HELPER ends with an error whatever the records hold (FORMAT 2.1 as the
        comparison wrote it): the helper is loaded before a row is read, also where no difference would need a
        number of it and where no row can be read.
        (d) THE ANSWERS BY CONSTRUCTION HOLD NO SENTENCES, and none are added: whether a sentence of a row
        applies is held by the two makings, which share no code, agreeing in every name on every case, and by
        the comparison's reading of both against FORMAT 2.9. The report says so where it carries a sentence.
        For the report besides: the word 'shortcut' reads the seeds that give the word of S3 (FORMAT 2.7), and
        the tests on e on five seeds stand under comparisons_on_five_seeds; the two part only where step 11 was
        started for S3 without a call, which the coordinator does not do.
        Point 19 (d) has no made-up case: each comparison tries it with compare/round2/as_the_harness.py
        --no-helper.

## Added 17:07 UTC, 5 December 2026: the mend of step 11 is fixed by digest (A27), before any score is read

A27. THE MEND OF STEP 11 IS FIXED. No score of a test eye exists: the queue is at seeds 1 and 2 (21 of 50 trainings
    done at 17:06 UTC; the word 'trained out' at 2,000 steps was written at 16:54 UTC; thresholds 0 of 42, tests 0 of
    43), nobody has opened its records, and the count of reads of a test eye since 03:58:46 UTC is 0.
    (1) WHAT IS FIXED. The file followup/step11/digests_of_the_mend.txt, whose own SHA-256 is
        c12a3edc30f8f0ab25f58c94da68479bc340f8ff5a94e057d0b132e382967062.
        Its first four lines are the files that the mend changes or adds:
        6111543aca35f16d76c2095465b635b6cf4fb7ab6b5682bc8b9097614e95b185  DEPARTURES.md
        091f49d3aecc3f0cc1ba91d84605331ef8bdc9c6b4c0ca71949bd98d96611ad2  README.md
        42575a98c1e125842a59455c1d8889eccba3d2b0cba9013a123cf536e87ed953  run_queue.py
        5ac75ae8c752482381fc05115589b45148a7f141603807680fb72cf855c94c97  test_step_11_at_the_steps_of_the_row.py
        Its other 46 lines are the files that must be unchanged; they have the SHA-256 that
        followup/step11/digests_before.txt (SHA-256 54bd2ca4d5fdfbef312aac63efcc9f23ed59fbbcfc5d6fb765f93b9aced728ff)
        has for the harness as it stands. Held by the coordinator at 17:05 UTC: 50 lines ': OK' in the copy
        followup/step11/tree/harness, 49 lines ': OK' in the harness.
    (2) HOW IT CAME TO BE. The fault: DISCLOSURES, item 19; A26, point 5. The mend was built in a copy (build.json,
        14:21 UTC) and checked three times by people who had built and added nothing: check.json (15:16 UTC:
        227,584 combinations, the plan right in all, steps 1 to 10 the same bytes, 22 of 23 planted faults noticed),
        check_again.json (16:13 UTC) and check_third.json (17:03 UTC), each with the positive verdict but the first.
        Two tests were added to the copy's new test file at the checks' asking (15:26 and 16:22 UTC:
        one_test_more/the_one_test_more.diff, test_at_4000/the_test_at_4000.diff) and one dated paragraph to
        DEPARTURES.md of the copy (16:27 UTC). No line of run_queue.py changed after the first check. build.json,
        check.json, one_test_more.json and check_again.json name older digests of the test file, of DEPARTURES.md and
        of the digest file; they are records of their time, and the digests above are the ones that hold.
    (3) WHEN IT IS USED. The mended files go into the harness's place ONLY IF A ROW NEEDS THEM: a row that is read at
        2,000 steps calls seeds 3 and 4 and one of its arms was trained again for another row. Then: only when no
        process of the harness runs and QUEUE_ENDED stands; before the FIRST call of step 11; by the nine steps
        'how to put it in place' of check.json with the words of check_third.json for steps 0, 2 and 6 (step 6
        begins with mkdir -p of the folder above its --basetemp; step 2 stops where README.md or DEPARTURES.md of
        the harness is not as digests_before.txt has it); step 11 is started by run_queue.py --step-11 with EVERY
        row that calls named in ONE call. If no row needs the mend, the harness stays as it was gated. The report
        says which it was, and whether each row that called had its seeds 3 and 4 trained at its steps (A26,
        point 5). A later item of DISCLOSURES says so if the files were put in place.
    (4) ACCEPTED IN WRITING: WHAT THE TESTS OF THE MEND DO NOT NOTICE. By the coordinator's decision of 16:16 UTC the
        test with a part at_4000 was the last one added. The third check planted five faults of its own around the
        words at 4,000 steps; the tests notice two and not three:
        t1, an arm whose entry under at_4000 holds a loss at 8,000 steps counts as not trained out (the queue can
        write that file: it is the real one once an arm was trained again); t5, where the file has a part at_4000
        and two rows are named that read an arm at different steps, only the higher steps are kept (the queue can
        write that state); t2, the word of an arm without an entry at 2,000 steps is read from at_4000 (the queue
        cannot write that file). A fault of the second check, m3x, is noticed by no test and is none: it gives
        the same answer for every word that can stand.
        The test file therefore does not hold: a made-up trained_out.json in the form the queue writes (the losses
        and the ratio beside each word); a plan for two or more rows on a file with a part at_4000; two different
        words under at_4000 in one file; a part at_4000 under a cut.
        THE MEND ITSELF HAS NONE OF THESE FAULTS: by reading (steps_of_the_row reads at_2000 alone and of an entry
        the key 'word' alone; runs_at_the_steps_of_the_rows reads no file), and held by the third check on 3,742
        files that the queue's own function wrote from made-up records (3,735 with a part at_4000; 22,452 steps of
        a row and 35,539 plans of one row or several, none differs from what the texts ask; 4,614 of the rows are
        the case that the mend is for), besides the 227,584 combinations of the first check and the 14,100 plans
        of the second. The coordinator accepts that the test file does not hold these four things.
    (5) The folders followup/step11/check, check_again, check_third, one_test_more, test_at_4000 and the two
        before_* folders are the records of this mend. Nothing under harness/ was changed, written or run for it.

    A26, POINT 22, ADDED AT 17:08 UTC, 5 DECEMBER 2026 (no score exists; nobody has opened the queue's records). Both
    makings were mended from the lists of round 2 at 16:54 and 16:55 UTC (reading/mend_a_round2.json,
    mend_b_round2.json: 71 and 139 tests pass; each reads all 106 cases, and the 93 outputs that stood have the
    bytes they had). They name states that no made-up record shows and that the queue cannot write, on which two
    makings could part. The comparison of round 3 had begun when this point was written.
    (22) (a) THE NAME OF A BEST RULE is the word 'rule' and digits, as the harness names its rules (rules.py:
        rule1 to rule7). Any other word under best_rule names no best rule, the prior among them (FORMAT 1.3:
        the prior is the best rule of no number): the rows that read that number cannot be read. A pass of S1
        is not to be earned against a floor that reads no volume.
        (b) NO NUMBER (point 19 (a)) is also: an infinite value, a value that is not a number, a truth value, a
        text, and an entry that is no object.
        (c) THE HELPER. A helper that loads without its function, or that ends the process while it is loaded,
        is a helper that cannot be loaded: an error and no reading (points 19 (d) and 21 (c)). A helper that
        was loaded and then fails in a call makes the row that asked for it a row that cannot be read (point
        12: the fixed sentence, the error printed); the making reads the other rows.

    A26, POINT 23, ADDED AT 17:40 UTC, 5 DECEMBER 2026 (no score exists; nobody has opened the queue's records). The
    comparison of round 3 returned at 17:28 UTC (reading/compare/round3.json): on the 106 cases that stood the two
    makings agree in every name and give every answer, and both do what points 19 and 21 ask. It added two cases
    (108 now, 43 silences) and made two choices without having seen point 22, which was written while it ran.
    (23) BOTH CHOICES ARE THOSE OF POINT 22 AND STAND: a word that is no rule's names no best rule, also where
        scores.json holds an entry under its key (point 22 (a); making B has this to change); a helper whose
        function is no function, and a helper whose file ends the process while it is loaded, are helpers that
        cannot be loaded (point 22 (c); making A has these two to change). Nothing is turned.
        For the report: where the helper fails in a call after it was loaded, the row has no word with the
        sentence 'a record has a form that the harness does not write', though the record is as the harness
        writes it; the frozen helper cannot do this but where the machine fails.
        A record: the three made-up folders that the first comparison left in reading/compare/round1/work (138
        files, 8 MB) were moved out of the experiment's folder at 17:40 UTC, to three_d/exp1_moved_out, so that
        a fourth round has room under the 30 MB of reading/; a note lies in their place.

    A26, POINT 24, ADDED AT 19:09 UTC, 5 DECEMBER 2026 (no score exists; nobody has opened the queue's records). The
    comparison of round 4 returned at 18:41 UTC (reading/compare/round4.json): on the 108 cases that stood the two
    makings agree in every name and give every answer, and both do what points 22 and 23 ask. They part in two
    places that no record of the queue and no run under the harness can reach (a rule's word with a zero before
    its number; something that can be called and is no function under the helper's name), and the comparison
    names a harder reading that neither takes. Each round has found a finer place of this kind. This point closes
    the two classes and says when the makings are done. The mends of round 4 had begun when it was written; the
    coordinator stopped them and they begin again with it.
    (24) (a) THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1, rule2, rule3, rule4, rule5, rule6, rule7
        (protocol, 4.4; rules.py, RULES), spelled exactly so. Nothing else under best_rule names a best rule:
        not rule07, rule0, rule8 or rule10, not the prior, not a word with anything before or after it. The rows
        that read that number then cannot be read. This takes the place of the form 'the word rule and digits'
        of point 22 (a); both makings change one pattern, and the choice of round 4 on a zero before the number
        is a part of it.
        (b) THE HELPER IS A FUNCTION: what stands under the name caught_nine_in_ten in
        protocol/power_of_the_rule.py is taken only if it is a function of Python defined in that file (a def);
        a class, an object that can be called, a built-in or anything else under the name is a helper that
        cannot be loaded: an error and no reading (points 19 (d), 21 (c), 22 (c)).
        (c) A HELPER THAT ENDS THE PROCESS, while it is loaded or in a call, ends the making with the exit code
        that the helper gave, 0 among them, and without a reading. No making can do otherwise, and
        print_scores.run_making refuses a making that wrote no file whatever its exit code. 'An exit code that
        is not 0' of point 19 (d) does not hold in that one state; the report says so. The frozen helper does
        neither.
        (d) WHEN THE MAKINGS ARE DONE. They are done when they agree in every name and number on every case of
        the records, both give every answer by construction, every planted fault that can change an output is
        noticed by a case, and both do what the points of this amendment decide. FROM ROUND 5 ON a place where
        the two part that this amendment does not decide, and that no record of the queue and no run under the
        harness can reach, is NO finding for either making and adds no case: the comparison lists it among the
        silences for the report, with the two readings and the harder one, and the makings stay as they are. A
        place that a record of the queue or a run under the harness CAN reach stays a finding, always.

## Added 03:38 UTC, 6 December 2026: the hold of the frozen files after the scores were printed (A28; a record for A25, point 2)

A28. THE HOLD AFTER PRINTING. The queue ended at 02:41:15 UTC on 6 December 2026 with every job done and no cut in
    force. print_scores.py ran once, from 02:48:06 to 02:51:05 UTC (exit code 0, nothing on the error stream;
    what it printed is report_printed_0248.txt, 95 lines). It ran both makings; it printed 'agree' for each of
    the seven rows, then the scores, then the words: every row 'not decided: not trained out'.
    (1) THE HOLD THAT A25, POINT 2, ASKS OF THE COORDINATOR. Right after the printing, between 02:51 and 02:53
        UTC, I held every file that runs/freeze.json names against the SHA-256 that the freeze holds for it, by
        commands of my own whose output stands in no file. So that the outcome stands in one, the same hold was
        made again at 03:37:43 UTC by followup/hold_after_printing/hold.py, which reads the runs folder and
        changes nothing in it; its answer is followup/hold_after_printing/hold.json. Both times the outcome was
        the same: of the 1,798 files that the freeze names, 1,796 have its digest, none is missing, and among the
        1,796 are scores.json (f88a5bfd...5088be), scores_second.json, scores_second_threshold.json,
        trained_out.json and test_eyes_begun.json. The two that differ are logs that gained lines AFTER the freeze
        took their digests: logs/the_freeze.log (the digest in the freeze is that of the empty file; the log then
        gained its two lines, the second of which names the SHA-256 of freeze.json, b53cbca3...9fbd97, which is
        the SHA-256 that freeze.json has) and queue.log (the digest is that of its first 20,727 bytes; the log
        then gained the line of the freeze's end and the line 'queue ended: every job is done'). No making
        changed a file of the scores: scores.json has the digest of the freeze after both makings ran.
    (2) THE TWO MAKINGS WROTE THE SAME BYTES (runs/makings/making_1.json and making_2.json, one SHA-256,
        57410f17...fbcbce); what that shows and what not is item 25 of DISCLOSURES.md. Where a text of this
        experiment names 'the making that holds', it is making 1, and making 2 says the same to the byte.
    (3) STEP 11 WAS NOT STARTED AND WILL NOT BE. No row calls seeds 3 and 4 (seeds_3_and_4.called is false in
        all seven rows): runs/step_11.json and runs/scores_step_11.json do not exist. The mend of step 11 that
        A27 fixed by digest was not put in place; the harness's files are those that the queue ran with.
    (4) WHAT IS CLOSED FROM NOW ON. The test eyes 6007 and 6008 were read once, by the queue's step, from
        02:09:14 UTC on, and their scores are printed. Nobody trains an arm of this experiment further, nobody
        scores a network on these eyes again, and no margin, line or rule of 3D-1 is changed. Whatever is run
        next in three dimensions is a new experiment with a text of its own and test eyes that nobody has scored.
    (5) WHAT THE COORDINATOR HAD READ OF THE SCORES WHEN THE REPORT WAS ORDERED (02:55 UTC): the printed file,
        trained_out.json, freeze.json, and of making 1 the word, the sentence names, the guard, the steps, the
        call and the cut of each row.

## Added 05:17 UTC, 6 December 2026: rulings on what the two readers of the report asked of the coordinator (A29)

A29. Two readers attacked the report of stage S (report/attack_claims.json and attack_missing.json, about 05:10 UTC).
    Neither found a sentence that reads a difference between two arms as a finding. They asked rulings:
    (1) HOW THE READS OF THE TEST EYES ARE TOLD. Not 'before any test eye was read' and not 'read once' without
        more. The words are: the reading was fixed before the queue's first job on the test eyes; the queue
        scored every trained network on them once; a trial of the harness's code had read one scan of test eye
        6007 before any training (DISCLOSURES.md, items 1 and 12; item 28 says what the older sentences mean).
    (2) A SIGNAL VOLUME IS NOT EARNED. The table of section 5 asks 'if S2 passes' for it and no row has a pass.
        The sentence of defaults beside the table names less (the checks pass; stage S has not failed S1), and
        the fixed texts do not say whether the guard's word counts as 'has not failed'. The report says both;
        its page for the owner says 'not earned', never 'the texts are silent'. Which of the two places is to
        hold in a later experiment is the owner's to say.
    (3) STAGE R. The texts fix that stage R starts after the freeze and reads frozen weights and thresholds;
        they give three cases for which arm it starts from (addendum 1, the entry that the report quotes),
        name the weights of R0 and a line of its own for R3. They do not say which weights of R or of N it
        reads when an arm was trained again, nor whether guard (1), which is worded 'for every reading',
        reaches the readings of stage R. The harder of the two readings is that it does: no word about real
        volumes from an arm that was not trained out, so none from arm R as it stands, and on arm R0, which
        was trained out at 2,000 steps, the texts allow no word 'a gain'. The texts' rule for a tie (the harder
        reading holds) is worded for the reading of section 5; no text says that it reaches this place. THE
        COORDINATOR RULES, as a ruling of the coordinator and no fixed text: until the owner decides otherwise
        the harder reading holds, and no stage R is started on the weights of 3D-1. The report tells the texts
        as they are, the two readings, and this ruling as the coordinator's.
    (4) 'CAUGHT NINE TIMES IN TEN'. Section 5 asks for this number beside every 'not decided', and the reading
        gives it for a difference that does not count at its margin and leaves it out for one that does. So an
        empty cell shows that a difference counted. The column stays, as the fixed text asks; the report says
        in one plain sentence what an empty cell is, and that under guard (1) this is no word and no finding: a
        difference of an arm that is not trained out may count only because one side has come further. The
        sentence 'it prints no outcome of a test' goes; true is 'it gives no word of a test'. Paragraphs that
        list which cells are filled are shortened to a pointer to the column.
    (5) THE RATIOS OF SEEDS 1 AND 2 stay in the section on the guards, under a head that says that no rule reads
        them: they tell how far one ratio of the guard moves between two trainings (0.005 to 0.033), which a
        reader needs to weigh a ratio that lies 0.0026 from the line. The report draws nothing from them, and
        says that at 4,000 steps there is one twin an arm, so that no such spread can be given there.
    (6) WHAT WAS KNOWN OF THE GUARD BEFORE THE READING WAS FIXED is item 29 of DISCLOSURES.md; THE LINE AT 4,000
        STEPS as a reading of a short text is item 30. The report tells both.
    (7) WHAT A TWIN IS goes into the report's section on the guard and, in one clause, into its brief and its
        page for the owner: a twin is a new training from its first step with twice the steps, its rate
        schedule stretched and other windows; 'still learning' is short for 'trained twice as long, its loss
        ended more than 5 % lower'. How many steps would be enough is not known, and the guard did not measure it.
    (8) SMALLER POINTS. The report names, without their values, the keys of making 1 that it leaves out; of a
        rule's number outside a gate of R2 it gives the number in its table and no sentence. Items 6 and 7 of
        the disclosures are told with the sentence that addendum 2, section 5, made both the rule at 08:56 UTC
        on 5 December. What the coordinator had read of the scores when the report was ordered is A28, point 5.

## Added 06:07 UTC, 6 December 2026: 42 of the 50 trained networks were scored on the test eyes (A30; a correction of A29, point 1)

A30. The last check of the report (report/check.json, about 06:05 UTC) found that the words which A29, point 1, gives
    for the reads of the test eyes say too much in one place: 'the queue scored every trained network on them
    once'. By the files the queue trained 50 networks and scored 42 of them on the test eyes, each once
    (harness/runs/scores.json holds 42 runs; the queue's log has 50 lines 'end train' and 42 lines 'end test eyes'
    of a run). The eight without scores are the twins that only the guard reads: R0_s0_4000, 2D-P_s0_4000 and
    the six twins of 8,000 steps of R, H, N, Z, X and 2D-V. They were scored on no eye: the guard reads their
    training loss alone. THE WORDS ARE, from now on: the queue scored on the test eyes, each once, the 42 trained
    networks that a row or a table reads; the eight twins that only the guard reads have no scores. Where A29,
    point 1, or item 28 of DISCLOSURES.md says 'every trained network', this is what is meant; item 31 of
    DISCLOSURES.md says the same. That both test eyes are spent does not change by it.
