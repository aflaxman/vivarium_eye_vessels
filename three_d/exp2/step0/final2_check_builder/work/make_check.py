"""Write check.json of the builder's reading of the text of step 0 (final2).

The time is read from the clock here, in the command that writes the file. Every old
sentence of a finding is held against the text before anything is written.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "check.json"
TEXT = HERE.parents[1] / "final2" / "text_of_step_0.md"

LINES = "The words are given as running text; the lines are those of final2/text_of_step_0.md."

FINDINGS = [
    {
        "sentence": "`start_run.sh` starts a training only where `gate/gate.json` holds the call that covers it with every point held: the second call covers the three trainings of the rehearsal, the third the two runs.",
        "where": "11.2, first paragraph (lines 1707 to 1709), read with the head, 'An addendum' (lines 32 to 39), 7.4 (lines 1225 to 1247), 3.4 (lines 563 to 566) and 5.1 (lines 767 to 769). Changes 2, 79 and 87. " + LINES,
        "what_is_wrong": "Findings 1 to 6 are one gap in six places. After a stop of 7.4 the coordinator may write 'the step goes on: <how>'. Nothing says what the gate then does with the point that the stop concerns. Built to the letter, that point fails again at the next call, and `start_run.sh` starts no training, whatever the word says. For a stop of 7.1 the text has a way (point 8: `stops.json` 'names the word that let it go on'). For 7.4 it has none. The text itself names stops of 7.4 whose cause stays and after which 'goes on' is the likely word: two growths that differ in the recorded version alone (3.4; points 2 and 6 then never hold), a second making that cannot read a package network at all (5.1; point 8, 'both second makings of section 5 agree', then never holds), a control that passes (point 8). If the coordinator means the other way (where the cause of a stop stays, the only word is 'the step does not go on'), 3.4 and 5.1 should say so, and this finding is settled by that sentence in the place of mine.",
        "how_i_know": "A reading of every sentence on the word (grep for 'word of the coordinator', 'decided in writing', 'decides in writing', `LOG.md`: lines 33 to 39, 554, 566, 632, 709, 929, 1090, 1097, 1225, 1370, 1400, 2008). None speaks of a point of the gate after a word. Points 2, 6, 8 and 10 to 13 of 11.2 have no clause like the one of point 8 for 7.1.",
        "how_grave": "would stop the step",
        "words_to_put_instead": "`start_run.sh` starts a training only where `gate/gate.json` holds the call that covers it with every point held: the second call covers the three trainings of the rehearsal, the third the two runs. A point that fails by a stop of 7.4 which a word of the coordinator has let pass (7.4) is written with its numbers, the stop and the word, and counts as held.",
    },
    {
        "sentence": "- the disk below its floor or the step's folder above its bound (section 10).",
        "where": "7.4, the last line of its list (line 1247); a new paragraph follows it. Read with 9.2 (lines 1403 to 1406) and the head (lines 35 to 39). Changes 2, 45 and 59. " + LINES,
        "what_is_wrong": "The word of the coordinator has a place and fixed words since this mend. The stop itself has neither. (a) `result_step0.py` cannot write 'The step stopped by 7.4: <the line of 7.4, with its numbers>' from a file: the fifteen lines show in different files in different forms (a point of `gate/gate.json`, two digests in `eyes.json`, `legacy` in `cache/digests.json`, a tie in `moves/moves.json`), and several show in no file at all (an eye that the maker refuses, a checked scan with other bytes than its cached volume, the three calls that differ from `checks.run`, a module from another place, a job that the runner refuses for the disk): the script ends, and only what it printed says why. (b) A script that stopped has no way to go on after the word 'the step goes on': run again it finds the same stop and stops again (`checks_step0.py` at the same scan, `make_cache_step0.py` at the same eye, `moves_step0.py` at the same look). Two builders would build two ways, or none.",
        "how_i_know": "9.1 has `stops.json` for the rules of section 7 as `stops_step0.py` reads them from `checks.json` and `counts.json` (11.1, point 8), once, before the second call. Nothing else is named for a stop that another script finds at another time. In 3D-1 the same kind of stop was a refusal of the queue or an exit code of a job (`run_queue.py`, lines 880 to 945); the step copies no queue.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "- the disk below its floor or the step's folder above its bound (section 10).\n\nWhatever finds one of these, a script or a call of the gate, prints as its last line \"The step stopped by 7.4: <the line of 7.4, with its numbers>.\" and ends with an error; the runner writes that line with the time into `LOG.md`. One function of `places_step0.py` makes the line, so that a script and the gate write the same line for the same stop. A word of the coordinator answers the stops that stand in `LOG.md` before it and after the word before it. After a word that the step goes on, the script or the call is run again: where it finds a stop whose line stands in `LOG.md` with such a word after it, it goes on past that stop and writes the stop and the word into its record.",
    },
    {
        "sentence": "Every role may read `eyes.json`: `places_step0.py` looks there for the refusal of a seed (11.1, point 3).",
        "where": "2.3, below the table of the roles (lines 343 to 344), read with the row `make` (line 336), the row `moves` (line 339), 7.1 (lines 1095 to 1098), 6.2 (lines 927 to 929) and 11.2, point 8 (lines 1747 to 1748). Changes 2, 14, 17 and 18. " + LINES,
        "what_is_wrong": "The word of the coordinator stands in `LOG.md` 'in these words' so that a program can tell it from other lines. But of the six roles only `gate` may read `LOG.md`. `stops_step0.py` runs in the role `make`, which reads `eyes.json`, `checks/` and `counts/` beside its own: it has to write the word into `stops.json` (7.1: 'Then the word that was given, with its time and who gave it'; 11.2, point 8: `stops.json` 'names the word that let it go on') and cannot read it. `moves_step0.py` is to wait 'until the coordinator has decided in writing' (6.2) and its role cannot read the decision. After a stop of 7.1 that the coordinator lets pass, the second call of the gate then cannot hold point 8.",
        "how_i_know": "The table of 2.3 as changed (lines 335 to 340) and the sentence below it; the role table is read as a list of what may be opened, as this mend read it when it gave `make` the right to read `checks/` and `counts/` (change 14: '`stops_step0.py` reads what another process wrote').",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "Every role may read `eyes.json`: `places_step0.py` looks there for the refusal of a seed (11.1, point 3). Every role may read `LOG.md` too, for the stops and the words of the coordinator that stand there (7.1, 7.4).",
    },
    {
        "sentence": "8. `stops_step0.py`: reads `checks.json` and `counts.json`, writes `stops.json` with the fixed sentences (section 7).",
        "where": "11.1, point 8 (lines 1629 to 1630). Follows from change 2. " + LINES,
        "what_is_wrong": "The fixed sentence of 7.1 ends with the word that was given, and point 8 of the gate asks that `stops.json` names it. The word is written after the script has run. So the script runs a second time and reads `LOG.md`; point 8 of 11.1 names neither.",
        "how_i_know": "7.1 (lines 1095 to 1098), 11.2, point 8, and 11.3, step 7 ('If 7.1 stops the step, it goes to the coordinator here').",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "8. `stops_step0.py`: reads `checks.json` and `counts.json`, writes `stops.json` with the fixed sentences (section 7). After a word of the coordinator on a stop of 7.1 it is run once more, reads the word in `LOG.md`, and writes it into `stops.json` with its time.",
    },
    {
        "sentence": "Where a tie does not hold, the scorers disagree or a sealed file has another digest, it forms no move and the result names the stop of 7.4 (ruling 25).",
        "where": "11.1, point 11 (lines 1646 to 1648), read with 6.2 (lines 927 to 929), 6.4 (lines 982 to 985) and 11.2, point 11 (line 1758). Change 78. " + LINES,
        "what_is_wrong": "Two things. (a) By 6.2 the rule of section 8 'is not read until the coordinator has decided in writing'. After the word the program has to form its moves; the passage gives it no way, and its role cannot read the word (finding 3). (b) The program is called twice: once on the two looks of the rehearsal, before the third call of the gate, which reads what it says (11.2, point 11), and once on the looks of the two runs. The text says so nowhere. In the first call the two runs do not exist, so 'it holds for each of the two runs the three ties' cannot be done there; a builder has to guess that the first call holds no tie and forms no move, and into which file it writes.",
        "how_i_know": "The three places named; 11.3, step 8, names 'the rehearsal' and no call of the program of the moves.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "Where a tie does not hold, the scorers disagree or a sealed file has another digest, it forms no move and the result names the stop of 7.4 (ruling 25). After a word that the step goes on it is run again and forms the moves (7.4). The program is called twice: after the two looks of the rehearsal, where it holds no tie, forms no move and writes into `moves/moves.json` what 6.4 asks of those looks, and after the looks of the two runs.",
    },
    {
        "sentence": "If a stop of 7.4 stands when the result is written, the result holds what was made until then and says in these words: \"The step stopped by 7.4: <the line of 7.4, with its numbers>. Word of the coordinator: <the word, with its time>.\" Where no word has been given yet, it says \"none yet\" in the place of the word. It names every part of 11.3 that was not run (ruling 30).",
        "where": "9.2 (lines 1403 to 1406). Change 59. " + LINES,
        "what_is_wrong": "'Stands' can be read two ways. A stop after which the step went on by the coordinator's word: is it told in the result or not? 7.4 says 'None is mended in silence', so it should be told; to the letter of 9.2 it need not be. And the result has no file from which to take the stop (finding 2).",
        "how_i_know": "9.2 against 7.4 (lines 1225 to 1227) and against the fixed sentence of 7.1, which does tell a stop that was let pass ('The step went on').",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "For every stop of 7.4 that stands in `LOG.md` (7.4), the result says in these words: \"The step stopped by 7.4: <the line of 7.4, with its numbers>. Word of the coordinator: <the word, with its time>.\" Where no word has been given yet, it says \"none yet\" in the place of the word. Where the step did not go on, the result holds what was made until then and names every part of 11.3 that was not run (ruling 30).",
    },
    {
        "sentence": "The gate is called three times (ruling 25).",
        "where": "11.2, first sentence (line 1703), read with point 14 (lines 1792 to 1796), point 11 (lines 1763 to 1765) and 9.1 (line 1362). Changes 51, 87, 91 and 93. " + LINES,
        "what_is_wrong": "Nothing says what is done when a call does not hold for a cause that is no stop of 7.4 and passes by itself: another training runs on the machine (point 14; the machine is shared), less memory is free at the third call than the peak of run A (points 11 and 14), a test fails (point 9). One operator calls the gate again; another takes 'three times' by its letter and stops. Nor is it said what `gate/gate.json` keeps of a call that was made twice, and which making `start_run.sh` reads.",
        "how_i_know": "A reading of 11.2 and of every sentence with 'call' (grep: lines 1078, 1362, 1383, 1652 to 1655, 1694, 1703 to 1716, 1765, 1794 to 1796, 1804 to 1812, 1999 to 2001). 7.4 has no line for another training or for too little memory.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "The gate is called three times (ruling 25). A call that does not hold is made again once what kept it from holding has passed or been mended; `gate/gate.json` keeps every making of a call with its time, and `start_run.sh` reads the last making of the call that covers the training. Where point 14 did not hold, the coordinator's line is written anew before the call is made again.",
    },
    {
        "sentence": "After the moves, `result_step0.py` holds points 10 and 12 once more for every process that ran after the third call, and the result says what it found.",
        "where": "11.2, second paragraph (lines 1712 to 1713), read with point 11 (lines 1758 to 1761), 9.2 (lines 1382 to 1383), 11.1, point 14, and 14.1, point 6. Changes 57, 80, 87 and 91. " + LINES,
        "what_is_wrong": "The search for a printed score (point 11) is made once, at the third call, in what the two looks of the rehearsal printed. The seventeen looks of the two runs, the seventeen calls of the second scorer and the second call of the program of the moves run after that call, and nothing searches what they printed. They are the processes that hold the scores of a trained R. 'A level of R outside `sealed/`' (7.4) can then stand in `opened/<name>.out` and no program of the step finds it. The rehearsal does not stand for them: no tie holds that `looks_step0.py`, `second_step0.py` and `moves_step0.py` are the same files then (the first tie of 6.4 is of `train_step0.py` alone), and the program of the moves takes another way in its second call.",
        "how_i_know": "11.2 names what is held after the third call: points 10 and 12 by the result, and the ties, the sealed digests and the agreement of the scorers by the program of the moves. The search of point 11 is not among them; 14.1, point 6, places it at point 11 alone.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "After the moves, `result_step0.py` holds points 10 and 12 once more for every process that ran after the third call, and the result says what it found. It also makes the search of point 11 once more, in what the looks, both scorers included, and the program of the moves printed after the third call; a name of a score that stands there otherwise than the test of 11.1, point 15, allows is a stop of 7.4.",
    },
    {
        "sentence": "14. `result_step0.py`: reads the files of the step outside `sealed/` and nothing else;",
        "where": "11.1, point 14 (lines 1653 to 1655), against 11.2, point 10 (lines 1753 to 1755). Changes 80 and 90. " + LINES,
        "what_is_wrong": "The same point says that the script 'holds points 10 and 12 of the gate once more'. Point 10 now ends: 'every original of section 2 still has its digest'. The originals lie under `S/three_d/exp1` and in the grower: they are no files of the step. So the script cannot read 'nothing else' and hold point 10 whole. One builder takes the digests again; another leaves them out and holds only the records.",
        "how_i_know": "The two sentences side by side. The role `gate` (2.3, line 340) would allow the reading: 'the originals and the texts of this section, to take their digests'.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "14. `result_step0.py`: reads the files of the step outside `sealed/` and, to take their digests once more for point 10, the originals of section 2, and nothing else;",
    },
    {
        "sentence": "9. **The tests** of 11.1 pass.",
        "where": "11.2, point 9 (line 1750). Not changed itself; changes 75 and 81 give it what it needs. " + LINES,
        "what_is_wrong": "Every other point has a file to read since this mend. This one has none. The tests are two runs (pytest under the instrument's Python; `run_torch_tests_step0.py` under the Python with PyTorch). The gate runs under the instrument's Python and the runner starts every process, so the gate is not to start them itself as the gate of 3D-1 did; it has to read what they printed, and the text does not say where.",
        "how_i_know": "In 3D-1 the gate started the tests with PyTorch itself (`harness/gate.py`, `step_torch_tests`, lines 236 to 254) and read their last line. In the step what a process prints goes to `opened/<name>.out` (11.1, point 2).",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "9. **The tests** of 11.1 pass: the gate reads what the two runs of the tests printed (`opened/<name>.out`; the last line of each counts the tests that passed and that failed).",
    },
    {
        "sentence": "11. **The rehearsal** (6.4): the three digests of the weights are the same; both looks of run A were made;",
        "where": "11.2, point 11 (lines 1756 to 1757), against 6.4 (lines 978 to 980). Changes 36 and 91. " + LINES,
        "what_is_wrong": "6.4 asks two things more of the rehearsal that no program holds: 'the weights that A kept at step 200 must have it too', and 'The logs of A and B are held against each other in the lines that hold a loss'. Change 36 says the logs 'are held'; it does not say by what. Point 11 lists neither, and the ties of the program of the moves are of the two runs alone.",
        "how_i_know": "Point 11 word by word against 6.4; 11.1, point 11 (the ties 'for each of the two runs').",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "11. **The rehearsal** (6.4): the three digests of the weights are the same, and the weights that run A kept at step 200 have that digest; the lines of the loss in the logs of A and B are the same but for the seconds; both looks of run A were made;",
    },
    {
        "sentence": "Every script runs with `-B`, is started by the runner of point 2 under the guard of `places_step0.py`, and writes a record with the time and the files that Python opened.",
        "where": "11.1, first paragraph (lines 1591 to 1592), against 11.2, point 11 (lines 1761 to 1762). Change 91. " + LINES,
        "what_is_wrong": "Point 11 has the gate write 'the peak memory of run A and of its looks, as their records hold it'. Only the record of a training is said to hold the peak memory (2.3, the row of `train.py`). For `looks_step0.py` and `second_step0.py` no sentence says that a record holds it, nor which file the record of a look is (`looks.json` holds 'no score' and a fixed list; the list of opened files lies in `opened/`).",
        "how_i_know": "2.3 (line 325), 2.4 (lines 375 to 383), 9.1 (lines 1364 and 1369) and 11.1, first paragraph, read for what a record holds. The record of 3D-1's training held no peak memory either (`harness/train.py`, lines 351 to 395).",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "Every script runs with `-B`, is started by the runner of point 2 under the guard of `places_step0.py`, and writes a record with the time, the peak memory of the process and the files that Python opened.",
    },
    {
        "sentence": "12. `start_run.sh`, which writes `started.json` and starts a training only where `gate/gate.json` holds the call that covers it (10.3, 11.2), and the watcher that writes `beside.log` (10.3).",
        "where": "11.1, point 12 (lines 1649 to 1651), against point 2 (lines 1596 to 1607) and the first paragraph (lines 1591 to 1593). Changes 73, 75 and 79. " + LINES,
        "what_is_wrong": "Point 2: the runner 'starts every process of the step' and takes 'the SHA-256 of the script that it starts'. Point 12: `start_run.sh` 'starts a training'. Which starts which is not said. It matters for a number that is held: the record of a run holds 'the SHA-256 of the script as the runner took it' (2.3), and the first tie of 6.4 is 'the same file `train_step0.py` by its digest'. If the runner starts `start_run.sh` and that starts the training, the digest in the record is that of `start_run.sh`. Also 'Every script ... is started by the runner ... under the guard' is true neither of `start_run.sh` nor of the watcher, and change 73 names the runner alone as the exception.",
        "how_i_know": "The three places side by side. In 3D-1 the shell script started the queue and the queue started the jobs (`harness/start_queue.sh`; `run_queue.py`, lines 937 to 945).",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "12. `start_run.sh`, which is not started by the runner and has no guard: it writes `started.json` and, only where `gate/gate.json` holds the call that covers the training (10.3, 11.2), has the runner start `train_step0.py`, so that the SHA-256 which the runner takes is that of `train_step0.py` (6.4); and the watcher that writes `beside.log` (10.3), which has no guard either.",
    },
    {
        "sentence": "If m is no number, because no volume gives a U at both ends, or if the two scorers disagree at an end, the rule is not read and the result says \"not read\", with the reason.",
        "where": "8.2, last paragraph (lines 1327 to 1328), against 11.1, point 11 (lines 1646 to 1648) and 6.2 (lines 927 to 929). Change 78. " + LINES,
        "what_is_wrong": "By the changed point 11 the program forms no move at all where a tie does not hold, where the scorers disagree at any look, or where a sealed file has another digest. Then there is no m. 8.2 says 'not read' for two cases only, and of the scorers only 'at an end'. So for a tie, a digest, or a disagreement at a look inside the long run the result has no words of section 8.",
        "how_i_know": "The three places side by side.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "If m is no number, because no volume gives a U at both ends, or if the program of the moves formed no move (11.1, point 11: a tie that does not hold, two scorers that disagree at a look or at an end, a sealed file with another digest), the rule is not read and the result says \"not read\", with the reason.",
    },
    {
        "sentence": "A number of the range is a seed where it stands in the name of a file or of a folder; in a command line; in the column `field` or `instrument_seed` of `index.csv`;",
        "where": "11.2, point 12, 'What a hit means' (lines 1780 to 1782), against 10.3 (lines 1535 to 1536) and 9.1 (lines 1363 to 1364, 1367). Change 67. " + LINES,
        "what_is_wrong": "`started.json` now holds 'every process of the machine with its command line', and `beside.log` holds processes of the machine too. Both are text files of the step outside `sealed/`, so the gate searches them. A number of the closed thousand in the command line of a process that is not the step's (another job on the shared machine) is then 'in a command line', and by the letter one such hit stops the step. The second thing of point 12 speaks of 'the command lines of every process of the step'; 'What a hit means' does not say 'of the step'. A builder has to guess how the gate reads `started.json`.",
        "how_i_know": "Point 12 against the new place of the list of the machine's processes. Section 13, point 11, says that the step cannot show what was done outside its scripts; so such a hit can only be listed.",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "A number of the range is a seed where it stands in the name of a file or of a folder; in a command line of a process of the step (the command lines of the other processes of the machine, which `started.json` and `beside.log` hold, are listed as such and stop nothing); in the column `field` or `instrument_seed` of `index.csv`;",
    },
    {
        "sentence": "the asked scans, the printed scans, the control; `checks.json`.",
        "where": "11.1, point 6 (lines 1626 to 1627), against 4.3 (lines 692 to 694) and 9.1 (line 1358). Change 50. " + LINES,
        "what_is_wrong": "`checks/drawn_numbers_of_a_replacing_eye.json` has a row in 9.1 now, and no script of 11.1 writes it. By 4.3 it is written 'before its first scan is made', that is before the cache; `checks_step0.py` runs after the cache (11.3, steps 5 and 6). A builder has to guess the script and the moment. It only matters where a threshold eye is replaced.",
        "how_i_know": "11.1, points 4 to 7, read for the file. The numbers need no eye: `volumes.scan_numbers(field, q, family)` (`volumes/volumes.py`, lines 548 to 626).",
        "how_grave": "a builder has to guess",
        "words_to_put_instead": "the asked scans, the printed scans, the control; `checks.json`; and, where a threshold eye was replaced, `checks/drawn_numbers_of_a_replacing_eye.json`, in a call of its own before the first scan of that eye is made (4.3).",
    },
    {
        "sentence": "for every volume and as means, at every look and at both ends, from both scorers, but for the score without a threshold, which the first scorer alone has (6.2).",
        "where": "6.5, 'Sealed' (lines 1009 to 1010), against 6.2 (lines 903 to 908) and 11.1, point 10 (lines 1632 to 1640). Change 38. " + LINES,
        "what_is_wrong": "The sentence says that means lie in `sealed/` 'from both scorers'. The second scorer is the byte copy called by `main()`: it writes the scores of every volume and no mean (`out[\"answers\"][str(directory)] = per_volume`), and by 6.2 nothing else of what a scorer gives is written. So one builder has `second_step0.py` form means and write a second file; another does not.",
        "how_i_know": "`harness/scores_second.py`, lines 434 to 471: the file holds `shown`, `masks_agree_with_the_truth_files` and `answers` by volume. `scores.mean_of` is the first scorer's (`harness/scores.py`, lines 520 to 529).",
        "how_grave": "a word",
        "words_to_put_instead": "for every volume, at every look and at both ends, from both scorers, and as means from the first scorer; the score without a threshold the first scorer alone has (6.2).",
    },
    {
        "sentence": "The same holds for a call of the second scorer (ruling 30).",
        "where": "6.2, after 'Twice' (lines 936 to 937), against 11.1, point 10 (lines 1638 to 1639). Change 33. " + LINES,
        "what_is_wrong": "A call of the second scorer ends by removing the marks of its look. If it is cut after it began to remove them, 'the same command' scores only the marks that are left and writes a file with fewer volumes over the whole one. The case is narrow (the removal takes a moment), but to the letter the sentence cannot be done there.",
        "how_i_know": "`scores_second.main()` scores whatever `*_field*_q*.npz` it finds in the folder of the answers (`harness/scores_second.py`, lines 440 to 470) and writes the out file anew (line 471).",
        "how_grave": "a word",
        "words_to_put_instead": "The same holds for a call of the second scorer (ruling 30); where it had already removed marks of its look, the look itself is made again first.",
    },
    {
        "sentence": "10. The sixteen looks of the long run and the end of the short run, by both scorers, into `sealed/`.",
        "where": "11.3, step 10 (lines 1814 to 1815), against 10.4 (line 1562), 6.3 (line 952) and 11.1, point 10. Changes 32 and 77. " + LINES,
        "what_is_wrong": "The marks of a look are removed by `second_step0.py`. 10.4 counts the marks 'for four looks of 16 volumes'. That holds only if the looks are made look by look, the first scorer and then the second. The order does not say so, and 6.3 speaks of 'another process, `looks_step0.py`', which can be read as one process for all seventeen. Then the marks of seventeen looks stand at once: 17 x 16 x 0.17 to 0.45 MB = 46 to 122 MB in the place of 12 to 30 MB. The folder still stays below 600 MB by the text's own sizes (at most about 576 MB), so nothing stops; the scores are the same either way.",
        "how_i_know": "Arithmetic on the row of `sealed/` in 10.4 and on the sum of the table (383 to 483 MB).",
        "how_grave": "a word",
        "words_to_put_instead": "10. The sixteen looks of the long run and the end of the short run, by both scorers, into `sealed/`: look by look, the first scorer and then the second, so that no more marks stand at once than 10.4 counts.",
    },
    {
        "sentence": "The two runs start only where that much memory, the peak of run A, is free on the machine when point 14 is held at the third call (the line `MemAvailable` of `/proc/meminfo`).",
        "where": "11.2, point 11 (lines 1763 to 1765), with 11.3, step 9. Changes 91 and 93; 14.1, point 4, leaves the reading to the coordinator. " + LINES,
        "what_is_wrong": "The free memory is read once, at the third call. The long run starts when the short run has ended: 0.6 to 0.7 hours later at the pace of 10.1, and 3.7 to 4.3 hours later at the slow pace of 10.2. Nothing reads the memory again then. The passage can be built as it stands; it holds less for the long run than its words suggest.",
        "how_i_know": "10.1 (0.60 to 0.69 hours for the short run) and 10.2 (8,000 steps at 1.67 to 1.94 s).",
        "how_grave": "a word",
        "words_to_put_instead": "The two runs start only where that much memory, the peak of run A, is free on the machine when point 14 is held at the third call (the line `MemAvailable` of `/proc/meminfo`); `start_run.sh` reads the same line once more before it starts the long run, and refuses while less is free.",
    },
    {
        "sentence": "No call of the second scorer with `--cells` was timed by itself: a scene is counted with the seconds of the first scan of a field, which hold the building of the scene and one scan.",
        "where": "10.1, below the table (lines 1503 to 1504). Change 64. " + LINES,
        "what_is_wrong": "The seconds of the first scan of a field do not hold the building of the scene. The cache maker of 3D-1 opens a field before its first scan, and the scene is built there; the cells of both volumes are made with the truth, also before the first scan. The seconds of a scan are counted inside `volumes.scan` alone: they hold one scan and what the maker keeps once for a field after its cells (the calibre map, the zones, the layers), and in 3D-1 the instrument's own picture of the scan. The number of the row can stay as an estimate (nothing else of the numbers moves); its reason is not what the code times.",
        "how_i_know": "`harness/make_cache.py`, line 264 (`volumes.open_eye`), line 267 (`joined.truth_of`, which calls `volumes.shown`) and lines 281 and 304 to 306 (`made.seconds`); `volumes/volumes.py`, line 253 (`build_scene` in `open_eye`) and lines 1126 and 1187 (the seconds of a scan). In the cache log of 3D-1 (`harness/make_cache.log`) the gap before a 'truth in' line that the truth does not fill is 1.2 to 2.2 s: that is the opening of a field. The truth of a field took 17.9 to 23.9 s. An upper bound from 3D-1's own queue log (`harness/runs/queue.log`, lines 192 and 193): the second scorer, called once with `--cells` on the two threshold fields with the saved answers of the scored runs, took 43 s in all.",
        "how_grave": "a word",
        "words_to_put_instead": "No call of the second scorer with `--cells` was timed by itself: a scene is counted with the seconds of the first scan of a field, as an estimate; those seconds hold one scan and what the maker keeps once for a field, and not the building of the scene, which the cache log of 3D-1 times by no line of its own.",
    },
    {
        "sentence": "of check C4, anything but pass or fail, the Dice of its one-line rule on the tail label and the lift (4.4);",
        "where": "9.4, first point (lines 1442 to 1443), against 4.4 (lines 733 to 735) and the fixed sentence of 7.1 ('the bound is Y'). Change 60. " + LINES,
        "what_is_wrong": "4.4 keeps the Dice and the lift 'with their two bounds'. The new line of 9.4 leaves the bounds out, so to its letter `limit_dice` and `limit_lift` of what `checks.c4` returns would not be written, and the fixed sentence of 7.1 needs the bound.",
        "how_i_know": "`volumes/checks.py`, lines 386 to 396: `c4` returns `limit_dice` and `limit_lift` beside the Dice and the lift.",
        "how_grave": "a word",
        "words_to_put_instead": "of check C4, anything but pass or fail, the Dice of its one-line rule on the tail label and the lift, with their two bounds (4.4);",
    },
    {
        "sentence": "And the moves bound a level from below: no score lies under 0, so the U of the end of the short run is at least the largest fall among the sixteen moves, and so for L and for every row.",
        "where": "Section 13, point 14 (lines 1935 to 1937). Change 97. " + LINES,
        "what_is_wrong": "The arithmetic is right, and it is half of what the moves give away. No score lies above 1 either, so the same moves bound the level from above: the U of the end of the short run is at most 1 less the largest rise. The result carries the limits of section 13 word for word (9.2), so the limit should be told whole.",
        "how_i_know": "A move is the mean of look less short end (6.5). With every score between 0 and 1: the short end is at least minus the move and at most 1 minus the move, for every look.",
        "how_grave": "a word",
        "words_to_put_instead": "And the moves bound a level from both sides: no score lies under 0 or above 1, so the U of the end of the short run is at least the largest fall among the sixteen moves and at most 1 less the largest rise, and so for L and for every row.",
    },
    {
        "sentence": "or, after a stop of 7.4, \"Word of the coordinator after the stop of 7.4: the step does not go on. <time>\".",
        "where": "The head, 'An addendum' (lines 37 to 39), against 7.1 (lines 1090 and 1097 to 1098). Change 2. " + LINES,
        "what_is_wrong": "By 7.1 the plan ends 'only by the coordinator's or the owner's word', and the fixed sentence of `stops.json` gives the word 'with its time and who gave it'. The fixed words in `LOG.md` begin 'Word of the coordinator' in every case, so a program cannot tell who gave it.",
        "how_i_know": "The two places side by side.",
        "how_grave": "a word",
        "words_to_put_instead": "or, after a stop of 7.4, \"Word of the coordinator after the stop of 7.4: the step does not go on. <time>\". Where the owner gave the word after a stop of 7.1, the coordinator writes it in the same words with \"of the owner\" in the place of \"of the coordinator\".",
    },
    {
        "sentence": "| `make` | growing; the cache; the checks; the counts; `stops_step0.py` | the grower, to read; `frozen/`; the networks; `cache/`; and, to read, `eyes.json`, `checks/` and `counts/` |",
        "where": "2.3, the table of the roles, the row `make` (line 336), against 9.1 (lines 1353 to 1354) and 5.2. Changes 14, 22, 24 and 49. " + LINES,
        "what_is_wrong": "The scratch place has a name and a row since this mend, and the row of the role does not name it. `count_step0.py` reads the twelve networks with every row drawn there, and another process wrote them (`grow_step0.py`). 'The networks' most likely means them too; `networks/` in 9.1 is the 22 fields alone.",
        "how_i_know": "9.1: `networks/` holds 'the four files of each of the 22 fields', `scratch/` 'the second growths and the twelve networks'.",
        "how_grave": "a word",
        "words_to_put_instead": "| `make` | growing; the cache; the checks; the counts; `stops_step0.py` | the grower, to read; `frozen/`; the networks, in `networks/` and in `scratch/`; `cache/`; and, to read, `eyes.json`, `checks/` and `counts/` |",
    },
    {
        "sentence": "\"No other training runs on this machine: before the rehearsal. <time>\" and \"No other training runs on this machine: before the two runs. <time>\".",
        "where": "10.3, second point (lines 1545 to 1547), with the head (lines 36 to 39). Changes 2 and 68. " + LINES,
        "what_is_wrong": "A program holds these lines 'in its fixed words', and the form of <time> is not fixed. A line with a time in another form than the gate looks for is not found, and point 14 fails for no cause.",
        "how_i_know": "3D-1 wrote its times in one form (`harness/places.py`, `utc()`, line 599); the Status line of this text writes its time in another.",
        "how_grave": "a word",
        "words_to_put_instead": "\"No other training runs on this machine: before the rehearsal. <time>\" and \"No other training runs on this machine: before the two runs. <time>\". In these lines and in the words of the coordinator at the head of this text, <time> is in UTC and has the form of `2026-12-06T12:52:14Z`.",
    },
]

FINE = ""
PASSAGES: dict[int, tuple[bool, bool, str]] = {
    1: (True, True, "The SHA-256 of the three files of rulings and of the two texts in final/ was not taken: those files are closed to me. The digest of the text that carried rulings 1 to 21 is the one my task names."),
    2: (True, False, "The word can be written as worded. But no program that needs it may read `LOG.md` but the gate, and nothing says how the gate or a script goes on after 'the step goes on' (findings 1 to 5). The words cannot say that the owner gave the word (finding 24), and the form of <time> is open (finding 26)."),
    14: (True, False, "`stops_step0.py`, in the role `make`, has to write the coordinator's word into `stops.json` and may not read `LOG.md` (finding 3). The row does not name `scratch/` (finding 25)."),
    17: (True, False, "The role cannot read the word that 6.2 has the program wait for (findings 3 and 5)."),
    29: (True, True, "A note for the builder, no fault of the text: a refusal of one of the twelve networks is no refusal of a seed; `places_step0.py` must not take it for one when it reads `eyes.json` (11.1, point 3)."),
    33: (False, True, "A cut look can be made again as worded. A cut call of the second scorer cannot, in one narrow case: where it had begun to remove the marks (finding 18). Who writes the sentence into `LOG.md` is not said; the runner's two lines for the same command would do."),
    36: (True, False, "No program is named that holds the logs of A and B against each other, and point 11 of the gate does not list it (finding 11)."),
    38: (True, False, "'As means ... from both scorers': the byte copy of the second scorer writes no mean (finding 17)."),
    45: (True, False, "`checks_step0.py` can hold the bytes and stop. But no point of the gate reads it, and nothing says where the stop is written (finding 2)."),
    50: (False, True, "The file has a row now and no script of 11.1 writes it (finding 16)."),
    51: (True, True, "What `gate/gate.json` keeps of a call that is made again is not said (finding 7)."),
    57: (True, True, "The search of point 11 is not among what is held once more (finding 8)."),
    59: (False, False, "No file says that a stop of 7.4 stands, which line it is and with which numbers (finding 2). Whether a stop that the step went on after is told is open (finding 6)."),
    60: (True, False, "4.4 keeps the two bounds as well; the new line leaves them out (finding 22)."),
    64: (True, False, "The seconds of the first scan of a field do not hold the building of the scene (finding 21). The estimate itself is of the right size by 3D-1's logs."),
    67: (True, True, "The list holds command lines of processes that are not the step's, and the gate searches the file (finding 15)."),
    68: (True, True, "The form of <time> is open (finding 26)."),
    72: (True, True, "`shutil.disk_usage(path).free / 1e9` is `places.free_gb` of 3D-1 (`harness/places.py`, line 595). It is the queue and the cache maker that call it, not the guard; the unit is right."),
    73: (True, False, "`start_run.sh` and the watcher are not started by the runner under the guard either (finding 13)."),
    77: (True, True, "Built as worded it works with the byte copy: `main()` has these options and reads them from `sys.argv`, so the new script has to set `sys.argv` for the call and put its own back, or the list of opened files would hold the made-up command line (3D-1's guard writes `sys.argv` at the end: `harness/places.py`, lines 672 to 679). `--cells networks` gives the prefix `networks/eye<e>_3mm_fovea`, which is the step's (3.3)."),
    78: (True, False, "After the coordinator's word the program has no way to form its moves; that it is called twice is said nowhere (finding 5). 8.2 names 'not read' for fewer cases than this point makes (finding 14)."),
    79: (True, False, "Whether `start_run.sh` starts the runner or the runner starts `start_run.sh` is not said, and the first tie of 6.4 hangs on it (finding 13)."),
    80: (False, False, "'Nothing else' and 'holds point 10 once more' cannot both be done: point 10 now takes the digests of the originals (finding 9). The search of point 11 is not held once more (finding 8)."),
    85: (True, True, "A note for the builder, no fault of the text: a test that plants such names cannot do it by Python's `open` in a process whose guard has started (the guard refuses the name), and numbers of the closed thousand in the source of a test lie in a text file that the gate searches; by 'What a hit means' they are listed and stop nothing."),
    87: (True, False, "A point that a stop of 7.4 concerns cannot be held after the word 'the step goes on' (finding 1). A call that does not hold has no next step (finding 7). The search of point 11 is not made again after the third call (finding 8)."),
    90: (True, True, "What it shows: no Python `open` for writing, and the 61 held originals unchanged. It does not show that no other file was made under 3D-1 by other means; the text does not claim that."),
    91: (True, False, "The records of the looks are not said to hold the peak memory (finding 12). Point 11 does not list all that 6.4 asks of the rehearsal (finding 11). The memory is read once for both runs (finding 20)."),
    93: (True, True, "See finding 20: the free memory is that of the third call, also for the long run."),
    95: (True, True, "'The rehearsal' has to hold the two looks of run A by both scorers and a call of the program of the moves, or point 11 cannot be held at the third call; the step does not say so (finding 5)."),
    97: (True, True, "The bound from below is right; the same moves bound a level from above (finding 23)."),
}


def running(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def main() -> int:
    raw = TEXT.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    body = running(raw.decode())
    missing = [f["sentence"] for f in FINDINGS if running(f["sentence"]) not in body]
    if missing:
        for sentence in missing:
            print("NOT IN THE TEXT:", sentence[:150])
        return 1
    for number, found in enumerate(FINDINGS, 1):
        if running(found["sentence"]) == running(found["words_to_put_instead"]):
            print("finding", number, "puts the same words")
            return 1
    passages = []
    for change in range(1, 104):
        can, agrees, wrong = PASSAGES.get(change, (True, True, FINE))
        passages.append(
            {
                "change": change,
                "can_be_done_to_the_letter": can,
                "agrees_with_the_text_around_it": agrees,
                "what_is_wrong": wrong,
            }
        )
    order = json.loads((HERE / "order.json").read_text())
    right = json.loads((HERE / "found_right.json").read_text())
    not_checked = json.loads((HERE / "not_checked.json").read_text())
    check = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sha256_of_the_text_i_read": digest,
        "verdict": "words to settle: the coordinator can settle them",
        "the_order_i_would_follow": order,
        "passages": passages,
        "findings": [
            {**found, "where": f"Finding {number}. " + found["where"]}
            for number, found in enumerate(FINDINGS, 1)
        ],
        "found_right": right,
        "not_checked": not_checked,
    }
    OUT.write_text(json.dumps(check, indent=1, ensure_ascii=False) + "\n")
    grades: dict[str, int] = {}
    for found in FINDINGS:
        grades[found["how_grave"]] = grades.get(found["how_grave"], 0) + 1
    print(OUT, check["written_utc"], digest)
    print(len(FINDINGS), "findings:", grades)
    print(
        sum(not p["can_be_done_to_the_letter"] for p in passages),
        "passages cannot be done to the letter;",
        sum(not p["agrees_with_the_text_around_it"] for p in passages),
        "do not agree with the text around them",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
