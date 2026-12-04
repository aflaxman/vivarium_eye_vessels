"""Pictures of the networks before and after, by the fixed renderer of round 3 and the picture measures of judge B.

    pic.py render WHICH SEED      WHICH = now | before: both devices (triton_3mm, plex_3mm), forms "all" and "loss", noise
                                  seed 1; superficial and deep slab as 8-bit PNG -> work/renders/  (resumable)
    pic.py measure                every render of work/renders that is not measured -> work/pictures/measured.jsonl
    pic.py table                  work/pictures/table.json: before and now per eye, the real scans beside (the judge's files)
    pic.py sheet DEVICE SEED...   sheets/look_<device>.png: a real scan, before, now; forms all and loss; superficial slab

Mine (the builder's) is only this wrapper. The renderer is octa/round3/render_v1/octa_render.py and the measures are
judging/anatomy_b/pictures/pic_measure.py (`measure`, `at_length`, `at_length_main`), both imported from where they lie,
unchanged; nothing is written into their folders. The real scans are OCTAGON healthy eyes (Topcon Triton) and AROMA
scans graded Good (Zeiss PLEX Elite), read through the judge's `real_items`; no ROSE picture is opened and no file name
of a real scan is written."""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
B = HERE.parent
OCTA = B.parents[2]
JUDGE = OCTA / "round3" / "judging" / "anatomy_b" / "pictures"
RENDERS = HERE / "renders"
OUT = HERE / "pictures"
DEVICES = ("triton_3mm", "plex_3mm")
FORMS = ("all", "loss")
mode, args = sys.argv[1], sys.argv[2:]
sys.argv = sys.argv[:1]


def prefix_of(which: str, seed: int) -> Path:
    return (B / "networks" if which == "now" else OCTA / "round3" / "combined" / "networks") / f"eye{seed}_3mm_fovea"


if mode == "render":
    from PIL import Image

    sys.path.insert(0, str(OCTA / "round3" / "render_v1"))
    import octa_render as R

    which, seed = args[0], int(args[1])
    RENDERS.mkdir(exist_ok=True)
    net = None
    for device in DEVICES:
        if all((RENDERS / f"{which}_{seed}__{device}__{form}__record.json").exists() for form in FORMS):
            continue
        start = time.time()
        if net is None:
            net = R.load_network(str(prefix_of(which, seed)))
        scene = R.build_scene(net, device)
        for form in FORMS:
            shot = R.render(scene, seed=1, form=form)
            name = f"{which}_{seed}__{device}__{form}"
            for slab in ("superficial", "deep"):
                Image.fromarray(shot.images[slab]).save(RENDERS / f"{name}__{slab}.png")
            (RENDERS / f"{name}__record.json").write_text(json.dumps(dict(which=which, seed=seed, device=device, form=form, noise_seed=1, prefix=str(prefix_of(which, seed)),
                                                                          seconds=round(time.time() - start, 1))) + "\n")
        print(time.strftime("%H:%M:%S", time.gmtime()), which, seed, device, f"{time.time() - start:.0f} s", flush=True)
        del scene
elif mode == "measure":
    sys.path.insert(0, str(JUDGE))
    import pic_measure as pm

    OUT.mkdir(exist_ok=True)
    path = OUT / "measured.jsonl"
    have = {json.loads(line)["key"] for line in path.read_text().splitlines()} if path.exists() else set()
    only = set(args)
    with path.open("a") as handle:
        for record in sorted(RENDERS.glob("*__record.json")):
            key = record.name.replace("__record.json", "")
            info = json.loads(record.read_text())
            if key in have or (only and info["form"] not in only and info["which"] not in only):
                continue
            start = time.time()
            pictures = {slab: pm.rd.read_grey(RENDERS / f"{key}__{slab}.png") for slab in ("superficial", "deep")}
            m = pm.measure(pictures, pm.rd.UM[info["device"]], info["device"])
            handle.write(json.dumps(dict(key=key, which=info["which"], seed=info["seed"], device=info["device"], form=info["form"], slabs=m), default=float) + "\n")
            handle.flush()
            print(time.strftime("%H:%M:%S", time.gmtime()), key, f"{time.time() - start:.0f} s", flush=True)
elif mode == "table":
    sys.path.insert(0, str(JUDGE))
    import pic_measure as pm

    def cut(m, name, c):
        cuts = m.get("cuts")
        if cuts is None or m.get(name) is None:
            return None
        i = [k for k, v in enumerate(cuts) if abs(v - c) < 1e-9]
        return m[name][i[0]] if i else None

    Q = {
        "closed share of the dark ground at the cut that leaves 15 mm/mm2 of line": lambda m: pm.at_length(m, 15.0, "cc_closed"),
        "cut that leaves 15 mm/mm2 of line (W)": lambda m: pm.at_length(m, 15.0, "cut"),
        "share of the line in links (pieces between two forks) at 14 mm/mm2": lambda m: pm.at_length_main(m, 14.0, "share_in_links"),
        "alignment between strands in blocks of 300 um at 14 mm/mm2": lambda m: pm.at_length_main(m, 14.0, "alignment_between_300"),
        "free ends per mm of line at the cut that leaves 15 mm/mm2": lambda m: pm.at_length(m, 15.0, "by_cut_ends_per_mm"),
        "largest connected piece over all line at 15 mm/mm2": lambda m: pm.at_length(m, 15.0, "by_cut_largest_piece_share"),
        "length of crest line at 0.4 W in the ring (mm/mm2)": lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.4),
        "skeleton length by the fixed mask (0.35 V), whole picture (mm/mm2)": lambda m: m.get("fixed_mask_skeleton_mm_per_mm2"),
    }
    rows = [json.loads(line) for line in (OUT / "measured.jsonl").read_text().splitlines()]
    # the judge's own measurements of the delivered networks (form all, seed 1) and of the real scans
    judge = [json.loads(line) for line in (JUDGE / "measured_rendered.jsonl").read_text().splitlines()]
    table: dict = {}
    for device in DEVICES:
        real = [json.loads(line) for line in (JUDGE / f"measured_real_{device}.jsonl").read_text().splitlines()]
        table[device] = {}
        for name, f in Q.items():
            entry: dict = {}
            vals = [f(r["slabs"]["superficial"]) for r in real]
            vals = [v for v in vals if v is not None and np.isfinite(v)]
            entry["real"] = dict(n=len(vals), median=float(np.median(vals)), p10=float(np.quantile(vals, 0.1)), p90=float(np.quantile(vals, 0.9))) if vals else None
            jv = {r["seed"]: f(r["slabs"]["superficial"]) for r in judge if r["design"] == "combined" and r["device"] == device}
            entry["before, form all, by the judge's own renders (eight eyes)"] = {str(k): v for k, v in sorted(jv.items())}
            for form in FORMS:
                for which in ("before", "now"):
                    entry[f"{which}, form {form}"] = {str(r["seed"]): f(r["slabs"]["superficial"]) for r in rows if r["device"] == device and r["form"] == form and r["which"] == which}
            table[device][name] = entry
    (OUT / "table.json").write_text(json.dumps(table, indent=1, default=float) + "\n")
    for device in DEVICES:
        print(device)
        for name, e in table[device].items():
            r = e["real"]
            print(f"  {name}\n    real median {r['median']:.3f} ({r['p10']:.3f} to {r['p90']:.3f}; n {r['n']})" if r else f"  {name}\n    real: none")
            for k, v in e.items():
                if k != "real" and v:
                    print("    " + k + ": " + " ".join(f"{s}:{'-' if x is None else format(x, '.3f')}" for s, x in sorted(v.items())))
elif mode == "sheet":
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sys.path.insert(0, str(JUDGE))
    import pic_measure as pm

    device, seeds = args[0], [int(s) for s in args[1:]]
    REAL = {"triton_3mm": (3, 17, 8, 25), "plex_3mm": (2, 9, 5, 20)}
    NAME = {"triton_3mm": "Topcon Triton (real: OCTAGON, healthy)", "plex_3mm": "Zeiss PLEX Elite (real: AROMA, graded Good)"}
    items = pm.real_items(device)
    fig, axes = plt.subplots(len(seeds), 5, figsize=(5 * 3.6, len(seeds) * 3.75), dpi=110, squeeze=False)
    for k, seed in enumerate(seeds):
        real = items[REAL[device][k % 4]]
        panels = [(f"real scan {'ABCD'[k % 4]}, superficial", pm.rd.read_grey(real["slabs"]["superficial"]))]
        for form in FORMS:
            for which in ("before", "now"):
                path = RENDERS / f"{which}_{seed}__{device}__{form}__superficial.png"
                panels.append((f"{which}, eye {seed}, form {form}", pm.rd.read_grey(path) if path.exists() else np.zeros((8, 8))))
        for ax, (title, img) in zip(axes[k], panels):
            ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            ax.set_title(title, fontsize=9)
            ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{NAME[device]}; superficial slab, 3 mm; 'before' = the refined combined prototype as delivered, 'now' = with the bed of rule 3.6; octa/round3/render_v1, noise seed 1", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    (B / "sheets").mkdir(exist_ok=True)
    out = B / "sheets" / f"look_{device}_eyes{'_'.join(str(s) for s in seeds)}.png"
    fig.savefig(out)
    print("wrote", out)
