## 9. What the step writes and prints, and what it never writes or prints

All files lie in the step's folder. A file holds what was done and found, with times read from
the clock in the command that wrote them (rule 10). No file says how the work was organised.

### 9.1 The files

| file | holds |
|---|---|
| `text_of_step_0.md`, `text_of_step_0.sha256` | this text, fixed, and its digest. Every record below names the digest |
| `draft/`, `attack_run/`, `attack_validity/`, `RULINGS_OF_THE_COORDINATOR_0959.md`, `mend/`, `mend.json`, `text_of_step_0.sha256.candidate` | written before the step was built: the draft of this text with its notes, two readings of the draft with their own arithmetic, the coordinator's rulings, and what was changed for each finding. They name the closed range as closed or speak of it, and `attack_validity/drawn_numbers.txt` holds the drawn numbers of 4.3. No process of the step opens them but the gate, which lists them with their digests (11.2, point 12) |
| `frozen/`, `frozen/COPIES.json` | the byte copies of section 2, and the digests on both sides |
| `harness/`, `harness/CHANGES.md` | the runner, the changed copies and the new scripts; every change with its reason, and a diff of every changed copy against its original |
| `networks/` | the four files of each of the 22 fields |
| `eyes.json` | 3.5 |
| `cache/` | 4.2: 136 volumes, 22 truth files, `index.csv`, `digests.json`, and the mark of 9.4 |
| `checks/<family>_field<e>_q<q>.json`, `checks/checks.json` | the checks of every scan that was checked (C1 to C4, or C1 to C3 for a development scan; of C4 only what 4.4 keeps), and what the maker counts of the scan; which scans were asked; the control; the least room of each bound; every scan outside a bound |
| `counts/counts.json`, `counts/counts_every_row.json` | 5.1 and 5.2 |
| `stops.json` | the rules of section 7 as they were read, with their numbers and the fixed sentences |
| `gate/design_in_writing.md` | the default lines and the choices of the judged design, written before the first eye is grown (9.3) |
| `gate/gate.json`, `gate/report.md` | section 11.2, point by point |
| `rehearsal/` | the three runs of 6.4, their digests of the weights, their logs |
| `run/R_s90_8000/`, `run/R_s90_16000/` | for each run `log.jsonl` (the loss every 50 steps with the seconds a step), `record.json`, `weights.pt` (the last weights), `kept/` (the weights after every 1,000th step) and `looks.json`: for every look or end the loss on the fixed windows, the two thresholds, the digest of the weights and the SHA-256 of every file that the look put into `sealed/`, and no score |
| `sealed/` | every score of R on a development eye and the marks behind it (6.5). Opened by nobody |
| `moves/moves.json`, `moves/sealed_digests.json` | what is shown of R's scores: their moves (6.5); the SHA-256 of every file of `sealed/` |
| `run/beside.log` | every five minutes while a training runs: the time, the load, and every process that takes more than a fifth of a processor *(proposal)* |
| `result/result.json`, `result/result.md` | the result of the step (9.2) |
| `torch_processes.log`, `opened/` | a line for every process that loads PyTorch before it computes, as 3D-1 had it; for every process the files that Python opened and its command line (section 13, point 12) |
| `LOG.md`, `DISCLOSURES.md` | what was run, in order, with times and command lines; what was not as this text says |

### 9.2 What the result holds

- the counts of 5.1 with the sentence of 7.2, the second count with the sentence of 5.2, and
  the sentence of 3.5 on the version that the networks name;
- the checks, with the least room of each bound;
- for each of the sixteen looks of the long run and for the end of the short run: the loss on
  the fixed windows, and its ratios (6.2); the two thresholds, and whether one is the first or
  the last value of the grid;
- the moves of 6.5 with their spreads, and whether the two scorers agreed;
- the number m and the sentences of 8.2;
- the seconds a step of each run (the median, the least and the greatest mean of 50 steps), the
  seconds of each whole run, the peak memory, the seconds a step of rehearsal run B, and what
  the later trainings would take at the pace of the two runs: 192,000 steps in the shorter form
  and 384,000 in the longer (arithmetic);
- the fixed sentence of 9.3, and the limits of section 13, word for word.

**The result holds no level of R** (ruling 1): no U and no L of R on a development eye, in no
row and no band, at no look and at no end, and no other score of R there. It says where the
sealed scores lie and that nobody has opened them.

If the plan ends, by 7.2 or by a word after a stop of 7.1, the result holds the counts, the
checks and `stops.json`, and says that no training was run.

**What the step prints.** What the files outside `sealed/` hold, and nothing else.

### 9.3 What is written down before the first eye is grown (ruling 2)

The gate writes the file `gate/design_in_writing.md`, with the time read from the clock in the
command that writes it, before the first eye is grown. The file holds:

- the default lines of the later experiment, as rule 6 quotes them, word for word, and the words
  "a default that the owner was given";
- the digests of the judged design and of the page that went to the owner (2.5);
- the choices of the judged design, by its section 3:
  - the score and the rows: its two questions are the gain, which is R less the best of 3D-1's
    seven rules, and the price of not knowing the physics, which is another arm, taught the
    test's physics, less R; both in U, in the held family; beside each stand L, the capillary
    row, the three bands of U and the score without a threshold;
  - the range: the estimate of a difference with its 90 % range over trainings, eyes and scans,
    and a word only where the whole range lies on one side of a line;
  - the check on the length: the move of each difference from the shorter to the longer
    length, on the development eyes, seed by seed;
  - the seeds, eyes and scans of the queue: eight seeds, each seed of each arm with 4,000 and
    with 8,000 steps, and words read at 8,000 (in the longer form 8,000 and 16,000); 16 eyes
    train with 6 scans each, 2 set thresholds, 4 serve development, 24 test with 3 scans each.

The step fixes none of this (section 1). It writes down how it stood. Three things are left open
on purpose, and the step is there to inform them: the form (section 8), the reach (the sentence
of 7.2) and the development eyes of the later check (section 12).

The result carries this fixed sentence: "Every choice of the later protocol that departs from
the judged design after this result was opened is named in that protocol as made with this
result in view." Beside it the result names the judged design by its SHA-256, and the time at
which `gate/design_in_writing.md` was written.

### 9.4 What the step never writes and never prints

- a score of a rule on any eye; of check C4, the L of a threshold (4.4);
- a score of R in its own family: the scores of the threshold search (6.2);
- outside `sealed/`: a level of U or L of R on a development eye, or of another score of R
  there (6.5);
- a difference between two arms, or between an arm and a rule; a number of R beside a number of
  an arm or of a rule of 3D-1;
- a word of the later experiment about a number of this step, or a number of the step held
  against the lines of rule 6;
- a number from 444001 to 444999 as a seed, or anything made from one;
- a picture, an array or a label made with the preset, in anything that leaves the step's
  folder. The volumes, the truth files, the marks and the weights stay in the folder; numbers
  may be reported (rule 4);
- anything under `S/three_d/exp1`, into the grower, or into the package's repository;
- a time that was not read from the clock in the command that wrote it.

**After the step** (ruling 13). The step ends and its cache stays: 16 held volumes of the
development eyes with their truth. A written mark stays in their folder until the protocol of
the later experiment is fixed: "No rule without learning is scored on these volumes until the
protocol of the second experiment is fixed by its digest." `make_cache_step0.py` writes that
sentence, the time and the digest of this text into
`cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md` before the first volume. The step cannot
enforce it.
