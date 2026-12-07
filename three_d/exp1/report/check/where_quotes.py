"""For chosen quoted passages, say in which text and under which heading they stand (reads only)."""
import re
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
SOURCES = {'protocol': 'protocol/protocol.md', 'addendum 1': 'protocol/addendum_1.md', 'addendum 2': 'protocol/addendum_2.md', 'FORMAT': 'reading/records/FORMAT.md'}
def norm(s):
    s = s.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
    s = s.replace('`', '').replace('*', '')
    return re.sub(r'\s+', ' ', s).strip()
probes = [
 'Trained out (amendment A10). A difference between two arms after the same number of steps',
 'An arm is trained out at 2,000 steps when the twin',
 'A twin with 8,000 steps of seed 0 then says whether 4,000 was enough',
 'No score on a threshold or test field enters this decision',
 'This is asked of R, H, N, Z, X, 2D-V and 2D-P.',
 'The loss of "trained out" is the mean, over the batches in the order drawn',
 'Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not.',
 '"Trained out" by the loss on 64 windows has not been tried',
 'R0 is held to "trained out" like every arm (4.2), by its twin.',
 "Every sentence about S1 says that the rules' numbers were set in the held family",
 "A network's threshold never sees the held family unless the arm is H",
 'Every sentence about U says what it is made of',
 'if the rows disagree in sign the report says so in the same sentence as the reading',
 'So S2 is easier to pass than in version 2, and the report says so beside S2.',
 'The stack as built is not written in any case: the checks of 2.7 are properties of the data.',
 'The report does not use the word "anatomy" for R against N anywhere.',
 'says that a pass of S4 is a pass against short random tubes',
 'Arm N stays in stage R either way.',
 'Every sentence about K says "on about 32 vessels of two eyes"',
 'sees 4.5 times the A-scans of a 3D arm a step. This favours the references.',
 'Beside every "stays at or below", every "within" and every "not decided" the report prints',
 'The owner has answered none of the plan',
 'Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold.',
 'Pass: a volume with random physics may be written.',
 'In simulation: S1 fails.',
 'Stage R starts only after the freeze of section 6.',
 'Tails are there (above 0.15)',
 'If 4,000 steps were not enough either, nothing is read from R0',
 'So every arm is trained out by one line, the starts from R and from N as well',
 'The eyes are the eight prototype networks 6001 to 6008',
 'Where an arm of a reading is not trained out, the reading is not given a word from the runs of 2,000 steps',
 'The fields are matched when the mean over the six tube fields 7001 to 7006 lies within 10 % of M_R',
 'No margin is moved after a score is seen. No third round.',
 '(7b) Where an arm is not trained out',
 'Never done: fewer steps or a smaller window for some arms only.',
]
for name, p in SOURCES.items():
    lines = open(BASE + '/' + p, encoding='utf-8').read().split('\n')
    heads = [(i, l) for i, l in enumerate(lines) if l.startswith('#')]
    # normalised text with a map back to lines
    for pr in probes:
        npr = norm(pr)
        # search in sliding windows of joined lines
        for i in range(len(lines)):
            chunk = norm(' '.join(lines[i:i + 6]))
            if npr in chunk and npr not in norm(' '.join(lines[i + 1:i + 7])):
                h = [hl for hi, hl in heads if hi <= i]
                print(f'{name}: line {i + 1}: under "{h[-1][:70] if h else ""}" :: {pr[:70]}')
