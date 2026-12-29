export const meta = {
  name: 'review-3d-test',
  description: 'Three readers check the protocol and the code of the second 3D training test before it is fixed',
  phases: [{ title: 'Read' }],
}
const ROOT = args.root
const COMMON = `You check a small machine learning experiment before it is fixed and run. Folder: ${ROOT}
Read first ${ROOT}/protocol/protocol.md (the text that will be fixed), then the code in ${ROOT}/code that your part names.
Data that exist: data/truth_*.npz, data/dev_held.npy, data/dev_random.npy (development eyes), data/train_random.npy (training eyes), networks of eyes in eyes/nets.
What counts: faults that could make the answer to one of the two questions WRONG or MEANINGLESS, places where the code does something else than the text says, and a step that would fail when it is run. Not wanted: style, more statistics, extra guards, extra arms, longer texts, wishes for a larger experiment. The first test of this kind failed because too many conditions were put on it. If a point is real but small, say so in one line.
Prove a fault where you can: run a small check of your own on development or training eyes. Put your scripts in ${ROOT}/review/NAME (your own new folder, NAME below).
Python with the package: /opt/vev/bin/python -B (numpy, scipy, pandas; no torch). Python with torch: /opt/vml/bin/python -B (torch, numpy, scipy; no pandas). Put ${ROOT}/code on sys.path. The machine is busy: one process at a time, OMP_NUM_THREADS=1 (2 for torch), nice -n 10, no run longer than 5 minutes, at most 1 GB of memory.
Do not: write anywhere else than your folder; change any file of the experiment; grow an eye; make up or try any seed from 444001 to 444999; open any other folder of the scratchpad; use the network; start agents.
Your answer goes to the person who runs the experiment: plain short sentences, each fault with the file and line, what goes wrong, how you know, and the smallest change that mends it.`
const FINDINGS = {
  type: 'object',
  properties: {
    faults: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          where: { type: 'string', description: 'file:line or section of the text' },
          what: { type: 'string', description: 'what is wrong and what it does to the answer' },
          how_known: { type: 'string', description: 'the check that shows it, with its numbers' },
          mend: { type: 'string', description: 'the smallest change that mends it' },
          weight: { type: 'string', enum: ['stops the experiment', 'changes an answer', 'small'] },
        },
        required: ['where', 'what', 'how_known', 'mend', 'weight'],
      },
    },
    checked_and_right: { type: 'array', items: { type: 'string' }, description: 'what you tested and found right, one line each' },
    verdict: { type: 'string', enum: ['can be fixed as it is', 'can be fixed after the mends above', 'should not be run in this form'] },
  },
  required: ['faults', 'checked_and_right', 'verdict'],
}
const PARTS = [
  {
    name: 'questions',
    task: `Your part: THE QUESTIONS AND THE READING. Files: protocol.md, evaluate.py, search_rules.py.
Does the design answer the two questions as they are put? Is there any way in which something of the test reaches a choice before the reading? Does evaluate.py do what sections 5 to 7 say: thresholds from the right scans, the right arms, means over scans, seeds and eyes in the right order, the range, the words in all their cases (also at their borders)? Try the range and the words on made-up scores with known truths of several kinds (large spread between seeds, between eyes, an eye that fails). Go through 'answers', 'thresholds' and 'read' as they will be called, with made-up count files in a folder of your own (T3D_SCORES), and see that they run and return what you put in.`,
  },
  {
    name: 'volumes',
    task: `Your part: THE VOLUMES AND THE TRUTH. Files: maker.py, data.py.
Does maker.py do what section 3 and the text at its head say, for each family? Check on development eyes: the truth is the network and nothing else; "under" and "under wide" by a second way of your own, written from the text; which vessel voxels are 'shown'; that a drawn vessel and its truth lie at the same place and depth in both families (a shift of the blur of a sample would favour one family: measure the offset along depth for each); that the false signal lies below its vessel and never above; that the numbers of 'random' and 'held' are what the text says and that the forms of 'held' never come from 'random'; that nothing in a volume tells truth in another way than a scan would (borders, exact zeros, order of files, seeds shared between scans or eyes). Does the volume of an eye hold all its vessels?`,
  },
  {
    name: 'methods',
    task: `Your part: THE SCORE, THE METHOD WITHOUT TRAINING AND THE NETWORK. Files: score.py, rules.py, search_rules.py, net.py, data.py.
Is the score what section 4 says, and can it be raised by an answer that finds vessels no better (thick marks, marks at borders of the region, everything marked)? Is the network taught what it is scored on, with input, truth, region and 'shown' cut and flipped alike (check a batch against the volumes)? Is its answer for a whole volume the same function as in training (scaling of the input, precision, size)? Does a training that was broken off go on rightly? Is the method without training a fair opponent, as strong as such a method can be made in reasonable time: look at runs/rules_try.log, try on two development scans of dev_held whether an obvious step is missing from the family that would lift it by more than 0.01, and say what you tried. If runs/pilot_* holds a trained network, look at its answers on a development scan for plain faults.`,
  },
]
phase('Read')
const got = await parallel(PARTS.map((p) => () => agent(`${COMMON}\n\nNAME of your folder: ${p.name}\n${p.task}`, { label: p.name, phase: 'Read', schema: FINDINGS, model: args.model })))
return PARTS.map((p, i) => ({ part: p.name, ...(got[i] || { faults: null }) }))
