# code/ of octa/forms: real layouts through the instrument with exchangeable forms

Run everything with `./run.sh SCRIPT ARGS` (nice 15, one thread, `python -I -B`: the scripts open downloaded
pictures). One job at a time.

| File | What |
|---|---|
| `forms.py` | the tool: `Form`, `Looks`, `Display`, `Layout`; `layout_scene`, `network_scene`, `acquire`, `render_layout`, `unit_v`, `candidates` |
| `ref/octa_render_v1.py`, `ref/octa_render_v2.py` | fixed copies of the renderer (version 1 snapshot md5 11dfbbeb; version 2 as of 18:19, md5 07f75f0f); `forms.py` is built on the second |
| `test_forms.py quick` / `full` | the proof of the build (version 1's "all", version 2's "vl", element for element) and tests of what is new -> `out/test_forms_<mode>.json` |
| `splits.py` | the fit and check parts, written once before any fit -> `out/splits.json` |
| `layouts.py SET` | hand and tracer layouts of a set -> `out/layouts/SET/`, for ROSE-1 `octa/restricted/forms/layouts/rose1/`; `out/layouts_SET.json` (numbers) |
| `stats.py` | the statistics of a picture, one code for real and rendered; display-dependent ones at equal length of line |
| `test_layouts.py` | planted answers for layouts and statistics -> `out/test_layouts.json` |
| `cases.py` | the planted cases (forms and changes of a layout), the display per export |
| `match_b.py` | the overlap constant at which I1 gives a capillary the brightness D17 gives it -> `out/matched_b.json` |
| `run_real.py SET` | statistics of the real pictures -> `out/real__SET.jsonl` |
| `run_planted.py SET KIND` | the planted cases rendered and measured -> `out/planted__SET__KIND.jsonl` |
| `tell_apart.py SET KIND` | what the pictures can tell apart -> `out/tell_apart__SET__KIND.md`, `.json` |
| `first_look.py SET KIND` / `table` / `sheet` | the three candidate forms at their start values beside the real pictures -> `out/first_look__SET__KIND.jsonl`, `out/first_look.md`, `sheets/first_look.png` |
| `blind.py SET KIND` | a blind return of planted forms: which grid cells no statistic rejects -> `out/blind__SET__KIND.md`, `.json` |
| `edge_check.py` | blur or lumen: the edge of wide vessels on OCTAGON under more blur and under wider thin lines -> `out/edge_check.json` |
| `rose_stroke.py` | what a ROSE-1 stroke marked by area says of the vessel under it (numbers only) -> `out/rose_stroke.json` |
| `width_lumens.py curve` / `test` / `apply SET KIND` | lumens of traced stretches from the width of their own ridge: the curve, the test on planted lumens, the layouts of the kind KIND_w |
| `queue2.sh`, `queue3.sh` | the queues of the evening, one job after the other |
| `run.sh` | the interpreter line |

Tests: `./run.sh test_forms.py quick` (4 min), `./run.sh test_forms.py full` (10 min), `./run.sh test_layouts.py` (15 s; needs the Giarratano layouts).
