"""Edits of parts/l_risks.md (section 10); every old text must occur exactly once."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "parts" / "l_risks.md"
text = path.read_text()
EDITS = [
    (
        """   places'. No repair is specified. An instrument model that dims slow capillaries will dim
   a tenth of each bed.
""",
        """   places'. No repair is specified. An instrument model that dims slow capillaries will dim
   a tenth of each bed. With the drawn table of section 4 (measured on the snapshot of the
   generator, not on this pattern) the spread and the slow share stay as they are, the deep
   bed runs as fast as the two above it (F6: 1.14 where 0.7 is asked; why is not known), and
   the solve needs 17.5 mmHg more than the tree has with the entries of the design and 35.4
   and 18.0 in two eyes with the generator's own (7.3).
""",
    ),
    (
        """   at most twenty eyes, all at the fovea; the bound by rule is 2.8 mm (6.2). Test 51 fails
   when an eye of the test exceeds the halo; an eye that is not in the test can still do it,
   and then two fields of that eye differ near their edges without a word.
""",
        """   at most twenty eyes, all at the fovea; the bound by rule is about 5.5 mm (6.2: a round
   in which a branch is asked reads up to 0.12 mm, not 0.034). Test 51 fails when an eye of
   the test exceeds the halo; an eye that is not in the test can still do it, and then two
   fields of that eye differ near their edges without a word. With the drawn table half the
   halo changed 65 and 108 pieces of a margin where the generator alone changed 28 and 30
   (snapshot; 7.3): the reach has to be measured again with it.
""",
    ),
    (
        """   nerve fibre bed: the package's own draws for these are new, are held by a pinned eye
   (test 58) and by nothing measured until work package I has run.
""",
        """   nerve fibre bed: the package's own draws for these are new, are held by a pinned eye
   (test 58) and by nothing measured until work package I has run. A pattern with the
   drawn table has no reference network at all: the table is held against the prototype of
   its design (test 74), what the beds make of it by the invariants and by the report.
""",
    ),
    (
        """12. **Sections 3.6 and 4 are placeholders.** The nerve fibre bed that is carried is long
    parallel lines that stripe a superficial slab, and its reach holds in test and not by
    its text. The trees bring 23 drawn vessels of 20 um and more into a 3 mm field where a
    real macula has seven to nine pairs (passed on by the builders, unverified). Both are
    behind interfaces (3.6, 4); the interface of section 4 is exercised by a stand-in only
    (test 34), and a rule that makes rows of its own needs a role that the format does not
    have yet.
""",
        """12. **Section 3.6 is a placeholder, and section 4 an interim rule with declared misses.**
    The nerve fibre bed that is carried is long parallel lines that stripe a superficial
    slab, and its reach holds in test and not by its text; it is behind an interface (3.6),
    and its text follows. The drawn table of section 4 is decided for now, and these are
    its declared misses, as the comparison that chose it words them (six eyes, the snapshot
    of the generator; 7.3):
    - *the labels of large vessels*: 2.79 mm/mm2 of labelled length where graders drew 4.4
      on ROSE-O, and 6.5 +- 3.2 artery-vein crossings where they marked 17.2 +- 8.4 and 10
      to 28 are tolerated (with every row drawn: 4.04 and 20.0). The labels of a network are
      exact for its picture; what is short is the eye;
    - *the number of pathways* (E6): 6.1 and 6.0 per mm2 where 7 to 13 are tolerated: an
      expected miss, a stem stands for a small tree of twigs;
    - *the bright end*: the line at half of white is 5.5 mm/mm2 where a real picture of one
      device has 7.6 +- 1.3, at an instrument model's start values;
    - *the trunks*: straight vessels to the fovea at about twice the real number on the
      outer circles; they are the node table's, kept by any rule that keeps the fundus
      picture;
    - *flow*: F6 out of tolerance in every eye (risk 1);
    - *the end of a stem* is blunt where half of its blood goes down.
    Beside the misses: nothing of the rule has run on the pattern of this specification; its
    four numbers (the radii 0.8 and 1.2 mm, 1.2 mm2 per mm, the tip share 0.5) are start
    values set on four eyes or fewer; the length of the superficial bed and the entries of
    a stem to the deeper beds have to be set again with it, and one number set on a few
    eyes did not hold the length in a seventh; and the prototype keys the kind of a stem's
    tip by a row number, which the package must not (test 73). What is still missing, a few
    long, crooked side branches of 15 to 25 um and fewer, less straight trunks, no rule of
    the network gave; it would be the growth engine's to give, and the engine does not
    change.
""",
    ),
    (
        """16. **A library that the package does not require.** The removal of dead branches was built
    with a graph library; the port has a function of its own for the blocks of a graph
""",
        """16. **A library that the package does not require.** The removal of dead branches was built
    with a graph library; the port has a function of its own (in `places`) for the blocks of a graph
""",
    ),
    (
        """20. **The evidence itself.** Eight eyes and eight more; measurers that are AI models running
    a code that no builder wrote, which is the strength of the numbers and their limit; no
    panel has seen this pattern, and the judges of earlier panels were AI vision models, not
    ophthalmologists or trained graders. One experiment, not checked independently, found
    that the rule of the labels and the choice of slab moved the score of a trained network
    more than the pattern did; it is why this version ports and does not redesign, and it is
    not established.
""",
        """20. **The evidence itself.** Eight eyes and eight more; measurers that are AI models running
    a code that no builder wrote, which is the strength of the numbers and their limit; no
    panel has seen this pattern, and the judges of earlier panels were AI vision models, not
    ophthalmologists or trained graders. The drawn table rests on one independent
    comparison of six eyes, one field, pictures through an instrument model at its start
    values, and judgements by eye that were an AI model's. One experiment, not checked
    independently, found that the rule of the labels and the choice of slab moved the score
    of a trained network more than the pattern did; it is why this version ports and does
    not redesign, and it is not established. If it holds, the labels that the drawn table
    changes (risk 12) weigh more than the pattern that it leaves alone.
21. **The role of the ring is not the chain alone.** Step 9h of 3.1 gives the role of the
    ring to a grown capillary wherever the laid chain has no sample in a bin of half a
    degree, which happens when the chain has fewer than 180 nodes: in two of the eight eyes
    that were measured (28 and 19 pieces, up to 80 and 85 um outside the outline) and, by
    the traits of the package, in about one eye of three. No place and no lumen depends on
    it; a label does, and `outline_mm` of the description is the chain, so a reader who
    takes the pieces of role 8 for the outline of the zone is wrong in such an eye. The
    port carries the rule as it runs (question 16).
22. **Two readings of one network.** The numbers of section 7 were measured by lumens and
    labels; the functions of the package read roles. Work package L ports the measurers'
    reading for the rows that need it, and the report prints both where they differ. One
    function, `first_beds` (E2), has no measured definition at all: what this text gives is
    a proposal.
23. **Sizes are lower ends.** 7,400 lines of package code and 49 days are reckoned from the
    prototype's lines; the base's own modules are half as long again per line of code, and
    their tests longer than the modules (9.3).
""",
    ),
    (
        """1. **The trees near the macula** (section 4). Version 2 asked whether a cut at 15 um was the
   right trade. The question is now before a judge with two designs; until it is answered
   the port carries the rule that was measured, with every vessel of the node table drawn.
   Agreed that the port does not wait?
""",
        """1. **The drawn table** (section 4) is decided for now, with its misses declared (risk 12).
   Three things in it are the owner's. (a) *The default.* The pattern and its reference
   networks were made with every row drawn; the rule that was chosen has run on the
   snapshot of the generator only. Should `stems` become 1 as soon as work package M is
   merged, or only when the drive of the superficial bed and the entries of a stem have
   been set again on the pattern and the report of I has both tables? This text does the
   first and marks the commit. (b) *The labels.* With the drawn table a 3 mm field has 2.8
   mm/mm2 of labelled vessel and 6.5 artery-vein crossings where graders drew 4.4 and
   marked 17.2, and with every row drawn 4.0 and 20.0; the pictures are nearer to real
   ones with it. If the rule of the labels moves a trained network more than the pattern
   does (unverified), which of the two is the dataset to be nearer to? (c) *One pathway per
   tip, or one per stem.* What was built has one pathway, with a kind of its own, for every
   tip of a stem; the text of the comparison names a stem with its branches as one pathway.
   Nothing was built so. Which is meant?
""",
    ),
    (
        """6. **Where the reference files are to live.** About 60 MB (three networks, three grown eyes,
   the stage records, the ten core files of the prototype): the data directory of whoever
   ports (the test is skipped everywhere else), an asset of a release, or the repository
   with large-file storage? And may a copy of five of the prototype's functions, which make
   generators, stand in the test tree as the source of the numbers that are fed in?
""",
        """6. **Where the reference files are to live.** About 60 MB for what the reference test reads
   (three networks, three grown eyes, the ten core files of the prototype and the two
   files they import), and with them the stage records, the networks of five more eyes and
   of the 6 mm field, three flow files and the report of the second measurement, which the
   solve's test and the report of I read (about 9 MB per network of 3 mm; the records have
   not been made, so their size is not known): the data directory of whoever ports (the
   tests are skipped everywhere else), an asset of a release, or the repository with
   large-file storage? Today they lie in a working directory that a restart clears. And may
   a copy of five of the prototype's functions, which make generators, stand in the test
   tree as the source of the numbers that are fed in?
""",
    ),
    (
        """10. **The ROSE-O counts** (17.2 crossings marked on 39 images; Ma et al. 2021, Hao et al.
    2022, doi:10.5281/zenodo.12775880) stay as targets G1 and G2: numbers measured on ROSE,
    which may be published with that citation. No image or label of ROSE is in this document
    or in anything it asks to be built, and the reference files hold none.
""",
        """10. **The ROSE-O counts** (17.2 crossings marked on 39 images; Ma et al. 2021, Hao et al.
    2022, doi:10.5281/zenodo.12775880) stay as targets G1 and G2, and the labelled length of
    4.4 mm/mm2 comes with G7: numbers measured on ROSE, which may be published with that
    citation. Section 4 also holds counts on pictures of the training folder of ROSE-1
    (numbers only, the same citation). No image or label of ROSE is in this document or in
    anything it asks to be built, the reference files hold none, and no test folder was
    opened.
""",
    ),
    (
        """15. **Three rows that are near or outside by the pattern's own rules**: the superficial bed
    in one part (0.948 for 0.95), the loop of the intermediate bed (38 % over), lumens of two
    beds through each other at the fovea (8.9 per field). Port as it is and write them into
    the documentation as known differences, which is what this version does, or hold the
    port for another round on any of them?""",
        """15. **Three rows that are near or outside by the pattern's own rules**: the superficial bed
    in one part (0.948 for 0.95), the loop of the intermediate bed (38 % over), lumens of two
    beds through each other at the fovea (8.9 per field). Port as it is and write them into
    the documentation as known differences, which is what this version does, or hold the
    port for another round on any of them?
16. **The role of the ring** (risk 21). Give role 8 to the laid chain alone, so that the
    pieces of that role are the outline of the zone in every eye? It would change labels
    and no place, and no label in the three eyes of the reference test; but it is a
    departure from the code that was measured, and this text does not make it. If yes, 3.1
    step 9h is not run in the superficial bed, and target D6 and test 44 read by role.
17. **Who sets the numbers of the drawn table, and on which eyes.** The four start values of
    the rule, the drive of the superficial bed beside it, and the entries of a stem (section
    4) were set by the builder of one design on four eyes or fewer of the snapshot. Work
    package I prints the tables on eight eyes of the package; is setting them part of the
    port, or a stage of its own after it?
18. **The second reading of a network.** Should the package keep the measurers' reading by
    lumen and label beside its own by role for good (two columns in every report), or only
    until the two tables have been compared once (risk 22)?""",
    ),
]
for old, new in EDITS:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{count} times: {old[:80]!r}")
    text = text.replace(old, new)
path.write_text(text)
print("edits made:", len(EDITS))
