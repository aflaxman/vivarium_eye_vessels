"""Task 5: what a network gets wrong on real development pictures, in numbers (nothing per pixel is written).

    python -I -B errors.py TAG TEST SEED [EVERY] ...   -> out/errors__<tag>__<test>__s<seed>.json

Missed: pixels of the graders' label that the network leaves unmarked, by the brightness of the pixel (grey in SDs of the
picture above its mean) and by the width of the stroke it belongs to; and the share of the label's centre line with no mark
within 2 px (a vessel missed, not a stroke drawn narrower). Marked outside: marks off the label by their distance from it
and by brightness; for ROSE-1 also inside and outside the frame of 32 px at the border.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib as v  # noqa: E402

ZB = [-9, 0.0, 0.5, 1.0, 1.5, 2.0, 9]
ZN = ["below the mean", "0 to 0.5", "0.5 to 1", "1 to 1.5", "1.5 to 2", "2 and more"]


def by_bins(values, flags, edges, names):
    out = {}
    for a, b, n in zip(edges[:-1], edges[1:], names):
        m = (values >= a) & (values < b)
        out[n] = dict(share_of_all=float(m.sum() / max(len(values), 1)), rate=float(flags[m].mean()) if m.any() else None, n=int(m.sum()))
    return out


def add(acc, key, values, flags):
    acc.setdefault(key, [[], []])
    acc[key][0].append(np.asarray(values, float))
    acc[key][1].append(np.asarray(flags, bool))


def one(tag, test, seed, every=1):
    rec = json.loads((v.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
    sd = v.read_weights(v.WEIGHTS / f"{tag}__{test}__unet__s{seed}.pt")
    samples = v.dev(test)[::every]
    probs = [v.predict(sd, s) for s in samples]
    valids = [s["valid"] if s["valid"] is not None else np.ones(p.shape, bool) for p, s in zip(probs, samples)]
    frac = float(np.mean([(s["target"] & m).sum() / m.sum() for s, m in zip(samples, valids)]))
    thr_f = float(np.quantile(np.concatenate([p[m] for p, m in zip(probs, valids)]), 1.0 - frac))
    deep = test == "rose1_dvc"
    out = dict(tag=tag, test=test, seed=seed, pictures=len(samples))
    for name, thr in (("at_the_record_threshold", rec["threshold"]), ("at_the_graders_fraction", thr_f)):
        acc, tot = {}, dict(label=0, missed=0, marks=0, off=0, off1=0, off2=0, offfar=0, cl=0, cl_missed=0, frame_marks=0, frame_off=0, inner_marks=0, inner_off=0,
                            frame_label=0, frame_px=0, inner_label=0, inner_px=0, sk_pred=0, sk_pred_far=0, sk_pred_in_zone=0, sk_pred_far_in_zone=0)
        for p, s, valid in zip(probs, samples, valids):
            img = s["image"].astype(float)
            z = (img - img[valid].mean()) / img[valid].std()
            pred = (p >= thr) & valid
            label = s["target"] & valid
            d_label = ndi.distance_transform_edt(~label) if label.any() else np.full(label.shape, 99.0)
            d_pred = ndi.distance_transform_edt(~pred) if pred.any() else np.full(label.shape, 99.0)
            if deep:
                centre = s["centre"] & valid
                sp = skeletonize(pred) if pred.any() else pred
                d_c = ndi.distance_transform_edt(~centre) if centre.any() else np.full(label.shape, 99.0)
                d_sp = ndi.distance_transform_edt(~sp) if sp.any() else np.full(label.shape, 99.0)
                zs = ndi.maximum_filter(z, size=3)  # a hand-drawn line lies a pixel beside its ridge
                add(acc, "line_missed_by_brightness", zs[centre], d_sp[centre] > 3)
                far = d_c[sp] > 3
                add(acc, "mark_off_by_brightness", zs[sp], far)
                tot["cl"] += int(centre.sum()); tot["cl_missed"] += int((d_sp[centre] > 3).sum())
                tot["sk_pred"] += int(sp.sum()); tot["sk_pred_far"] += int(far.sum())
                if centre.any():
                    from skimage.morphology import convex_hull_image

                    zone = ndi.distance_transform_edt(~convex_hull_image(centre)) <= 3
                    tot["sk_pred_in_zone"] += int((sp & zone).sum()); tot["sk_pred_far_in_zone"] += int((sp & zone & (d_c > 3)).sum())
                    dz = ndi.distance_transform_edt(~zone)
                    add(acc, "mark_off_by_distance_outside_the_labelled_zone", dz[sp & (d_c > 3)], np.ones(int((sp & (d_c > 3)).sum()), bool))
                continue
            sk = skeletonize(label) if label.any() else label
            ed = ndi.distance_transform_edt(label)
            _, (ir, ic) = ndi.distance_transform_edt(~sk, return_indices=True) if sk.any() else (None, (np.zeros(label.shape, int), np.zeros(label.shape, int)))
            width = 2.0 * ed[ir, ic] - 1.0
            missed = label & ~pred
            add(acc, "missed_by_brightness", z[label], missed[label])
            add(acc, "missed_by_width", width[label], missed[label])
            add(acc, "centre_line_without_a_mark_within_2px_by_brightness", ndi.maximum_filter(z, size=3)[sk], d_pred[sk] > 2)
            add(acc, "centre_line_without_a_mark_within_2px_by_width", width[sk], d_pred[sk] > 2)
            if "thick" in s:
                thick = s["thick"] & valid
                line_alone = s["centre"] & valid & ~ndi.binary_dilation(thick, structure=np.ones((3, 3), bool))
                tot.setdefault("line_alone", 0); tot.setdefault("line_alone_no_mark_1px", 0); tot.setdefault("thick_px", 0); tot.setdefault("thick_missed", 0)
                tot["line_alone"] += int(line_alone.sum()); tot["line_alone_no_mark_1px"] += int((d_pred[line_alone] > 1.5).sum())
                tot["thick_px"] += int(thick.sum()); tot["thick_missed"] += int((thick & ~pred).sum())
                add(acc, "line_alone_without_a_mark_by_brightness", ndi.maximum_filter(z, size=3)[line_alone], d_pred[line_alone] > 1.5)
                frame = np.ones(label.shape, bool); frame[32:-32, 32:-32] = False
                tot["frame_marks"] += int((pred & frame).sum()); tot["frame_off"] += int((pred & frame & ~label).sum())
                tot["inner_marks"] += int((pred & ~frame).sum()); tot["inner_off"] += int((pred & ~frame & ~label).sum())
                tot["frame_label"] += int((label & frame).sum()); tot["frame_px"] += int((valid & frame).sum())
                tot["inner_label"] += int((label & ~frame).sum()); tot["inner_px"] += int((valid & ~frame).sum())
            off = pred & ~label
            add(acc, "off_label_by_brightness", z[pred], off[pred])
            tot["label"] += int(label.sum()); tot["missed"] += int(missed.sum()); tot["marks"] += int(pred.sum()); tot["off"] += int(off.sum())
            tot["off1"] += int((off & (d_label <= 1.0)).sum()); tot["off2"] += int((off & (d_label > 1.0) & (d_label <= 2.0)).sum()); tot["offfar"] += int((off & (d_label > 2.0)).sum())
            tot["cl"] += int(sk.sum()); tot["cl_missed"] += int((d_pred[sk] > 2).sum())
        doc = dict(threshold=float(thr))
        if deep:
            doc.update(lines_with_no_mark_within_3px=tot["cl_missed"] / max(tot["cl"], 1), marks_further_than_3px_from_a_line=tot["sk_pred_far"] / max(tot["sk_pred"], 1),
                       share_of_marks_inside_the_labelled_zone=tot["sk_pred_in_zone"] / max(tot["sk_pred"], 1),
                       marks_further_than_3px_from_a_line_inside_the_zone=tot["sk_pred_far_in_zone"] / max(tot["sk_pred_in_zone"], 1),
                       mark_length_over_label_length=tot["sk_pred"] / max(tot["cl"], 1))
            doc["lines_missed_by_brightness"] = by_bins(np.concatenate(acc["line_missed_by_brightness"][0]), np.concatenate(acc["line_missed_by_brightness"][1]), ZB, ZN)
            doc["marks_off_by_brightness"] = by_bins(np.concatenate(acc["mark_off_by_brightness"][0]), np.concatenate(acc["mark_off_by_brightness"][1]), ZB, ZN)
            if "mark_off_by_distance_outside_the_labelled_zone" in acc:
                dzv = np.concatenate(acc["mark_off_by_distance_outside_the_labelled_zone"][0])
                doc["marks_off_the_lines_where"] = dict(inside_the_zone=float((dzv == 0).mean()), up_to_10px_outside=float(((dzv > 0) & (dzv <= 10)).mean()),
                                                         from_10_to_30px_outside=float(((dzv > 10) & (dzv <= 30)).mean()), further=float((dzv > 30).mean()))
        else:
            doc.update(label_missed=tot["missed"] / max(tot["label"], 1), marks_off_the_label=tot["off"] / max(tot["marks"], 1),
                       marks_off_within_1px=tot["off1"] / max(tot["marks"], 1), marks_off_1_to_2px=tot["off2"] / max(tot["marks"], 1),
                       marks_off_further_than_2px=tot["offfar"] / max(tot["marks"], 1), centre_line_of_the_label_without_a_mark_within_2px=tot["cl_missed"] / max(tot["cl"], 1))
            doc["missed_by_brightness"] = by_bins(np.concatenate(acc["missed_by_brightness"][0]), np.concatenate(acc["missed_by_brightness"][1]), ZB, ZN)
            doc["missed_by_width_of_the_stroke"] = by_bins(np.concatenate(acc["missed_by_width"][0]), np.concatenate(acc["missed_by_width"][1]), [0, 2.5, 4.5, 99], ["1 to 2 px", "3 to 4 px", "5 px and more"])
            for k in ("centre_line_without_a_mark_within_2px_by_brightness",):
                doc[k] = by_bins(np.concatenate(acc[k][0]), np.concatenate(acc[k][1]), ZB, ZN)
            doc["centre_line_without_a_mark_within_2px_by_width"] = by_bins(np.concatenate(acc["centre_line_without_a_mark_within_2px_by_width"][0]),
                                                                           np.concatenate(acc["centre_line_without_a_mark_within_2px_by_width"][1]), [0, 2.5, 4.5, 99], ["1 to 2 px", "3 to 4 px", "5 px and more"])
            doc["marks_off_the_label_by_brightness"] = by_bins(np.concatenate(acc["off_label_by_brightness"][0]), np.concatenate(acc["off_label_by_brightness"][1]), ZB, ZN)
            if "line_alone" in tot:
                doc.update(thick_missed=tot["thick_missed"] / max(tot["thick_px"], 1), hand_lines_off_thick_without_a_mark_within_1px=tot["line_alone_no_mark_1px"] / max(tot["line_alone"], 1),
                           frame_of_32px=dict(label_fraction=tot["frame_label"] / tot["frame_px"], marked_fraction=tot["frame_marks"] / tot["frame_px"], marks_off_the_label=tot["frame_off"] / max(tot["frame_marks"], 1)),
                           inside_the_frame=dict(label_fraction=tot["inner_label"] / tot["inner_px"], marked_fraction=tot["inner_marks"] / tot["inner_px"], marks_off_the_label=tot["inner_off"] / max(tot["inner_marks"], 1)))
                doc["hand_lines_off_thick_without_a_mark_by_brightness"] = by_bins(np.concatenate(acc["line_alone_without_a_mark_by_brightness"][0]),
                                                                                   np.concatenate(acc["line_alone_without_a_mark_by_brightness"][1]), ZB, ZN)
        out[name] = doc
    (v.OUT / f"errors__{tag}__{test}__s{seed}.json").write_text(json.dumps(out, indent=1))
    d = out["at_the_record_threshold"]
    print(tag, test, seed, json.dumps({k: (round(x, 3) if isinstance(x, float) else x) for k, x in d.items() if not isinstance(x, dict)}), flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    for i in range(0, len(args), 4):
        one(args[i], args[i + 1], int(args[i + 2]), int(args[i + 3]))
