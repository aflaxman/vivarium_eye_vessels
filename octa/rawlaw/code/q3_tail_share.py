"""Q3: the tail of a wide vessel on the bright outer band (ellipsoid zone, relative depth 1.0 to 1.12), where the
tissue is static and 20 to 30 dB above the noise, as a share of the lumen's own excess over static tissue, by calibre.
Also just under the lumen (10 to 40 um). Static reference: the same band 25 um and more from wide vessels (class En
of q1_pass, which lies under the capillary bed) and the band of the avascular core (class Fn has no band; the core's
band level is taken from q0 levels of D4 by local signal, 0.047).
    python -I q3_tail_share.py Q1_SAMPLES.npz OUT.json
"""
import sys, json
import numpy as np

d = np.load(sys.argv[1]); out = sys.argv[2]
UM = 1.74
rows = {x: i for i, x in enumerate(d["prof_rows"])}; P = d["profiles"]; M = d["prof_meta"]; off = d["prof_offsets"]; z0 = int(np.nonzero(off == 0)[0][0])
cols = {c: i for i, c in enumerate(d["cols"])}
cal = M[:, 3]; on = M[:, 4] > 0
rel = P[:, rows["rel"], :]
band = (rel >= 1.0) & (rel <= 1.12)
En = d["S_En"]
res = {}
print("calibre | lumen | 10-40 um under the lumen | on the bright band under the vessel | band away from wide vessels | share of the lumen's excess that is on the band | SNR dB of the band under the vessel")
for e in ("d4", "d1", "d11"):
    far = float(0.5 * (En[:, cols[f"{e}_01"]].mean() + En[:, cols[f"{e}_23"]].mean()))
    v = (P[:, rows[f"{e}_01"], :] + P[:, rows[f"{e}_12"], :] + P[:, rows[f"{e}_23"], :]) / 3
    own = (10 ** (P[:, rows["own_db_01"], :] / 10) + 10 ** (P[:, rows["own_db_23"], :] / 10)) / 2 - 1
    res[e] = {"band_away_from_wide_vessels": round(far, 4)}
    for lo, hi in ((15, 25), (25, 35), (35, 45), (45, 60)):
        for name, sel in (("axis", (cal >= lo) & (cal < hi) & on), ("all of the eroded mask", (cal >= lo) & (cal < hi))):
            if sel.sum() < 40:
                continue
            hs = np.round(cal[sel] / UM).astype(int)
            vv, bb, oo = v[sel], band[sel], own[sel]
            lum = np.mean([vv[i, z0 + 2:z0 + max(h, 4)].mean() for i, h in enumerate(hs)])
            under = np.mean([vv[i, z0 + h + 6:z0 + h + 23].mean() for i, h in enumerate(hs)])
            ok = bb.sum(axis=1) >= 5
            onband = float((vv * bb).sum() / bb.sum()); snr_band = float(10 * np.log10((oo * bb).sum() / bb.sum()))
            share = (onband - far) / (lum - far); share_under = (under - far) / (lum - far)
            res[e][f"{lo}-{hi}um, {name}"] = {"a_scans": int(sel.sum()), "median_calibre_um": round(float(np.median(cal[sel])), 1), "lumen": round(float(lum), 4), "under_10_40um": round(float(under), 4), "on_band": round(onband, 4),
                                             "share_on_band": round(float(share), 3), "share_10_40um_under": round(float(share_under), 3), "snr_db_band": round(snr_band, 1)}
            print(f"  {e} {lo}-{hi} um ({name}, n {int(sel.sum())}, median {np.median(cal[sel]):.1f}): {lum:.4f} | {under:.4f} | {onband:.4f} | {far:.4f} | {share:.3f} (just under: {share_under:.3f}) | {snr_band:.1f}")
# one number for a saturating law: share = 1 - exp(-h / h0), least squares over the axis classes of D4 and D11
hs_, sh_ = [], []
for e in ("d4", "d11"):
    for k, r in res[e].items():
        if isinstance(r, dict) and k.endswith("axis"):
            hs_.append(r["median_calibre_um"]); sh_.append(r["share_on_band"])
hs_, sh_ = np.array(hs_), np.array(sh_)
grid = np.linspace(5, 80, 301); err = [((1 - np.exp(-hs_ / g) - sh_) ** 2).sum() for g in grid]
h0 = float(grid[int(np.argmin(err))])
res["saturating_law_share_1_minus_exp_minus_h_over_h0"] = {"h0_um": round(h0, 1), "rms_error": round(float(np.sqrt(min(err) / len(hs_))), 3), "share_at_6.5um": round(float(1 - np.exp(-6.5 / h0)), 3)}
print("share on the band = 1 - exp(-h / h0): h0", round(h0, 1), "um, RMS error", res["saturating_law_share_1_minus_exp_minus_h_over_h0"]["rms_error"], "; a lumen of 6.5 um would then leave", res["saturating_law_share_1_minus_exp_minus_h_over_h0"]["share_at_6.5um"])
json.dump(res, open(out, "w"), indent=1)
