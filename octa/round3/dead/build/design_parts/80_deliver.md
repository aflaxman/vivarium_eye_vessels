## 8. What is delivered, and one command for any other field (task 6)

- **The mended copy**: `octa/round3/dead/build/proto/` (its `README.txt` begins with what differs from the prototype).
- **Networks for the judge**, built by the frozen copy (no bed of the nerve fibre layer; bound 1.0 mm), exchange
  format version 1, four files each (`_nodes.parquet`, `_segments.parquet`, `_layers.npz`, `.json`), in
  `octa/round3/dead/build/networks/`: `eye6001_3mm_fovea`, `eye6001_6mm_fovea`, and the same for eyes 6002, 6003 and
  6004. The segment table has one column more than the prototype's (`mended`, 0 in every row).
- **Any other field, one command** (from `octa/round3/dead/build/`; `py.sh` puts the copy, the pinned engine and the
  kit on the path, one thread, nice 15):

      ./py.sh -c "import assemble as A; A.make(6005, (0.5, 0.0), 4.0, 0.4, prefix='/some/dir/eye6005_4mm')"

  `A.make(seed, centre, side, margin=0.4, prefix=None, params=None, flow=False, halo=None)`, as in the prototype.
  An eye that is not in `build/cache/` is grown first with the pinned engine. Variants by `params`:
  `{"bed0": "before", "dead_wide": "leave"}` builds the delivered prototype's network; `{"dead_wide": "leave"}` the
  order alone (no bed 0, bound 0.5 mm); `{"bed0": "before"}` the other order (round 1's bed in the graph, bound 1.0
  mm). The judging eyes were not built or looked at by me.
- **The amended text**: `octa/round3/dead/build/spec_step11_amended.md`.
- **Records**: `census/` (task 1), `why2/` and `why/` (task 2, with the drawings), `cand/`, `caseflow/`, `look/` (task
  3), `full/`, `rules/`, `rows/` (task 4), `gaps/` (the gaps, with the drawings), `order/` (blood in what the order
  takes; the other order), `work/` (logs and tables), `code/` (every tool and queue), `log.md`.
