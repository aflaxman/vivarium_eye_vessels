async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'capillary-port',
  description: 'Port the capillary pattern into the package by specification v3: work packages in waves on side branches, each wave integrated, the reference test as checkpoint; then documents, two independent reviews, fixes and a last check',
  phases: [
    { title: 'Build', detail: 'work packages in waves: side by side on branches of their own, then integrated' },
    { title: 'Document', detail: 'documents, packaging, whole suite' },
    { title: 'Review', detail: 'two independent reviewers: against the specification, and as a maintainer' },
    { title: 'Fix', detail: 'findings fixed and checked' },
  ],
}

const ARGS = {
 "review_specification": "- The reference test of 8.1: run it yourself on the three eyes, and build one further eye of the eight with the package and with the prototype and compare piece for piece. - Every parameter of bed_params.PARAMS against the appendix; every stream against the table of 6.1. - The same tissue in two fields that overlap (test 50), on an eye that no builder used. - The seven tests that the builder's review said cannot hold as stated (5, 21, 22, 30, 44, 47, R6): what became of each. - WHAT THE COORDINATOR OF THE PORT COLLECTED WHILE IT WAS BUILT (hold each against the code and say what should become of it): (1) the seven entries 'Decisions of the coordinator after the port was launched' at the end of 9.0 of the specification (nine by now: read to the end of 9.0): is the code what each entry says; (2) the weights of the regression (6.3 item 5 against 3.1 step 9c); (3) the border of the occupancy of a bed at the edge of its box; (4) `lumen_clip`, a parameter that nothing reads, and two places at one point, both kept as the prototype had them; (5) `near_fovea` and `large_from_disc`, rules that the prototype did not have: are they named as such; (6) the parameters that no test holds (about 110 of 164 when the first wave was merged): list the ones that can be changed without a test failing and say which of them a user would set; (7) the bed of the nerve fibre layer: the two places where the code was ported against the text of 3.6 (items 3 and 6) and the reach of the rule (up to 1.0 mm where ends are tied, 0.6875 mm stated): does the halo that the tests ask of it hold on an eye that no builder used; (8) retina/layers.py computes four functions in the prototype's order of operations since wave 2: are the layers of the seed that the tests hold what they were, to the digits the tests state, and does anything that reads a depth change; (9) the measuring functions: no row of TARGETS keeps a number that the package cannot measure again (entry 7): for every row that is MEASURED on eyes of the prototype, run its function on the eight development eyes and hold the result against the stored value; L2 with from_both=True, H1 by inside_drawn_lumens, F8 with the margin; (10) byte for byte only in the reference numerical environment (entries 2 and 4): with the AVX-512 code of numpy switched off, is the reference test skipped and not failed, and which tests then still hold the pattern. (11) the fit tests of the modules do not hold the sign of the lean across the seam between beds and nerve_fibre (a turned sign changes what the carried rule picks only at an exact tie): is that enough for a rule that reads the lean otherwise; (12) entry 9: one order of a box in the whole package (x0, x1, y0, y1): is any box or window of vnv/capillary_anatomy.py still in the other order, and does one test hold a box that is not square about the origin through tissue, fields and the measuring functions; does validate ask of the description for the caliber traits of the eye; (13) the harness of the reference puts three private functions of nerve_fibre.py in place for the length of a block: what breaks if one is renamed, and does a test say so.",
 "review_maintainer": "- The suite with VEV_DATA_DIR set to an empty directory and with the reference data present. - Time and peak memory of a 3 mm and a 6 mm field against 9.3. - That no output of simulate run, network.generate and vessel_dataset changed (one eye and one dataset from the development branch and from this branch, byte for byte). - That nothing new draws from the growth engine's generator and no module of retina/ makes a generator. - WHAT THE COORDINATOR OF THE PORT COLLECTED WHILE IT WAS BUILT: (1) where the reference networks live (a cache of about 60 MB that a restart can clear): do the documents say how they are made again and what is skipped without them; (2) the builders left comparison scripts outside the repository (the scratch folders port_b_work to port_l_work): which of them does the repository need as a test or a tool; (3) the time of the whole suite with the new tests against the time before (1,366 tests, about 15 minutes), and the ten slowest new tests. (4) the run with every adapter of the port at once was made from scratch (port_w2_work) and is no test of the repository: does the reference test of wave 3 cover what it showed.",
 "resume_notes": {
  "integrate:4": "WHAT THE COORDINATOR ASKS OF THE INTEGRATOR OF WAVE 4 (decision D23, entry 11 (j) at the end of 9.0 of the specification; a report, not a change: the port carries the solve as it runs). (1) Say which treatment the package's solve has at the arterial roots of a field (an inflow given, or a pressure given) and what it does with a vessel that the edge of what is saved cuts. (2) On the 6 mm field of one reference eye give the pressures that the solve yields at the arterial roots (the largest and the 95th centile, in mmHg) beside the pressures of the arterial tree at the same roots, and the same for the venous side. An outside check of another solve, one that forces the demand of the tissue through every arterial root, found up to 538 mmHg at arterial roots of 6 mm fields where the tree has 45 to 57: if the package's solve does the same, say so plainly, because its speeds go into rendered pictures. (3) Entry 11 of 9.0 (the order of the removal and of the bed of the nerve fibre layer, the bound of 1.0 mm) is NOT built in this wave: it is for the work packages that follow the port."
 }
}

// The waves of the port are written into this file; what a launch passes as args is laid over them
// (only_waves: stop after the waves; first_wave, last_wave: keys of the first and last wave to build;
// resume_notes; history: what earlier launches built).
const PORT = Object.assign({
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "what": "capillary_port",
 "spec": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/v3/capillaries_spec_v3.md",
 "base_worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_base",
 "base_branch": "wip/capillary-port",
 "against": "3cbe420",
 "context": "WHAT IS BUILT NOW, AND WHAT IS NOT\nThe port of the capillary pattern into the package, by section 9 of the capillary specification, version 3 (/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/v3/capillaries_spec_v3.md;\nits head says where every piece of evidence lies, and design/v3/findings.md what two reviews found and what became of\nit). Three rounds of prototypes arrived at a bed that is grown; the prototype that stands is\n/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/proto (the ten files of the pattern that 9.0 names, 4,303 lines, with the tools that ran and\nmeasured it beside them; README.txt) and was measured by two independent measurers. The port puts its rules into\ntyped, checked and tested modules of the package, on top of the base that the development branch holds\n(retina/tissue.py, layers.py, hemo.py, interchange.py, vnv/capillary_anatomy.py). It starts from commit 3cbe420\nof the development branch: the base of the specification (6acab4b) with one commit of small fixes on top (a band\nabout the zone, and the plateau of ring_speed, are refused where a part of them lies outside field and margin; three\ntests). It does NOT improve the pattern: the reference test of section 8.1 (the package builds the prototype's\nnetworks of three eyes piece for piece) is the judge, and it can only judge a port that changes nothing. Not in the\nport (9.3): the nerve fibre bed in sheets (3.6), a flow that is even, another rule for what is drawn, the instrument\nmodel.\n\n- The prototype runs on the growth engine as it was at commit c632059 (worktree /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin, src on the path)\n  with /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit; design/v3/checks/ shows that the engine of the base grows the same eyes.\n- The growth engine does not change: the eyes that a field is built on are the eyes of the package as they are.\n- The exchange format's roles and keys change with package A (the base says they may, until a generator has written\n  its first network); the format version stays 1.\n- From wave to wave a file changes hands (9.0): vnv/capillary_anatomy.py with its tests goes from A to L, beds.py\n  from B to E, wiring.py from D to M, capillaries.py from H2 to K. No two packages of a wave write one file.\n- Networks, cached eyes and reference files are data: they go into the data directory\n  (~/.cache/vivarium_eye_vessels/, or VEV_DATA_DIR), never into the repository; tests that need them are skipped where\n  they are absent, and the suite must pass with VEV_DATA_DIR set to an empty directory.\n- The machine is shared with other experiments, and a queue of network trainings has priority: prefix every command\n  that runs longer than a few seconds with `nice -n 15`, run one process at a time and load no PyTorch. Four\n  processes of other work were killed by the memory limit tonight; a field of 6 mm needs 0.7 GB (9.3), and nothing\n  of the port needs more than 2 GB.\n- Read the clock (date -u) in the same step as any time you write down.",
 "waves": [
  {
   "key": "1a",
   "packages": [
    {
     "key": "a0",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_a0",
     "branch": "wip/port-a0",
     "task": "Work package A0 of section 9.2 of the specification: the first commit of A, on which every other package builds. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. Build ONLY what 9.0 calls the first commit of wave 1: retina/bed_params.py with the whole second table of the appendix (PARAMS and parameters, with tests/test_retina_bed_params.py), and in retina/tissue.py the hash functions with a name as key, rehash, normal_of, cell_names and the stream table of 6.1 (with their tests in the built test file of tissue). Nothing else of A: the rest of A is built by a colleague in the next wave on top of your commit. The keys and hashes of seven seeds that tests/test_retina_tissue.py holds exactly must stay as they are, and the five streams that are read keep their numbers."
    }
   ],
   "integrate": "3. This wave is one package; hold it against 9.0 ('The first commit of wave 1') and against the appendix: every name of the second table is in bed_params.PARAMS with its default. Then prepare the next wave: from the integrated branch create its worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_a -b wip/port-a wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_b -b wip/port-b wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_c -b wip/port-c wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_d -b wip/port-d wip/capillary-port . Check that each holds the merged modules."
  },
  {
   "key": "1b",
   "packages": [
    {
     "key": "a",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_a",
     "branch": "wip/port-a",
     "task": "Work package A of section 9.2 of the specification: the base amended, and the parameters (the rest of A). Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. The first commit of A is on your branch already (bed_params.py and the hashes of tissue.py): build the rest of the entry. Of its files docs/model.md is not yours here: report what its section 12 will have to say (streams, roles, the defaults that change)."
    },
    {
     "key": "b",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_b",
     "branch": "wip/port-b",
     "task": "Work package B of section 9.2 of the specification: the grower. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    },
    {
     "key": "c",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_c",
     "branch": "wip/port-c",
     "task": "Work package C of section 9.2 of the specification: the reference harness, first part. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. This wave: the copies with their checksums, the converter as_format, compare, the stage records and the substitution runner, as far as they need nothing but the roles of A (your entry says what needs A, D and G: that is the next wave). The reference networks and cached eyes go into the data directory (~/.cache/vivarium_eye_vessels/capillary_reference/, or VEV_DATA_DIR), never into the repository; a test that needs them is skipped where they are absent."
    },
    {
     "key": "d",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_d",
     "branch": "wip/port-d",
     "task": "Work package D of section 9.2 of the specification: the plan of an eye. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    }
   ],
   "integrate": "3. The wave is merged when (9.0, the table of waves): tests 1 to 20, 24, 28, 29, the plan halves of 30 and 34, 35 (the dictionary) and 62 pass, and the substitution run of B gives the reference network of the eye (Q2 to Q5 of 8.1). Run them and say plainly for each whether it holds; a test that cannot hold yet because it needs a later wave is named with the wave. Then prepare the next wave: from the integrated branch create its worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_e -b wip/port-e wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_f -b wip/port-f wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_g -b wip/port-g wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_l -b wip/port-l wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_c2 -b wip/port-c2 wip/capillary-port . Check that each holds the merged modules."
  },
  {
   "key": "2",
   "packages": [
    {
     "key": "e",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_e",
     "branch": "wip/port-e",
     "task": "Work package E of section 9.2 of the specification: one bed from fields. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    },
    {
     "key": "f",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_f",
     "branch": "wip/port-f",
     "task": "Work package F of section 9.2 of the specification: what the beds read of an eye. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    },
    {
     "key": "g",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_g",
     "branch": "wip/port-g",
     "task": "Work package G of section 9.2 of the specification: the bed of the nerve fibre layer, the rule that is carried. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. The rule of 3.6 in sheets is NOT built here: it plugs in later behind NerveFibreRequest (9.3)."
    },
    {
     "key": "l",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_l",
     "branch": "wip/port-l",
     "task": "Work package L of section 9.2 of the specification: the measuring functions of the pattern. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    },
    {
     "key": "c2",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_c2",
     "branch": "wip/port-c2",
     "task": "Work package C of section 9.2 of the specification: the reference harness, second part. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. The first part is on your branch. This wave: reference_layers (needs A), ReferencePlan (needs D) and reference_nerve_fibre_bed (needs G: if G is not merged when you come to it, write it against the interface NerveFibreRequest / NerveFibreBed of 3.6 and say so), and the tests of the entry up to Q1; the substitution run of D (the plan is merged). The substitution run of E is run by whoever merges this wave, when E is there: leave the runner ready for it and say how it is called."
    }
   ],
   "integrate": "3. The wave is merged when: tests 21, 23, 25, 26, 36 to 40, 63 and 75 pass and the substitution runs of D and E give the reference network. Run them and say plainly for each whether it holds. Then prepare the next wave: from the integrated branch create its worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_h1 -b wip/port-h1 wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_h2 -b wip/port-h2 wip/capillary-port . Check that each holds the merged modules."
  },
  {
   "key": "3",
   "packages": [
    {
     "key": "h1",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_h1",
     "branch": "wip/port-h1",
     "task": "Work package H1 of section 9.2 of the specification: the places of a field. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    },
    {
     "key": "h2",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_h2",
     "branch": "wip/port-h2",
     "task": "Work package H2 of section 9.2 of the specification: one field. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. H1 is built beside you: its module places.py lies below fields.py (1.1); agree on names through the public names of 1.1 and say in your report what you assumed of it."
    }
   ],
   "integrate": "3. THE CHECKPOINT OF THE PORT. The wave is merged when the reference test Q1 to Q6 of 8.1 passes on the three eyes 6001, 6002 and 6003, with tests 22, 27, 30 to 34, 35 (the import order), 41 to 46, 48 to 61 and 66, and the substitution of wire._no_blood. Run the reference test and say plainly, with the numbers of pieces compared and the first piece that differs if one does, whether it passes. If it does not: find with the stage records and the substitution runs which package departs, mend it there with a test, and say what was wrong. Nothing later rests on a reference test that fails. Then prepare the next wave: from the integrated branch create its worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_k -b wip/port-k wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_m -b wip/port-m wip/capillary-port ; git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_i -b wip/port-i wip/capillary-port . Check that each holds the merged modules."
  },
  {
   "key": "4",
   "packages": [
    {
     "key": "k",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_k",
     "branch": "wip/port-k",
     "task": "Work package K of section 9.2 of the specification: the solve. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    },
    {
     "key": "m",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_m",
     "branch": "wip/port-m",
     "task": "Work package M of section 9.2 of the specification: the drawn table of section 4. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. The growth engine does not change and the eyes are the eyes of the package as they are: the rule reads the node table as it comes (octa/design/v3/NOTE_FROM_THE_COORDINATOR_2306.md)."
    },
    {
     "key": "i",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_i",
     "branch": "wip/port-i",
     "task": "Work package I of section 9.2 of the specification: calibration check and report. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it."
    }
   ],
   "integrate": "3. The wave is merged when tests 47 and 67 to 74 pass and the report runs. The reference test of wave 3 must still pass with `stems` = 0. Say plainly for each whether it holds, and give the tables of the report as they come out. Then prepare the next wave: from the integrated branch create its worktrees with branches of their own, with exactly these commands: git -C /home/user/vivarium_eye_vessels worktree add /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_j -b wip/port-j wip/capillary-port . Check that each holds the merged modules."
  },
  {
   "key": "5",
   "packages": [
    {
     "key": "j",
     "worktree": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port_j",
     "branch": "wip/port-j",
     "task": "Work package J of section 9.2 of the specification: into the simulation, documentation. Your entry in section 9.2 of the specification lists your files, the sections to read, what is ported from which file of the prototype, the public functions with their signatures, the tests, what you need and what you hand on. Build exactly that. Read first: 9.0 (the three rules of the port and the waves), 9.1 (what replaces the prototype's hashing.py, tissue.py and layers.py, and the order of a box), the sections your entry names, the rows of design/v3/port_map.md for the files you port, and the public names of 1.1. Port the code as it runs; where the text and the code differ, port the code and report it. The shipped model specification asks for no field, so no output of `simulate run`, of network.generate or of vessel_dataset changes: hold that with a test."
    }
   ],
   "integrate": "3. The wave is merged when tests 64 and 65 pass, the reference test still passes, and the whole suite passes once: run it at nice 15 and give the count."
  }
 ],
 "documents": "The capillary beds exist in the package now. CLAUDE.md, docs/model.md (section 12 and what follows from it), docs/validation.md, README.rst and CHANGELOG.rst say what the package can do (build the network of a field of an eye, save it in the exchange format, measure it), with which rule of the drawn table, and what is not there (the nerve fibre bed in sheets, an even flow, the instrument). The sentences of CLAUDE.md that say no capillary bed is built yet are brought up to date, and so are the counts (tests, parameters, streams, roles, targets). Numbers that were measured on the prototype are named as such, with the eyes; the declared misses of section 4 stand in the documents as known differences from real eyes.",
 "review_specification": "- The reference test of 8.1: run it yourself on the three eyes, and build one further eye of the eight with the package and with the prototype and compare piece for piece. - Every parameter of bed_params.PARAMS against the appendix; every stream against the table of 6.1. - The same tissue in two fields that overlap (test 50), on an eye that no builder used. - The seven tests that the builder's review said cannot hold as stated (5, 21, 22, 30, 44, 47, R6): what became of each.",
 "review_maintainer": "- The suite with VEV_DATA_DIR set to an empty directory and with the reference data present. - Time and peak memory of a 3 mm and a 6 mm field against 9.3. - That no output of simulate run, network.generate and vessel_dataset changed (one eye and one dataset from the development branch and from this branch, byte for byte). - That nothing new draws from the growth engine's generator and no module of retina/ makes a generator."
}, ARGS)
// args: { scratch, what, spec, base_worktree, base_branch, against, waves: [{ key, packages: [{ key, worktree, branch, task }], integrate }], context, review_specification, review_maintainer, documents }
const N = PORT.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const BASE = PORT.base_worktree
const BASE_BRANCH = PORT.base_branch
const AGAINST = PORT.against
const env = wt => 'cd ' + wt + ' && PYTHONPATH=' + wt + '/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const TRAILERS = `Commit messages are in the imperative, say what changed and why, and end with exactly these two lines:
[Left out of this copy: the line that names the co-author of a commit.]
Claude-Session: https://claude.ai/code/session_01U4Qk2Zw65JYjTrDCWeGrpE`

const CONTEXT = `THE PROJECT
The package vivarium_eye_vessels (repository ${REPO}; read CLAUDE.md first) simulates the development of the blood vessels of the healthy human retina. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms.

${PORT.context}

THE SPECIFICATION is the authority: ${PORT.spec}. Read the sections that your work names before you write. Where it is silent, contradicts itself or cannot be built as written, choose the simpler reading, do it, and report it. Where it says that a module is taken from a prototype, port that code, do not write it anew.

RULES OF THE PACKAGE (CLAUDE.md has them in full)
- No existing output changes: the eye of a seed is the eye it was (tests/test_retina_engine.py holds that), the node table and everything computed from it stay as they are, and nothing new draws from the growth engine's random generator.
- Python 3.11 to 3.13; type hints on every function; black with line length 94 and isort with the black profile (the pinned versions are in setup.py; run /opt/vev/bin/black and /opt/vev/bin/python -m isort); sparse comments; descriptive names; docstrings that say what a function gives, in plain words.
- Code and documents say nothing about how the work was organised, name no development tool and no AI product.
- Data-use rules (CLAUDE.md, "Data Use Rules"): no image or label of the ROSE datasets enters the repository, as a file, as an array in code or as part of a figure; numbers measured on them may, with their citation. The package never downloads ROSE. A test that needs a real data set reads it from the cache directory and is skipped where it is absent.
- Test parts of the real label sets (the ROSE-1 test folders, Giarratano regions 31 to 55, all of OCTA-500) shape nothing: no number in code or documents is fitted on them.
- Parameters live in a dictionary or a frozen record with defaults and are merged by a function that refuses unknown names and lists of the wrong length, as plexus.parameters does.
- Non-Python files that the package reads go into PACKAGE_DATA (setup.py) and MANIFEST.in; every import is a declared requirement; tests/test_packaging.py checks both.
- Do not touch CODEOWNERS, .github/, update_readme.py, environment.sh, artifact_requirements.txt, LICENSE, .zenodo.json, or __uri__ in __about__.py.
- ${TRAILERS}
- Commit on your branch only. Never push, never create a pull request, never touch the checkout at ${REPO} (work in the worktree you are given).

MACHINE
Four cores and 15 GB of memory that other jobs share: one process at a time, keep any process under about 2 GB. The whole test suite takes 10 to 20 minutes; run the tests of your own files often and the whole suite only where your task says so.`

const WP_SCHEMA = {
  type: 'object',
  properties: {
    branch: { type: 'string' },
    commit: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    public_functions: { type: 'array', items: { type: 'string' } },
    tests: { type: 'string', description: 'which tests of the specification are written, how many pass, which are left and why' },
    departures: { type: 'array', items: { type: 'string' }, description: 'every place where you departed from the specification or found it silent or wrong, with what you did' },
    not_done: { type: 'array', items: { type: 'string' } },
    for_the_documents: { type: 'array', items: { type: 'string' }, description: 'what CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst will have to say' },
  },
  required: ['branch', 'commit', 'files', 'public_functions', 'tests', 'departures', 'not_done', 'for_the_documents'],
}

const history = PORT.history || []
phase('Build')
const KEYS = PORT.waves.map(w => w.key)
const FIRST = PORT.first_wave ? KEYS.indexOf(PORT.first_wave) : 0
const LAST = PORT.last_wave ? KEYS.indexOf(PORT.last_wave) : KEYS.length - 1
if (FIRST < 0 || LAST < FIRST) throw new Error('first_wave and last_wave are keys of waves, in their order: ' + KEYS.join(', '))
for (const wave of PORT.waves.slice(FIRST, LAST + 1)) {
  const built = await parallel(wave.packages.map(p => () => agent(
    `${CONTEXT}

YOUR TASK
${p.task}
Work in the worktree ${p.worktree} (branch ${p.branch}). Run Python as: ${env(p.worktree)} -m pytest -q --no-header -p no:cacheprovider tests/<your test file>
Do not edit CLAUDE.md, README.rst, CHANGELOG.rst or docs/: report what they will have to say. Commit your work on the branch when your tests pass and black and isort are clean.
${history.length ? 'What was built before you, as its authors reported it: ' + JSON.stringify(history) : ''}`,
    { label: 'build:' + p.key, phase: 'Build', schema: WP_SCHEMA },
  )))
  const integrated = await agent(
    `${CONTEXT}

YOUR TASK: integrate one wave of work packages.
Colleagues built these packages on branches of their own, each from the branch ${BASE_BRANCH}: ${JSON.stringify(built)}
1. In the worktree ${BASE} (branch ${BASE_BRANCH}) merge their branches (git merge --no-ff, one after the other; resolve what conflicts). Read every merged file once: do the pieces fit each other (names, units, types, what one hands the other)? Fix what does not fit, with a test, and say what you fixed.
2. Run the tests of the new files and the engine, network, dataset and packaging tests; black and isort.
${wave.integrate || ''}
Run Python as: ${env(BASE)} -m pytest ...
Do not edit CLAUDE.md, README.rst, CHANGELOG.rst or docs/ yet; report what they will have to say.${(PORT.resume_notes || {})['integrate:' + wave.key] ? '\n\n' + PORT.resume_notes['integrate:' + wave.key] : ''}`,
    { label: 'integrate:' + wave.key, phase: 'Build', schema: WP_SCHEMA },
  )
  history.push({ wave: wave.key, built, integrated })
}

if (PORT.only_waves) return { history }

phase('Document')
const documented = await agent(
  `${CONTEXT}

YOUR TASK: documents, packaging and the whole suite.
The branch ${BASE_BRANCH} in the worktree ${BASE} holds new work (git log and git diff against ${AGAINST}). What its authors reported: ${JSON.stringify(history)}
1. Read every new and changed file. Then bring the documents up to what the code is, in the manner of the documents as they stand (read how docs/model.md, docs/validation.md, CLAUDE.md, README.rst and CHANGELOG.rst speak, and write like them): the modules under "Architecture" in CLAUDE.md, commands under "Development Commands", the interface statements (CLAUDE.md and the package docstrings agree word for word where they state an interface), docs/model.md and docs/validation.md for what is modelled, what is not and how it is tested, an entry in CHANGELOG.rst under Unreleased, the number of tests and of parameters wherever the documents give them. Every number in a document is one you computed or read from the code. Say plainly what is not in the package yet.
${PORT.documents || ''}
2. Packaging: setup.py (requirements, console scripts, PACKAGE_DATA), MANIFEST.in and tests/test_packaging.py as they need to be.
3. Run black --check, isort --check, the reStructuredText check (uv run --no-project --with docutils --with pygments python ${N}/merge/rst_check.py README.rst CHANGELOG.rst) and the WHOLE test suite once at the end: ${env(BASE)} -m pytest -q --no-header -p no:cacheprovider
Commit. Report the count of tests and anything that fails.`,
  { label: 'document', phase: 'Document', schema: WP_SCHEMA },
)

const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    examined: { type: 'array', items: { type: 'string' } },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['defect', 'departs from the specification', 'weak test', 'document', 'minor'] },
          where: { type: 'string' },
          finding: { type: 'string' },
          evidence: { type: 'string' },
          remedy: { type: 'string' },
        },
        required: ['severity', 'where', 'finding', 'evidence', 'remedy'],
      },
    },
    surviving_mutants: { type: 'array', items: { type: 'string' } },
  },
  required: ['examined', 'findings', 'surviving_mutants'],
}

phase('Review')
const REVIEW_HEAD = `${CONTEXT}

You are an independent reviewer. The branch ${BASE_BRANCH} (worktree ${BASE}; do not change it, work on copies under ${N}/review_${PORT.what}/<your label>/) holds new work: see git log and git diff against ${AGAINST}. You did not write it; assume it has defects. For every finding give the place, the evidence (what you ran) and a remedy.`
const reviews = await parallel([
  () => agent(
    `${REVIEW_HEAD}
Your label: specification. Your side is whether the code is what the specification says and whether it is right.
- For each module, go through the specification's text for it line by line: a function, a column, a rule or a default that is missing, different or added.
- Numbers: hold what the code computes against the values the specification quotes and against the prototypes and experiments it was ported from, on the same inputs.
- "No eye changes": grow four eyes with ${AGAINST} and with this branch and compare the node tables and the state entry for entry; check that nothing new reads the growth engine's generator.
- Determinism: the same call twice in fresh processes with different PYTHONHASHSEED; with numpy's AVX-512 and AVX2 code switched off (NPY_DISABLE_CPU_FEATURES); say what is the same to the last bit and what within a tolerance, and whether the tests ask for the right one.
- Tests: for each new test file make at least six mutants of the code that a good test should catch (a sign, an off-by-one, a swapped argument, a wrong default, a missing rule) and report the ones that survive.
${PORT.review_specification || ''}`,
    { label: 'review:specification', phase: 'Review', schema: FINDINGS_SCHEMA },
  ),
  () => agent(
    `${REVIEW_HEAD}
Your label: maintainer. Your side is what a maintainer and a reader meet.
- The documents against the code: every sentence of CLAUDE.md, docs/model.md, docs/validation.md, README.rst and CHANGELOG.rst that the branch added or changed, held against what the code does; interfaces as CLAUDE.md and the docstrings state them; counts of tests and parameters.
- The rules of the package: type hints everywhere, black and isort clean, no word about how the work was organised, no development tool or AI product named, the governance files byte for byte as on ${AGAINST}, parameters refused by name, the data-use rules (no array that comes from a restricted image; numbers with their citations; nothing fitted on a test part).
- Packaging: build a wheel from a clone of the branch, install it into a fresh environment with uv, import every new module from the wheel, start every console script and run the new tests against the installed package; tests/test_packaging.py.
- Errors a user meets: wrong arguments to every public function and command: is the message one sentence that names what is wrong?
- Cost: time and peak memory of what a user will call, at the sizes the specification names.
- The whole test suite once, and its time.
${PORT.review_maintainer || ''}`,
    { label: 'review:maintainer', phase: 'Review', schema: FINDINGS_SCHEMA },
  ),
])

const findings = reviews.filter(Boolean).flatMap(r => r.findings)
const survivors = reviews.filter(Boolean).flatMap(r => r.surviving_mutants)
log(findings.length + ' findings, ' + survivors.length + ' surviving mutants')

phase('Fix')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: fix what two reviewers found on the branch ${BASE_BRANCH} (worktree ${BASE}).
Findings: ${JSON.stringify(findings)}
Mutants that no test caught: ${JSON.stringify(survivors)}
For each finding: reproduce it; if it is real, fix it and add or strengthen a test that would have caught it; if it is not, say why with the evidence. For each surviving mutant add a test that kills it. Keep the documents and the counts in them in step. Then black, isort, the reStructuredText check and the whole suite. Commit as a new commit (do not amend).
Run Python as: ${env(BASE)} -m pytest ...
YOU ARE THE SECOND AT THIS STAGE. The worker of the session was restarted at 15:46 UTC on 5 December 2026 and cut the first fixer in its last step, after more than five hours: all of its work stands in the worktree and none of it is committed. Read /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/fix_capillary_port/NOTE_FROM_THE_COORDINATOR_1554.md before anything else, and do what it says: nothing is reset or made a second time; you hold the tree as it stands against every finding, mend what is open, run the whole suite once and commit.`,
  { label: 'fix', phase: 'Fix', schema: WP_SCHEMA },
)

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    head: { type: 'string' },
    findings_closed: { type: 'string' },
    new_findings: { type: 'array', items: { type: 'string' } },
    whole_suite: { type: 'string' },
    formatting: { type: 'string' },
    existing_outputs_unchanged: { type: 'string' },
    verdict: { type: 'string', enum: ['ready to merge', 'ready with small fixes', 'not ready'] },
    reasons: { type: 'string' },
  },
  required: ['head', 'findings_closed', 'new_findings', 'whole_suite', 'formatting', 'existing_outputs_unchanged', 'verdict', 'reasons'],
}

const checked = await agent(
  `${CONTEXT}

YOUR TASK: the last check before the branch ${BASE_BRANCH} (worktree ${BASE}; do not change it) is merged into the development branch.
What the reviewers found: ${JSON.stringify(findings)}. Surviving mutants: ${JSON.stringify(survivors)}. What the fixer reports: ${JSON.stringify(fixed)}
1. For each finding and mutant: is it closed? Run its scenario again or make the mutant again in a copy.
2. The whole suite once, black --check, isort --check, the reStructuredText check, git diff --check against ${AGAINST}.
3. No existing output changes: four eyes (two with default parameters, two with a coarse plexus) grown with ${AGAINST} and with this branch give the same node tables and the same state, entry for entry; 'simulate run' of the shipped specification writes the same result files; a dataset of two eyes written by vessel_dataset is the same bytes.
4. Read the whole diff once more for anything that names a tool or says how the work was organised, for anything from restricted data but cited numbers, and for anything fitted on a test part.
Verdict: ready to merge, ready with small fixes (name them), or not ready.`,
  { label: 'check', phase: 'Fix', schema: CHECK_SCHEMA },
)

return { history, documented, findings, survivors, fixed, checked }
}
