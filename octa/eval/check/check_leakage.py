"""Audit, task 1: is anything of the test side used before scoring?

    python -I check_leakage.py records     the run records against the splits (who trained on what)
    python -I check_leakage.py content     the same pixels or the same eye on both sides of a split
    python -I check_leakage.py filters     the filter parameters again, from training images only

Reads the data with the audit's own code (PIL and numpy); from the harness only the split tables
and the names of the folders are taken, and they are compared with the folders themselves.
"""
from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
OCTA = EVAL.parent
sys.path.insert(0, str(EVAL / "code"))

GIA = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
ROSE1 = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1"
O500 = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"

LINES: list[str] = []
FAULTS: list[str] = []


def say(text: str = "") -> None:
    print(text, flush=True)
    LINES.append(text)


def fault(text: str) -> None:
    say("FAULT " + text)
    FAULTS.append(text)


def grey(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode not in ("L", "I;16", "1", "F"):
        im = im.convert("L")
    return np.asarray(im).astype(np.float64)


# ---------------------------------------------------------------- records


def records() -> None:
    import datasets  # the split tables under test

    splits = json.loads((EVAL / "splits.json").read_text())
    say("== A. The split tables")
    for name, sp in datasets.SPLITS.items():
        tr, va, te = (set(sp[p]) for p in ("train", "val", "test"))
        if name.startswith("rose1"):
            say(f"{name}: train folder {min(tr)}-{max(tr)}, validation = train folder {min(va)}-{max(va)}, test folder {min(te)}-{max(te)} "
                f"(train and test folders number their own subjects)")
            if tr & va:
                fault(f"{name}: training and validation identifiers overlap")
        else:
            say(f"{name}: train {len(tr)}, validation {len(va)}, test {len(te)}; overlaps {len(tr & va)}, {len(tr & te)}, {len(va & te)}")
            if tr & va or tr & te or va & te:
                fault(f"{name}: parts overlap")
        if name in splits["splits"] and splits["splits"][name] != sp:
            fault(f"{name}: splits.json differs from datasets.SPLITS")
    te500 = datasets.SPLITS["octa500_3m"]["test"]
    say(f"octa500_3m test identifiers: {te500[0]} to {te500[-1]} ({len(te500)}); the task names 10451 to 10500 as the official test eyes")
    if te500 != [str(i) for i in range(10451, 10501)]:
        fault("octa500_3m: the test part is not 10451-10500")

    say("\n== B. Few-label draws: are the k images taken from the training part only?")
    for name in ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m"):
        pool = set(datasets.SPLITS[name]["train"])
        bad = 0
        for k in (1, 2, 5, 10, 20):
            for d in range(3):
                ids = datasets.few_label_draw(name, k, d)
                # the draw again with the audit's own lines
                rng = np.random.RandomState(zlib.crc32(f"{name}|k={k}|draw={d}".encode()))
                mine = sorted(rng.choice(datasets.SPLITS[name]["train"], size=k, replace=False).tolist())
                if ids != mine or ids != splits["few_label_draws"][name][str(k)][d]:
                    fault(f"{name} k={k} draw={d}: draw differs from splits.json or from its recomputation")
                if not set(ids) <= pool or len(set(ids)) != k:
                    bad += 1
        say(f"{name}: 15 draws, {bad} with an identifier outside the training part or repeated")
        if bad:
            fault(f"{name}: few-label draw outside the training part")

    say("\n== C. Every run record: what it trained on, selected on and scored on")
    runs = EVAL / "runs"
    n = {"filter": 0, "supervised": 0, "simulated": 0, "few_labels": 0, "other": 0}
    for p in sorted(runs.glob("*.json")):
        if p.name.startswith("_"):
            continue
        r = json.loads(p.read_text())
        stage = r.get("stage", "other")
        test = r.get("test_set")
        if test not in datasets.SPLITS:
            say(f"   {p.name}: test set {test!r}: not checked")
            continue
        sp = datasets.SPLITS[test]
        scored = [row["sid"].split("_")[-1] for row in r["per_image"]]
        prefix = {row["sid"].split("_")[0] for row in r["per_image"] if "_" in row["sid"]}
        scored_on_val = r.get("scored_on") == "validation part"
        want = sp["val"] if scored_on_val else sp["test"]
        if scored != want:
            fault(f"{p.name}: scored images are not the {'validation' if scored_on_val else 'test'} part")
        if test.startswith("rose1") and not scored_on_val and prefix != {"test"}:
            fault(f"{p.name}: ROSE images scored do not come from the test folder ({prefix})")
        if stage == "filter":
            n["filter"] += 1
            if r["n_search_images"] > len(sp["train"]):
                fault(f"{p.name}: more search images than the training part holds")
        elif stage == "supervised":
            n["supervised"] += 1
            if r["n_train"] != len(sp["train"]) or r["n_select"] != len(sp["val"]):
                fault(f"{p.name}: n_train {r['n_train']} / n_select {r['n_select']} are not the training and validation parts")
        elif stage == "simulated":
            n["simulated"] += 1
            if r["n_train"] != 450 or r["n_select"] != 50 or "no real label" not in r["train_source"]:
                fault(f"{p.name}: not 450 simulated training and 50 simulated selection images")
        elif stage == "few_labels":
            n["few_labels"] += 1
            ids = r["train_ids"]
            if ids != datasets.few_label_draw(test, r["k"], r["draw"]) or not set(ids) <= set(sp["train"]):
                fault(f"{p.name}: train_ids are not the draw of the training part")
            if r["n_train"] != r["k"] or r["n_select"] != r["k"]:
                fault(f"{p.name}: n_train or n_select is not k")
            if r["seed"] != 100 + r["draw"]:
                fault(f"{p.name}: seed is not 100 + draw")
            want_lr = 2e-3 if r["init"] == "scratch" else 3e-4
            if abs(r["lr"] - want_lr) > 1e-12:
                fault(f"{p.name}: learning rate {r['lr']}")
        else:
            n["other"] += 1
    say(f"records checked: {n}")
    # pairs of few-label runs use the same images
    pairs = {}
    for p in sorted(runs.glob("few__*.json")):
        r = json.loads(p.read_text())
        pairs.setdefault((r["test_set"], r["k"], r["draw"]), {})[r["init"]] = r
    bad = [k for k, v in pairs.items() if len(v) != 2 or v["scratch"]["train_ids"] != v["kreitner"]["train_ids"] or v["scratch"]["steps"] != v["kreitner"]["steps"]]
    say(f"few-label pairs (scratch, pre-trained) on the same images and steps: {len(pairs) - len(bad)} of {len(pairs)}")
    if bad:
        fault(f"few-label pairs that differ: {bad}")

    say("\n== D. Saved weights: does any come from a run that saw real images or labels?")
    for w in sorted((EVAL / "weights").glob("*.pt")):
        tag, test, net, seed = w.stem.split("__")
        rec = runs / f"sim__{tag}__{test}__{net}__{seed}.json"
        ok = rec.exists() and json.loads(rec.read_text())["stage"] == "simulated"
        say(f"   {w.name}: {'simulated-only run ' + rec.name if ok else 'NO simulated-only record'}")
        if not ok:
            fault(f"weights {w.name} have no simulated-only record")
    hidden = [str(p) for p in (OCTA / "restricted").rglob("*.pt")] + [str(p) for p in (OCTA / "restricted").rglob("*.pth")]
    say(f"   weight files under restricted/: {len(hidden)}")


# ---------------------------------------------------------------- content


def best_ncc(a: np.ndarray, b: np.ndarray, sigma: float = 1.5) -> float:
    """Largest normalised cross-correlation of two images of one size over all cyclic shifts.

    Both are smoothed, standardised and correlated through the Fourier transform. A second
    recording of the same eye, moved by any number of pixels, gives a clear peak."""
    a = ndi.gaussian_filter(a, sigma)
    b = ndi.gaussian_filter(b, sigma)
    a = (a - a.mean()) / (a.std() + 1e-9)
    b = (b - b.mean()) / (b.std() + 1e-9)
    c = np.fft.irfft2(np.fft.rfft2(a) * np.conj(np.fft.rfft2(b)), s=a.shape) / a.size
    return float(c.max())


def content() -> None:
    import datasets

    say("== E. Giarratano: identical runs of pixels between any two files")
    ims = {i: grey(GIA / "original_images" / f"{i}.tif") for i in range(1, 56)}
    shapes = {v.shape for v in ims.values()}
    say(f"55 files, shapes {shapes}, grey range {min(v.min() for v in ims.values()):.0f}-{max(v.max() for v in ims.values()):.0f}")
    # every row and every column of every file, as bytes; two files that hold the same line of 91
    # pixels anywhere (not only on their borders) are linked
    lines: dict[bytes, list[tuple[int, str, int]]] = {}
    for i, im in ims.items():
        u = im.astype(np.uint16)
        for r in range(u.shape[0]):
            if u[r].std() > 0:
                lines.setdefault(u[r].tobytes(), []).append((i, "row", r))
        for c in range(u.shape[1]):
            if u[:, c].std() > 0:
                lines.setdefault(np.ascontiguousarray(u[:, c]).tobytes(), []).append((i, "col", c))
    links = {}
    for where in lines.values():
        files = sorted({w[0] for w in where})
        for x in range(len(files)):
            for y in range(x + 1, len(files)):
                links.setdefault((files[x], files[y]), []).append(where)
    say(f"pairs of files that share a whole line of 91 pixels: {len(links)}")
    # shorter runs: any 24 consecutive pixels of a row or column found in another file
    seg = 24
    segs: dict[bytes, set[int]] = {}
    for i, im in ims.items():
        u = im.astype(np.uint16)
        for arr in (u, u.T):
            for r in range(arr.shape[0]):
                row = np.ascontiguousarray(arr[r])
                for c in range(0, arr.shape[1] - seg + 1):
                    piece = row[c : c + seg]
                    if piece.std() > 2:
                        segs.setdefault(piece.tobytes(), set()).add(i)
    seg_links = set()
    for files in segs.values():
        if len(files) > 1:
            fs = sorted(files)
            for x in range(len(fs)):
                for y in range(x + 1, len(fs)):
                    seg_links.add((fs[x], fs[y]))
    say(f"pairs of files that share a run of {seg} identical pixels anywhere: {len(seg_links)}; all of them among the whole-line pairs: {seg_links <= set(links)}")
    part_of = {}
    for part in ("train", "val", "test"):
        for i in datasets.SPLITS["giarratano"][part]:
            part_of[int(i)] = part
    across = [(a, b) for a, b in sorted(set(links) | seg_links) if part_of[a] != part_of[b]]
    say(f"linked pairs with the two files in different parts of the split: {across}")
    if across:
        fault(f"Giarratano: files that share pixels are in different parts: {across}")
    # the scans that the links give, against the harness's table
    parent = list(range(56))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in links:
        parent[find(a)] = find(b)
    groups: dict[int, list[int]] = {}
    for i in range(1, 56):
        groups.setdefault(find(i), []).append(i)
    mine = sorted(groups.values())
    theirs = sorted(datasets.GIARRATANO_SCANS)
    say(f"groups by shared lines: {len(mine)}: {mine}")
    merged_only_by_them = [g for g in theirs if g not in mine]
    say(f"groups of the harness that the shared lines do not give: {merged_only_by_them}")
    for g in mine:
        if len({part_of[i] for i in g}) > 1:
            fault(f"Giarratano: group {g} lies in two parts")
    cut = [g for g in mine if 30 in g or 31 in g or 21 in g or 22 in g]
    say(f"groups at the two cuts (21|22 and 30|31): {cut}")

    say("\n== F. Giarratano: the same tissue in two files without identical pixels? (largest correlation over all shifts)")
    test_ids = [int(i) for i in datasets.SPLITS["giarratano"]["test"]]
    other_ids = [int(i) for i in datasets.SPLITS["giarratano"]["train"] + datasets.SPLITS["giarratano"]["val"]]
    within = [best_ncc(ims[a], ims[b]) for g in mine if len(g) > 1 for a in g for b in g if a < b]
    cross = {(a, b): best_ncc(ims[a], ims[b]) for a in other_ids for b in test_ids}
    v = np.array(list(cross.values()))
    top = sorted(cross.items(), key=lambda kv: -kv[1])[:5]
    say(f"train or validation against test, {len(v)} pairs: median {np.median(v):.3f}, 99th percentile {np.percentile(v, 99):.3f}, largest {v.max():.3f} {top[0][0]}")
    say(f"   the five largest: {[(k, round(x, 3)) for k, x in top]}")
    say(f"for scale, files of one scan (neighbouring tiles, no common area but one line), {len(within)} pairs: median {np.median(within):.3f}, largest {max(within):.3f}")
    # a positive control: one file against itself moved by 20 px with fresh noise
    rng = np.random.default_rng(0)
    ctrl = [best_ncc(ims[i], np.roll(ims[i], (13, -21), (0, 1)) + rng.normal(0, 0.5 * ims[i].std(), ims[i].shape)) for i in (3, 33, 50)]
    say(f"positive control (a file against itself, moved by (13, -21) px, noise of half its SD added): {[round(c, 3) for c in ctrl]}")

    say("\n== G. ROSE-1: are a test subject's images in a training folder, in this slab or another?")
    def rose(slab: str, part: str) -> dict[str, np.ndarray]:
        folder = ROSE1 / slab / part / "img"
        return {p.stem: grey(p) for p in sorted(folder.iterdir())}

    data = {(s, p): rose(s, p) for s in ("SVC", "DVC", "SVC_DVC") for p in ("train", "test")}
    for (s, p), d in data.items():
        say(f"   {s}/{p}: {len(d)} files {sorted(d)[0]}..{sorted(d)[-1]}, shapes {{{', '.join(str(x.shape) for x in list(d.values())[:1])}}}")
    icon = (slice(272, 298), slice(6, 23))

    def clean(x: np.ndarray) -> np.ndarray:
        y = x.copy()
        y[icon] = np.median(x)
        return y

    for s_test in ("SVC", "DVC", "SVC_DVC"):
        for s_train in ("SVC", "DVC", "SVC_DVC"):
            vals = {(a, b): best_ncc(clean(x), clean(y)) for a, x in data[(s_test, "test")].items() for b, y in data[(s_train, "train")].items()}
            k, m = max(vals.items(), key=lambda kv: kv[1])
            say(f"   test {s_test:7s} against train {s_train:7s}: {len(vals)} pairs, largest correlation over all shifts {m:.3f} (test {k[0]}, train {k[1]})")
            if m > 0.5:  # the same subject in two slabs: 0.88 and more (SVC, SVC_DVC), 0.28 and more (DVC, SVC_DVC); see below
                fault(f"ROSE-1: test {s_test} {k[0]} resembles train {s_train} {k[1]} (correlation {m:.2f})")
    # the same number is the same subject in the three slabs (positive control for the measure)
    for s_a, s_b in (("SVC", "SVC_DVC"), ("DVC", "SVC_DVC"), ("SVC", "DVC")):
        for part in ("test", "train"):
            same = [best_ncc(clean(data[(s_a, part)][i]), clean(data[(s_b, part)][i])) for i in data[(s_a, part)]]
            ids = sorted(data[(s_a, part)])
            other = [best_ncc(clean(data[(s_a, part)][i]), clean(data[(s_b, part)][j])) for i in ids[:9] for j in ids[:9] if i != j]
            say(f"   {s_a} against {s_b}, {part}: same number: smallest {min(same):.3f}, median {np.median(same):.3f}; other numbers: largest {max(other):.3f}")
    # labels: gt = thick or thin; widths
    say("\n== H. OCTA-500 3 mm (provisional copy): identifiers, folders of the copy, the same eye twice?")
    where = {}
    for sub in ("train", "val", "test"):
        for p in sorted((O500 / sub / "image").iterdir()):
            where.setdefault(p.stem, []).append(sub)
    dup = {k: v for k, v in where.items() if len(v) > 1}
    say(f"   {len(where)} identifiers, {min(where)} to {max(where)}; in more than one folder: {len(dup)}")
    by_folder = {sub: sorted(k for k, v in where.items() if v == [sub]) for sub in ("train", "val", "test")}
    say("   folders of the copy: " + "; ".join(f"{sub} {v[0]}-{v[-1]} ({len(v)})" for sub, v in by_folder.items()))
    sp = datasets.SPLITS["octa500_3m"]
    for part in ("train", "val", "test"):
        if by_folder[part] != sp[part]:
            say(f"   note: the copy's {part} folder is not the harness's {part} part")
    ims5 = {k: grey(O500 / v[0] / "image" / f"{k}.bmp") for k, v in where.items()}
    labs5 = {k: grey(O500 / v[0] / "label" / f"{k}.bmp") > 127 for k, v in where.items()}
    vals = {(a, b): best_ncc(ims5[a], ims5[b]) for a in sp["test"] for b in sp["train"] + sp["val"]}
    k, m = max(vals.items(), key=lambda kv: kv[1])
    v = np.array(list(vals.values()))
    say(f"   test against train and validation, {len(v)} pairs: median {np.median(v):.3f}, 99.9th percentile {np.percentile(v, 99.9):.3f}, largest {m:.3f} {k}")
    # Different eyes of this set correlate at 0.3 to 0.5 at their best shift (a dark centre and vessels
    # running towards it in every image); a second recording of one eye is far above that (control
    # below: 0.98). First run of this script used 0.3 as the limit and raised a false alarm at 0.51.
    if m > 0.75:
        fault(f"OCTA-500: test eye {k[0]} resembles training eye {k[1]} (correlation {m:.2f})")
    # identical labels or images
    seen: dict[bytes, str] = {}
    same = []
    for kk in sorted(ims5):
        for arr in (ims5[kk].astype(np.uint8).tobytes(), labs5[kk].tobytes()):
            if arr in seen:
                same.append((seen[arr], kk))
            seen[arr] = kk
    say(f"   byte-identical images or labels under two identifiers: {same}")
    lab_v = {(a, b): best_ncc(labs5[a].astype(float), labs5[b].astype(float), sigma=2.0) for a in sp["test"] for b in sp["train"] + sp["val"]}
    k2, m2 = max(lab_v.items(), key=lambda kv: kv[1])
    say(f"   labels, test against train and validation: largest correlation over all shifts {m2:.3f} {k2}")
    if m2 > 0.6:
        fault(f"OCTA-500: the label of test eye {k2[0]} resembles that of training eye {k2[1]} ({m2:.2f})")
    for a, b in same:
        ia, ib = np.array_equal(ims5[a], ims5[b]), np.array_equal(labs5[a], labs5[b])
        d = 2 * (labs5[a] & labs5[b]).sum() / (labs5[a].sum() + labs5[b].sum())
        parts = [next(pp for pp in ("train", "val", "test") if x in sp[pp]) for x in (a, b)]
        say(f"   {a} and {b}: images identical {ia}, labels identical {ib}, Dice between the two labels {d:.4f}, "
            f"label correlation over shifts {best_ncc(labs5[a].astype(float), labs5[b].astype(float), sigma=2.0):.3f}; parts {parts}")
        if parts[0] != parts[1] and "test" in parts:
            fault(f"OCTA-500: {a} and {b} are the same image and lie on both sides of the test cut")
    ctrl = best_ncc(ims5["10460"], np.roll(ims5["10460"], (17, 9), (0, 1)) + np.random.default_rng(1).normal(0, 0.5 * ims5["10460"].std(), (304, 304)))
    say(f"   positive control (an eye against itself moved by (17, 9) px with noise): {ctrl:.3f}")


# ---------------------------------------------------------------- filters


def filters_again() -> None:
    import datasets
    import filters

    say("== I. Filter parameters again, searched on the training part only (harness functions, called from here)")
    rows = (("giarratano", "adaptive_threshold"), ("giarratano", "vesselness"), ("octa500_3m", "adaptive_threshold"),
            ("rose1_svc", "adaptive_threshold"), ("octa500_3m", "vesselness"), ("rose1_svc", "vesselness"))
    if "dvc" in sys.argv:  # the two rows of the deep complex take five minutes each (a skeleton per candidate)
        rows = (("rose1_dvc", "adaptive_threshold"), ("rose1_dvc", "vesselness"))
    for test, method in rows:
        rec = json.loads((EVAL / "runs" / f"filter__{test}__{method}.json").read_text())
        info = datasets.INFO[test]
        train = datasets.load(test, "train")
        got = filters.run(method, info, train, datasets.load(test, "test"))
        same = (got["params"] == rec["params"] and got["cut"] == rec["cut"] and got["min_size"] == rec["min_size"])
        key = "dice" if info.label_kind == "mask" else "cl_f1"
        m = float(np.mean([r[key] for r in got["per_image"]]))
        say(f"   {test:11s} {method:18s}: stored {rec['params']} cut {rec['cut']} min {rec['min_size']}; again {got['params']} cut {got['cut']} min {got['min_size']}; "
            f"same {same}; training score {got['train_score']:.4f} (stored {rec['train_score']:.4f}); test {key} {m:.4f} (stored {rec['summary'][key]['mean']:.4f})")
        if not same:
            fault(f"filter {test}/{method}: the search on training images does not give the stored parameters")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "records"
    {"records": records, "content": content, "filters": filters_again}[what]()
    say()
    say(f"{len(FAULTS)} FAULTS: " + " | ".join(FAULTS) if FAULTS else "no fault found by this part")
    (HERE / "out" / f"check_leakage_{what}{'_dvc' if 'dvc' in sys.argv else ''}.log").write_text("\n".join(LINES) + "\n")
