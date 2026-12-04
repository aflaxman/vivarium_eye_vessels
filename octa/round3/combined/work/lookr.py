"""lookr.py : the looks of the second stage. One renderer for everything (octa/round3/render_v1, unchanged), devices triton_3mm and plex_3mm,
forms "all" and "loss", slabs superficial and deep; real pictures of the same device at the same scale beside them (OCTAGON healthy eyes for
the Triton, AROMA 3 mm scans graded Good for the PLEX Elite; neither is in a test part; no ROSE picture is opened; no file name of a real
scan is written anywhere: AROMA's hold subject codes).

    lookr.py render LABEL PREFIX [PREFIX ...]     pictures -> work/look/LABEL/<name>__<device>__<form>__<slab>.png (what exists is kept)
    lookr.py measure LABEL                        the measures below on every picture of LABEL -> work/look/LABEL/measures.json, short table
    lookr.py real                                 the same measures on real pictures -> work/look/real/measures.json
    lookr.py sheet OUT.png DEVICE LABEL [LABEL ...] [--eyes a,b]   real beside rendered, one device

Measures that read real and rendered pictures alike (none is this builder's own):
  twigs/code/spokes.measure            brightness of the capillary lines that cross circles about the fovea and its robust spread between
                                       lines (in units of the wide-vessel level), vessels that stand out per circle (coordinator's note of 13:11)
  continuity/real/code/cont_measures   measure_bed in the parafoveal ring of pictures.regions; read at equal length of line (note of 13:45):
                                       closed share of the dark ground and largest piece at 15 mm/mm2, alignment between strands in blocks of
                                       300 um and share of the line in links at 14 mm/mm2 (interpolated between the cuts; the nearest cut where
                                       the length is out of range)
  round2/sprouts/work/deep_pictures    bright centres of a deep slab per mm2 (the sprouts designer's counter; no judge's code)
"""
import glob, json, os, re, sys, time
import numpy as np
from PIL import Image

OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
HERE = OCTA + "round3/combined/work/look/"
for extra in ("round3/render_v1", "round2/sprouts/work", "twigs/code", "continuity/real/code"):
    sys.path.insert(0, OCTA + extra)
UM = {"triton_3mm": 9.375, "plex_3mm": 10.0}
grey = lambda path: np.asarray(Image.open(path).convert("L"))


def render(label, prefixes):
    import octa_render as R
    os.makedirs(HERE + label, exist_ok=True)
    for prefix in prefixes:
        if "=" in prefix:  # NAME=PREFIX: a name of the caller's choice (the probes of one eye)
            name, prefix = prefix.split("=", 1)
        else:
            name = re.search(r"(\d{4})", os.path.basename(prefix)).group(1)
        for dev in UM:
            if os.path.exists(f"{HERE}{label}/{name}__{dev}__loss__deep.png"):
                continue
            t = time.time()
            scene = R.build_scene(R.load_network(prefix), dev)
            for form in ("all", "loss"):
                shot = R.render(scene, seed=1, form=form)
                for slab in ("superficial", "deep"):
                    Image.fromarray(np.asarray(shot.images[slab])).save(f"{HERE}{label}/{name}__{dev}__{form}__{slab}.png")
            print(label, name, dev, round(time.time() - t, 1), "s", flush=True)


def at_length(lengths, values, want):
    lengths, values = np.asarray(lengths, float), np.asarray(values, float)
    order = np.argsort(lengths)
    return float(np.interp(want, lengths[order], values[order]))


def measure_sup(img, dev):
    import cont_measures as cm
    import pictures as pc
    import spokes as SK
    um = UM[dev]
    out = {}
    try:
        res = SK.measure(np.asarray(img, float), um)
        rows = [c for c in res["circles"].values() if c.get("counted")]
        val = lambda key: float(np.nanmedian([c[key] for c in rows])) if rows else None
        out.update(bed_brightness_V=val("bed_brightness_median"), spread_V=val("bed_brightness_sd_median"), stand_out=val("stand_out"), stand_out_thin=val("stand_out_thin"))
    except Exception as error:
        out["spokes_error"] = str(error)[:80]
    try:
        reg = pc.regions(np.asarray(img, float), um, dev)
        f = cm.flat(cm.measure_bed(np.asarray(img, float), um, reg["ring"]))
        main = ("0.3", "0.4", "0.5")
        lm = [f[f"length_mm_per_mm2@{c}"] for c in main]
        out.update(closed_share_at_15=at_length(f["by_cut_length_mm_per_mm2"], f["cc_closed"], 15.0), largest_piece_at_15=at_length(f["by_cut_length_mm_per_mm2"], f["by_cut_largest_piece_share"], 15.0),
                   alignment_between_300_at_14=at_length(lm, [f[f"alignment_between_300@{c}"] for c in main], 14.0), share_in_links_at_14=at_length(lm, [f[f"share_in_links@{c}"] for c in main], 14.0),
                   length_at_cut_0p4=f["length_mm_per_mm2@0.4"], zone_area_mm2=reg["zone_area_mm2"])
    except Exception as error:
        out["cont_error"] = str(error)[:80]
    return out


def measure_deep(img, sup=None, dev=None):
    """The sprouts designer's count of bright centres; and, when the superficial picture of the same scan is given (it names the parafoveal ring),
    the layout of the deep slab by the continuity measures at equal length of line (the coordinator's note of 16:39 quotes such numbers for real and
    rendered deep slabs: a real deep slab is not a net of polygons)."""
    import deep_pictures as DP
    m = DP.measure(np.asarray(img))
    out = dict(bright_centres_per_mm2=m["bright_node_per_mm2"], alignment_150um=m["alignment_150um"], radial_cos2=m["radial_cos2"])
    if sup is not None:
        try:
            import cont_measures as cm
            import pictures as pc
            reg = pc.regions(np.asarray(sup, float), UM[dev], dev)
            f = cm.flat(cm.measure_bed(np.asarray(img, float), UM[dev], reg["ring"]))
            main = ("0.3", "0.4", "0.5")
            lm = [f[f"length_mm_per_mm2@{c}"] for c in main]
            out.update(deep_closed_share_at_15=at_length(f["by_cut_length_mm_per_mm2"], f["cc_closed"], 15.0), deep_largest_piece_at_15=at_length(f["by_cut_length_mm_per_mm2"], f["by_cut_largest_piece_share"], 15.0),
                       deep_alignment_between_300_at_14=at_length(lm, [f[f"alignment_between_300@{c}"] for c in main], 14.0), deep_share_in_links_at_14=at_length(lm, [f[f"share_in_links@{c}"] for c in main], 14.0),
                       deep_length_at_cut_0p4=f["length_mm_per_mm2@0.4"])
        except Exception as error:
            out["cont_error"] = str(error)[:80]
    return out


def measure(label):
    out = {}
    for path in sorted(glob.glob(f"{HERE}{label}/*.png")):
        name, dev, form, slab = os.path.basename(path)[:-4].split("__")
        out[f"{name} {dev} {form} {slab}"] = measure_sup(grey(path), dev) if slab == "superficial" else measure_deep(grey(path), grey(path.replace("__deep.png", "__superficial.png")), dev)
    json.dump(out, open(f"{HERE}{label}/measures.json", "w"), indent=1)
    table(label, out)


def med(rows, key):
    v = [r[key] for r in rows if r.get(key) is not None]
    return (float(np.median(v)), float(np.std(v)), len(v)) if v else (float("nan"), float("nan"), 0)


def table(label, out):
    keys_s = ("spread_V", "bed_brightness_V", "stand_out", "stand_out_thin", "closed_share_at_15", "largest_piece_at_15", "alignment_between_300_at_14", "share_in_links_at_14")
    keys_d = ("bright_centres_per_mm2", "deep_closed_share_at_15", "deep_largest_piece_at_15", "deep_alignment_between_300_at_14", "deep_share_in_links_at_14")
    for dev in UM:
        for form in ("all", "loss"):
            rows = [v for k, v in out.items() if f" {dev} {form} superficial" in k]
            if rows:
                print(f"{label:9s} {dev:10s} {form:4s} sup  n={len(rows)} | " + " | ".join(f"{k} {med(rows, k)[0]:.3f}" for k in keys_s))
            rows = [v for k, v in out.items() if f" {dev} {form} deep" in k]
            if rows:
                print(f"{label:9s} {dev:10s} {form:4s} deep n={len(rows)} | " + " | ".join(f"{k} {med(rows, k)[0]:.3f}" for k in keys_d))


def real_paths():
    import pictures as pc
    tri = pc.rd.scans("triton_3mm")
    plex = [it for it in pc.rd.scans("plex_3mm", quality=("Good",)) if it["key"].startswith("train")]  # training folders only, graded Good
    return tri, plex


def real():
    tri, plex = real_paths()
    os.makedirs(HERE + "real", exist_ok=True)
    out = {}
    for dev, items in (("triton_3mm", tri[:16]), ("plex_3mm", plex[:16])):
        for n, it in enumerate(items):
            sup, deep = grey(it["slabs"]["superficial"]), grey(it["slabs"]["deep"])
            if sup.shape[0] != sup.shape[1]:
                continue
            out[f"real{n:02d} {dev} all superficial"] = measure_sup(sup, dev)
            out[f"real{n:02d} {dev} all deep"] = measure_deep(deep, sup, dev)
    json.dump(out, open(HERE + "real/measures.json", "w"), indent=1)
    table("real", out)


def sheet(out_png, dev, labels, eyes):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tri, plex = real_paths()
    items = tri if dev == "triton_3mm" else plex
    reals = [items[k] for k in ((3, 9) if dev == "triton_3mm" else (1, 6))]
    cols = [("real " + ("OCTAGON (Triton)" if dev == "triton_3mm" else "AROMA (PLEX Elite), graded Good") + f", scan {chr(65 + i)}", None, r) for i, r in enumerate(reals)]
    for label in labels:
        for eye in eyes:
            if os.path.exists(f"{HERE}{label}/{eye}__{dev}__all__superficial.png"):
                cols.append((f"{label}, eye {eye}", (label, eye), None))
    rows = [("superficial", "all"), ("superficial", "loss"), ("deep", "all"), ("deep", "loss")]
    fig, axes = plt.subplots(len(rows), len(cols), figsize=(4.2 * len(cols), 4.3 * len(rows)))
    for r, (slab, form) in enumerate(rows):
        for c, (title, sim, real_item) in enumerate(cols):
            img = grey(real_item["slabs"][slab]) if sim is None else grey(f"{HERE}{sim[0]}/{sim[1]}__{dev}__{form}__{slab}.png")
            axes[r, c].imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            axes[r, c].set_title(f"{title}\n{slab}" + ("" if sim is None else f", form {form}"), fontsize=9)
            axes[r, c].set_xticks([]); axes[r, c].set_yticks([])
    fig.tight_layout(); fig.savefig(out_png, dpi=75); print("wrote", out_png)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "render":
        render(sys.argv[2], sys.argv[3:])
    elif what == "measure":
        measure(sys.argv[2])
    elif what == "real":
        real()
    elif what == "sheet":
        args = [a for a in sys.argv[2:] if not a.startswith("--")]
        eyes = sys.argv[sys.argv.index("--eyes") + 1].split(",") if "--eyes" in sys.argv else ["6001", "6002"]
        sheet(args[0], args[1], args[2:], eyes)
