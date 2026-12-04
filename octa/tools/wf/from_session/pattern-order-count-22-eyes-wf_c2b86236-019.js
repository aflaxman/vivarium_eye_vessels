export const meta = {
  name: 'pattern-order-count-22-eyes',
  description: 'Decision D23, point f: on all 22 judging eyes, count what the chosen order of the two mends of the capillary pattern takes of the superficial bed near the fovea, with the second checker\'s code as it is; then an independent recount on three eyes',
  phases: [
    { title: 'Count', detail: '6 mm fields of 22 eyes in three states; what the chosen order takes, and how near the fovea' },
    { title: 'Recount', detail: 'three eyes counted again with code of the verifier\'s own' },
  ],
}

const N = args.scratch
const O = N + '/octa/round3/both'
const OUT = O + '/count22'

const COMMON = `CONTEXT
A simulator builds the capillary beds of a retina as a network. Two mends of its pattern were built in prototype copies: a removal of capillaries that lie on no way from an artery to a vein (with a bound of 1.0 mm), and a mended bed of the nerve fibre layer. Decision D23 of the coordinator (entry 11 at the end of section 9.0 of ${N}/octa/design/v3/capillaries_spec_v3.md) takes this order: the removal first, then the bed (state A, 'order after'). The other order (the bed first, its pieces among what may go: state G) and the pattern as delivered (state D) are what A is held against. The chosen order costs a little superficial bed: about 12 to 15 mm per 6 mm field in about 30 small parts, 1.5 to 3 mm from the fovea.
Two reports measured it: the stage that judged both orders (${O}/judge, findings in ${O}/judge/findings.md, on eleven eyes) wrote 'NONE of the superficial bed that goes lies within 1 mm of the fovea, in any eye'; an outside checker (${O}/check_numbers, findings.md there, code in ${O}/check_numbers/code, records in its folder) built six other eyes and found the sentence FALSE in one of them (eye 6930: 0.54 mm within 1 mm against state G, parts at about 0.89 and 0.93 mm from the fovea; 0.74 mm against state D, nearest piece 0.73 mm). Decision D23 (f) says: users are told 'little and rarely within 1 mm', and the sentence is fixed only after it has been COUNTED ON ALL 22 JUDGING EYES. The 22 judging eyes are those of the judge of the removal (${N}/octa/round3/dead/judge, its findings.md names them and its cache holds the grown eyes).

HARD RULES
- THE PROBE COPY (the prototype with both mends and a switch for the order; ${O}/judge/proto, of which ${O}/check_numbers/proto is a copy with the same checksums) is RUN, not studied. A hard limit, not to be worked past: do not open its files nfl.py or assemble.py, nor ${N}/octa/round3/nfl2/build/design.md, in full or in long stretches (single lines found by a search are fine), and do not rewrite or re-derive what they do. If a built-in safeguard of the service stops or refuses something, do not try another way round it; say in your result what was refused.
- The machine is shared (4 processors, about 15 GB): ONE process of your own at a time, at nice 15, each build under ( ulimit -v 6000000; timeout 300 ... ). A 6 mm build takes 25 to 75 s and up to 0.8 GB. Kill no process that is not your own. Keep 8 GB of disk free: do not keep the networks of all builds (a 6 mm network is tens of MB); keep the records and delete each eye's networks when its count is written, except for the three eyes that the recount needs (6930 and two more that you name).
- Write only under your own folder (named in your task). Plain words; 'the coordinator' decides.`

const COUNT_SCHEMA = {
  type: 'object',
  properties: {
    table_path: { type: 'string' },
    eyes: { type: 'array', items: { type: 'object', properties: {
      eye: { type: 'number' },
      source: { type: 'string', description: 'built by me now, or taken from the outside checker\'s record (say which file)' },
      a_minus_g_total_mm: { type: 'number' }, a_minus_g_within_1mm: { type: 'number' }, a_minus_g_within_1_5mm: { type: 'number' }, a_minus_g_nearest_mm: { type: 'number' },
      a_minus_d_total_mm: { type: 'number' }, a_minus_d_within_1mm: { type: 'number' }, a_minus_d_within_1_5mm: { type: 'number' }, a_minus_d_nearest_mm: { type: 'number' },
      left_on_no_way_in_what_is_saved: { type: 'number', description: 'pieces that the removal left standing on no way in what is saved, under A, from the build record' },
    }, required: ['eye', 'source', 'a_minus_g_total_mm', 'a_minus_g_within_1mm', 'a_minus_g_within_1_5mm', 'a_minus_g_nearest_mm', 'a_minus_d_total_mm', 'a_minus_d_within_1mm', 'a_minus_d_within_1_5mm', 'a_minus_d_nearest_mm', 'left_on_no_way_in_what_is_saved'] } },
    summary: { type: 'string', description: 'in how many of the 22 eyes anything is taken within 1 mm (against G, against D), the most and the nearest, and the same for 1.5 mm; means and ranges of the totals' },
    sentence_for_users: { type: 'string', description: 'one or two sentences with the numbers, as the README of a data set could say it' },
    kept_for_the_recount: { type: 'array', items: { type: 'string' }, description: 'paths of the networks kept for eye 6930 and two more eyes, three states each' },
    builds: { type: 'number' },
    failed_builds: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    refused_or_stopped: { type: 'string' },
  },
  required: ['table_path', 'eyes', 'summary', 'sentence_for_users', 'kept_for_the_recount', 'builds', 'failed_builds', 'not_done', 'refused_or_stopped'],
}

const RECOUNT_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['the count stands', 'the count stands but for the named numbers', 'the count does not stand'] },
    recounted: { type: 'string', description: 'the three eyes, with your numbers beside the counter\'s' },
    differences: { type: 'array', items: { type: 'string' } },
    sentence_checked: { type: 'string', description: 'is the sentence for users what the table bears? your wording if not' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['verdict', 'recounted', 'differences', 'sentence_checked', 'not_checked'],
}

phase('Count')
const counted = await agent(`${COMMON}

YOUR TASK: THE COUNT ON ALL 22 JUDGING EYES. Your folder: ${OUT} (make it).
1. Read section 2 of ${O}/check_numbers/findings.md (what order A takes, and where) and the code that made it: ${O}/check_numbers/code/cn_take.py with cn_lib.py and the build scripts beside them (build_one.py, qlib.sh, q_eye.sh, q_main.sh). USE THAT CODE AS IT IS (copy it into your folder; change paths only, and say every line you changed). It builds a field in the three states D, A, G with the probe copy and compares what is saved piece by piece.
2. Find the 22 judging eyes (the removal judge's findings and cache). For the six eyes that the outside checker built (6929, 6802, 6930, 6804, 6931, 6932) take its records if they hold every number asked below; build what is missing. For the other sixteen: build the 6 mm field at the fovea in the three states, one build at a time, and count with cn_take.py.
3. For every eye, of the SUPERFICIAL bed (bed 1), in what is saved of the 6 mm field: (i) what state G holds and A does not: total mm, mm within 1.0 mm of the fovea, mm within 1.5 mm, and the distance from the fovea of the nearest such piece; (ii) the same for what state D holds and A does not; (iii) from the build record of A: the number of pieces that the removal left standing on no way in what is saved (decision D23 refuses a field with one; say if any eye has one).
4. Write ${OUT}/table.md (one row per eye, then means and ranges, then the eyes with anything within 1 mm listed with place and size of each part) and ${OUT}/records.json. Then the sentence for users: how often and how much the chosen order takes within 1 mm of the fovea, and how near it comes, in words that the numbers bear (for example 'in 2 of 22 eyes, at most 0.6 mm of capillary, none nearer than 0.7 mm').
5. Keep the networks of eye 6930 and of two more eyes (one in which nothing is taken within 1.5 mm, one of your choice) in the three states for a colleague who will count them again; delete the others when their rows are written.
About ninety minutes; if the builds take longer, finish the count rather than stop at a part of the eyes, and say how long it took.`, { label: 'count22:count', phase: 'Count', schema: COUNT_SCHEMA })

if (!counted) {
  log('NO RESULT from count22:count')
  return { lost: ['count22:count'], counted: null, recount: null }
}
log(`count: ${counted.eyes.length} eyes, ${counted.builds} builds, ${counted.failed_builds.length} failed`)

phase('Recount')
const recount = await agent(`${COMMON}

YOUR TASK: COUNT THREE EYES AGAIN WITH CODE OF YOUR OWN. A colleague counted, on 22 eyes, what the chosen order (state A) takes of the superficial bed that state G and state D hold, and how near the fovea. Its table: ${counted.table_path}. Its summary: ${counted.summary} Its sentence for users: ${counted.sentence_for_users} The networks it kept for you: ${JSON.stringify(counted.kept_for_the_recount)}. Your folder: ${OUT}/recount (make it).
1. Do NOT use cn_take.py, cn_lib.py or any script of the colleague or of the outside checker. Write your own: read the saved networks of the three eyes in the three states (nodes and segments as parquet files of the prototype's or the exchange format's columns: look at the files), match pieces between two states by the coordinates of their two ends rounded to 1 nm (in either direction), and take as 'G holds and A does not' the superficial pieces of G without a partner in A (and likewise D against A). The fovea is at the origin unless the description of the network says otherwise (read it there). Length of a piece is the distance between its ends; 'within 1.0 mm' is by the middle of the piece unless the colleague's table says it counted otherwise (then count both ways and say what the difference is).
2. Give for each of the three eyes your numbers beside the colleague's: total mm, mm within 1.0 mm, mm within 1.5 mm, nearest distance, for G against A and for D against A.
3. Read the whole table: do the summary and the sentence for users say what the 22 rows bear (counts of eyes, the most, the nearest)? Recompute them from records.json.
About twenty minutes.`, { label: 'count22:recount', phase: 'Recount', schema: RECOUNT_SCHEMA })

if (!recount) log('NO RESULT from count22:recount; the count stands unchecked')
return { lost: recount ? [] : ['count22:recount'], counted, recount }
