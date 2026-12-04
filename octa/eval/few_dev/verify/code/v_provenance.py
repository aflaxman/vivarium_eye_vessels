"""Independent check, part 2: what the code, the addendum and the 16 starts are. No PyTorch.

- the code that the records name (SHA-256 of 12 files) against the files as they lie there now; file times
- the addendum: its time against the first record
- every start: its weight file (time, SHA-256), the record of the run that trained it (what it was trained on),
  the folder of its simulated set (meta.json; number of pictures; are there second trainings)
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402


def ts(x: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(x))


def main() -> None:
    out: dict = {}
    recs = c.load_records()
    any_rec = next(iter(recs.values()))
    code = any_rec["code_sha256"]
    now = {"few_dev": {f: c.sha256(c.FEW / "code" / f) for f in code["few_dev"]}, "harness": {f: c.sha256(c.EVAL / "code" / f) for f in code["harness"]}}
    out["code_files_named_by_the_records"] = {k: sorted(v) for k, v in code.items()}
    out["code_now_equals_the_records"] = now == code and all(r["code_sha256"] == code for r in recs.values())
    times = {}
    for group, folder in (("few_dev", c.FEW / "code"), ("harness", c.EVAL / "code")):
        for f in code[group]:
            st = os.stat(folder / f)
            times[f"{group}/{f}"] = {"mtime": ts(st.st_mtime), "ctime": ts(st.st_ctime)}
    out["code_file_times"] = times
    st = os.stat(c.ADDENDUM)
    first = min(r["written_utc"] for r in recs.values())
    started = min(r["started_utc"] for r in recs.values())
    out["addendum"] = {"mtime": ts(st.st_mtime), "ctime": ts(st.st_ctime), "sha256_now": c.sha256(c.ADDENDUM), "first_record_started_utc": started, "first_record_written_utc": first,
                       "changed_after_the_first_record": ts(max(st.st_mtime, st.st_ctime)) > started}
    out["latest_code_time"] = max(max(v["mtime"], v["ctime"]) for v in times.values())
    out["code_changed_after_the_first_record_started"] = out["latest_code_time"] > started
    # other files of few_dev/code and their times (which were written after the queue started)
    out["other_code_files"] = {p.name: ts(p.stat().st_mtime) for p in sorted((c.FEW / "code").glob("*.py")) if p.name not in code["few_dev"]}

    plan = c.plan_block()
    starts = []
    for t in c.TESTS:
        for i in c.INITS[t][1:]:
            w = c.EVAL / "weights" / f"{i}__{t}__unet__s0.pt"
            stw = os.stat(w)
            row = {"test": t, "init": i, "weights": w.name, "weights_mtime": ts(stw.st_mtime), "weights_ctime": ts(stw.st_ctime), "bytes": stw.st_size,
                   "sha256_is_the_addendums": c.sha256(w) == plan["weights_sha256"][t][i]}
            dev = c.EVAL / "runs_dev" / f"dev__sim__{i}__{t}__unet__s0.json"
            tst = c.EVAL / "runs" / f"sim__{i}__{t}__unet__s0.json"
            row["dev_record_exists"] = dev.exists()
            row["test_mode_record_exists"] = tst.exists()  # only its presence and its header are read here, never a test image
            d = json.loads(dev.read_text())
            trained_by = d if d.get("weights_from_run") is None else (json.loads(tst.read_text()) if tst.exists() else None)
            row["dev_record"] = {k: d.get(k) for k in ("stage", "train_source", "select_on", "scored_on", "sim_tag", "sim_folder", "sim_name", "sim_role", "sim_policy", "sim_fingerprint",
                                                       "n_train", "n_select", "steps", "lr", "seed", "crop", "threshold", "written", "weights_from_run", "train_time_s", "warnings", "sim_label_fraction")}
            if trained_by is not None:
                row["trained_by_record"] = {k: trained_by.get(k) for k in ("name", "stage", "train_source", "sim_folder", "sim_name", "n_train", "n_select", "steps", "lr", "seed", "written", "train_time_s",
                                                                            "sim_fingerprint")}
                # the weight file is written just before its record: its time must lie at or just before the record's
                row["weights_time_minus_record_written_s"] = None
                try:
                    wr = time.mktime(time.strptime(trained_by["written"], "%Y-%m-%d %H:%M:%S"))  # the harness writes local time; the machine's clock is UTC
                    row["weights_time_minus_record_written_s"] = round(stw.st_mtime - (wr - time.timezone), 1)
                except Exception as exc:  # noqa: BLE001
                    row["weights_time_note"] = str(exc)
            folder = Path(d["sim_folder"])
            row["sim_folder_exists"] = folder.exists()
            if folder.exists():
                meta = json.loads((folder / "meta.json").read_text())
                row["meta"] = {k: meta.get(k) for k in ("layout", "name", "pixel_size_um", "device", "slab", "role")}
                row["meta_labels"] = meta.get("labels")
                row["meta_other_keys"] = sorted(set(meta) - {"layout", "name", "pixel_size_um", "device", "slab", "role", "labels"})
                row["n_images"] = len(list((folder / "images").glob("*.png")))
            row["other_seeds_saved"] = sorted(p.name for p in (c.EVAL / "weights").glob(f"{i}__{t}__unet__s*.pt") if p.name != w.name)
            starts.append(row)
    out["starts"] = starts
    (c.OUT / "provenance.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "starts"}, indent=1))
    for r in starts:
        d = r["dev_record"]
        print(f"\n{r['test']:11s} {r['init']:20s} weights {r['weights_mtime']} sha_ok {r['sha256_is_the_addendums']} | dev record: {d['stage']}, '{d['train_source']}', written {d['written']}, "
              f"weights_from_run {d['weights_from_run']}, n_train {d['n_train']}+{d['n_select']}, steps {d['steps']}, seed {d['seed']}, thr {d['threshold']}")
        if "trained_by_record" in r:
            tb = r["trained_by_record"]
            print(f"   trained by {tb['name']} ({tb['stage']}; '{tb['train_source']}'; written {tb['written']}; train {tb['train_time_s']:.0f} s); weights time minus that record's: {r.get('weights_time_minus_record_written_s')} s")
        print(f"   set: {d['sim_folder'].replace(str(c.OCTA), '')} (exists {r['sim_folder_exists']}; {r.get('n_images')} pictures; meta {r.get('meta')}; other keys {r.get('meta_other_keys')})")
        for k, v in (r.get("meta_labels") or {}).items():
            print(f"      label {k}: {str(v)[:400]}")
        print(f"   other seeds saved: {r['other_seeds_saved']}")


if __name__ == "__main__":
    main()
