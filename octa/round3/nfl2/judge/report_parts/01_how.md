## 1. What was measured, on what, and how

- **Who.** I am the second judge of the mended bed. I did not build it. I am an AI model; where I judge a picture, that
  is an AI vision model's look and is said so. The first judge of the first rebuild (`round3/nfl/judge`) and anatomy
  judge B of round 3 (`round3/judging/anatomy_b`) are other sessions; their code is used unchanged and their numbers are
  named as theirs.
- **Code.** `code/` is a byte copy of the first judge's `code/` (which holds judge B's code byte for byte): of its 106
  files 101 have the first judge's md5 at the end of this judging; the five that differ are wrappers (`env.sh`, `build.sh`, `jrun.sh`,
  `jpic.sh`, `jq_grow.sh`), in which I set this folder and a limit of memory (3 GB of address space) and of time per
  process. Their definitions are applied unchanged: `measure_net.py`, `same_tissue.py`, `flow_solve.py`,
  `build_one.py`, `r2wiring.py` (judge B); `jm_bed.py`, `jm_ends.py`, `jm_through.py`, `jm_head.py`, `jm_other.py`,
  `jm_expect.py`, `jm_wiring3.py`, `jm_saved_wiring.py`, `jm_probe_build.py` (the first judge); `pictures/pic_measure.py`
  (judge B). Written by me, each named where its numbers stand: `jw_own.py` (my own count of ways, with a self-test),
  `jw_revived.py`, `jw_ties.py`, `jw_tips.py`, `jw_ladder.py` (with a self-test), `jw_bedbed.py`, `jw_overlap.py`,
  `jw_slivers.py`, `jw_stack.py`, `jw_faces.py`, `jw_faces2.py`, the two probe builders `jw_probe_thin.py` and
  `jw_probe_nfl.py`, the collectors `jc_*.py`, the picture scripts `pictures/jp_*.py`, the queues `q*.sh`.
- **The prototype.** `build/nfl2/proto` is a byte copy of the builder's `proto/` (md5 of `nfl.py` 51768745..., the one
  the builder's text names; equal to the builder's `work/steps/proto_final2`). `build/nfl1/proto` is the first rebuild's, `build/before/proto`
  the delivered refined prototype with round 1's bed, `build/step2a/proto` the builder's step "wall in space alone".
  Nothing of the builder's, of the judges' folders, of the specifications or of the repository was changed.
- **My builds are the delivered networks byte for byte.** The fourteen delivered fields, each built here in a fresh
  process under a hash seed of my own: 14 of 14 with the md5 of the delivered node table, segment table and layer file.
  Every "mended" number below is of a network built here; the delivered files stand in for my builds only where the md5
  is the same.
- **Eyes.** Development eyes 6001 to 6008. Judging eyes: 6101 to 6104 and 6701, 6702 (the first judge's), and 6801 to
  6804, which no file under `octa/` named before this judging and which were grown here by the pinned engine. Eighteen
  eyes.
- **Fields built with the mended prototype** (BUILDS_COUNT builds; the tables of a field are deleted when it is
  measured, its record and description stay under `nets/`): 3 mm at the fovea of all eighteen eyes; 6 mm at the fovea of
  twelve (the first judge's twelve); 4 mm about (0.5, 0), which holds the window at 2 mm nasal, of fourteen; an odd 3 mm
  field about (0.137, -0.291) of twelve; the dense nasal 3 mm field about (1.45, 0.45) of six; the disc field (4.5 mm
  about the nerve head) of eyes 6001 to 6004 and 6801 to 6804; a 3 mm field moved onto the head of seven eyes; on six
  heads two 3 mm fields whose edge cuts the head (one 0.2 mm inside its centre, one at its lower edge) and a 6 mm field
  beside the head; halos of 0.2, 0.4, 0.6, 0.8 and 1.5 mm on eight fields and of 0.2 to 1.5 mm on a ninth; five 3 mm
  fields at and beyond the edge of the finely meshed tissue (the one beyond it does not build); a 12 mm field as four
  tiles of 6 mm; second builds under other hash seeds; pairs for the cost. Besides: 12 builds with the refined
  prototype, 2 with the first rebuild's, 3 with the builder's step, 34 probes.
- **A probe is never a model.** Networks changed for a test are under `nets/probe_*` and are called PROBE wherever they
  are shown or counted: no bed at all (`probe_no_bed0`); the switch revive off (`probe_revive_off`); two statements of
  the amended text built as the text has them (`probe_text`, `probe_text3`); the drawn table without its thinnest twigs
  (`probe_thin12`, `probe_thin15`). The first rebuild (`nets/nfl1`), the refined prototype (`nets/before`) and the
  builder's step (`nets/step2a`) are other people's models built here for comparison.
- **Pictures.** Eyes 6001 to 6004 with round 1's bed, the first rebuild and the mended bed through `round3/render_v1`
  (unchanged), `triton_3mm` and `plex_3mm`, form "all", noise seeds 1 and 2; judge B's `pic_measure.py`; the real side
  is judge B's own measurement files of 36 OCTAGON and 37 AROMA scans, numbers only. The harness of the macula study
  (`octa/macula/harness`, unchanged, quick mode: AngioVue 3 mm); its real values are numbers of the ROSE-1 training
  folders. No ROSE image was opened; no tracing; OCTA-500 not at all. No sheet named for the owner holds a real scan;
  my sheets with real crops are named `with_real_...`.
- **The machine.** One process of mine at a time through one lock, nice 15, one thread, 3 GB of address space and a
  limit of time per process, every queue resumable, no torch. No process of mine hit a limit; none went above 2 GB
  (heaviest build HEAVIEST_MB MB; the heaviest measuring script on a 6 mm field, my own count of ways, 729 MB, metered at the end). The coordinator's note of 05:15 was read at the start; I looked for others about
  every half hour and there was none.
- **Two mistakes of mine, both found and mended, both in the log.** (1) My own count of ways first drew all nodes of the
  drawn arteries into one node; it found dead pieces where judge B's rows have none; mended, and the wrong reading
  kept as a named stricter count. (2) The wrapper of my queues logged "exit 0" for every measuring step, because it read
  the clock before the status; found when two steps of one queue had failed. I then searched every queue log for a
  traceback or a kill (none but those two) and checked that every logged step left its output file; the two steps were
  run again.
