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
