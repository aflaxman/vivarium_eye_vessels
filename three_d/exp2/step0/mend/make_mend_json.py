"""Write mend.json and the candidate digest of the mended text of step 0.

Reads the mended text, takes its SHA-256 and counts its words, reads the clock, and writes
``../mend.json`` and ``../text_of_step_0.sha256.candidate``. It changes nothing else.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

STEP = Path(__file__).resolve().parent.parent
TEXT = STEP / "text_of_step_0.md"
RUN, VALIDITY = "attack_run/attack.json", "attack_validity/attack.json"
RULINGS = "RULINGS_OF_THE_COORDINATOR_0959.md"
TAKEN = ("yes", "in another way", "no")


def finding(source: str, name: str, taken: str, what: str) -> dict[str, str]:
    if taken not in TAKEN:
        raise ValueError(f"{name}: {taken!r} is not one of {TAKEN}")
    return {"from": source, "finding": name, "taken": taken, "what_changed_or_why_not": what}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


FINDINGS = [
    finding(
        RUN,
        "1. The gate's search for numbers of the test range will meet counts of voxels",
        "yes",
        "11.2, point 12, is written anew, and ruling 11 decides the same. The search uses the "
        "pattern of the register's own search (the script is held by digest in 2.5; another "
        "digest of it stops nothing, and the pattern is written out in the gate). A number of "
        "the range is a seed in the name of a file or folder, in a command line, in the "
        "columns field and instrument_seed of the index, or under the keys seed, field, e, "
        "eye, instrument_seed and generator_seed. Only such a hit stops the step. Every other "
        "hit is listed with what the number is. The files written before the step was built "
        "(the draft, both readings, the rulings, the mend) have a row in 9.1 and are listed by "
        "the gate as naming the range as closed. A test on planted files is in 11.1.",
    ),
    finding(
        RUN,
        "2. Which digest of the weights: of the file or of the tensors",
        "yes",
        "0.2, 2.3 (row train.py), 6.3 and 6.4: 'the digest of the weights' is everywhere the "
        "digest over the tensors (ruling 12). The SHA-256 of each file is recorded beside it "
        "and held against that same file only. A test in 11.1 saves one set of weights under "
        "two names. The reason that the finding gives (the library names the records of a "
        "file after the file) is marked in 6.4 as a reading that was not run: PyTorch is not "
        "installed outside the closed folder.",
    ),
    finding(
        RUN,
        "3. The option keeps weights after every 1,000th step; the rehearsal needs 100 and 200",
        "yes",
        "2.3, 6.3 and the table of 6.4: one option that keeps the weights after every N-th "
        "step. N is 1,000 in the two runs and 100 in the rehearsal (ruling 12). Nothing else "
        "of the option differs.",
    ),
    finding(
        RUN,
        "4. checks.run always computes C4; 4.4 forbids C4 on a development eye",
        "yes",
        "Verified in checks.py, lines 474 to 499. Ruling 4 decides that C4 stays, as the "
        "finding mends it. 4.3: a scan of a threshold or training eye goes through checks.run "
        "as it is; a scan of a development eye goes through checks.c1, c2 and c3 alone, with "
        "the arguments that run forms; C1 to C3 take no class of a voxel, so the truth of a "
        "development eye is not handed to its checks. 4.4: of C4 only pass or fail, the Dice "
        "on the tail label, the lift and their two bounds are kept; one test holds that "
        "neither L of a threshold reaches a file, one that no development field reaches "
        "checks.run or checks.c4. The finding's test 'on a threshold scan' is carried in two "
        "places, because the tests are built before any eye is grown: a test on made-up "
        "arrays, and on every asked scan the three calls beside checks.run when the checks "
        "are run, where a difference stops the step (4.4, 7.4). Question 14.",
    ),
    finding(
        RUN,
        "5. What the queue of 3D-1 did for every job; the step has no queue",
        "yes",
        "Verified in run_queue.py (lines 914 to 946), places.py and nets.py. 11.1, point 2: a "
        "runner sets the two thread variables, the file for the list of opened files, the "
        "path, the niceness and the working folder for every process, and every record holds "
        "them (ruling 12). The guard does not start without the file for its list (2.3). 2.4 "
        "says what is on the path. 6.2 and 6.4: a look computes the loss on the fixed windows "
        "by the training's own function with the same threads. So that a difference in a last "
        "digit is found before the two runs and not after them, the rehearsal holds the loss "
        "at the end of run A against its look at 200 steps (6.4; gate point 11).",
    ),
    finding(
        RUN,
        "6. What places_step0.py must keep, drop and add is partly left to guess",
        "yes",
        "Verified in data.py, nets.py and places.py. 2.3: the four names that stay without "
        "content (EYES_TEST = (), ARMS_2D = (), is_a_job_of_the_queue() always false, "
        "MODELS_2D a refused path); the two variables of the environment go out; a table of "
        "the roles with what each may open. The finding named four roles. The text has five "
        "(make, train, look, moves, gate), because ruling 1 seals the scores: sealed/ is open "
        "to look and moves alone.",
    ),
    finding(
        RUN,
        "7. 'Before the first look of section 6': the rehearsal makes looks inside the gate",
        "in another way",
        "It pulled against V8, which sets the bar earlier, and ruling 10 decides for the "
        "earlier bar: an addendum is written before the first eye of the step is grown, or not "
        "at all, and never to sections 7 and 8 once one of their inputs exists (the head of "
        "the text; 11.3, step 4). So the question which look counts falls away. The lines are "
        "written down by the gate before the first eye is grown (ruling 2; 9.3; 11.2), which "
        "is before the rehearsal makes any look.",
    ),
    finding(
        RUN,
        "8. The description of every eye names a package version that is not the grower's",
        "yes",
        "Verified: /opt/vev has version 0.1.dev26+g76810c3c6 installed in place of the main "
        "checkout, and the grower's code writes that into every description. 2.1 (a fourth "
        "point). 3.4: the gate holds the version unchanged from the first growth to the second "
        "(ruling 12); two growths that differ in that version alone stop the step, and the "
        "record says what differs. 3.5: the version of both growths is recorded, and the "
        "result has a fixed sentence. 7.4; gate point 2.",
    ),
    finding(
        RUN,
        "9. The list of opened files does not hold the parquet tables, nor anything of a "
        "killed process",
        "yes",
        "Made again with a probe (a parquet table gave no 'open' event; an npz and a JSON "
        "file did). Section 13, point 12; 6.1 (a killed run); 2.3 ('every file which Python "
        "itself opens'); 9.1; gate point 12 refers to it.",
    ),
    finding(
        RUN,
        "10. How a command knows that another process trains a network; the rehearsal is "
        "not covered",
        "yes",
        "10.3, the stricter of the two forms offered. The command lists every process, takes "
        "for a training one whose memory map names PyTorch or whose command line names a "
        "script that begins with 'train', and refuses while one of them is not the step's own. "
        "The coordinator's line in LOG.md names the time of the list. The same holds before "
        "each of the two runs and each of the three runs of the rehearsal. By what a training "
        "is told is marked as a proposal. Question 17.",
    ),
    finding(
        RUN,
        "11. Two ways in which the gate could pass while something is wrong",
        "yes",
        "(1) 7.1, 7.4 and gate point 8: checks.json holds a record for every asked, added, "
        "printed and control scan; the gate counts them (ruling 12); an asked scan without a "
        "record stops the step. (2) 2.4 and gate point 10: every record names the file of "
        "every module of the copies and of places; a process stops where one does not lie in "
        "the step's folder; no folder of 3D-1 is ever on a path, and nothing of the step "
        "writes under three_d/exp1.",
    ),
    finding(
        RUN,
        "12. Scores that are no number, and the recall of a band",
        "yes",
        "6.2 'Twice': agreement in L and U of every row, in the recall of every row, in U of "
        "the bands and in the counts of the bands; no recall of a band is asked; where both "
        "scorers give no number they agree, and such scores are counted. 6.4: what is said of "
        "the rehearsal's two looks, without a value. Since ruling 1 seals the scores, the "
        "agreement is found by the program that forms the differences, which prints names and "
        "sizes and no score.",
    ),
    finding(
        RUN,
        "13. git status may write into the package's repository",
        "yes",
        "2.1 and gate point 2: git --no-optional-locks status --porcelain (ruling 12).",
    ),
    finding(
        RUN,
        "14. The drawn numbers of the scans can be known before the text is fixed",
        "in another way",
        "It pulled against V3: the other reading had already worked the numbers out, so a "
        "text cannot say that nobody has. Decided for V3, and ruling 5 decides the same. 4.3 "
        "says that the numbers were worked out, how, and what they say. The asked scans stay "
        "as the draft named them before anybody had drawn; no scan is taken out, added or "
        "drawn again for what it draws. For an eye that replaces a threshold eye the numbers "
        "are written down before its first scan is made.",
    ),
    finding(
        RUN,
        "15 (a). No file is named from which the gate takes the lines",
        "in another way",
        "The file exists, and the gate writes it, not the coordinator (ruling 2): "
        "gate/design_in_writing.md, with the clock read in the command, before the first eye "
        "is grown. It holds the default lines of rule 6 word for word, the digests of the "
        "judged design and of the page that went to the owner, and the choices of the judged "
        "design (9.3; gate point 4).",
    ),
    finding(
        RUN,
        "15 (b). Under which keys the gate looks in the register",
        "yes",
        "3.2: entries whose runs hold the numbers, whose use names the step and the SHA-256 "
        "of the text, whose maker names the commit of the grower; a table of the six entries "
        "with what each says is done on which eyes (ruling 14; this also takes V10).",
    ),
    finding(
        RUN,
        "15 (c). 7.1 and 7.2 have no fixed sentence for the plan that ends",
        "yes",
        "A fixed sentence in 7.1 (the step stopped, with scan, check, reading and bound, and "
        "then the word that was given) and one in 7.2 (the plan ends). stops_step0.py writes "
        "them (11.1, point 8).",
    ),
    finding(
        RUN,
        "15 (d). The control draws with the family number 0",
        "yes",
        "3.2: the family number 2 for random, 3 for held and 0 for the control as built; the "
        "six scan seeds of eye 385001 also serve the control.",
    ),
    finding(
        RUN,
        "15 (e). The maker pays for a field once: 22 first scans, not 24",
        "yes",
        "10.1: 22 first scans of a field and 114 further scans; the hours of the row stay at "
        "0.08 to 0.17 (arithmetic).",
    ),
    finding(
        RUN,
        "15 (f). 'In a quieter hour' is not in the record",
        "yes",
        "10.2, written with V14: three measurements at nice 15 (0.37, 1.67 and 1.94 s a "
        "step), and the README's own sentence that the load says little of what a step costs.",
    ),
    finding(
        RUN,
        "15 (g). The gate's file and the text do use the words of the lines",
        "yes",
        "Section 1: no file of the step uses the words 'clearly more' or 'no more than a rule' "
        "of a number that the step measured.",
    ),
    finding(
        RUN,
        "15 (h). At nice 15 on a quiet machine run B is as fast as run A",
        "yes",
        "6.4, row B: its seconds say what a step cost at nice 15 in those minutes; the load "
        "of the machine stands beside them, and on a quiet machine B is as fast as A.",
    ),
    finding(
        VALIDITY,
        "V1. The only guard of the later experiment's lines lives in the step's result; "
        "nothing else of the judged design is pinned",
        "yes",
        "The first four mends are in the text, and rulings 1 and 2 decide the fifth. 2.5 "
        "holds judgement.md and the page that went to the owner by digest, and the gate takes "
        "both again. 9.3: the gate writes gate/design_in_writing.md before the first eye is "
        "grown, with the default lines, both digests and the choices of the judged design "
        "(score and rows, the range, the check on the length, the seeds, eyes and scans of "
        "the queue); the result carries the fixed sentence of ruling 2 word for word; 9.3 "
        "names the three things that are left open on purpose. The fifth point, levels or "
        "moves: ruling 1 seals the levels. 6.5, 9.2 and 9.4: every score of R on a "
        "development eye goes into sealed/, the step shows moves with their spreads and no "
        "level, and a test holds the list of what a look may write outside sealed/ (11.1).",
    ),
    finding(
        VALIDITY,
        "V2. The level of a rule on a package eye exists already and is open",
        "yes",
        "Looked up without printing a value: the key stands once in each of the three files. "
        "Ruling 3. 7.1 tells the fact (eye 2001, random, scan 0; the three files), says that "
        "the files are closed from now on and that no file of the step repeats the number; "
        "the guard of the step refuses the three files (11.1, point 3); section 1 and section "
        "13, point 1, say it in one clause; the sentence 'A level of R says nothing about a "
        "gain' is gone; 9.4 keeps a number of R from standing beside a number of a rule. The "
        "register already holds eye 2001 and its scan seed 200100 as seen (looked up).",
    ),
    finding(
        VALIDITY,
        "V3. The chances of 7.1 and 4.3 are facts that the seeds fix",
        "yes",
        "The drawn numbers were made again twice (the reader's script, and separate lines "
        "that draw from families.json): the same. 4.3 gives the facts in the place of the "
        "chances, keeps the 24 asked scans, shortens the fall-back to the case of a replaced "
        "threshold eye, and names the four training scans with the long grain. 7.1 names the "
        "risk at C1 (with the rough arithmetic, made again: 0.917 to 0.947 against 0.95) and "
        "at C2 (c), and no longer calls every failure a fault of a range. What a failing "
        "asked scan means was the coordinator's to decide: by ruling 5 it stops the step "
        "before any training and goes to the coordinator with the numbers of the scan, and "
        "the plan ends only by the coordinator's or the owner's word (7.1).",
    ),
    finding(
        VALIDITY,
        "V4. What the rule of section 8 can bear",
        "yes",
        "The arithmetic was made again (3.1, 12.8 and 7.4 to 11.4 in 100; nine in ten from "
        "0.051; a rise of 0.02 seen 27 times in 100). 8.1 has the paragraph 'What one pair of "
        "trainings can bear' with both assumptions side by side, and the sentence on R alone "
        "is replaced. Rulings 6 and 7 changed what the rule reads: the ends of two trainings "
        "of 8,000 and 16,000 steps, with fixed words (8.2). So the finding's ending of row 1 "
        "(the look at 8,000 steps lies at 0.55 of the top rate) is no caveat of the rule any "
        "more; it stands in 6.1 as the reason for two runs, and in section 13, point 5. "
        "Beside every case the result says: 'One pair of trainings sees a true rise nine "
        "times in ten only from about 0.05 on. Nothing here shows that the shorter form is "
        "enough.' The fifteen steps between neighbouring looks are shown as moves, with their "
        "standard deviation (6.5). Section 13, points 2 and 3.",
    ),
    finding(
        VALIDITY,
        "V5. 'Not monotone' holds the highest of nine looks against one",
        "in another way",
        "The first of the two ways offered, in the words of ruling 7: a fall is the mirror of "
        "a rise, m below -0.03, with fixed words of its own, and every m falls into exactly "
        "one of three rows (8.2). The row 'not monotone' and the number d are gone, where the "
        "finding would print d beside the rule: by ruling 6 the looks inside the long run "
        "decide nothing. They are shown as moves, from which the highest look can be seen. "
        "The sentence on fitting is struck (ruling 7). In its place 8.2 says that the step "
        "picks no look and says no cause, with the reason from the note on the trainings.",
    ),
    finding(
        VALIDITY,
        "V6. Rule 7.2: an assumed case, a number that rests on the default lines, and a stop "
        "that can hardly act",
        "yes",
        "7.2, kept as a rule and called a backstop (ruling 8): 'assumed here, as one case' "
        "with both ways in which the truth may differ; a paragraph 'A backstop'; the quarter "
        "lies between 2,225 and 3,206, and the text says which end it takes; the design's "
        "numbers are a floor; the reach at the one known count; 500 is called a judgement and "
        "nothing else; 2,225 stays if the owner sets other lines. One part in another way: "
        "the sentence of the result gives X and Y, worked out from the median, and sets them "
        "beside no line, because rule 6 lets the step read nothing against the lines.",
    ),
    finding(
        VALIDITY,
        "V7. Growing with the defaults is the text's own choice and bears on the count",
        "yes",
        "Verified in docs/model.md at the commit (stems = 1; 7.6 against 17.2 crossings; "
        "20.2 with every row drawn). Ruling 9. 3.3 says that the defaults are a choice and "
        "what it bears on; 3.5 records the drawing rule from the description; the sentence of "
        "7.2 says 'grown with its default rule for which vessels are drawn'; section 13, "
        "point 9. The finding's question is decided: the count of section 5, and nothing "
        "else, is made a second time on the six threshold and development eyes with every row "
        "drawn (3.3, 5.2), with the parameters of the grower's tests/reference, held by digest "
        "(2.5). Looked up for the text: those parameters differ from the defaults in stems (0 "
        "for 1) and also in halo (1.0 mm for 1.5 mm), and the fixed sentence of 5.2 says so. "
        "Question 4.",
    ),
    finding(
        VALIDITY,
        "V8. The addendum rule is later than the rule of 3D-1 that it calls 'like'",
        "yes",
        "Ruling 10, which is the stricter of the two forms that the finding offers: an "
        "addendum is written before the first eye of the step is grown, or not at all, and "
        "never to sections 7 and 8 once one of their inputs exists. Afterwards what is not as "
        "the text says goes into DISCLOSURES.md and changes no rule. A stop of 7.1 or 7.4 is "
        "answered by a written word of the coordinator that changes no seed, asked scan, "
        "bound or sentence of sections 7 and 8. The text no longer calls its rule 'like' that "
        "of 3D-1.",
    ),
    finding(
        VALIDITY,
        "V9. A10's 'more than one initialisation', and a third length",
        "yes",
        "Section 12: a paragraph on the one initialisation (both runs start from the first "
        "weights of seed 90). 8.3: a length other than the two forms is no outcome of this "
        "step. Section 13, point 4 (ruling 13).",
    ),
    finding(
        VALIDITY,
        "V10. The development eyes, and what other eyes do not mend",
        "yes",
        "3.2: the register's entries say what the step does on which eyes; they are made on "
        "the day the text is fixed and completed afterwards (ruling 14). Section 12: the later "
        "protocol takes other development eyes for its own check on the length (ruling 13), "
        "and a paragraph 'What other eyes do not mend'.",
    ),
    finding(
        VALIDITY,
        "V11. Limits that the result would not carry",
        "yes",
        "Section 13, point 9 (every number was made with the preset under its notice), point "
        "3 (a call for the longer form does not show 16,000 steps to be enough), point 13 (a "
        "cut run of 8,000 or 16,000 steps); 6.4 ('for runs of 30 steps'); 6.2 (a look says "
        "where a threshold is the first or the last value of the grid). Ruling 13 asks the "
        "same of section 13.",
    ),
    finding(
        VALIDITY,
        "V12. The prohibition on scoring a rule ends with the step while the cache stays",
        "yes",
        "Ruling 13: a written mark stays in the folder of the development volumes until the "
        "later protocol is fixed. 9.4 'After the step': make_cache_step0.py writes the "
        "sentence, the time and the digest of the text into "
        "cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md before the first volume (4.2, 2.3, "
        "gate point 7). The text says that the step cannot enforce it.",
    ),
    finding(
        VALIDITY,
        "V13. R's scores in its own family, and the list of what a look may write",
        "yes",
        "Verified in evaluate.py and scores.py. 6.2: the scores of the threshold search are "
        "scores of R in its own family and are written nowhere; each scorer is handed the two "
        "lumen marks and nothing else; the second scorer is called without the volumes. 9.4 "
        "lists it. 2.3 (row evaluate.py). A test in 11.1 holds the list of names, which by "
        "ruling 1 is now the list of what may stand outside sealed/.",
    ),
    finding(
        VALIDITY,
        "V14. A third timing at nice 15, and 'a quieter hour'",
        "yes",
        "Verified in timing.json and the README of 3D-1's harness. 10.2, and the row of the "
        "rehearsal in 10.1.",
    ),
]

QUESTIONS = [
    "1. THE RULINGS CAME AS A FILE, NOT AS A MESSAGE. RULINGS_OF_THE_COORDINATOR_0959.md was "
    "written while the mend was under way (its time by the file system stands under "
    "'the_rulings'), and was found only "
    "after a first whole version of the mended text had been made without it (SHA-256 "
    "63b75124f5f450aa070c8eb4173eeb70f9d2ee148661e1475626ff099021e70c, 20,463 words; it is not "
    "kept). The text was then written again to carry the fifteen rulings; 0.4 says where each "
    "is carried. The file was taken as yours because of its place, its name and what it "
    "decides. Nothing more could be checked. If it is not yours, the text carries rulings "
    "that nobody gave: say so before fixing. Rulings 6 and 1 change rules 1 and 2 of your "
    "list; the text quotes the ten rules as they were (0.3) and says in 0.4 what changed.",
    "2. READING (14.1, 1): the moves of the looks of the long run are taken against the end of "
    "the short run. Ruling 1 says 'the look named in the rule of section 8', and by ruling 6 "
    "that rule reads two ends. The move of the sixteenth look is then the m of the rule.",
    "3. READING (14.1, 2): the weights that the short run keeps before its end are not "
    "scored. The option keeps them all the same (ruling 12), so that the two runs differ in "
    "their steps alone. Scoring them would add seven looks and about 0.2 machine hours.",
    "4. READING (14.1, 3 and 4): the second count takes the parameters of the grower's "
    "tests/reference as they are. They differ from the defaults in stems (0 for 1) and also in "
    "halo (1.0 mm for 1.5 mm: how far beyond the margin a network is built). So the six pairs "
    "differ in two parameters and not in the drawing rule alone; the fixed sentence of 5.2 "
    "says so. The other way: the defaults with stems = 0 alone, which is not 'the parameters "
    "with which the package rebuilds the prototype's networks'. The six networks are written "
    "to a scratch place, grown twice like every network, counted and removed.",
    "5. READING (14.1, 5): the spread of a score between eyes is sealed with the score; only "
    "the spread of a move is shown. The later protocol will want the spread of U between eyes "
    "of the package to plan its reach. It gets that when the scores are opened, or by your "
    "word. A spread is no level, but the text takes the more careful reading of ruling 1.",
    "6. READING (14.1, 6): your word after a stop of 7.1 says that the plan ends, or that the "
    "step goes on with the failing scan named in the result. It moves no bound, draws nothing "
    "again and takes no scan out.",
    "7. READING (14.1, 7): the Python with PyTorch is run with the libraries of its own "
    "folder, S/octa/eval/venv, without which it cannot start. The guard refuses every other "
    "path under S/octa. Ruling 14 says 'nothing else under octa/eval is opened'.",
    "8. ONE ASKED SCAN MAY FAIL C1: eye 385001, random, scan 5 (G 39.4 um). By rough "
    "arithmetic its C1 may read 0.917 to 0.947 against the bound of 0.95. If it fails, the "
    "step stops before any training and comes to you with the numbers (ruling 5; 7.1).",
    "9. THE DIGESTS 'AS IT STANDS WHEN THE TEXT IS FIXED' (ruling 2; 2.5). The text holds "
    "judgement.md cb39de0f...dbdd8, the page that went to the owner c7af7669...4e14 (the "
    "memo's copy has the same bytes) and the rulings c690e073...423e, as they stood when the "
    "text was written. If one of them is edited before fixing, 2.5 and the head of the text "
    "need the new digest, and that changes the digest of the text. Afterwards another digest "
    "stops the step. An earlier check advised striking the last point of section 1.4 of the "
    "judgement before it goes to the owner.",
    "10. THE REGISTER (3.2; ruling 14). Six entries are to be made on the day the text is "
    "fixed, with the commit of the grower, the digest of the text and what the step does on "
    "which eyes. The gate stops without them. The register still asks that its own search is "
    "run in the folders that were closed to it; the gate writes whether that was done.",
    "11. THE HOURS FOR THE OWNER (ruling 15; 10.1): 3.2 to 4.3 machine hours, in the place of "
    "'about two'. The lower sum is 3.15 before rounding. Without priority the two runs alone "
    "take 11.1 to 12.9 hours (10.2). Half a day of building comes before them, by a judgement "
    "that nobody has tested.",
    "12. /opt/vev (ruling 12): nobody installs the package again there between the first and "
    "the second growth of an eye, or the two growths differ in one entry of the description "
    "and the step stops. Today it holds 0.1.dev26+g76810c3c6, in place of the main checkout.",
    "13. THE THREE CLOSED FILES (ruling 3) lie outside the step's folder. The guard of the "
    "step refuses them. Whoever else writes or reads for the second experiment has to be "
    "told; the text cannot do that.",
    "14. RULING 4 AND THE TEST 'ON A THRESHOLD SCAN'. The tests are built before any eye is "
    "grown. So the text has the test on made-up arrays, and in addition the three calls "
    "beside checks.run on every asked scan when the checks are run; a difference stops the "
    "step (4.4, 7.4). Strike the second if the checks are to run exactly once on a scan.",
    "15. THE DIGESTS OF THE SEALED FILES (ruling 1). So that nobody but the two scorers and the "
    "program of the moves opens sealed/, a look writes the SHA-256 of every file that it puts "
    "there into looks.json, outside sealed/, and the program of the moves takes the digests "
    "again (6.2, 6.5). A digest holds no score. The marks are kept for the two ends alone.",
    "16. JUDGEMENTS THAT STAND IN THE TEXT, each called a judgement there: 0.03 (section 8), "
    "2,225, 500 and 'more than two of 22' (7.2), and the bound of 600 MB (10.4).",
    "17. BY WHAT A TRAINING ON THE MACHINE IS TOLD (10.3) is a proposal: PyTorch in the memory "
    "map of a process, or a script whose name begins with 'train'; and your written line in "
    "LOG.md before each of the five trainings (two runs, three of the rehearsal).",
    "18. REHEARSAL RUN B trains 200 steps at nice 15, as the draft proposed and ruling 6 lets "
    "stand. Rule 7 says that the step's training runs at nice 5. The text keeps B at nice 15, "
    "because B is there to say what a step costs without priority.",
    "19. THE MARK OF RULING 13 lies in cache/volumes/held/, which holds the 16 held volumes of "
    "the development eyes and also the 12 held volumes of the threshold eyes.",
    "20. DISCLOSED, FOR THE RECORD. (a) The drawn numbers of the step's scans (fields 385001 "
    "to 385006 and 558001 to 558016) were made again for this mend, with the reader's script "
    "and with separate lines, before the text is fixed and before the seeds are in the "
    "register; also those of eye 2001, scan 0, which was made before this text. No eye was "
    "opened and no field of the closed thousand was drawn. (b) Before the rulings were "
    "written, and so before ruling 3 closed them, the three files that hold a number of C4 "
    "were searched for the "
    "name of one key, with a count as the only output; no value was printed or read. They "
    "were not opened again. (c) The grower's parameter modules were loaded once, read only "
    "and without compiled files, to hold the reference parameters against the defaults; its "
    "tree is still clean and its source has the digest of 2.1.",
]

BUILDER = [
    "An addendum is possible only until the first eye is grown (the head of the text; 11.3). "
    "Build the copies, the runner, places_step0.py, the scripts and their tests first, have "
    "them read, and raise every doubt about the text before any eye is grown. The first call "
    "of the gate writes gate/design_in_writing.md before the first eye (9.3; 11.2).",
    "From the coordinator, and the gate does not pass without them: the six entries of the "
    "register (3.2); a written line in LOG.md before each of the five trainings (10.3); a "
    "written word after any stop of 7.1 or 7.4.",
    "The Python with PyTorch lies in a closed folder: S/octa/eval/venv/bin/python. It is run "
    "with the libraries of S/octa/eval/venv; nothing else under S/octa is opened. Nobody has "
    "looked for this text whether it still stands there.",
    "The path of a process (2.4): harness/ of the step, then frozen/harness, and for the "
    "instrument's Python frozen/volumes and frozen/src_octa/src (for growing, src of the "
    "grower instead). No folder under three_d/exp1 on any path, and no write there: the list "
    "of processes that load PyTorch goes to the step's own folder. places_step0.py is put "
    "under the name 'places' in memory before nets.py or data.py is imported. Every record "
    "names the file of every loaded module.",
    "places_step0.py (2.3; 11.1, point 3): keeps EYES_TEST = (), ARMS_2D = (), "
    "is_a_job_of_the_queue() (false) and MODELS_2D (refused) as names; takes no place from "
    "the environment; has five roles (make, train, look, moves, gate), with sealed/ open to "
    "look and moves alone; does not start without a file for its list of opened files; "
    "refuses the closed range, every write under 3D-1 or the grower, every path under S/octa "
    "but the venv, the real data, the sealed folders of 3D-1 and the three files of 7.1.",
    "The runner (11.1, point 2) sets OMP_NUM_THREADS and MKL_NUM_THREADS to 2, the list file, "
    "the path, the working folder and the niceness for every process: 5 for the two runs and "
    "for the rehearsal runs A and C, 15 for everything else.",
    "The six networks with every row drawn (3.3; 5.2): parameters from "
    "tests/reference/params.json and layer_params.json of the grower (digests in 2.5); "
    "capillaries.network(state, table, (0.0, 0.0), 3.0, params=params, "
    "layers=capillaries.eye_layers(state, layer_params)). A scratch place, grown twice, "
    "counted, removed. Never a volume, a check or a training on them. Whether the frozen "
    "maker reads such a network has not been tried; 5.2 says what is done if it refuses.",
    "The checks (4.3; 4.4): checks.run on a scan of a threshold or training eye. Of C4 keep "
    "pass or fail, the Dice on the tail label, the lift and their two bounds; drop "
    "everything else that checks.c4 returns before anything is written or printed "
    "(l_of_the_best_threshold, and l_of_the_best_threshold_with_the_rule inside forms, among "
    "it). On a scan of a development eye call checks.c1, c2 and c3 alone, with factor = "
    "physics.get('f') or 1.0 and asked = (the scan's noise family is the table's asked "
    "family), as lines 474 to 499 of checks.py form them. On every asked scan make the three "
    "calls beside checks.run and stop where they differ. The control: six scans of eye "
    "385001 as built, in memory, never written, each must fail.",
    "train_step0.py (2.3; 6.3; 6.4): the option with N (1,000 in both runs, 100 in the "
    "rehearsal) writes kept/weights_<step>.pt; the digest of the weights is one SHA-256 over "
    "the tensors (name, type, shape, bytes, in the order of the names), with the SHA-256 of "
    "each file beside it; fixed_windows_loss untouched. Both runs have seed 90 and the "
    "generators [0, 90, 8000] and [0, 90, 16000]; the names are run/R_s90_8000 and "
    "run/R_s90_16000; the short run is trained first.",
    "looks_step0.py (6.2; 6.5): seventeen scored sets of weights, the sixteen looks of the "
    "long run and the end of the short run. Thresholds on the twelve random scans of the two "
    "threshold eyes, and nothing of that search written. Each scorer gets the two lumen marks "
    "and nothing else; the second scorer runs without --volumes. Every score and every mark "
    "goes into sealed/ and nowhere else. looks.json holds the loss on the fixed windows, the "
    "two thresholds, the digest of the weights and the SHA-256 of every file put into "
    "sealed/, and no score. The marks are kept for the two ends alone.",
    "moves_step0.py (6.5; section 8): the one program that reads sealed/. It holds the two "
    "scorers against each other, writes moves/moves.json (the end of the long run less the "
    "end of the short run; every look of the long run less the end of the short run; for U "
    "and L in three rows, U in three bands and the score without a threshold; each with its "
    "spread over the four eyes and over the scans of an eye; the fifteen steps between "
    "neighbouring looks), reads the rule of section 8 with the fixed words of 8.2, and "
    "writes moves/sealed_digests.json. It prints no level. A test holds the list of what a "
    "look and this program may write outside sealed/.",
    "The gate (11.2) is called twice: before the first eye is grown, and before the first "
    "training. Its search (point 12) uses the pattern of seeds/register_work/search_range.sh; "
    "a hit stops only where the number is a seed; everything else is listed.",
    "The fixed sentences stand in 3.5, 5.2, 7.1, 7.2 (with X and Y worked out from the "
    "median), 8.2 and 9.3. The result holds no level of R (9.2). make_cache_step0.py writes "
    "the mark cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md before the first volume.",
    "Every growth records what network.package_version() gave (3.5); the gate holds it "
    "unchanged between the two growths of an eye. Nobody installs the package again in "
    "/opt/vev while eyes are grown.",
    "The list of opened files does not see the two parquet tables of a network; do not build "
    "a refusal on it for those two files (the description and the layer file are seen).",
    "If a threshold eye is replaced, its drawn numbers are written into "
    "checks/drawn_numbers_of_a_replacing_eye.json before its first scan is made (4.3).",
    "Disk (10.4): the folder under 600 MB; 8.3 GB free before a job that writes more than "
    "50 MB, 8.1 GB before every other job.",
]

NOT_KNOWN = [
    "Who wrote the rulings file. It was taken as the coordinator's by its place, its name and "
    "what it decides (question 1).",
    "Whether the Python with PyTorch still stands in its closed folder, and what it holds.",
    "Whether the installed PyTorch names the records of a saved file after the file (run "
    "finding 2 rests on a reading of the library; it could not be run outside the closed "
    "folder).",
    "Whether the second making of 'the scan could show' (through the adapter for old "
    "networks) runs on a network of the package and gives the maker's array. By a reading of "
    "the frozen code it should; it was not run.",
    "Whether the frozen maker reads a network with every row drawn, and what such a network "
    "costs to grow. Neither was tried.",
    "Whether a training and a look give the same loss on the fixed windows to the last digit "
    "in two processes. The rehearsal tests it before the two runs.",
    "Whether scan 5 of eye 385001 in the random family passes C1 on an eye of the package, "
    "and how C2 (c) reads at r near 0.84 there. One scan of one eye of the package has been "
    "checked.",
    "How far two trainings with one seed and two lengths lie apart by chance on eyes of the "
    "package. Every chance of section 8 rests on spreads between separate trainings of 3D-1 "
    "on prototype eyes.",
    "The base of U on more than one eye of the package, and on eyes with every row drawn; "
    "which rule for the drawn vessels made the prototype networks of 3D-1.",
    "The base of U of the two test eyes of 3D-1 (not in the open texts), which decides where "
    "between 2,225 and 3,206 'a quarter' lies.",
    "The memory of a training that holds 96 volumes and the truth of 16 fields, and what a "
    "step costs today at nice 5 and at nice 15.",
    "Whether the register's search was run in the folders that were closed to it.",
    "Whether the owner has answered the three questions of the page since it was sent.",
    "Whether the package will be installed again in /opt/vev while the step runs.",
    "Whether judgement.md or the page that went to the owner will still be edited before this "
    "text is fixed (question 9).",
]

PULLED_APART = [
    "Run finding 14 against V3. The first: nobody draws the scan numbers before the text is "
    "fixed. The second: they are drawn, and the facts replace the chances. Decided for V3, "
    "because the numbers stood in the step's folder when the mend began; the text says so and "
    "keeps the asked scans as they were named before anybody drew. Ruling 5 decides the same.",
    "Run finding 7 against V8. The first would let the bar for an addendum fall at the first "
    "look of the long run; the second would have it before the first eye is grown. Decided "
    "for V8, the more careful one. Ruling 10 decides the same.",
    "Run finding 4 and V2 against the letter of rule 2. Both would keep C4 on threshold and "
    "training eyes; rule 2 says that no rule is scored on an eye of the package. That was "
    "the coordinator's to decide: the first version of the mend took the reading without C4 "
    "and put the question. Ruling 4 decides that C4 stays, and the text now carries that.",
    "V1, fifth point, against the last sentence of rule 2. Rule 2 let the step print the "
    "level of R's own scores; V1 asked whether levels or moves go out. That was the "
    "coordinator's to decide. Ruling 1 seals the levels.",
    "V6 against rule 6. V6 would have the result's sentence set the reach beside the 0.03 "
    "between the lines; rule 6 lets the step read nothing against the lines. The sentence "
    "gives X and Y and sets them beside no line.",
    "V4 and V5 against each other in one point. V4 would keep the rule on two looks of one "
    "run and say what it can bear; V5 would change its third row. Ruling 6 takes the ground "
    "from both: the rule reads the ends of two trainings, and ruling 7 fixes its words.",
]

DISCLOSURES = [
    "Read for this mend: the draft and its notes; both readings whole, with the scripts and "
    "outputs beside them; the rulings; judgement.md, the page that went to the owner, "
    "cost.json and check.json; the package note, the pilot note and the note on the "
    "trainings, in parts; the register (the keys of register.json, a look-up of ten numbers, "
    "search_range.sh); of 3D-1 its protocol and second addendum in parts, COORDINATOR.md "
    "(A10), families.json, checks.py, volumes.py in parts, and of its harness train.py, "
    "places.py, data.py, nets.py, evaluate.py, scores.py, scores_second.py, make_cache.py, "
    "run_queue.py (two parts), timing.json and README.md in parts; of the grower "
    "docs/model.md in parts, capillaries.py, network.py, interchange.py and the two files "
    "of tests/reference.",
    "Ran, all read only or inside step0/mend: sha256sum on files that the text holds; a "
    "look-up of the installed version in /opt/vev/bin/python; git --no-optional-locks "
    "rev-parse and status in the grower; the reader's drawn_numbers.py once more (its output "
    "is the saved one) and separate lines that draw the same scan numbers from families.json; "
    "arithmetic on the chances of sections 7 and 8, on C1 at a long grain and on the hours; "
    "a search for one key name in three files with a count as the only output, before the "
    "rulings were written and so before ruling 3 closed those files; a probe that wrote a "
    "parquet table, an "
    "npz and a JSON file under an audit hook into step0/mend and removed them; one load of "
    "the grower's parameter modules with -B, to hold the reference parameters against the "
    "defaults; mend/assemble.py, which reads the originals of section 2 to hold their "
    "digests and runs the digest command of 2.1 in the grower's src; df.",
    "Not done: nothing of the step was built; no eye was grown; no volume was made; nothing "
    "was trained or scored; no field of the closed thousand was drawn; no closed folder was "
    "opened, listed or searched; under exp1/harness/runs nothing was opened; no file outside "
    "three_d/exp2/step0 was changed.",
    "Removed, inside step0/mend only: the pieces of the first version of the mended text and "
    "two patch scripts, all written for this mend.",
    "The tool that writes files refused no file name. Once it refused to overwrite a piece "
    "that a script had changed on disk; that piece was then written under a new name.",
]


def main() -> int:
    data = TEXT.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    words = len(data.decode("utf-8").split())
    taken = [entry["taken"] for entry in FINDINGS]
    counted = {word: taken.count(word) for word in TAKEN}
    found = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "text": str(TEXT),
        "sha256_of_the_text": digest,
        "words": words,
        "the_draft": {
            "file": str(STEP / "draft" / "text_of_step_0.md"),
            "sha256": sha256_of(STEP / "draft" / "text_of_step_0.md"),
        },
        "the_attacks": {name: sha256_of(STEP / name) for name in (RUN, VALIDITY)},
        "the_rulings": {
            "file": str(STEP / RULINGS),
            "sha256": sha256_of(STEP / RULINGS),
            "last_written_utc_by_the_file_system": time.strftime(
                "%Y-%m-%dT%H:%M:%SZ", time.gmtime((STEP / RULINGS).stat().st_mtime)
            ),
            "how_they_were_taken": (
                "As decided, as the file asks of whoever mends the text. It was found in the "
                "step's folder while the mend was under way; see question 1."
            ),
        },
        "in_short": (
            "All 15 findings of the reading on the run (finding 15 in its eight parts) and "
            "all 14 of the reading on validity were opened with their evidence. None is "
            f"refused: of the {len(FINDINGS)} entries {counted['yes']} are taken as proposed "
            f"and {counted['in another way']} in another way. The evidence of each was found "
            "as the finding says, where it could be looked up. What the findings and the "
            "draft had left to the coordinator is decided by fifteen rulings, which the text "
            "carries (its 0.4). Two of them change a rule of the coordinator's list: R is "
            "trained twice, for 8,000 and 16,000 steps, and the rule of section 8 reads the "
            "two ends; and the levels of R on the development eyes are sealed, so that the "
            "step shows moves alone. Where a ruling leaves room, the text takes the more "
            "careful reading and says so in its 14.1; those seven readings and what else "
            "needs a word are in 'questions_for_the_coordinator'."
        ),
        "findings": FINDINGS,
        "findings_counted": counted,
        "where_two_findings_pulled_apart": PULLED_APART,
        "questions_for_the_coordinator": QUESTIONS,
        "what_a_builder_needs_first": BUILDER,
        "not_known": NOT_KNOWN,
        "disclosures": DISCLOSURES,
        "how_the_text_file_is_made": (
            "mend/assemble.py joins the ranges of the draft that stay as they are with the "
            "pieces mend/part_*.md and mend/v2_*.md, takes every digest from the draft or "
            "from the files and holds it against the originals, and reads the clock and df "
            "in the command that writes the text. mend/make_mend_json.py writes this file "
            "and the candidate digest."
        ),
    }
    (STEP / "mend.json").write_text(
        json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (STEP / "text_of_step_0.sha256.candidate").write_text(
        f"{digest}  text_of_step_0.md\n", encoding="utf-8"
    )
    print(found["written_utc"], digest, words, counted, len(FINDINGS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
