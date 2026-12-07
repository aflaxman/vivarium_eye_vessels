"""Writes check.json of the reading 'does the text say what was decided, and is every
finding answered'. The time is read from the clock in this command, and the digest of the
text is taken again here, so the file says which bytes were read."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
STEP = HERE.parent
TEXT = STEP / "final" / "text_of_step_0.md"
READ = "ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38"

now = hashlib.sha256(TEXT.read_bytes()).hexdigest()
if now != READ:
    raise SystemExit(f"The text is no longer the text that was read: {now}")


def ruling(name: str, where: str, wrong: str = "") -> dict[str, object]:
    return {"ruling": name, "holds": True, "where": where, "what_is_wrong": wrong}


def finding(name: str, closed: str, where: str) -> dict[str, str]:
    return {"finding": name, "closed": closed, "where": where}


RULINGS = [
    ruling(
        "R1: the levels of R are sealed; only moves are shown",
        "0.2 (level, move, spread, sealed); the note at rule 2 in 0.3, and 0.4; section 1 ('No "
        "level of R is shown'); 2.3 (looks_step0.py writes every score and mark into sealed/ and "
        "nothing of the threshold search; sealed/ is open to the roles look and moves alone); 6.2 "
        "(the loss on the fixed windows shown as it is; the scores sealed; 'Twice'); 6.4 (the "
        "rehearsal's two looks sealed, no value printed); 6.5 (sealed, shown, nothing else); 7.3; "
        "7.4 (a level outside sealed/ stops the step); 8.1 (the two levels stay sealed); 9.1 "
        "(looks.json holds no score); 9.2 (the result holds no level); 9.4; 11.1 (points 10, 11 "
        "and 14, and the test on the list of what may stand outside sealed/); section 13, points "
        "1 and 14.",
        "Nothing against the ruling. I went through every file that the text has a look, the "
        "rehearsal, the threshold search, the second scorer, the program of the moves, the gate "
        "and the result write or print: looks.json (the loss, the two thresholds, the digest of "
        "the weights, the digests of the sealed files), moves.json, spreads.json, "
        "sealed_digests.json, the logs and records of the runs, stops.json, the gate's files and "
        "the result. None is to hold a level, a single score or a mean. The scores of the "
        "threshold search are written nowhere. The second scorer is a byte copy; its main writes "
        "one file at the place that --out names and prints nothing (scores_second.py, lines 423 "
        "to 472), so with --out under sealed/ its scores lie there. Three things beside the "
        "ruling are mine (new finding 1): 9.2 has the result say that nobody has opened the "
        "sealed scores, which the step cannot show; the levels can be made again from files that "
        "are not sealed; and the sixteen moves bound a level from below.",
    ),
    ruling(
        "R2: the judged design is held by digest; the gate writes the lines and the design down "
        "before the first eye; one fixed sentence in the result",
        "2.5 (judgement.md cb39de0f... and the page that went to the owner c7af7669..., both "
        "taken again: the same); 9.3 (gate/design_in_writing.md with the clock before the first "
        "eye is grown; the score and rows, the range, the check on the length, the seeds, eyes "
        "and scans of the queue, each as section 3 of the judged design has it; the fixed "
        "sentence word for word); 9.2; 11.2 (the first call; points 3 and 4).",
    ),
    ruling(
        "R3: what is already open of a rule on an eye of the package is told as a fact; three "
        "files are closed; one sentence goes",
        "7.1 ('What is already open of a rule on an eye of the package': eye 2001, family "
        "random, scan 0, no eye of the step; the three files by name; closed from now on); "
        "section 1 ('No answer to the owner's question'); section 13, point 1; 11.1, point 3 "
        "(the guard refuses the three files). The sentence 'A level of R says nothing about a "
        "gain' is not in the text (searched).",
        "Nothing. I did not open the three files, so I cannot say whether 'one of its inner "
        "numbers' is the whole of what they hold of C4.",
    ),
    ruling(
        "R4: C4 stays for threshold and training eyes, without the L of a threshold; never on a "
        "development eye, by a test",
        "4.3 ('By which code'; asked; the fall-back for a replaced threshold eye: C1 to C3 among "
        "the development eyes; printed: C1 to C3 for the 16 development scans); 4.4; section 1 "
        "('No rule is scored'); 9.1 (the row of checks/); 9.4; 11.1 (point 6, and the test 'no "
        "development field reaches checks.run or checks.c4'); section 13, point 8.",
        "Nothing against the ruling: I found no place where C4 is run, asked or printed on a "
        "development scan, and the test stands in 4.4 and in 11.1. The three calls are those "
        "that checks.run forms (checks.py, lines 474 to 499), and C1 to C3 take no class of a "
        "voxel. One sentence of 4.4 describes the code wrongly, and the first line of 9.4 says "
        "more than 4.4 does (new finding 2).",
    ),
    ruling(
        "R5: a failed check stops the step and does not end the plan by itself; the 24 asked "
        "scans stay; what is known of them is told; the control stays",
        "The head ('An addendum'); 4.3 (asked; 'What these scans draw is known, and how'; 'The "
        "asked scans stay as they are'; the control); the head of section 7; 7.1 (the rule, the "
        "fixed sentence, 'Why nothing is mended', 'What is known of the asked scans'); 7.3; 7.4; "
        "9.2; 11.2, point 8; 11.3, step 7.",
        "Nothing. I searched every place that speaks of the plan ending: it ends by 7.2, or by "
        "the coordinator's or the owner's word after a stop of 7.1, and nowhere by a failed "
        "check alone. What 4.3 and 7.1 say the scans draw is what the saved output "
        "drawn_numbers.txt holds (read, not drawn again).",
    ),
    ruling(
        "R6: two trainings of R with training seed 90, of 8,000 and 16,000 steps; the rule reads "
        "the two ends; the rehearsal stands; the hours are counted again",
        "The note at rule 1 in 0.3, and 0.4; 3.2 (90 for both runs, 91 for the rehearsal); 6.1 "
        "(two runs, each from the first weights with its own schedule; why two runs); 6.2 "
        "(seventeen scored sets of weights); 6.4 (three runs of 200 steps, seed 91); 8.1 (m is U "
        "at the end of the long run less U at the end of the short run; the looks inside the "
        "long run decide nothing); 10.1; section 12; section 13, points 4 and 5.",
        "Nothing. No place reads the look at 8,000 steps inside the long run as the rule's "
        "input; it is one of sixteen moves, and section 13, point 5, names it as such. By "
        "train.py (STEPS = 2000) the generators are [0, 90, 8000], [0, 90, 16000] and [0, 91, "
        "200] and the names R_s90_8000 and R_s90_16000, as the text has them.",
    ),
    ruling(
        "R7: the fixed words of the rule, what one pair of trainings can bear, whose choice it "
        "is; one sentence goes; 0.03 stays and is called a judgement",
        "8.1 ('0.03 stays, and it is a judgement'; 'What one pair of trainings can bear'); 8.2 "
        "(the three sentences; the two sentences beside every case); 8.3 (the owner's choice, "
        "with the hours in hand).",
        "Nothing. The three sentences are the ruling's word for word but for the first capital "
        "and the full stop (held by a script). The sentence on a score that 'fits its 16 "
        "training eyes more than eyes' is not in the text (searched). The arithmetic of 8.1 "
        "comes out again: 3.1, 12.8 and 0.002 in 100; 7.4 to 11.4 in 100; nine times in ten "
        "from 0.051; a rise of 0.02 seen 26.8 times in 100.",
    ),
    ruling(
        "R8: the stop for too few voxels is kept as the draft had it and called a backstop; the "
        "count itself is the result",
        "7.2 (the rule as the draft had it: a median below 2,225, or more than two of 22 below "
        "500; 'A backstop'); the head of section 5.",
    ),
    ruling(
        "R9: the eyes are grown with the package's defaults, told as a choice with what it bears "
        "on; the count, and nothing else, a second time on six eyes with every row drawn; the "
        "limit in section 13",
        "3.3 (a choice; stems = 1; 7.6, 17.2 and 20.2 crossings, as docs/model.md of the commit "
        "has them); 5.2; the fixed sentence of 7.2 ('grown with its default rule for which "
        "vessels are drawn'); section 13, point 9, and 'Not known after the step'.",
    ),
    ruling(
        "R10: an addendum only before the first eye is grown, and never to sections 7 and 8 once "
        "one of their inputs exists",
        "The head ('An addendum'); the last paragraph of 11.1; 11.3, step 4.",
    ),
    ruling(
        "R11: the gate's search for the test range uses the register's own pattern and looks "
        "where a number is a seed; other numbers are listed; the earlier files are listed as "
        "naming the range as closed",
        "11.2, point 12 ('What a hit means'); 2.5 (the search script by digest: the same "
        "today); 9.1 (the row of what was written before the step was built); 7.4; the test in "
        "11.1.",
        "Nothing against the ruling. One gap is the pattern's own: it does not take a number "
        "that follows 'field', and the step names its cache and its checks so (new finding 3).",
    ),
    ruling(
        "R12: the small mends of the reading on the run",
        "The digest of the weights is the digest over the tensors: 0.2, 2.3 (the row of "
        "train.py), 6.3, 6.4. The option with N (1,000 in the two runs, 100 in the rehearsal): "
        "2.3, 6.3, 6.4. What the queue of 3D-1 set for every job: 11.1, point 2. The version in "
        "the description of an eye: 2.1, 3.4, 3.5; 11.2, point 2 (the installed version is still "
        "0.1.dev26+g76810c3c6). The limits of the list of opened files: section 13, point 12. "
        "The gate counts the checked scans: 11.2, point 8. No folder of 3D-1 on a path, nothing "
        "written under three_d/exp1, the list of the processes that load PyTorch in the step's "
        "own folder: 2.4, 9.1, 9.4. git with --no-optional-locks: 2.1; 11.2, point 2.",
    ),
    ruling(
        "R13: what section 13 also says; the mark with the development volumes",
        "Section 13, point 9 (the preset and its notice), point 3 (a call for the longer form "
        "does not show 16,000 steps to be enough), point 4 (one initialisation) and 'After the "
        "step'; section 12; 9.4 (the mark, its words, when it is written); 4.2; 2.3; 11.2, "
        "point 7.",
    ),
    ruling(
        "R14: the register gets the seeds and what was done on which eyes; of the folder with "
        "PyTorch only the Python is run",
        "3.2 (six entries, each with what the step does on its numbers; entered on the day the "
        "text is fixed; the gate stops without them, at its first call: 11.2, point 1); 11.3, "
        "step 1; 2.4.",
    ),
    ruling(
        "R15: the owner is told the hours that the text counts",
        "10.1 (3.3 to 4.5 machine hours in the place of 'about two').",
        "Nothing. The number is the sum of the rows of 10.1 (3.26 to 4.47). Two rows lie a few "
        "minutes above what their own unit times give (see numbers); the coordinator's word of "
        "11:34 keeps the table.",
    ),
    ruling(
        "R16: the second count in two ways, twelve networks, each grown twice, counted and "
        "removed; the fixed sentence says which difference each pair shows",
        "Section 1; the entries of 3.2; 3.3 ((a) and (b), with the lines of code); 3.4; 3.5; 5.2 "
        "(the table of the pairs and the fixed sentence); 10.1; 10.4; 11.1, point 4; 11.2, "
        "point 6; 11.3, step 4; section 13.",
        "Nothing. Held against the grower's files, read as text: the reference parameters "
        "differ from the 164 defaults of the beds in stems (0 for 1) and halo (1.0 for 1.5) "
        "alone, and the 77 parameters of the layers are the defaults. I found no 'six networks' "
        "left over.",
    ),
    ruling(
        "R17: spreads are shown, means are sealed",
        "0.2; 0.4; section 1; 6.5 ('Shown: the spreads at the two ends'; 'Nothing else'); 7.3; "
        "8.2; 9.1 (moves/spreads.json); 9.2; 9.4; 11.1 (point 11 and the test on the file of "
        "the spreads); 11.3, step 11; section 13, point 7; 14.1.",
        "Nothing. The text takes U and L in the row 'all' and forms the two spreads as those of "
        "a move; it says so in 14.1, and the coordinator's word of 11:34 confirms both. No "
        "sentence still says that the spread of a score is sealed.",
    ),
    ruling(
        "R18: the register's search in the closed folders was run; the gate writes the sentence "
        "and does not ask for the search again",
        "11.2, point 1: the sentence word for word, its two times quoted as the coordinator's, "
        "and the gate's own time from the clock.",
    ),
    ruling(
        "R19: the coordinator's written line comes twice; the short run first; how a training "
        "on the machine is told stays",
        "6.1 (pace); 9.1 (LOG.md); 10.3; 11.2 (the first paragraph and point 14, held twice); "
        "11.3, steps 8 and 9.",
        "Nothing. No place still asks for a line before each of five trainings.",
    ),
    ruling(
        "R20: eight points confirmed as the mended text read them; the judged design is not "
        "edited before the text is fixed",
        "Moves against the end of the short run, the sixteenth is m: 6.5, 8.1. The weights that "
        "the short run keeps are not scored: 6.2. The word after a stop of 7.1: 7.1 and the "
        "head. The Python with PyTorch and its libraries, every other path under S/octa "
        "refused: 2.4; 11.1, point 3. Both forms of the test of ruling 4: 4.4; 11.1. The digests "
        "of the sealed files outside sealed/, full precision inside: 6.2, 6.5, 9.1, and a test "
        "in 11.1. Rehearsal run B at nice 15: 6.4, 10.3; 11.1, point 2. The mark with the held "
        "volumes: 9.4. The judged design not edited: 2.5 (its digest is unchanged today).",
    ),
    ruling(
        "R21: nobody installs the package again in /opt/vev while the step runs; the three "
        "closed files are named as closed in every later brief",
        "3.4; 7.1.",
    ),
]

VALIDITY = [
    finding(
        "V1: the only guard of the later experiment's lines lives in the step's result; "
        "nothing else of the judged design is pinned",
        "yes",
        "2.5 (both files by digest); 9.3 (the gate writes the lines and the choices of the "
        "design before the first eye; the fixed sentence of ruling 2; the three things left "
        "open on purpose); levels or moves: ruling 1, 6.5.",
    ),
    finding(
        "V2: the level of a rule on an eye of the package exists already and is open",
        "yes",
        "7.1; section 1; section 13, point 1; 9.4 (no number of R beside a number of a rule); "
        "the register holds eye 2001 and scan seed 200100 as seen (looked up: entries of the "
        "kinds eye and scan). Ruling 3.",
    ),
    finding(
        "V3: the chances of 7.1 and 4.3 are facts that the seeds fix",
        "yes",
        "4.3 (the facts; the asked scans stay; the fall-back only for a replaced threshold eye; "
        "the four training scans with the long grain by name); 7.1 (C1 and C2 (c) both named; "
        "'Why nothing is mended'); what a failing scan means: ruling 5.",
    ),
    finding(
        "V4: what the rule of section 8 can bear",
        "yes",
        "8.1 ('Why R alone is read'; 'What one pair of trainings can bear'); 8.2 (the two "
        "sentences beside every case; the fifteen steps shown beside); section 13, points 2 and "
        "3. The endings that the finding wanted for its rows fell away with rulings 6 and 7: "
        "the rule reads two ends.",
    ),
    finding(
        "V5: 'not monotone' holds the highest of nine looks against one",
        "yes",
        "8.2: three rows, a fall is the mirror of a rise, in the words of ruling 7; the row "
        "'not monotone' and the number d are gone; the sentence on fitting is gone; 'the step "
        "picks no look and no weights and says no cause'.",
    ),
    finding(
        "V6: rule 7.2 is an assumed case, rests on the default lines, and can hardly act",
        "yes",
        "7.2 ('as one case', with both ways; 'A backstop'; 2,225 to 3,206 and which end; the "
        "floor; 500 a judgement and nothing else; the number stays if the owner sets other "
        "lines). One part is left with a reason that holds: the result's sentence gives X and Y "
        "and sets them beside no line, because rule 6 lets the step read nothing against the "
        "lines.",
    ),
    finding(
        "V7: growing with the defaults is the text's own choice and bears on the count",
        "yes",
        "3.3; 3.5 (the drawing rule recorded); the fixed sentence of 7.2; section 13, point 9; "
        "the second count: rulings 9 and 16, 5.2.",
    ),
    finding(
        "V8: the addendum rule is later than the rule of 3D-1 that it calls 'like'",
        "yes",
        "The head: ruling 10, the stricter form. The word 'like' is gone.",
    ),
    finding(
        "V9: A10's 'more than one initialisation', and a third length",
        "yes",
        "Section 12 ('A10 also asks for more than one initialisation. The rule reads one'); "
        "8.3 ('A length other than the two forms is no outcome of this step'); section 13, "
        "point 4.",
    ),
    finding(
        "V10: the development eyes, and what other eyes do not mend",
        "yes",
        "3.2 (the entries of the register say what is done on which eyes); section 12 ('What "
        "limits the departure'; 'What other eyes do not mend').",
    ),
    finding(
        "V11: limits that the result would not carry",
        "yes",
        "Section 13, points 9, 3 and 13; 6.4 ('for runs of 30 steps'); 6.2 and 9.2 (a "
        "threshold that is the first or the last value of the grid).",
    ),
    finding(
        "V12: the bar on scoring a rule ends with the step while the cache stays",
        "yes",
        "9.4 ('After the step'), in the form of ruling 13: the mark lies with the held "
        "volumes, not with the whole cache, and the text says that the step cannot enforce it.",
    ),
    finding(
        "V13: R's scores in its own family, and the list of what a look may write",
        "yes",
        "6.2 (the scores of the threshold search are written nowhere; each scorer is handed "
        "the two lumen marks alone); 9.4; 2.3 (the row of evaluate.py); the test in 11.1.",
    ),
    finding(
        "V14: a third timing at nice 15, and 'a quieter hour'",
        "yes",
        "10.2 (0.37, 1.67 and 1.94 s at loads of 5.4, 5.9 and 6.6, as timing.json and the "
        "README of 3D-1's harness have them); the row of the rehearsal in 10.1.",
    ),
]

RUN = [
    finding(
        "Run 1: the gate's search for numbers of the test range will meet counts of voxels",
        "yes",
        "11.2, point 12; 2.5; 9.1; the test in 11.1. Ruling 11. (My new finding 3 is about "
        "the pattern itself.)",
    ),
    finding(
        "Run 2: which digest of the weights, of the file or of the tensors",
        "yes",
        "0.2; 2.3; 6.3; 6.4; the test in 11.1 (one set of weights under two names).",
    ),
    finding(
        "Run 3: the option keeps weights after every 1,000th step; the rehearsal needs 100 "
        "and 200",
        "yes",
        "2.3; 6.3; the table of 6.4: N is 1,000 in the two runs and 100 in the rehearsal.",
    ),
    finding(
        "Run 4: checks.run always computes C4; 4.4 forbids C4 on a development eye",
        "yes",
        "4.3; 4.4; 11.1 (point 6 and two tests); 7.4. Ruling 4; both forms of the test by "
        "ruling 20.",
    ),
    finding(
        "Run 5: what the queue of 3D-1 did for every job; the step has no queue",
        "yes",
        "11.1, point 2 (the runner); 2.3 (the guard does not start without the file for its "
        "list); 2.4 (the path); 6.2, point 1, and 6.4 (a look computes the loss by the "
        "training's own function, with its threads; held in the rehearsal).",
    ),
    finding(
        "Run 6: what places_step0.py must keep, drop and add is partly left to guess",
        "yes",
        "2.3: the four names that stay without content, the two variables of the environment "
        "go out, the table of the five roles.",
    ),
    finding(
        "Run 7: 'before the first look of section 6': the rehearsal makes looks inside the gate",
        "left with a reason that holds",
        "The head and 11.3, step 4: ruling 10 puts the bar at the first growth, so which look "
        "counts is no question any more; the lines are written down before the first eye "
        "(9.3).",
    ),
    finding(
        "Run 8: the description of every eye names a package version that is not the grower's",
        "yes",
        "2.1 (the fourth point); 3.4; 3.5 (with the fixed sentence of the result); 7.4; 11.2, "
        "point 2. Rulings 12 and 21.",
    ),
    finding(
        "Run 9: the list of opened files does not hold the parquet tables, nor anything of a "
        "killed process",
        "yes",
        "Section 13, point 12; 6.1; 2.3 ('every file which Python itself opens'); 11.2, "
        "point 12.",
    ),
    finding(
        "Run 10: how a command knows that another process trains a network; the rehearsal is "
        "not covered",
        "yes",
        "10.3 (by what a training is told; every start lists the processes and refuses; all "
        "five trainings covered); the coordinator's line twice: ruling 19.",
    ),
    finding(
        "Run 11: two ways in which the gate could pass while something is wrong",
        "yes",
        "7.1 and 7.4 (an asked scan without a record stops the step); 11.2, point 8 (the gate "
        "counts the records); 2.4 and 11.2, point 10 (the file of every loaded module; no "
        "folder of 3D-1 on a path). (My new finding 5 is about what runs after the gate.)",
    ),
    finding(
        "Run 12: scores that are no number, and the recall of a band",
        "yes",
        "6.2 ('Twice'); 6.4 (what is said of the rehearsal's looks, without a value); 6.5.",
    ),
    finding(
        "Run 13: git status may write into the package's repository",
        "yes",
        "2.1; 11.2, point 2: git --no-optional-locks status --porcelain.",
    ),
    finding(
        "Run 14: the drawn numbers of the scans can be known before the text is fixed",
        "left with a reason that holds",
        "4.3: they were worked out, and the text says so and how, as ruling 5 orders; the "
        "asked scans were named before and were not changed after. The finding's own mend "
        "('nobody works them out') could no longer be true.",
    ),
    finding(
        "Run 15: eight small things that a builder or operator has to guess",
        "yes",
        "(a) 9.3: gate/design_in_writing.md, written by the gate (ruling 2). (b) 3.2: the keys "
        "runs, use and maker, which register.json has. (c) 7.1 and 7.2: a fixed sentence each. "
        "(d) 3.2: family number 0 for the control. (e) 10.1: 22 first scans. (f) 10.2. (g) "
        "section 1: 'of a number that the step measured'. (h) 6.4, the row of run B.",
    ),
]

NUMBERS = [
    {
        "what": "every digest that the text states, taken again",
        "found": "All as the text has them: the draft (23573aa4...), the mended text "
        "(ab8e839b..., at final/mended_text_of_step_0.md and still at step0/text_of_step_0.md), "
        "the two files of rulings (c690e073..., 611eaa8d...), the six files of the maker and "
        "the truth, the five byte copies and the four originals of the changed copies of the "
        "harness, the three fixed texts of 3D-1, the judged design (cb39de0f...), the page that "
        "went to the owner and its copy in the memo's folder (c7af7669..., the same bytes), the "
        "two files of reference parameters (5ff9a084..., 7728dabd...), the register's search "
        "script (c5d5633e...), drawn_numbers.txt (2c7aa401...); the one digest over the 43 "
        "files of the frozen instrument (2e89998c...) and over the 52 files of the grower "
        "(bdb2da4a...), each by the command of 2.1; the maker's digest da11a0ae...3a2c, formed "
        "again from its two parts as volumes.maker_digest forms it. The grower: HEAD "
        "8afc4d219422b5534d9229383d21939077735e21, tree 4c88768b..., committed "
        "2026-12-06T03:57:53+00:00, a clean tree, no compiled file.",
        "same": True,
    },
    {
        "what": "the seeds against the register",
        "found": "register.json has 186 entries. No run of any entry holds one of the 22 eyes, "
        "of the 8 numbers set aside or of the 124 scan seeds. No entry touches the thousand "
        "that is kept for the test eyes or the scan seeds of its fields; no entry holds 385035 "
        "or 385090; the step takes neither. 90 and 91 stand in no entry of the kind training "
        "(those hold 0 to 4, 10 to 17 and 100 to 102); as small numbers they lie inside runs "
        "of eye and scan entries of earlier work, as every small number does. The six- and "
        "eight-digit numbers of the text are the step's own, the bounds of the closed ranges, "
        "the tube range, and 200100, the scan seed of eye 2001 that the register holds as "
        "seen.",
        "same": True,
    },
    {
        "what": "what the scans draw (4.3, 7.1)",
        "found": "As drawn_numbers.txt has it (read; nothing was drawn again): eye 385001, "
        "random, scan 5 with G 39.4, W 35.8, m 1.80, fade 1,463.4, r 0.519; r = 0 in 385001 "
        "scans 1 and 2 (random) and 385002 scan 3 (held); 0.841 and 0.836; the four training "
        "scans with G above 37 um; five training scans with r above 0.85, the largest 0.898; "
        "385004 scans 0 and 3 with 0.882 and 0.874. Of the four training scans three have a "
        "fade under 100 um (32, 26 and 91 um); the text calls two of them short and names all "
        "four with their numbers.",
        "same": True,
    },
    {
        "what": "scans, volumes, checks and counts added up",
        "found": "96 + 12 + 16 = 124 scan seeds; 96 + 12 + 12 + 16 = 136 volumes in 22 fields; "
        "142 scans checked with the six of the control, 24 of them asked; 22 truth files; 22 "
        "+ 12 = 34 counts; 44 + 24 = 68 growths.",
        "same": True,
    },
    {
        "what": "trainings, kept weights and looks added up",
        "found": "Two runs (24,000 steps) and three runs of the rehearsal (run C is started "
        "twice). 17 + 9 + 8 = 34 sets of weights. 16 looks of the long run, the end of the "
        "short run and 2 looks of the rehearsal: 19, of which 17 are scored for the moves. "
        "Later trainings: 16 x 12,000 = 192,000 and 16 x 24,000 = 384,000 steps.",
        "same": True,
    },
    {
        "what": "the hours, from the queue log's times",
        "found": "queue.log has five trainings of 8,000 steps of the 3D network: 2,478, 2,482, "
        "2,353, 2,286 and 2,161 s, so 0.60 to 0.69 h and, doubled, 1.20 to 1.38 h. Thresholds "
        "of a 3D arm on six scans took 25 to 30 s; a job on 12 to 16 test volumes 30 to 47 s. "
        "The rows of 10.1 add up to 3.26 to 4.47, which the text gives as 3.3 to 4.5. Seven "
        "rows are the arithmetic of their unit times, and one is a plain estimate (the second "
        "scorer, the moves and the gate). Two lie above their unit times: the rehearsal comes to "
        "0.11 to 0.22 h (the text has 0.11 to 0.26) and the looks to 0.43 to 0.58 h (the text "
        "has 0.45 to 0.61). The plain count is 3.23 to 4.39. The difference is two to five "
        "minutes; the one who applied the rulings put it to the coordinator, whose word of "
        "11:34 keeps the table. Without priority: 24,000 steps at 1.67 and 1.94 s are 11.1 to "
        "12.9 h; the looks 1.2 to 1.7 h; the whole step 13.5 to 16.7 h, as 10.2 has it.",
        "same": "with a note",
    },
    {
        "what": "the disk",
        "found": "The rows of 10.4 come out again (149.6 to 190.4; 28.6 to 33.0; 169.4 to "
        "198.0; 12.2 to 15.3; 11.9 to 29.8; 10 to 14) and add up to 382 to 480 MB. The twelve "
        "networks: 92.4 to 108.0 MB. sealed/ at the end: 6.4 to 15.4 MB. The originals that "
        "are copied weigh 2.33 MB. The step's folder holds about 2 MB today. Free at "
        "11:29:47 UTC on 6 December: 11,488 MiB by df -BM, which is 12.05 GB of 10^9 bytes "
        "and 11.22 GiB. The text's '11.5 GB' is df's number of MiB over 1,000; the floor of "
        "3D-1 is held in GB of 10^9 bytes (places.py, free_gb). See new finding 7.",
        "same": "with a note",
    },
    {
        "what": "the arithmetic of 7.1, 7.2 and 8.1",
        "found": "0.0114 x sqrt(2) = 0.0161 and twice that 0.0322. Chances as under ruling 7. "
        "The reach at 5,382: 0.023 to 0.036 and 0.028 to 0.043; a quarter of the base: 2,225 "
        "to 3,206; doubled 0.036 to 0.056. C1 of scan 385001-5: exp(-(12.5 / 39.4)^2) = 0.9042 "
        "and, with the shares of the readings of addendum 2, 0.917 to 0.947.",
        "same": True,
    },
    {
        "what": "the schedule, the passes, the grid",
        "found": "Warm-up 400 and 800 steps; the share of the top rate 0.9996 at 1,000, 0.546 "
        "at 8,000 and 0.010 at 16,000 steps of the long run, 0.010 at the end of the short "
        "run (rate_factor of train.py); 14.77, 7.39 and 23.64 passes; 304 x 304 x 16 = "
        "1,478,656 voxels; 88,869 parameters.",
        "same": True,
    },
    {
        "what": "quotes and numbers taken from other texts",
        "found": "As their sources have them: A10 (COORDINATOR.md of 3D-1); 'No score on a "
        "threshold or test field enters this decision' (3D-1's protocol); 'Of C4 the maker's "
        "scripts write the Dice and the lift and not the L of a threshold' and the control's "
        "four failures (addendum 2, 8.5); 0.9190 to 0.9374, 0.9482, 0.8975, 0.877, 0.033, 30 "
        "steps (addendum 2); the bounds of the checks and the family numbers 2, 3 and 0 "
        "(families.json); 0.0114, 0.028, 0.063, 0.0187, 0.0051, 0.58 to 4.4 (the pilot note); "
        "the two quotes and 1.6 % of the note on the trainings; 7.6, 17.2, 20.2, 0.17 and 0.10 "
        "and the four growing lines (docs/model.md of the commit); the times of the package "
        "note; section 3 of the judged design; the page that went to the owner. Two small "
        "things are in new finding 7.",
        "same": "with a note",
    },
    {
        "what": "the three fixed sentences of ruling 7, the sentence of ruling 2, the sentence "
        "of ruling 18, the mark of ruling 13",
        "found": "Each stands in the text once, word for word.",
        "same": True,
    },
    {
        "what": "the text itself",
        "found": "final/text_of_step_0.md: 24,580 words, 1,826 lines, 133,877 bytes, SHA-256 "
        "ab5621ca...fa38, the digest that final/apply.json and the coordinator's word of "
        "11:34 name. It was the same when this file was written.",
        "same": True,
    },
]

RULES = [
    {
        "rule": "Only arm R is trained: two runs of 8,000 and 16,000 steps with training seed "
        "90, and three rehearsals of 200 steps with seed 91 (ruling 6)",
        "holds": True,
        "note": "3.2, 6.1, 6.4. No second arm is trained (section 1, 9.4).",
    },
    {
        "rule": "No rule without learning is scored on an eye of the package",
        "holds": True,
        "note": "None of the seven rules is run by the step's own scripts. Check C4 holds a "
        "plain threshold against the truth inside itself on threshold and training eyes; "
        "ruling 4 lets it stay, its L is dropped, and section 1 and 4.4 say so. See new "
        "finding 2 for one wrong sentence there.",
    },
    {
        "rule": "Nothing printed or written is a difference between two arms or between an "
        "arm and a rule",
        "holds": True,
        "note": "9.4. The lift of C4 is a difference between a threshold with and without "
        "the one-line rule; ruling 4 keeps it.",
    },
    {
        "rule": "No level of R's U or L on a development eye stands outside the sealed folder "
        "(ruling 1); spreads between eyes and between scans are shown at the two ends "
        "(ruling 17)",
        "holds": True,
        "note": "See ruling 1 and new finding 1.",
    },
    {
        "rule": "No test eye exists and no number of the closed thousand is touched",
        "holds": True,
        "note": "Section 1; 3.2; 9.4; the guard of 11.1, point 3; the gate's point 12. The "
        "text names the closed range by its four bounds and no number inside it. The gate's "
        "search ends before the trainings (new finding 5).",
    },
    {
        "rule": "Eyes from commit 8afc4d2, from a worktree that is read only and never moved; "
        "3 mm at the fovea",
        "holds": True,
        "note": "2.1; 3.3. The worktree stands at that commit with a clean tree today.",
    },
    {
        "rule": "Volumes by the unchanged maker of 3D-1 on its frozen copy of the instrument; "
        "truth by the scratch truth of 3D-1; preset angiovue_3mm under its notice",
        "holds": True,
        "note": "2.2; 4.2; rule 4 in 0.3; 9.4; section 13, point 9.",
    },
    {
        "rule": "Seeds from the register: training eyes 558001 up, threshold and development "
        "eyes 385001 up without 385035 and 385090, scan seeds 100 e + q",
        "holds": True,
        "note": "3.1; 3.2. Lowest numbers first; see numbers.",
    },
    {
        "rule": "The default lines (0.05 and 0.02) are quoted and nothing is read against them",
        "holds": True,
        "note": "Rule 6 in 0.3; section 1; 9.3; 9.4. 7.2 and 8.1 use the 0.03 between the "
        "lines in the reasons for a number and say that the numbers stay if the owner sets "
        "other lines; the result's sentence of 7.2 sets X and Y beside no line.",
    },
    {
        "rule": "The trainings run at nice 5 with two threads ahead of other work, all else "
        "at nice 15",
        "holds": True,
        "note": "6.1; 10.3; 11.1, point 2. Rehearsal run B trains at nice 15, by ruling 20.",
    },
    {
        "rule": "Nothing under three_d/exp1 is changed",
        "holds": True,
        "note": "2.2 to 2.4; 2.6; 9.4; the guard refuses every open for writing there.",
    },
    {
        "rule": "What ends or stops the step is fixed with numbers",
        "holds": True,
        "note": "7.1 (the bounds of the maker's table), 7.2 (2,225; 500; more than two of "
        "22), 7.4, 8.1 (0.03), each with where it comes from or called a judgement.",
    },
    {
        "rule": "Every time in a file comes from the clock",
        "holds": True,
        "note": "Rule 10; 9.1; 9.3; 9.4. The one time that is not read from the clock is "
        "quoted as the coordinator's (the sentence of ruling 18), and the text says so.",
    },
    {
        "rule": "No sentence says how the work was organised",
        "holds": True,
        "note": "I found no word on tools or on who the hands were. The text names the "
        "coordinator, the owner, 'a reader of the draft' (which ruling 5 orders), 'someone who "
        "did not write it', and the texts that came before it (the draft, two readings, the "
        "mend, the rulings); I took that as saying where a sentence comes from. One word is "
        "in new finding 7 (d).",
    },
]

NEW = [
    {
        "sentence": "9.2: 'It says where the sealed scores lie and that nobody has opened "
        "them.' Section 13, point 14: 'That nobody opens the sealed scores. The guard refuses "
        "them to every process of the step but three, and their digests are held; a person "
        "can still open a file.' 0.2 and 6.5: a move 'holds no level'.",
        "what_is_wrong": "Three things about what the seal can show. (1) The result cannot "
        "say that nobody has opened the sealed scores. A digest shows that a file was not "
        "changed, not that it was not read, and the lists of opened files hold only what the "
        "step's own processes opened. Section 13, point 14, says itself that the step cannot "
        "show it; 9.2 has the result say it all the same. (2) The levels can be made again "
        "without opening sealed/. The kept weights and the last weights of both runs, the 16 "
        "development volumes, their truth and the scorer lie in the step's folder and are not "
        "sealed; one look by hand gives every level in a few minutes. The text gives the weights no "
        "mark like that of ruling 13 and does not tell this limit. (3) The moves bound a "
        "level. No score lies under 0, so each move is at least minus the level of the end of "
        "the short run: that level is at least the largest fall among the sixteen moves, for "
        "U, for L and for every row and band. Where an early look scores little, the bound "
        "lies near the level. 'It holds no level' is true; that a level is bounded is not "
        "told. Ruling 1 orders the move of every look, so this is a limit to tell, and "
        "nothing that the text does against the ruling.",
        "how_grave": "It would mislead a reader of the result a little: 'sealed' reads as "
        "'nobody can know a level before the protocol is fixed'. No rule, number or seed is "
        "touched. Section 13 goes into the result word for word, so the place to mend is "
        "there.",
        "words_to_put_instead": "9.2: 'It says where the sealed scores lie, that their files "
        "have the digests that the looks recorded, and that by the lists of opened files no "
        "process of the step but the two scorers and the program of the moves opened them. It "
        "cannot say that no person did (section 13, point 14).' Section 13, point 14: 'That "
        "nobody knows a level before the later protocol is fixed. The guard refuses the "
        "sealed scores to every process of the step but three, and their digests are held; a "
        "digest shows that a file was not changed, not that it was not read, and a person can "
        "still open a file. The kept weights, the development volumes and their truth are not "
        "sealed: whoever scores them again has the levels, and the step cannot prevent that. "
        "And the moves bound a level from below: no score lies under 0, so the U of the end "
        "of the short run is at least the largest fall among the sixteen moves, and so for L "
        "and for every row.' For the coordinator to decide: whether a written mark like that "
        "of ruling 13 is to lie with the kept weights ('No look is made of these weights "
        "outside the step until the protocol of the second experiment is fixed').",
    },
    {
        "sentence": "4.4: 'The code returns the number under two names: "
        "`l_of_the_best_threshold`, and `l_of_the_best_threshold_with_the_rule` inside "
        "`forms`.' Section 1: 'its inner number is dropped'. 9.4: 'a score of a rule on any "
        "eye; of check C4, the L of a threshold (4.4);'",
        "what_is_wrong": "They are two numbers, not one number under two names. In checks.py "
        "(lines 366 to 396) l_of_the_best_threshold is the L of the best plain threshold, and "
        "l_of_the_best_threshold_with_the_rule is the L of the best threshold with the "
        "one-line rule added, once for each of the two forms of that rule; the lift is the "
        "second less the first. Both readers of the draft passed the sentence. Nothing is let "
        "out by it: 4.4 drops both names and a test holds both, and both have to go, because "
        "the lift that is kept and either L would give the other. And the first line of 9.4 "
        "says more than 4.4 does: the Dice of the one-line rule on the tail label is a score "
        "of a hand-written rule on an eye, and 4.4 keeps it, as ruling 4 allows.",
        "how_grave": "A wrong sentence about the code in a text that is fixed by its digest; "
        "it changes nothing that the step keeps or drops.",
        "words_to_put_instead": "4.4: 'The code returns two such numbers: "
        "`l_of_the_best_threshold`, the L of the best plain threshold, and inside `forms`, "
        "once for each form of the one-line rule, `l_of_the_best_threshold_with_the_rule`, "
        "the L of the best threshold with that rule added.' Section 1: 'its inner L of a "
        "threshold, with and without the one-line rule, is dropped'. 9.4: 'a score of one of "
        "the seven rules of 3D-1 on any eye; of check C4, anything but pass or fail, the Dice "
        "of its one-line rule on the tail label and the lift (4.4);'",
    },
    {
        "sentence": "11.2, point 12: 'That pattern takes a number that stands by itself or is "
        "glued to `eye`, `seed`, `e` or `_`, and not one that follows a point, a digit or "
        "another letter.' 11.1, the tests: 'a file name, a command line, a column `field` and "
        "a key `seed` with such a number each stop the step'.",
        "what_is_wrong": "The step names its cache and its checks field<e>_q<q>.npz, "
        "field<e>.npz and <family>_field<e>_q<q>.json (4.2, 9.1). In these names the number "
        "follows the letter d, and the register's pattern does not take it. I tried the "
        "pattern of search_range.sh on made-up names and lines, with a number n of the "
        "closed thousand (the file of these names is removed again, so that no such number "
        "stands in this folder): it finds eye<n>_3mm_fovea.json, a command line with --field "
        "<n> and a line with the key field and the value <n>, and it does not find "
        "field<n>_q0.npz, field<n>.npz or held_field<n>_q2.json. So the search "
        "of the file names, the fourth of the four things of point 12, is blind for the very "
        "names that the cache gives a field. The guard does name `field` (11.1, point 3), and "
        "the column field of index.csv is read as the third thing, so such a file would still "
        "be met. And the test of 11.1 passes or fails by which name is planted.",
        "how_grave": "Small. A gap in one of four proofs; a builder has to guess which file "
        "name the test plants.",
        "words_to_put_instead": "After that sentence: 'The step names its cache and its "
        "checks `field<e>_q<q>`, and the register's pattern does not take a number that "
        "follows `field`. So for the names of files and folders the gate also takes a number "
        "of the range that follows `field`.' In the test of 11.1: 'a file name of each form "
        "(`eye<n>_3mm_fovea` and `field<n>_q0`)'.",
    },
    {
        "sentence": "9.1: '`draft/`, `attack_run/`, `attack_validity/`, "
        "`RULINGS_OF_THE_COORDINATOR_0959.md`, `RULINGS_OF_THE_COORDINATOR_1045.md`, `mend/`, "
        "`mend.json`, `text_of_step_0.sha256.candidate`, `final/` | written before the step "
        "was built: ... No process of the step opens them but the gate, which lists them with "
        "their digests (11.2, point 12)'",
        "what_is_wrong": "The row is a closed list, and the step's folder now holds things "
        "that it does not name: COORDINATOR_ON_THE_APPLY_STAGE_1134.md (the coordinator's "
        "word on the nine points of the apply stage, which says of itself that it is no "
        "ruling that the text has to hold) and the folder of this check "
        "(final_check_rulings/). The other check of the same text is to write a folder of "
        "its own beside them; it was not there at 11:51 UTC. This check speaks of the closed "
        "range and holds no number of it, so the gate's search meets nothing here. But the "
        "fixed text would describe a folder that holds more than it says, and 9.1 says of "
        "its row that the gate lists these files with their digests.",
        "how_grave": "Small, and it can be settled without a word of the text: keep them "
        "outside the step's folder from the moment the digest file is written. If they "
        "stay, the row needs their names, and that changes the digest.",
        "words_to_put_instead": "Either move them out of the step's folder before the "
        "text is fixed, or add to the row: '`COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, "
        "`final_check_rulings/`, `final_check_builder/`' and to its second cell: 'the "
        "coordinator's word on the nine points that the applying of the rulings left, and two "
        "checks of this text'.",
    },
    {
        "sentence": "11.2: 'The gate is called twice.' Point 12: 'No seed of the test range "
        "was touched. Shown by four things.' Point 10: 'nothing under `S/three_d/exp1` was "
        "written.'",
        "what_is_wrong": "Both calls of the gate come before the two runs. The lists of "
        "opened files and the command lines of the two runs, the looks, the second scorer, "
        "the program of the moves and the result are searched by nothing, and nothing holds "
        "point 10 for them afterwards. The guard still refuses the range and every write "
        "under 3D-1 when such a process runs, and every process holds its own modules (2.4), "
        "so nothing is let in. What is missing is the proof for the second half of the step. "
        "The result does not claim it; section 13, point 11, speaks only of commands outside "
        "the step's scripts.",
        "how_grave": "Small. A proof that covers the first half of the step and reads as if "
        "it covered all of it.",
        "words_to_put_instead": "In 11.2, after the first paragraph: 'After the moves, "
        "`result_step0.py` holds points 10 and 12 once more for every process that ran after "
        "the second call, and the result says what it found.' Or, with no new work, in "
        "section 13, point 11: 'The gate's search ends before the two runs; for what runs "
        "after it the guard alone stands.'",
    },
    {
        "sentence": "3.3: 'Such a network is the like of the prototype fields.' The fixed "
        "sentence of 5.2: 'With the parameters with which the package rebuilds the "
        "prototype's networks, which are the like of the prototype fields, it is C to D times "
        "that with the default rule'.",
        "what_is_wrong": "It says a little more than is known. 3.3 says itself that the "
        "prototype networks of 3D-1 were 'most likely' made with every row drawn and that "
        "this 'could not be checked'. And by the package's own document the package builds "
        "other beds on the eye of a seed than the prototype did, unless it is fed the "
        "prototype's own numbers. So such a network is like the prototype fields in its "
        "parameters, as far as is known, and the fixed sentence of the result does not carry "
        "that. The words are those of ruling 16, and the coordinator's word of 11:34 lets the "
        "sentence stand as written; I say it once and leave it there.",
        "how_grave": "Small. The owner reads the ratio C to D beside '8,900 to 12,823' as "
        "like against like.",
        "words_to_put_instead": "In the fixed sentence: '..., which are the like of the "
        "prototype fields as far as is known (which rule drew the fields of 3D-1 could not be "
        "checked), it is C to D times ...'.",
    },
    {
        "sentence": "(a) 10.4: '11.5 GB were free at 11:21:42 UTC on 6 December 2026 (`df`, "
        "read with the clock in one command).' (b) 7.2: '\"further if eyes differ, and "
        "further again by the shift for the move\"'. (c) 7.1: 'its C1 read 0.848 at G 26.7 um "
        "and r 0.79 (the package note, 3.4)'. (d) 7.1 and the table of 0.4: 'in every later "
        "brief of the second experiment'.",
        "what_is_wrong": "Four small things. (a) The number is df's count of MiB over 1,000. "
        "The floor of 8 GB is held by 3D-1's guard in GB of 10^9 bytes; in that unit about "
        "12.0 GB were free (12.05 at 11:29:47). (b) The judged design has 'further if eyes "
        "differ (V, Q-4), and further again by the shift for the move'; the quote leaves the "
        "brackets out without a mark. (c) The package note, 3.4, has that the scan passed C1 "
        "to C4 and that C1 read 0.848; G 26.7 um and r 0.79 are not in it. They follow from "
        "field 2001, scan 0 and the family, as the numbers of 4.3 do. (d) 'Brief' is a word "
        "of how work is handed out; it is the ruling's own word.",
        "how_grave": "Each is small; none bears on a rule.",
        "words_to_put_instead": "(a) '12.0 GB (of 10^9 bytes, the unit of the floor) were "
        "free at ...', with the number as the command reads it. (b) 'further if eyes differ "
        "[...], and further again by the shift for the move'. (c) '... its C1 read 0.848 (the "
        "package note, 3.4); the scan drew G 26.7 um and r 0.79, which follow from its field, "
        "its number and its family'. (d) 'the coordinator names them as closed to whoever "
        "writes or reads for the second experiment later'.",
    },
]

NOT_CHECKED = [
    "Whether the step can be built and run to the letter. Another reader has that question; "
    "I did not open that reader's folder.",
    "The three files that ruling 3 closes. I did not open them, so I cannot say whether any "
    "file of the step repeats their number, nor whether they hold more than one number of "
    "C4.",
    "Anything that needs a run. Nothing of the step was built, no eye was grown, no number "
    "of a scan was drawn (I read the saved output drawn_numbers.txt), no volume was made, "
    "nothing was trained or scored.",
    "The closed folders. None was opened, listed or searched. I did not look whether the "
    "Python with PyTorch still stands in its folder.",
    "Addendum 1 of 3D-1 (A.13, B.6, E.2), which I read only through the maker's table and "
    "addendum 2; sections 3.1 to 3.6 and 12.4 of 3D-1's protocol beyond the quotes; that the "
    "frozen instrument is the branch at f02855b.",
    "The pilot note and the note on the trainings beyond the numbers and quotes that the "
    "text takes; memo/cost.json (not opened); the 1.6 s of a check in 10.1, which the text "
    "gives without a source and calls an estimate.",
    "Of the register: I held the step's numbers against the runs of its 186 entries and "
    "against the rest of register.json; I did not follow an entry to its sources.",
    "Whether the test of 11.1 on the names of scores can live with a file of moves that has "
    "to say which score a move is of; that is a question of building.",
    "The files beside the text in final/ (apply.py, the four files of edits, applied.json, "
    "said.py): I read apply.json whole and the difference between the mended text and the "
    "final text; I did not run apply.py.",
    "Whether the closed places that the guard is to refuse (11.1, point 3) are all of the "
    "closed places of the project; the text names the paths under S/octa, the real data, the "
    "sealed folders of 3D-1 and the three files of 7.1, and gives every role a list of what "
    "it may open.",
]

DID = [
    "Read whole: the final text; both files of rulings; the two readings of the draft "
    "(attack.json of each); mend.json; final/apply.json; the coordinator's word of 11:34 "
    "(COORDINATOR_ON_THE_APPLY_STAGE_1134.md), which appeared in the step's folder while I "
    "read and which I took as the coordinator's by its place and its name.",
    "Read in parts, each by its path: of 3D-1 volumes/checks.py, volumes/volumes.py "
    "(maker_digest), volumes/families.json, harness/train.py, harness/evaluate.py, "
    "harness/scores.py (score_volume), harness/scores_second.py (its main), "
    "harness/places.py (a few lines), harness/timing.json, harness/README.md (section 6), "
    "COORDINATOR.md (A10), the protocol and addendum 2 (the quoted places), and "
    "harness/runs/queue.log (nothing else under runs); the judged design (section 3); the "
    "page that went to the owner; the package note (1.2, 1.5, 3.3, 3.4); the pilot note and "
    "the note on the trainings (lines found by a search for the numbers and quotes of the "
    "text; some of these lines of the pilot note hold more than spreads, and I use nothing "
    "of them); the register (seeds_register.md from 'Free for a new experiment' on, "
    "register.json through a script, search_range.sh, search_results.txt); of the grower "
    "docs/model.md (the quoted places), bed_params.py and layers.py as text, and the heads "
    "of four functions.",
    "Also: the difference between the mended text and the final text; a search in "
    "final/apply.py for how the free disk is read; the names in the step's folder, in the "
    "register's folder and at the top of the scratch space (names only, no closed folder "
    "entered).",
    "Ran, all read only: sha256sum; the digest command of 2.1 in the two source folders; "
    "git --no-optional-locks rev-parse, log and status in the grower; grep, sed, wc and "
    "diff on the files above; the register's pattern on a file of made-up names in my own "
    "folder, which I removed again; a look-up of the installed version in "
    "/opt/vev/bin/python; df, du (with the "
    "other check's folder left out by name), nproc, free; arithmetic.",
    "Two slips, said plainly. One line of arithmetic on the free disk ran in the system's "
    "python3 and not in /opt/vev/bin/python -I -B. And a first print of apply.json was "
    "written into the top of the scratch space; I moved it into my own folder with the "
    "next command. Nothing else was written outside final_check_rulings.",
]

OUT = {
    "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "question": "Does the text say what was decided, and is every finding answered?",
    "text": str(TEXT),
    "sha256_of_the_text_i_read": READ,
    "verdict": "to be mended from the list",
    "verdict_in_words": "All twenty-one rulings are carried, and I found no sentence that "
    "contradicts one. Every finding of the two readings of the draft is closed, or left "
    "with a reason that holds. The digests, the seeds, the sums, the hours and the disk come "
    "out again. The list is mine and short: seven entries, all small. Two sentences do not "
    "hold as they stand (the result saying that nobody has opened the sealed scores; check "
    "C4's 'one number under two names'). A limit of the seal is not told: the levels can be "
    "made again from files that are not sealed, and the moves bound a level from below. The "
    "rest are two gaps of the gate, the list of files in 9.1, one phrase of a fixed sentence, "
    "and small things. None touches a rule, a "
    "number of a rule, a seed, a ruling or sections 7 and 8. So the coordinator has two "
    "honest ways: mend from the list and fix the new digest, or fix this digest and carry "
    "the list in an addendum before the first eye is grown, which the text's own rule "
    "allows.",
    "rulings": RULINGS,
    "findings_of_the_attacks": VALIDITY + RUN,
    "numbers": NUMBERS,
    "the_rules_of_the_brief_as_they_stand_after_the_rulings": RULES,
    "new_findings": NEW,
    "not_checked": NOT_CHECKED,
    "what_i_read_and_ran": DID,
}

assert len(RULINGS) == 21 and len(VALIDITY) == 14 and len(RUN) == 15
target = HERE / "check.json"
target.write_text(json.dumps(OUT, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(target, OUT["written_utc"], len(json.dumps(OUT)))
