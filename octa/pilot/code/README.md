# Pilot sets: how to make everything again

Everything under `pilot/` is made by the scripts of this folder from three things that are only read:
the package, the five prototypes (copied here unchanged: `proto/`, sha256 of every file in
`proto_sha256_at_copy.txt`) and, for three measurements and two sheets, the real data sets. What each
set is, the label rules, the fractions and the problems: `../sets.md`. The trail of the work:
`../log.md`.

The package is a snapshot of the repository at commit c632059, `package_c632059/src`, made with

    git -C /home/user/vivarium_eye_vessels archive c632059 src | tar -x -C package_c632059

It is pinned because the working tree of the repository changed during the pilot and the growth
prototype does not run on the later commit (`../sets.md`, section 2). `py.sh` puts the snapshot on the
import path; to use another commit, make another snapshot and change the one line of `py.sh`.

    ./run_all.sh            # all stages; one process at a time; every stage skips what exists
    ./run_all.sh 3 5        # stages 3 to 5 only
    PHYSICS_NETWORKS="units growth" ./run_all.sh 5 5    # stage 5 for the named networks only

On the machine of the pilot (four shared cores, load 3 to 11 from other jobs) the stages took 4.4 hours
of wall time and 3.6 hours of CPU time together: eyes 7 minutes, networks 33, export renders 56,
response tables 6, physics renders 2 h 45 min, the rest 2 minutes. Where a command may run for two hours
at most, run stage 5 in two parts (as above). Peak memory of any process: 1.3 GB. Interpreter:
`/opt/vev/bin/python` (Python 3.11, numpy 2.4, scipy 1.16, pandas 3.1, Pillow 13). `py.sh` sets the
import path for the stages that need the package and holds every numerical library to one thread.

| stage | script | what it does | writes |
|---|---|---|---|
| 1 | `01_grow_eyes.py` | grows the eyes of seeds 6001 to 6032 (`plexus.run`, `network.vessel_network`) | `work/eyes/eye<seed>.pkl` |
| 2 | `02_build_networks.py NETWORK SEED...` | the 3 x 3 mm field at the fovea by one capillary prototype with its default parameters and its own margin; `trees` and `meshnotwigs` are the two ablations | `work/networks/NETWORK/e<seed>*` (interchange format and the layer boundaries of the eye) |
| 3 | `04_render_export.py render NETWORK SEED...` (run with `python -I -B`) | four randomised acquisitions per eye through the instrument prototype "export"; labels | `sets/NETWORK_export_svc`, `sets/NETWORK_export_dvc` |
| 4 | `03_render_physics.py responses` | the response tables that the labels of the instrument prototype "physics" need, one per sampled preset | `work/physics_responses/` |
| 5 | `03_render_physics.py render NETWORK SEED...` | four randomised acquisitions per eye through the instrument prototype "physics"; labels | `sets/NETWORK_physics_svc`, `sets/NETWORK_physics_dvc` |
| 6 | `05_finish_sets.py` | `meta.json` of every complete set; label fractions | `sets/*/meta.json`, `work/fractions.json`, `work/fractions.md` |
| 7 | `06_check_sets.sh` | the harness's own check of every set (`evaluate_simulated.py --check-only`) | `work/check/` |
| 8 | `07_sheets.py instruments / giarratano / random` | the sheets | `sheets/` |

Shared code: `common.py` (paths, seeds, names, the acquisition seed, the mirror rule),
`label_rules.py` (the layer boundaries of an eye as each instrument needs them; the two label rules
of the pilot; the drawer of centre lines and strokes), `physics_tables.py` (the sampler and the
response tables of the thin-volume instrument).

Checks and measurements that are not part of the chain:

| script | what it shows |
|---|---|
| `measure_real_labels.py OUT.json` (harness's interpreter, `-I -B`) | what the real labels mark: stroke widths of OCTA-500 and ROSE-1, line lengths, the reach of the ROSE-1 deep ring. Numbers only: `work/real_labels.json` |
| `04_render_export.py verify NETWORK SEED` | slabs in the scene against the eye's layer model; the pilot's use of the prototype's label code against `labels.labels`; registration of every label on the picture, with and without displaced B-scans |
| `03_render_physics.py verify NETWORK SEED` | pictures with the kept lumen against the prototype alone (bit for bit); the pilot's use of the label code against `labels.make`; slabs; registration |
| `physics_table_check.py SEED` | the response table from a small calibration field against the prototype's full-field table |
| `package_check.py` | the eye and the networks under the snapshot of the package against the ones made before it |
| `label_registration_check.py` | where every label of every set lies on its picture, to a fraction of a pixel; which pictures fail the whole-pixel test and what their acquisition drew: `work/label_registration.json` |
| `all_by_region.py` | `labels/all` by region of 91 x 91 px (at the fovea, beside it) against the Giarratano regions of the same kind: `work/all_by_region.json` |
| `08_summary.py` | time, memory and disk from the records: `work/summary.json` |
| `09_report_rows.py` | one row per set (fractions beside the real ones, the harness's verdict): `work/report_rows.json` |
| `07_sheets.py rose` | simulated pictures and labels beside ROSE-1. It shows ROSE images and writes only under `restricted/_sheets/pilot/` |

Scripts without the package are run as `/opt/vev/bin/python -I -B SCRIPT` (no bytecode is written, the
environment is ignored); `measure_real_labels.py` with the harness's interpreter, because it uses the
harness's loaders.

Rules that the scripts keep: nothing is written outside `pilot/` (and `restricted/_sheets/pilot/` for
the one restricted sheet); no file of a prototype, of the harness or of the repository is changed; no
ROSE image or label is copied; one process at a time.

`work/` (eyes, networks, records, logs) is not needed to use the sets. `work/eyes` and `work/networks`
are large (0.35 and 1.6 GB for the 32 eyes) and were removed when the sets were finished, but for seed
6001, which the `verify` runs use; stages 1 and 2 make the rest again in 40 minutes, and the later
stages skip every sample whose pictures exist. `work/records` (one JSON per eye, network and
acquisition: what the sampler drew, fractions, time, memory), `work/logs`, `work/check` and
`work/physics_responses` stay.
