"""The merge plan of the register, part 1: seeds of eyes.

Every entry names the entries of the two readers' lists that it is made of (T: by_texts.json, C: by_code.json;
a pair (index, [k, ...]) takes only those sources of that entry) and the sources that the register's maker
added (path, words), which the build finds on their lines.  Nothing here is read by anything but
make_register.py."""

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = "/home/user/vivarium_eye_vessels/"

SPENT = "spent: scored as a test eye"
SEEN = "seen: grown or looked at, cannot be a test eye"
RESERVED = "reserved"
PROPOSED = "proposed only"
DRAWN = "a training or draw seed: may be used again, say so in the new text"
TEST = "held in a test of the package"

PROTO3 = "trees and anatomy of the package's growth engine, capillaries of the round 3 prototype 'combined'"
FUNDUS = "the package's growth engine (drawn vessels only, no capillaries)"
ANATOMY = "anatomy only (plexus.anatomy or eye_anatomy of the seed; nothing grown)"
PACKAGE = "the package's growth engine with the capillaries of the port (wt/merge_port)"
COARSE = "the package's growth engine on a coarse plexus (another eye than the default eye of the seed)"

EYES = [
    dict(n="6001 to 6008", k="eye", T=[0], st=SEEN, maker=PROTO3,
         note="By part: 6001 to 6005 trained on, 6006 for every threshold, 6007 and 6008 scored as the test (their own entries)."),
    dict(n="6001 to 6005", k="eye", T=[1], C=[53], st=SEEN, maker=PROTO3),
    dict(n="6006", k="eye", T=[2], C=[54], st=SEEN, maker=PROTO3),
    dict(n="6007, 6008", k="eye", T=[3], C=[55], st=SPENT, maker=PROTO3,
         note="Both seeds had a history before 3D-1: shaping eyes of the prototypes from round 2 on, eyes of the pilot's 2D training "
              "sets, reference networks of the port; the fundus eye of seed 6007 was a tile of blind panel 4 (their entries)."),
    dict(n="6007, 6008", k="eye", T=[17], st=PROPOSED, maker=PROTO3,
         use="3D-2 options: what the designs do with the spent test eyes of 3D-1",
         note="THESE TWO ARE SPENT (entry '6007, 6008', 3D-1: test eyes). The status here is that of the proposal alone."),
    dict(n="6001 to 6008", k="eye", T=[55], C=[82], st=SEEN,
         maker="trees and anatomy of the package's growth engine; capillaries of the prototypes of round 2 (lobules, sprouts, fitted) and round 3 ('combined')"),
    dict(n="6001 to 6008", k="eye", C=[49], st=TEST, maker=PROTO3,
         use="the reference networks of the capillary port, held in tests of the merge tree (3 mm at the fovea of 6001 to 6008, 6 mm of 6001)",
         done="held in tests of the merge tree (wt/merge_port, not yet on the development branch) by checksums; their networks lie in the "
              "cache directory and are read by the capillary report as 'another maker'; the eyes 6001 to 6003 are grown again by the "
              "tests, and the key of eye 6001 with twenty hashes of the pattern is held as it is",
         extra=[("wt/merge_port/tests/test_retina_tissue.py", "EYE_OF_THE_PATTERN = 6001"),
                ("wt/merge_port/tests/test_reference_prototype.py", "made = sources.run(modules, 6001")],
         note="The networks of the spent test eyes 6007 and 6008 are among them (cache directory, checksums)."),
    dict(n="6001 to 6008", k="eye", T=[131], st=RESERVED, maker=PROTO3,
         note="A reservation made on 5 December, after the eyes were used: all eight are seen and 6007, 6008 spent (their entries)."),
    dict(n="6001 to 6032", k="eye", T=[52], C=[79], st=SEEN,
         maker="trees and anatomy of the package's growth engine (commit c632059); capillaries of the three designs of round 1 (mesh, units, growth)",
         note="So 6009 to 6032 are used, and 6007, 6008 were in training pictures of 2D networks before 3D-1 (with other capillaries than those of 3D-1)."),
    dict(n="6001 to 6004", k="eye", T=[73], C=[94, (83, [1, 2])], st=SEEN,
         use="E21, the trees near the macula (harness, two designs, their judge); E23, the forms of the instrument (content runs)",
         maker="trees of the package's growth engine and of its studied variants; capillaries of prototypes of rounds 2 and 3"),
    dict(n="57, 2001, 6001 to 6008", k="eye", runs=[[57, 57], [2001, 2001], [6001, 6008]], T=[(82, [0])], C=[93], st=SEEN,
         done="grown; 18 networks rendered in many variants of the prototype renderers to find why rendered capillary beds look closed "
              "(lobules and sprouts 6001 to 6008, units 2001 and 57; noise seeds 1 and 2, on lobules 6001 seeds 1 to 5); eye 6006 by the verification",
         use="E15, why real capillary beds look open and rendered ones closed",
         maker="trees of the package's growth engine; capillaries of round 2's prototypes (lobules, sprouts) and of round 1's 'units'",
         note="by_code read the names of the kept eyes (2001, 6001 to 6004, 6006); by_texts the report's table (18 networks). Both stand."),
    dict(n="6001", k="eye", T=[116], C=[(64, [0, 1, 2, 3, 5])], st=SEEN, maker=PROTO3 + "; also grown as a fundus eye with the package's defaults for the deck"),
    dict(n="6005", k="eye", T=[117], C=[(64, [4])], st=SEEN, maker=PROTO3),
    dict(n="6001 to 6008, 6101 to 6104, 6701, 6702, 6801 to 6804", k="eye", T=[130], C=[118], st=SEEN, maker=PROTO3 + " with the mended nerve-fibre bed"),
    dict(n="0, 11, 68, 103, 204, 2001, 6001 to 6008, 7008, 7009", k="eye", T=[71], C=[90], st=SEEN,
         runs=[[0, 0], [11, 11], [68, 68], [103, 103], [204, 204], [2001, 2001], [6001, 6008], [7008, 7009]],
         maker=FUNDUS + ", pinned and with a patched closing stage; 11 (also), 204 and 68 on the coarse plexus",
         note="CORRECTED from by_code, whose list held nine of the eighteen (it read lines 28 to 36 of common.py; 6002, 6004 to 6008 and 0 "
              "stand in the lines after). The eighteen: seed 11 twice (coarse and default) and once cut off by max_steps, 103, 2001, 6001 to "
              "6008, 0, 7009, 7008, 204, 68."),
    dict(n="6101 to 6104", k="eye", T=[56], C=[83, 50], st=SEEN,
         maker="trees of the package's growth engine; capillaries of the prototypes of rounds 2 and 3"),
    dict(n="6201, 6202, 6301, 6302", k="eye", T=[57], C=[116], st=SEEN, maker=PROTO3,
         extra=[("port_g_work/out/eye6201_3mm_fovea.json", None), ("port_g_work/out/eye6202_3mm_fovea.json", None)],
         note="6201 AND 6202 LIE IN THE RANGE 6201 TO 6208 that the design 'the smallest change' proposes as unseen test eyes. FOUND BY THE "
              "HUNT: networks of both eyes lie in the work folder of the port's package G (names only), beside 6001 to 6008 and 6101 to 6104."),
    dict(n="6201 and up (the upper end is not written)", k="eye", runs=[[6201, 6201]], C=[117], st=RESERVED,
         runs_are="the first number alone: 'seeds from 6201 up', one for every simulated tile of round 2's panels",
         maker="would have been: trees of the pinned engine, capillaries of round 2's prototypes",
         note="A reservation by a task text of 3 December. No name in octa/round2 carries a seed from 6201 up and octa/round2/judging holds no "
              "panel folder; the panel of the twigs experiment that followed used 6401 to 6424. Whether any tile was built: not determined."),
    dict(n="6201 to 6208", k="eye", T=[15], C=[65], st=PROPOSED, maker="would be: " + PROTO3,
         note="NOT UNSEEN: 6201 and 6202 were built and measured by the builders of the round 3 pattern and by the port's package G "
              "(entry '6201, 6202, 6301, 6302'), and 'seeds from 6201 up' were set aside for the tiles of round 2's panels (entry '6201 and up')."),
    dict(n="6301 to 6324", k="eye", T=[58], C=[85, (119, [1])], st=SEEN,
         maker="trees of the pinned growth engine; capillaries of round 1's 'units' and round 2's lobules, sprouts, fitted"),
    dict(n="6401 to 6424", k="eye", T=[61], C=[86], st=SEEN,
         maker="trees of the pinned growth engine; capillaries of round 2's lobules (odd seeds) and fitted (even seeds)"),
    dict(n="6501 to 6524", k="eye", T=[63], C=[91, (119, [0, 2])], st=SEEN,
         maker="trees of the growth engine under three variants of its closing stage (U, S, B*); capillaries of round 1's 'units'"),
    dict(n="7501 to 7524", k="eye", T=[65], C=[(92, [0])], st=SEEN,
         maker="NO eye of these seeds was grown: the numbers keyed the bed generator of round 1's 'units' (every draw of the bed and the traits "
               "it adds to an eye) on the trees and landmarks of the eyes 6501 to 6524",
         extra=[("octa/macula/transfer_by_trees/verify/work/null2", None)],
         note="KIND DECIDED: by_texts filed these under 'eye', by_code under 'other (bed keys)'. They are seeds of a capillary generator, "
              "which the kinds of this register count as eye seeds; the growth engine has never run on them. Their pictures have the noise "
              "seeds 75010 to 75244 (a scan entry, found by the hunt)."),
    dict(n="8501 to 8524", k="eye", T=[66], C=[(92, [1])], st=SEEN,
         maker="as 7501 to 7524: keys of the bed generator of 'units' on the trees of 6501 to 6524; no eye of these seeds was grown",
         note="A second draw that was 'being built' at 10:43 on 5 December and was not trained. How far the build came is not said; today "
              "the checker's work folder holds the first draw only (null2). Listed as seen, to be on the safe side. The numbers lie beside "
              "the 8101 to 8452 that designs for the second 3D experiment propose."),
    dict(n="6701, 6702", k="eye", T=[74], C=[(104, [2, 3])], st=SEEN, maker=PROTO3 + " and its mended copies"),
    dict(n="6801 to 6804", k="eye", T=[75], C=[(104, [1, 2])], st=SEEN, maker=PROTO3 + " and its mended copies"),
    dict(n="6901 to 6916", k="eye", T=[76], C=[103], st=SEEN, maker=PROTO3 + " and its mended copies"),
    dict(n="6921 to 6936", k="eye", T=[77], C=[(104, [0, 1, 2])], st=SEEN, maker=PROTO3 + " and its mended copies"),
    dict(n="7113 to 7124", k="eye", T=[(78, [0, 1, 3, 4, 6])], C=[(105, [0, 3, 4])], st=SEEN, maker=PROTO3 + " with both mends",
         done="grown: 7113 to 7118 measured in both orders of the two mends by the judge of E37 (it took 7113 to 7124 as fresh eyes); "
              "7119 to 7124 built by the two checkers of the builder's copy (fresh eyes)",
         use="E37, the two mends of the pattern together: judge and checkers"),
    dict(n="7101 to 7112", k="eye", T=[(78, [2, 5])], C=[(105, [1, 2])], st=RESERVED, maker="would be: " + PROTO3 + " with both mends",
         done="reserved in writing: left by the coordinator for a later, independent judge of E37 (to work in octa/round3/both/judge2)",
         use="E37: eyes set aside for a second judge",
         note="Whether that judge ran on them is not said by any open text (the folder is closed). The numbers 7101 to 7103 are also stream "
              "numbers of octa_dataset."),
    dict(n="7001 to 7020", k="eye", T=[72], C=[89], st=SEEN, maker=ANATOMY + "; 7008 and 7009 were then grown (entry of the eighteen eyes)",
         note="The same digits as the tube fields 7001 to 7006 of 3D-1 and the stream numbers 7001 to 7009 of the instrument."),
    dict(n="9000 to 9023", k="eye", T=[83], C=[96], st=RESERVED, maker="would be: " + PACKAGE,
         note="NOT UNTOUCHED: 9001 to 9004 were grown and rendered on 3 December for the renderer of round 2, with other capillaries (their "
              "entry). The fit and the calibration of the package's instrument have not been run (labels.CALIBRATIONS is empty)."),
    dict(n="9000 to 9023", k="eye", C=[42], st=TEST, maker="none: a made-up record in a test; no eye is grown"),
    dict(n="9001 to 9004", k="eye", T=[60], C=[84], st=SEEN,
         maker="trees of the pinned growth engine; capillaries of round 1's 'units'",
         note="INSIDE THE RESERVED 9000 TO 9023. The reservation speaks of eyes 'of the capillary model' of the package; these four served the "
              "same purpose for the prototype renderer. Their trees and anatomy are those of the reserved seeds."),
    dict(n="8101 to 8130", k="eye", T=[21], C=[(68, [0, 3, 4])], st=PROPOSED, maker="would be: package eyes"),
    dict(n="8201 to 8204", k="eye", T=[22], C=[(68, [1])], st=PROPOSED, maker="would be: package eyes"),
    dict(n="8301 to 8312", k="eye", T=[23], C=[(68, [2])], st=PROPOSED, maker="would be: package eyes"),
    dict(n="8101 to 8108", k="eye", T=[25], C=[(67, [0])], st=PROPOSED, maker="would be: package eyes"),
    dict(n="8111, 8112", k="eye", T=[26], C=[(67, [1])], st=PROPOSED, maker="would be: package eyes"),
    dict(n="8121 to 8124", k="eye", T=[27], C=[(67, [2])], st=PROPOSED, maker="would be: package eyes"),
    dict(n="8201 to 8224", k="eye", T=[28], C=[(67, [3])], st=PROPOSED, maker="would be: package eyes",
         note="Overlaps the DEVELOPMENT eyes 8201 to 8204 of the design 'on the package's own eyes'. The memo's judgement names no test "
              "seed: 'The test seeds are worked out from the digest of the fixed protocol' (memo/judgement.md, line 187)."),
    dict(n="2001", k="eye", T=[29], C=[52], st=SEEN, maker=PACKAGE + " and the merge commit 8afc4d2"),
    dict(n="57, 2001", k="eye", T=[30], C=[99], st=SEEN, maker=PACKAGE),
    dict(n="0, 3, 5, 7", k="eye", runs=[[0, 0], [3, 3], [5, 5], [7, 7]], T=[31, 32, 34], C=[(100, [0, 1, 2])], st=SEEN,
         done="grown with capillary beds and written as small OCTA data sets in the merge of port and instrument: eye 5 on the coarse "
              "plexus (candidates for the smallest real run), eyes 3 and 7 in the trials of the documents and of a mend, eye 0 with the "
              "defaults by the refusal test that did not refuse on the merged tree",
         use="port merge: the smallest real runs of octa_dataset",
         maker=PACKAGE + "; 5 (and by the names 3, 7) on a coarse or small plexus",
         note="One source of by_code is struck: merge_port/docs_work/trial/scans_eye no longer exists (the folder is being worked in)."),
    dict(n="0 to 1999", k="eye", T=[33], C=[97], st=SEEN, maker=ANATOMY),
    dict(n="57, 2001", k="eye", T=[36], C=[72], st=SEEN,
         maker="trees of the package's growth engine; capillaries of each of the three designs of round 1 (mesh, units, growth)"),
    dict(n="2003", k="eye", T=[37], C=[73], st=SEEN, maker="trees of the package's growth engine; a stand-in network and the beds of 'mesh'"),
    dict(n="1 to 6", k="eye", T=[38], C=[(74, [0, 1])], st=SEEN, maker="trees of the package's growth engine; capillaries of round 1's three designs"),
    dict(n="11 to 15", k="eye", T=[39], C=[(74, [2])], st=SEEN, maker="trees of the package's growth engine; capillaries of round 1's 'mesh' (11 to 15) and 'units' (11 to 14)",
         extra=[("octa/design/units/measured.json", "seeds 11 to 14 were grown too")]),
    dict(n="1 to 208", k="eye", T=[40], st=SEEN, maker="trees of the package's growth engine; capillaries of round 1's 'mesh' on 1.7 mm at the fovea"),
    dict(n="1 to 4000", k="eye", T=[41], st=SEEN, maker=ANATOMY, extra=[("octa/design/mesh/measured.json", '"seeds": "1 to 4000"')]),
    dict(n="1 to 4000", k="eye", C=[123], st=SEEN, maker=ANATOMY,
         note="The same numbers as the mesh design's population, for another use: the traits of 4,000 eyes for the research report and its check."),
    dict(n="1 to 1000", k="eye", runs=[[1, 1000]], st=SEEN, maker=ANATOMY, found=True,
         done="anatomy and layer model drawn for the outline of the terminal ring of the design 'units' ('1000 eyes (seeds 1 to 1000) ... "
              "without growing it'); NOT grown",
         use="design stage: the units design's statistics of the avascular zone",
         extra=[("octa/design/units/measured.json", "seeds 1 to 1000")]),
    dict(n="0 to 219", k="eye", T=[42], st=SEEN, maker=ANATOMY),
    dict(n="3011, 4242", k="eye", T=[43], C=[(75, [2, 3])], st=SEEN,
         maker="trees of the package's growth engine; capillaries of round 1's three designs"),
    dict(n="3001 to 3006", k="eye", T=[44], C=[(75, [0, 1])], st=SEEN, maker="trees of the package's growth engine; capillaries of the designs of round 1"),
    dict(n="5001 to 5016", k="eye", T=[45], st=SEEN, maker=FUNDUS),
    dict(n="5001 to 5040", k="eye", T=[46], st=SEEN, maker=ANATOMY),
    dict(n="5001 to 5040", k="eye", T=[97], C=[20], st=TEST, maker=ANATOMY,
         note="Published in docs/model.md and held in tests/test_retina_layers.py; 5001 to 5016 were grown at the design stage (their entry)."),
    dict(n="3001 to 3006", k="eye", T=[69], C=[88], st=SEEN, maker=FUNDUS + " under variants of the closing stage; 3001 to 3004 with prototype capillaries, rendered"),
    dict(n="3001 to 3024", k="eye", C=[122], st=SEEN, maker=FUNDUS,
         note="A third taker of numbers from 3001 up: the judges of round 1 (3001 to 3006, 3011) and a checker of E28 (3001 to 3006, as 'fresh')."),
    dict(n="2001 to 2014", k="eye", T=[129], C=[121], st=SEEN, maker=FUNDUS, runs=[[2001, 2014]],
         done="grown and measured as fundus eyes at the start of the OCTA work: 2001 to 2006 are the six eyes of the research report, 2007 to "
              "2012 were measured the same way as a check, and the report's checker grew 2013 and 2014 as unseen eyes (and 2001 to 2012 again)",
         use="OCTA research stage (2 December): what the package draws in a field",
         note="RESOLVES a 'heard of, not found' of by_texts (2013 and 2014). CORRECTED from by_texts, which had the checker on 2011 and 2012: "
              "that is what its task text asked; by its script the check used 2013 and 2014, the report having measured 2007 to 2012 by then."),
    dict(n="0, 7, 101 to 108, 2001 to 2012", k="eye", T=[68], C=[87], st=SEEN, maker=FUNDUS + " under variants of the closing stage"),
    dict(n="101 to 108", k="eye", T=[99], C=[5], st=SEEN, maker=FUNDUS),
    dict(n="101 to 108", k="eye", T=[70], st=SEEN, maker=FUNDUS + " and variants of its closing stage"),
    dict(n="11 to 18", k="eye", T=[79], C=[106], st=SEEN, maker=COARSE),
    dict(n="0 to 99", k="eye", T=[80], C=[98], st=SEEN, maker=ANATOMY),
    dict(n="0 to 299", k="eye", T=[81, (98, [2])], C=[18], st=SEEN, maker=ANATOMY,
         use="capillary specification 3 and the package's documents: the avascular zone of the layer model over 300 eyes that are not grown"),
    dict(n="0 to 999", k="eye", T=[(98, [1])], C=[17], st=TEST, maker=ANATOMY, runs=[[0, 999]],
         use="the layer model: the ranges of its 18 traits over 1,000 eyes",
         done="anatomy and layer traits drawn for the ranges of the 18 traits of the layer model over 1,000 eyes; NOT grown; held in a test of the package and published"),
    dict(n="0 to 2999", k="eye", T=[(98, [0])], C=[16], st=SEEN, maker=ANATOMY, runs=[[0, 2999]],
         done="anatomy drawn for a published statistic (in 2.8 % of eyes the cup reaches beyond the rim of the disc); NOT grown",
         use="the package's documents: statistics over the anatomy of 3,000 seeds"),
    dict(n="10000 to 10299", k="eye", C=[76], st=SEEN, maker=ANATOMY,
         note="Beside them lie 10301 to 10500, which are numbers of real eyes of OCTA-500 and no seeds."),
    dict(n="2001 to 2008", k="eye", T=[91], C=[45], st=SEEN, maker=PACKAGE),
    dict(n="12", k="eye", T=[92], C=[47, 101], st=SEEN, maker=PACKAGE),
    dict(n="11, 12, 13", k="eye", C=[48], st=TEST, maker=PACKAGE + " (tests of the merge tree)"),
    dict(n="31337", k="eye", T=[93], C=[51], st=SEEN, maker=PACKAGE),
    dict(n="123456", k="eye", T=[94], C=[0], st=SEEN, maker=FUNDUS + "; once with the port's capillaries (cost table)"),
    dict(n="11", k="eye", T=[95], C=[21], st=SEEN, maker=FUNDUS + "; in the tests also on the coarse plexus"),
    dict(n="0 to 17, 2^63, 10^30", k="eye", runs=[[0, 17]], T=[(96, [0])], C=[22], st=TEST, maker=COARSE,
         runs_are="exact below 2^53; the seeds 2^63 and 10^30 are named in 'numbers' and stand in no run",
         done="grown to the end on the coarse plexus, and their anatomy and layers drawn, in tests of the package (twenty eyes)",
         use="the package's tests of the engine and of the layers"),
    dict(n="68, 204", k="eye", runs=[[68, 68], [204, 204]], T=[(96, [1])], C=[23], st=TEST, maker=COARSE,
         done="grown on the coarse plexus in tests of the package: the two eyes in which a venous vessel cannot leave a shared plexus edge",
         use="the package's tests of the engine: shared-edge eyes"),
    dict(n="5, 12", k="eye", C=[24], st=TEST, maker=COARSE, runs=[[5, 5], [12, 12]]),
    dict(n="2, 3, 5, 23, 57, 100 to 159, 2001", k="eye", T=[(96, [2, 3])], C=[25], st=TEST, maker=ANATOMY,
         runs=[[2, 3], [5, 5], [23, 23], [57, 57], [100, 159], [2001, 2001]]),
    dict(n="1 to 9", k="eye", T=[126], C=[26], st=TEST, maker=COARSE, runs=[[1, 5], [7, 9]],
         done="grown with few tissue sites and written as small data sets in temporary folders, in tests of the package (a data set of the "
              "eyes 4 and 3, in that order; 5, 2, 9; 7; 8; 1, 2, 3); seed 4 of a coarse plexus is the eye whose path differed between sets of instructions",
         use="the package's tests of retina/dataset.py",
         runs_are="the seeds that the lines name: 4, 3; 5, 2, 9; 7; 8; 1, 2, 3 (6 is not among them)"),
    dict(n="1 to 7, 101, 102", k="eye", C=[27], st=TEST, maker=COARSE + "; 7 anatomy only", runs=[[1, 7], [101, 102]]),
    dict(n="0, 1, 11, 2^63 + 1, 2^64 + 1, 10^30, 10^4299", k="eye", T=[125], C=[28], st=TEST, maker="none: keys and hashes of the seeds; nothing grown",
         runs=[[0, 1], [11, 11]], runs_are="exact below 2^53; four larger seeds are named in 'numbers' and stand in no run"),
    dict(n="2^53 + 1, 10^30, 10^31 + 1, 10^218, 10^227, 10^400", k="eye", C=[29], st=TEST, maker="the Vivarium component set up with the seed",
         runs=[], runs_are="all above 2^53: named in 'numbers', in no run"),
    dict(n="1 to 40 (coarse plexus); 15, 40 (defaults)", k="eye", runs=[[1, 40]], st=TEST, maker=COARSE + "; 15 and 40 also with the defaults", found=True,
         done="the first steps of development taken through the Vivarium component, to the first vessel table that the model computes on "
              "its own schedule, in a test of the package (42 cases); not grown to the end by that test",
         use="the package's tests of the component: 'the default model takes its first steps whatever the seed'",
         extra=[("$R/tests/test_vasculature_component.py", "[(seed, COARSE_PLEXUS) for seed in range(1, 41)] + [(15, {}), (40, {})],")]),
    dict(n="15, 123456, 11, 202, 909, 4242, 101 to 108, 0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828, 999983, 20261128, 2147483647, "
           "4294967295, 500, 777, 8675309", k="eye", T=[100], C=[6], st=SEEN, maker=FUNDUS),
    dict(n="0, 15, 40, 107, 123456, 4294967295", k="eye", C=[7], st=SEEN, maker=FUNDUS,
         runs=[[0, 0], [15, 15], [40, 40], [107, 107], [123456, 123456], [4294967295, 4294967295]]),
    dict(n="1 to 200", k="eye", C=[19], st=SEEN, runs=[[1, 200]],
         maker="the package's growth engine: the tissue of each eye was laid (sites and demand); whether an eye was grown to the end is not said",
         note="The 187 of these seeds that are not among the thirty of the evaluation (docs/model.md, line 274)."),
    dict(n="1 to 8", k="eye", T=[101], C=[8], st=SEEN, maker=FUNDUS,
         extra=[("updates/plot_six_eyes.py", "seeds 1 to 6 (not selected)"), ("updates/six_eyes_seeds_1_to_6.png", None),
                ("updates/sheet_5_8/contact_sheet.json", '"seed": 5,'), ("updates/sheet_5_8/contact_sheet.json", '"seed": 8,')],
         note="FOUND BY THE HUNT: they were also looked at. A picture of the six default eyes of seeds 1 to 6 and a contact sheet of the "
              "seeds 5 to 8 lie among the pictures made for the owner (scratchpad/updates)."),
    dict(n="1001 to 1060", k="eye", T=[102], C=[13, 111], st=SEEN, maker=FUNDUS),
    dict(n="60 seeds between 5001 and 99999: 5319, 5527, 8141, 8272, 9647, 12768, 14008, 17859, 18916, 21465, 22607, 22663, 24183, 24716, "
           "26429, 26793, 28109, 31763, 31891, 34697, 35979, 38932, 45017, 45234, 45273, 45341, 47912, 48858, 52057, 54240, 54395, 54476, "
           "56196, 57464, 57555, 58467, 64778, 66388, 67091, 68584, 68968, 71668, 74233, 77236, 78393, 78802, 79899, 80871, 81042, 84372, "
           "86927, 88136, 88975, 92462, 93211, 93709, 94001, 94112, 94586, 95847", k="eye", C=[110], st=SEEN, maker=FUNDUS,
         runs="SET2",
         extra=[("integration/traits/check/figures/sparsest_seed54476_in_03_h.png", None)],
         note="A SCATTERED LIST that no document of the package names. CHECKED: the register's maker read the 'seed' of all 60 rows of both "
              "records of the second set and found these 60 numbers. One of them was looked at as a picture of its own (54476, the sparsest). "
              "The generator that drew them is the draw seed 2026112901 (its entry)."),
    dict(n="45234", k="eye", T=[104], C=[14], st=SEEN, maker=FUNDUS),
    dict(n="30000 to 30599; 40000 to 40399", k="eye", T=[103], C=[15], st=SEEN, maker=FUNDUS + ", followed until it showed whether a shared edge stays"),
    dict(n="41, 97, 124, 211, 733, 30086, 31337", k="eye", C=[113], st=SEEN,
         maker="the package's growth engine in its final review (30086, 124, 31337); a candidate engine of the refinement rounds (41, 97, 211, 733)",
         runs=[[41, 41], [97, 97], [124, 124], [211, 211], [733, 733], [30086, 30086], [31337, 31337]]),
    dict(n="panel 1: 11, 202, 909, 4242 (and 123456 for the legacy model); panel 2: 5, 808, 1234, 2718, 31415; panel 3: 7, 4096, 65537, "
           "271828, 161803", k="eye", T=[105], C=[108, (12, [0, 1, 2])], st=SEEN,
         maker="candidate engines of the rounds (not the package's engine: the eye of a seed under a candidate is another eye)",
         runs=[[5, 5], [7, 7], [11, 11], [202, 202], [808, 808], [909, 909], [1234, 1234], [2718, 2718], [4096, 4096], [4242, 4242],
               [31415, 31415], [65537, 65537], [123456, 123456], [161803, 161803], [271828, 271828]]),
    dict(n="11, 202, 909, 4242", k="eye", C=[4], st=SEEN, maker=FUNDUS,
         runs=[[11, 11], [202, 202], [909, 909], [4242, 4242]]),
    dict(n="1013, 2237, 4099, 6007, 65539 (black and white); 31339, 161807, 271829 (arteries and veins)", k="eye", T=[106],
         C=[(12, [3, 4, 5]), (109, [0])], st=SEEN, maker=FUNDUS + " (with eye_caliber_sd 0.07, as the panel saw it)",
         extra=[("integration/regen4/robust/prototype_seeds/seed6007.json", None)],
         note="SEED 6007 IS HERE: the fundus eye of seed 6007 was shown to the judges of panel 4 before the prototype network of eye 6007 "
              "became a test eye of 3D-1."),
    dict(n="4099, 6007, 271829", k="eye", C=[11], T=[(106, [1])], st=SEEN, maker=FUNDUS + " (with eye_caliber_sd 0.07)",
         runs=[[4099, 4099], [6007, 6007], [271829, 271829]]),
    dict(n="919, 5387, 86249, 7927, 104743 (family v3b_g3); 1319, 6143, 99991, 7907, 15485863 (family supply_g3)", k="eye", T=[107], runs_of_T=True,
         C=[(109, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10])], st=SEEN, maker="two earlier candidate engines (other engines than the package's)"),
    dict(n="123456, 11, 202, 909, 4242, 15, 103, 8675309", k="eye", T=[108], C=[9], st=SEEN, maker=FUNDUS,
         done="grown; each drawn in all 15 frames of the HRF photographs (120 drawings) to measure how drawings differ from frame to frame "
              "and what the artery/vein labeller leaves; published in the module text and in docs/validation.md",
         use="validation of the fundus eyes: eight eyes drawn in the 15 frames (the observation model)",
         note="CORRECTED from by_texts, which read 'eight drawings': the sentence before the cited line says 'Eight further eyes ... drawn in "
              "all 15 frames' (docs/validation.md, line 439), and the module text says the same."),
    dict(n="11, 15, 202, 909, 4242, 123456", k="eye", C=[30], T=[(110, [0])], st=SEEN, maker=FUNDUS,
         runs=[[11, 11], [15, 15], [202, 202], [909, 909], [4242, 4242], [123456, 123456]]),
    dict(n="11, 31, 77, 202, 909, 4242", k="eye", C=[31], T=[(110, [1])], st=SEEN, maker=FUNDUS,
         runs=[[11, 11], [31, 31], [77, 77], [202, 202], [909, 909], [4242, 4242]]),
    dict(n="86, 123456", k="eye", C=[32], T=[(110, [2])], st=SEEN, maker=FUNDUS, runs=[[86, 86], [123456, 123456]]),
    dict(n="2001 to 2012", k="eye", T=[111], C=[1, 115], st=SEEN, maker=FUNDUS),
    dict(n="2001, 2005, 2009", k="eye", C=[2], st=SEEN, maker=FUNDUS, runs=[[2001, 2001], [2005, 2005], [2009, 2009]]),
    dict(n="1 to 40, 77", k="eye", C=[3], T=[(112, [0])], st=SEEN, maker="none known", runs=[[1, 40], [77, 77]],
         done="published as an example of a command line (vessel_dataset --seeds 1-40,77) in the README and the module text; no source says that it was run",
         use="the package's documents: an example of vessel_dataset",
         note="Listed as seen out of caution: whoever follows a published example grows these eyes. All of them are used elsewhere as well."),
    dict(n="21 to 25", k="eye", C=[33], T=[(112, [1])], st=SEEN, maker="none known", runs=[[21, 25]],
         done="published as an example of a command line (vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25) in the README and "
              "docs/validation.md; no source says that it was run",
         use="the package's documents: an example of vnv_blind_panel",
         note="Listed as seen out of caution. The panel seed of the example (1; 0 by default; 17 in the module text) is a draw seed (its entry)."),
    dict(n="0 to 99; 0 to 9; 3; 0, 1; 5, 6", k="eye", T=[(112, [2, 3, 4])], C=[(43, [2, 3])], st=SEEN, maker="none known", runs=[[0, 99]],
         done="published as examples of command lines (octa_dataset --eyes 0-99 in CLAUDE.md, --eyes 0-9 in the README, 'grows eye 3' in "
              "the merged tree's validation document; --eyes 0-1 and 5-6 in sentences that tests hold); no source says that the lines of "
              "the documents were run as written",
         use="the package's documents: examples of octa_dataset",
         note="Listed as seen out of caution. Eye 3 was grown for the document's example in the merge (entry '0, 3, 5, 7')."),
    dict(n="2001 to 2004; 11, 12", k="eye", C=[46], T=[(112, [5, 6])], st=SEEN, maker="would be: " + PACKAGE, runs=[[11, 12], [2001, 2004]],
         done="published as examples of command lines of vnv_capillary_report in the merge tree; no source says that these lines were run",
         use="the merge tree's documents: examples of vnv_capillary_report",
         note="Listed as seen out of caution; every one of these eyes was grown with the port's capillaries for other uses."),
    dict(n="0 to 9; 0 to 199", k="eye", C=[(43, [0, 1])], st=TEST, maker="none: numbers of stand-in networks and keys of draws in tests; no eye of the model is grown",
         runs=[[0, 199]],
         done="named as eyes of data sets that tests of octa_dataset write from stand-in networks (0 to 9), and as keys of the draw of the "
              "side of an eye (0 to 199)",
         use="instrument tests: eye numbers of tests/test_octa_dataset.py"),
    dict(n="5, 50, 100000", k="eye", T=[128], st=TEST, maker="none: numbers of stand-in networks in a test"),
    dict(n="7, 42, 909, 2024, 123456, 31, 77, 5150 (calibration); 11, 202, 909, 4242 (held out)", k="eye", T=[113], st=SEEN,
         maker="THE EARLIER MODEL of the package (the particle model, last complete at commit 091564c): another eye for every seed"),
    dict(n="1, 2, 3, 6001", k="eye", T=[114], C=[102], st=SEEN, maker=FUNDUS + " (the deck's field of eye 6001 is the round 3 prototype network)"),
    dict(n="57, 2001", k="eye", T=[115], C=[44], st=TEST,
         maker="networks of earlier generators (the three designs of round 1) in the cache directory; not the package's capillaries"),
    dict(n="2001", k="eye", T=[118], st=SEEN, maker=FUNDUS + ", and as a package eye with the port's capillaries"),
    dict(n="11, 103, 2001, 2002", k="eye", T=[122], st=SEEN, maker=FUNDUS + "; 11 and 103 also on the coarse plexus"),
    dict(n="11, 57, 2001", k="eye", T=[123], st=SEEN, maker=FUNDUS + " (11, 2001); cached stand-in networks of round 1 (57, 2001)"),
    dict(n="414, 2003", k="eye", runs=[[414, 414], [2003, 2003]], st=SEEN, maker=FUNDUS, found=True,
         done="grown and written as a vessel data set with the base and with the head of the port, in its last check (two eyes, four fields)",
         use="E29, the port: the last check ('no existing output changed')",
         extra=[("last_check_port/scripts/outputs.sh", "--seeds 2003,414"), ("last_check_port/out/ds_head/eye_414", None)]),
    dict(n="1 to 5, 8, 11, 64, 77, 202, 909, 2718, 4242, 31337, 123456", k="eye", C=[112], st=SEEN,
         maker="the candidate engines of the fundus tournament (accretion, colonization, remodel, sinks): other engines than the package's",
         runs=[[1, 5], [8, 8], [11, 11], [64, 64], [77, 77], [202, 202], [909, 909], [2718, 2718], [4242, 4242], [31337, 31337], [123456, 123456]]),
    dict(n="0 to 3, 5, 7, 8, 11, 13, 15, 40, 41, 77, 97, 202, 909, 2718, 4242, 123456, 2147483647, 4294967295", k="eye", C=[114], st=SEEN,
         maker=FUNDUS + " at its port (round 4 engine) and the prototype it was ported from",
         runs=[[0, 3], [5, 5], [7, 8], [11, 11], [13, 13], [15, 15], [40, 41], [77, 77], [97, 97], [202, 202], [909, 909], [2718, 2718],
               [4242, 4242], [123456, 123456], [2147483647, 2147483647], [4294967295, 4294967295]]),
    dict(n="0 to 19, 68, 103, 204, 2001 to 2012, 30086", k="eye", st=SEEN, maker=FUNDUS + "; by the names of the folders several on a coarse plexus", found=True,
         runs=[[0, 19], [68, 68], [103, 103], [204, 204], [2001, 2012], [30086, 30086]],
         done="grown and written as vessel data sets by the reviewers of the data set command (names of eye folders; no text was read)",
         use="the review of the command vessel_dataset (task 25)",
         extra=[("review_dataset/geometry/edge/coarse_a/eye_0", None), ("review_dataset/geometry/edge/coarse_b/eye_19", None)],
         note="From names alone, read by the hunt over the names of the scratch space; 18 and 19 are the only numbers that no other entry holds."),
    dict(n="1000 to 1023; 7000 to 7011", k="eye", runs=[[1000, 1023], [7000, 7011]], st=TEST, found=True,
         maker="none: the keys of made-up seeds (tissue.seed_key(1000 + number), tissue.seed_key(7000 + number)) in tests of the beds; nothing grown",
         done="held in tests of the merge tree: the tissue keys of the seeds 1000 + n (24 scenes of a bed) and 7000 + n (12 scenes of growth)",
         use="the merge tree's tests of the capillary beds (tests/test_retina_beds.py)",
         extra=[("wt/merge_port/tests/test_retina_beds.py", "tissue.seed_key(7000 + number)"),
                ("wt/merge_port/tests/test_retina_beds.py", "key=tissue.seed_key(1000 + number),"),
                ("wt/merge_port/tests/test_retina_beds.py", "SCENES_OF_GROWTH = 12"), ("wt/merge_port/tests/test_retina_beds.py", "SCENES_OF_A_BED = 24")]),
]
