# What order A takes of the superficial bed near the fovea, counted on the 22 judging eyes

Folder `octa/round3/both/count22/`, 4 December 2026. The 6 mm field at the fovea of each judging eye of the removal's judge (6701, 6702, 6801 to 6804, 6921 to 6936), in what is saved (field and margin of 0.4 mm), superficial bed (bed 1) only. States, all built with the probe copy (run, not read): D the pattern as delivered (`{"bed0": "before", "dead_wide": "leave"}`), A the chosen order (the removal first, then the mended bed: the probe's defaults), G the bed first with its pieces among what may go (`{"bed0_order": "first", "bed0_in_graph": "may_go"}`). Compared piece by piece with the outside checker's `cn_take.py` and `cn_lib.py`, unchanged. 'Within 1.0 / 1.5 mm': the length of the pieces whose MIDDLE lies nearer to the fovea than that (the checker's rule). 'Nearest': the nearest point of any such piece. Simulated eyes only; no composite number; every number below is read from a record by `code/c22_table.py`.

## 0. In short

- **Within 1.0 mm of the fovea order A lacks superficial bed in 7 of 22 eyes** (against G or D; in 3 of them against both). Against G (the bed first): 5 of 22 eyes (6701: 0.07 mm, 6702: 0.24 mm, 6925: 0.13 mm, 6930: 0.54 mm, 6933: 0.06 mm). Against D (as delivered): 5 of 22 eyes (6701: 0.07 mm, 6924: 0.09 mm, 6925: 0.13 mm, 6930: 0.74 mm, 6935: 0.76 mm).
- **The most in one eye**: 0.54 mm against G (eye 6930), 0.76 mm against D (eye 6935); that is at most 1.06 % of the superficial bed within 1 mm of an eye. Mean over the 22 eyes: 0.048 mm against G, 0.082 mm against D.
- **The nearest piece that A lacks**: 0.83 mm from the fovea against G (eye 6702), 0.73 mm against D (eye 6930). A piece reaches within 1.0 mm (nearest point) in 7 of 22 eyes ([6701, 6702, 6924, 6925, 6930, 6933, 6935]).
- **Within 1.5 mm**: something in 18 of 22 eyes against G (at most 2.82 mm, eye 6924; mean 1.05 mm) and in 19 of 22 against D (at most 4.79 mm, eye 6924; mean 1.06 mm); nothing against either in 2 eyes ([6804, 6934]).
- **The totals**: A lacks 14.37 (5.19 to 21.46) mm of superficial bed per 6 mm field that G holds (1.21 (0.53 to 1.82) % of that bed, 33.7 (17.0 to 48.0) parts) and 13.53 (8.13 to 21.49) mm that D holds (1.15 (0.68 to 1.80) %).
- **Left standing on no way in what is saved, under A** (the build records): 0 pieces in 22 eyes; eyes with one: NONE. Decision D23 would refuse none of these fields.
- **Two comparisons, two meanings.** Against G is what the choice of the order costs. Against D is how the chosen order differs from the pattern as delivered: of its five eyes, in three (6924, 6930, 6935) the part within 1.0 mm is one that the bed-first order lacks as well (section 3, last list), and in two (6701, 6925) it is the part that G holds too.
- **Held against decision D23 (f).** 'Little' stands: at most 0.76 mm in an eye, about 1 % of the superficial bed within 1 mm; 0.05 and 0.08 mm in the mean of 22 eyes. 'None nearer than 0.7 mm' stands (0.73 mm against D, 0.83 mm against G). 'Rarely' and 'one eye of fourteen' do NOT stand: 5 of 22 eyes against G, 5 of 22 against D, 7 of 22 against one or the other; two of the stage's own eyes are among them (6701 and 6702 against G; the stage held A against F, the bed staying, which was not built here).

**The sentence for users** (as the README of a data set could say it):

> Within 1 mm of the fovea the order of the two steps costs little, in about one eye in four: against the order with the bed of the nerve fibre layer first, superficial capillary is missing there in 5 of 22 simulated eyes, at most 0.54 mm in one eye (about 0.6 % of the superficial bed within 1 mm), in parts 0.10 to 0.26 mm across, none of it nearer to the fovea than 0.83 mm. Against the pattern as first delivered it is also 5 of 22 eyes (7 of 22 by one count or the other), at most 0.76 mm (about 1 %), none nearer than 0.73 mm; from 1 mm outward such parts are common (within 1.5 mm in 20 of 22 eyes, about 1 mm of capillary per eye).

In the short form of the task: in 5 of 22 eyes, at most 0.54 mm of capillary, none nearer than 0.83 mm (against the other order); in 5 of 22 eyes, at most 0.76 mm, none nearer than 0.73 mm (against the pattern as delivered); in 7 of 22 eyes by one count or the other.

## 1. One row per eye

| eye | source | G holds, A does not: mm | within 1.0 mm | within 1.5 mm | nearest piece, mm | D holds, A does not: mm | within 1.0 mm | within 1.5 mm | nearest piece, mm | pieces left standing on no way in what is saved, under A (build record) |
|---|---|---|---|---|---|---|---|---|---|---|
| 6701 | built now | 19.89 | 0.07 | 1.88 | 0.97 | 19.98 | 0.07 | 1.62 | 0.97 | 0 |
| 6702 | built now | 11.95 | 0.24 | 1.03 | 0.83 | 8.73 | 0.00 | 0.07 | 1.46 | 0 |
| 6801 | built now | 21.46 | 0.00 | 1.38 | 1.14 | 18.59 | 0.00 | 0.38 | 1.38 | 0 |
| 6802 | the checker's record | 8.06 | 0.00 | 0.00 | 1.94 | 10.90 | 0.00 | 1.26 | 1.25 | 0 |
| 6803 | built now | 21.28 | 0.00 | 2.75 | 1.02 | 20.62 | 0.00 | 2.67 | 1.18 | 0 |
| 6804 | the checker's record | 16.07 | 0.00 | 0.00 | 1.56 | 15.29 | 0.00 | 0.00 | 1.60 | 0 |
| 6921 | built now | 12.13 | 0.00 | 0.68 | 1.19 | 9.10 | 0.00 | 1.09 | 1.19 | 0 |
| 6922 | built now | 15.42 | 0.00 | 0.64 | 1.00 | 12.07 | 0.00 | 0.00 | 1.79 | 0 |
| 6923 | built now | 15.76 | 0.00 | 0.42 | 1.11 | 18.19 | 0.00 | 0.35 | 1.17 | 0 |
| 6924 | built now | 21.40 | 0.00 | 2.82 | 1.02 | 19.15 | 0.09 | 4.79 | 0.97 | 0 |
| 6925 | built now | 13.93 | 0.13 | 1.95 | 0.97 | 11.57 | 0.13 | 1.20 | 0.97 | 0 |
| 6926 | built now | 10.58 | 0.00 | 1.54 | 1.05 | 9.43 | 0.00 | 1.23 | 1.15 | 0 |
| 6927 | built now | 9.83 | 0.00 | 1.96 | 1.21 | 11.32 | 0.00 | 1.46 | 1.34 | 0 |
| 6928 | built now | 20.31 | 0.00 | 0.04 | 1.49 | 21.49 | 0.00 | 0.04 | 1.49 | 0 |
| 6929 | the checker's record | 10.88 | 0.00 | 1.54 | 1.09 | 8.13 | 0.00 | 0.87 | 1.11 | 0 |
| 6930 | built now | 13.96 | 0.54 | 0.95 | 0.89 | 10.87 | 0.74 | 0.84 | 0.73 | 0 |
| 6931 | the checker's record | 8.73 | 0.00 | 0.34 | 1.36 | 14.65 | 0.00 | 1.44 | 1.21 | 0 |
| 6932 | the checker's record | 16.81 | 0.00 | 1.12 | 1.06 | 12.60 | 0.00 | 0.71 | 1.38 | 0 |
| 6933 | built now | 13.27 | 0.06 | 1.30 | 0.97 | 8.41 | 0.00 | 0.67 | 1.38 | 0 |
| 6934 | built now | 15.30 | 0.00 | 0.00 | 1.60 | 13.39 | 0.00 | 0.00 | 1.90 | 0 |
| 6935 | built now | 5.19 | 0.00 | 0.00 | 1.74 | 9.32 | 0.76 | 0.76 | 0.82 | 0 |
| 6936 | built now | 13.99 | 0.00 | 0.87 | 1.25 | 13.74 | 0.00 | 1.77 | 1.15 | 0 |
| **mean (least to most), 22 eyes** | | 14.37 (5.19 to 21.46) | 0.05 (0.00 to 0.54) | 1.05 (0.00 to 2.82) | least 0.83 (eye 6702) | 13.53 (8.13 to 21.49) | 0.08 (0.00 to 0.76) | 1.06 (0.00 to 4.79) | least 0.73 (eye 6930) | 0 in all; eyes with one: none |

## 2. Means, ranges, and how often

| | against G (the bed first) | against D (as delivered) |
|---|---|---|
| superficial bed that A does not hold, mm per 6 mm field: mean (least to most) | 14.37 (5.19 to 21.46) | 13.53 (8.13 to 21.49) |
| as a share of that bed in what is saved, % | 1.21 (0.53 to 1.82) | 1.15 (0.68 to 1.80) |
| in how many parts | 33.7 (17.0 to 48.0) | 27.4 (14.0 to 39.0) |
| eyes with anything within 1.0 mm (middle of a piece) | 5 of 22: [6701, 6702, 6925, 6930, 6933] | 5 of 22: [6701, 6924, 6925, 6930, 6935] |
| eyes whose nearest piece is nearer than 1.0 mm | 5 of 22: [6701, 6702, 6925, 6930, 6933] | 5 of 22: [6701, 6924, 6925, 6930, 6935] |
| the most within 1.0 mm in one eye, mm | 0.54 (eye 6930) | 0.76 (eye 6935) |
| the most as a share of the superficial bed within 1.0 mm, % | 0.57 | 1.06 |
| mean within 1.0 mm over the 22 eyes, mm | 0.048 | 0.082 |
| the nearest piece in any eye, mm from the fovea | 0.83 (eye 6702) | 0.73 (eye 6930) |
| the nearest piece of an eye, mm: mean (least to most) | 1.20 (0.83 to 1.94) | 1.25 (0.73 to 1.90) |
| eyes whose nearest piece is nearer than 0.8 / 0.9 / 1.0 / 1.1 / 1.2 / 1.5 mm | 0 / 2 / 5 / 11 / 14 / 18 of 22 | 1 / 2 / 5 / 5 / 11 / 19 of 22 |
| eyes with anything within 1.5 mm (middle of a piece) | 18 of 22 | 19 of 22 |
| the most within 1.5 mm in one eye, mm | 2.82 (eye 6924) | 4.79 (eye 6924) |
| mean within 1.5 mm over the 22 eyes, mm | 1.05 | 1.06 |

Against either: anything within 1.0 mm in 7 of 22 eyes ([6701, 6702, 6924, 6925, 6930, 6933, 6935]), at most 0.76 mm, the nearest piece 0.73 mm from the fovea; anything within 1.5 mm in 20 of 22 eyes, at most 4.79 mm; nothing within 1.5 mm against either in 2 eyes ([6804, 6934]).

## 3. The eyes with anything within 1 mm: every part, with place and size

Place: the middle of the part (weighted by length), mm from the fovea; +x is towards the nerve head (nasal), +y superior. A part is what hangs together through shared nodes among the pieces that A does not hold. 'Cut at the circle': the same length with every piece cut where it crosses the circle of 1 mm instead of counted whole by its middle. A part that is named against G and against D with the same place and size is one part that both hold.

| eye | against | part at (x, y), mm | where | length of the part, mm | of it within 1.0 mm, mm (cut at the circle) | pieces | across, mm | its nearest piece, mm from the fovea |
|---|---|---|---|---|---|---|---|---|
| 6701 | G (the bed first) | (1.016, 0.106) | nasal | 0.30 | 0.07 (0.08) | 26 | 0.10 | 0.97 |
| 6701 | D (as delivered) | (1.016, 0.106) | nasal | 0.30 | 0.07 (0.08) | 26 | 0.10 | 0.97 |
| 6702 | G (the bed first) | (0.814, -0.217) | nasal | 0.24 | 0.24 (0.24) | 23 | 0.15 | 0.83 |
| 6924 | D (as delivered) | (-0.977, -0.554) | inferior and temporal | 1.19 | 0.09 (0.09) | 112 | 0.33 | 0.97 |
| 6925 | G (the bed first) | (-0.191, 1.075) | superior | 1.04 | 0.13 (0.13) | 98 | 0.26 | 0.97 |
| 6925 | D (as delivered) | (-0.191, 1.075) | superior | 1.04 | 0.13 (0.13) | 98 | 0.26 | 0.97 |
| 6930 | G (the bed first) | (-0.151, -0.931) | inferior | 0.36 | 0.36 (0.36) | 33 | 0.11 | 0.89 |
| 6930 | G (the bed first) | (-1.005, 0.029) | temporal | 0.39 | 0.18 (0.18) | 36 | 0.16 | 0.93 |
| 6930 | D (as delivered) | (0.317, -0.859) | inferior | 0.83 | 0.74 (0.74) | 82 | 0.29 | 0.73 |
| 6933 | G (the bed first) | (1.019, 0.286) | nasal | 0.36 | 0.06 (0.05) | 34 | 0.19 | 0.97 |
| 6935 | D (as delivered) | (0.318, 0.842) | superior | 0.76 | 0.76 (0.76) | 73 | 0.20 | 0.82 |

Per eye, within 1.0 mm by the two rules (middle of the piece / cut at the circle), and as a share of the superficial bed that the state holds within 1.0 mm:

- eye 6701: against G 0.07 / 0.08 mm in 1 part(s) (0.08 % of 90.198 mm), nearest 0.97 mm; against D 0.07 / 0.08 mm in 1 part(s) (0.08 % of 90.198 mm), nearest 0.97 mm
- eye 6702: against G 0.24 / 0.24 mm in 1 part(s) (0.29 % of 84.198 mm), nearest 0.83 mm; against D 0.00 / 0.00 mm in 0 part(s) (0.00 % of 83.954 mm), nearest 1.46 mm
- eye 6924: against G 0.00 / 0.00 mm in 0 part(s) (0.00 % of 86.039 mm), nearest 1.02 mm; against D 0.09 / 0.09 mm in 1 part(s) (0.10 % of 86.125 mm), nearest 0.97 mm
- eye 6925: against G 0.13 / 0.13 mm in 1 part(s) (0.18 % of 72.89 mm), nearest 0.97 mm; against D 0.13 / 0.13 mm in 1 part(s) (0.18 % of 72.968 mm), nearest 0.97 mm
- eye 6930: against G 0.54 / 0.54 mm in 2 part(s) (0.57 % of 94.426 mm), nearest 0.89 mm; against D 0.74 / 0.74 mm in 1 part(s) (0.79 % of 94.629 mm), nearest 0.73 mm
- eye 6933: against G 0.06 / 0.05 mm in 1 part(s) (0.07 % of 87.718 mm), nearest 0.97 mm; against D 0.00 / 0.00 mm in 0 part(s) (0.00 % of 87.657 mm), nearest 1.38 mm
- eye 6935: against G 0.00 / 0.00 mm in 0 part(s) (0.00 % of 70.79 mm), nearest 1.74 mm; against D 0.76 / 0.76 mm in 1 part(s) (1.06 % of 71.551 mm), nearest 0.82 mm

Not asked, from the same records (`cn_take.py` compares every pair): is what D holds and A lacks within 1.0 mm something that G holds? Per eye, mm within 1.0 mm that D holds and G does not / that G holds and D does not / that A holds and G does not / that A holds and D does not:

- eye 6701: 0.00 / 0.00 / 0.00 / 0.00
- eye 6702: 0.00 / 0.24 / 0.00 / 0.00
- eye 6801: 0.07 / 0.00 / 0.07 / 0.00
- eye 6802: 0.13 / 0.00 / 0.13 / 0.00
- eye 6923: 0.08 / 0.00 / 0.08 / 0.00
- eye 6924: 0.09 / 0.00 / 0.00 / 0.00
- eye 6925: 0.08 / 0.00 / 0.08 / 0.00
- eye 6930: 0.74 / 0.54 / 0.00 / 0.00
- eye 6933: 0.00 / 0.06 / 0.00 / 0.00
- eye 6935: 0.76 / 0.00 / 0.00 / 0.00

## 4. Left standing on no way (decision D23 refuses a field with one)

From the build record of A (`wiring.left_standing_on_no_way_in_what_is_saved`): 0 pieces in the 22 eyes; eyes with one: NONE. In the built box under A (what is saved and the halo of 1.0 mm around it, `left_standing_on_no_way_in_the_built_box`): eyes with a vessel left: none. The bed's own check after it is laid (`nfl_check`: pieces of the bed, of links and ties, or of the other beds on no way in what is saved), under A: eyes with one: none. Not asked, for comparison: under G eyes with a piece left in what is saved: none; under D (the delivered bound of 0.5 mm; pieces by eye): {6701: 125, 6931: 280, 6935: 48}, mm by bed {6701: {'1': 1.4227}, 6931: {'1': 2.9086, '2': 0.06, '4': 0.0017}, 6935: {'1': 0.26, '2': 0.2142, '4': 0.0}}. In these eyes a part of what D holds and A does not is the delivered pattern's own fault (vessels on no way that its bound of 0.5 mm left standing); the records do not say where they lie.

## 5. My builds beside the outside checker's records

- eye 6930: the same bytes in the three files of the three states (md5 of my build against the md5 in the checker's build record, both with hash seed 0): YES; the same numbers from `cn_take.py`: YES (mine / the checker's: G not A: total_mm 13.9583 / 13.9583, within_1mm_mm 0.5426 / 0.5426, within_1_5mm_mm 0.9456 / 0.9456, nearest_mm 0.8912 / 0.8912, parts 32 / 32; D not A: total_mm 10.8697 / 10.8697, within_1mm_mm 0.7449 / 0.7449, within_1_5mm_mm 0.8445 / 0.8445, nearest_mm 0.7291 / 0.7291, parts 23 / 23).

## 6. What is kept for the recount

The 6 mm field at the fovea of three eyes in the three states, as networks of the exchange format in `octa/round3/both/count22/keep/` (prefix `STATE_eEYE_f6`; four files each: `_nodes.parquet`, `_segments.parquet`, `_layers.npz`, `.json`; 204 MB in all): eyes 6930, 6934 and 6935.

- **eye 6930** (asked for): the eye of the outside checker's finding; the most within 1.0 mm against G (0.54 mm) and the nearest piece of all 22 eyes (0.73 mm, against D).
- **eye 6934**: nothing is taken within 1.5 mm, against G or against D (the nearest pieces lie 1.60 and 1.90 mm from the fovea). The first such eye among those built here; eye 6804 is the other one of the 22.
- **eye 6935** (my choice): the most within 1.0 mm of all 22 eyes, and against D only (0.76 mm in one part, 0.82 mm from the fovea), while against G nothing lies within 1.5 mm. It is the eye in which the two comparisons differ most, and the delivered pattern itself leaves 48 pieces standing on no way in it (section 4).

The kept data files have the md5 that their build records hold (27 files checked), and `cn_take.py` run on them again gives the records of `rec/take/` byte for byte (three eyes; `work/recount/`). To count one of them again with the code used here (one process, about ten seconds):

    M=<scratchpad>/octa/round3/both/count22
    ( ulimit -v 4000000; PROTO=$M/code $M/py.sh $M/code/cn_take.py OUT.json D=$M/keep/D_e6930_f6 A=$M/keep/A_e6930_f6 G=$M/keep/G_e6930_f6 )

The networks of the other fourteen eyes that were built here were deleted when their rows were written (`rec/build/*.dropped`). Each can be made again with `code/c22_queue.sh EYE` after its records in `rec/take`, `rec/parts` and `rec/build` are moved away; the bytes come out the same (section 5: eye 6930 here and two hours earlier in the checker's folder).

## 7. The code: what is the outside checker's, every line that was changed, and what is mine

- **As the outside checker wrote them, byte for byte** (md5 in `work/code_md5_of_the_checker.txt`): `code/cn_take.py`, `code/cn_lib.py`, `code/build_one.py`.
- **Changed, paths and the two limits of this task, nothing else:**
  - `py.sh`, line 2 (a comment) and line 4 (`PYTHONPATH`): `check_numbers` became `count22`, so that the probe copy that runs is `count22/proto`.
  - `code/qlib.sh`, line 1 (a comment) and line 2 (`export M=`): `check_numbers` became `count22`; line 6 (`jrun`, the line that every build runs under): `ulimit -v 4000000` became `ulimit -v 6000000` and `timeout 900` became `timeout 300`, the limits that this task sets for a build.
- **Not used:** the checker's `q_eye.sh` and `q_main.sh`: they also build the 3 mm fields and run the holes and the blood. In their place `code/c22_queue.sh`, mine: the same steps in the same order for the 6 mm field only (the three builds through `build` of `qlib.sh`; `cn_take.py` through `q_eye.sh`'s own line `mrun`, copied unchanged; `drop`), and the keeping of three eyes.
- **Mine:** `code/c22_parts.py` (every part with its place, and its length within 1.0 and 1.5 mm; `cn_take.py` keeps the six largest parts and the nearest; the pieces are chosen through `cn_lib` exactly as `cn_take.py` chooses them, and `c22_table.py` holds its four totals against `cn_take.py`'s: the same in all 17 eyes), `code/c22_table.py` with this text (the table and `records.json`).
- **The probe:** `count22/proto` is a copy of `check_numbers/proto` made with `cp`: 25 files, every `.py` with the md5 of `check_numbers/work/probe_md5.txt` and of `judge/proto` (`work/probe_md5.txt`). It was run, not read: I opened neither `nfl.py` nor `assemble.py` nor the mended bed's `design.md`, not even by a search. Of the copy I read `grow.py` and `eyes.py` only (where the cache of grown eyes is).
- **The grown eyes:** `count22/cache/eyeEYE.pkl` are links to the files of the removal judge's cache (`octa/round3/dead/judge/cache`, for six eyes the cache that it links to); nothing was written through them. Their md5 are in `work/eyes_md5.txt`; the six that the outside checker copied have the same md5 in its folder.
- **The builds:** 51 builds of mine are in the table (17 eyes in three states), one at a time under one lock, nice 15, one thread, hash seed 0, each under `( ulimit -v 6000000; timeout 300 )`: 25 s (20 to 31) per build, peak memory 679 MB (604 to 761). None failed; none was repeated. Free disk was 9.3 GB before the first build and 8.9 GB at the end with the three kept eyes, and stayed above 8.8 GB in between (as `df -BM` counts).

## 8. Limits, and what was not done

- **Five eyes are the outside checker's records, not built again** (6929, 6802, 6804, 6931, 6932): they hold every number asked. For them the list of all parts and the lengths "cut at the circle" do not exist; none is needed within 1.0 mm, because in each of them the nearest piece lies beyond 1.0 mm (1.06 to 1.94 mm against G, 1.11 to 1.60 mm against D), so no point of any piece is inside the circle. Eye 6930 was built again because its networks had to be kept; it gave the checker's bytes and numbers.
- **"Within" is by the middle of a piece** (the checker's rule). With every piece cut at the circle instead, the lengths within 1.0 mm move by 0.01 mm at the most, and the same seven eyes have something there; no eye changes sides.
- **1.0 mm is not a line that the pattern knows.** The nearest piece that A lacks lies between 0.73 and 1.94 mm from the fovea over the 22 eyes; six eyes have theirs between 1.00 and 1.10 mm against G. A piece reaches within 1.1 mm in 11 of 22 eyes against G, where it is 5 at 1.0 mm (against D: 5 and 5; section 2).
- **What is "taken" depends on what A is held against.** Against G it is what the choice of the order costs. Against D it also holds what both orders lack (eye 6935: all of its 0.76 mm; eye 6930: all of its 0.74 mm; eye 6924) and, in eyes 6701, 6931 and 6935, vessels that the delivered pattern left standing on no way. I did not look for where those lie.
- **The 6 mm field at the fovea only**, in what is saved. No 3 mm field, no other bed than the superficial one, no holes, no blood: not asked.
- **Why the stage's sentence was wrong was not looked into.** Its log has one line on it (`judge/log.md`, under "THE HOLES WITH EIGHT EYES"): within 1 mm of the fovea the superficial bed is the same under D, A and F "on the graph (the same number of spaces, the same mean area, the same largest)". By my reading the sentence rests on those closed spaces and not on a comparison of pieces; I did not check that. Two of the eyes that it measured, 6701 and 6702, are among the seven here (0.07 and 0.24 mm against G; the stage held A against F, the bed staying, which I did not build).
- **Slips of mine, said here:** once a file of checksums stood in `/dev/shm` for a second (outside my folder; removed in the same command), and twice a Python of under a second ran beside a build (once to read a record of the checker, once an empty script). Nothing else was written outside `count22/` (checked at the end: no file changed in the folders that my runs read), and no process that is not mine was touched.
- **Time:** about 40 minutes of the ninety (17:48 to 18:28 UTC); the 51 builds and the 34 counts ran from 17:53 to 18:18, one process at a time.

