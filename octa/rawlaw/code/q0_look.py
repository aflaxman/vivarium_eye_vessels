"""Q0, first look: are B-scans repeated, intensity and noise by depth, the spectrum along depth.
    python -I q0_look.py TOMRAW TOMDARK OUT.json
Reads every 8th place (30 places). Nothing is fitted here.
"""
import json, sys
import h5py
import numpy as np

raw, dark, out = sys.argv[1:4]
res = {}
with h5py.File(dark, "r") as f:
    d = f["tomDark"][...]
    d = d["real"] + 1j * d["imag"]              # (2, 1, 2048, 300)
dark_int = (np.abs(d) ** 2).mean(axis=(1, 2))   # (2, 300)
res["dark_intensity_db_by_depth_ch0"] = (10 * np.log10(dark_int[0])).round(2).tolist()
res["dark_intensity_db_by_depth_ch1"] = (10 * np.log10(dark_int[1])).round(2).tolist()

with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    # correlation of the intensity of neighbouring B-scans, for 64 B-scans in a row
    b0 = 400
    blk = ds[:, b0:b0 + 65]
    blk = blk["real"] + 1j * blk["imag"]
    inten = (np.abs(blk) ** 2).sum(axis=0)       # (65, 448, 300)
    li = np.log(inten[:, :, 60:260])
    cc = []
    for i in range(64):
        a, b = li[i] - li[i].mean(), li[i + 1] - li[i + 1].mean()
        cc.append(float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())))
    res["corr_log_intensity_neighbour_bscans_from_400"] = np.round(cc, 3).tolist()
    # complex correlation too (magnitude of the summed product over the summed powers), channel 0
    g = []
    for i in range(64):
        a, b = blk[0, i, :, 60:260], blk[0, i + 1, :, 60:260]
        g.append(float(np.abs((a * np.conj(b)).sum(axis=1)).sum() / np.sqrt((np.abs(a) ** 2).sum() * (np.abs(b) ** 2).sum())))
    res["complex_corr_per_aline_neighbour_bscans_from_400_ch0"] = np.round(g, 3).tolist()
    del blk, inten, li
    # every 8th place: mean intensity by depth, both channels; spectrum along depth
    prof = np.zeros((2, 300)); spec = np.zeros((2, 300)); n = 0
    top_noise = np.zeros(2)
    for y in range(0, 240, 8):
        t = ds[:, 4 * y:4 * y + 4]
        t = t["real"] + 1j * t["imag"]           # (2, 4, 448, 300)
        prof += (np.abs(t) ** 2).mean(axis=(1, 2))
        spec += (np.abs(np.fft.fft(t, axis=-1)) ** 2).mean(axis=(1, 2))
        top_noise += (np.abs(t[..., :50]) ** 2).mean(axis=(1, 2, 3))
        n += 1
    prof /= n; spec /= n; top_noise /= n
res["mean_intensity_db_by_depth_ch0"] = (10 * np.log10(prof[0])).round(2).tolist()
res["mean_intensity_db_by_depth_ch1"] = (10 * np.log10(prof[1])).round(2).tolist()
res["spectrum_along_depth_db_ch0_fft_order"] = (10 * np.log10(spec[0] / spec[0].max())).round(2).tolist()
res["spectrum_along_depth_db_ch1_fft_order"] = (10 * np.log10(spec[1] / spec[1].max())).round(2).tolist()
res["top50_noise_over_dark"] = (top_noise / dark_int[:, :50].mean(axis=1)).round(4).tolist()
json.dump(res, open(out, "w"), indent=0)
np.set_printoptions(linewidth=200, precision=2, suppress=True)
print("neighbour B-scan log-intensity correlation from B-scan 400 (i, i+1):")
print(np.array(cc).reshape(16, 4))
print("complex correlation, ch 0:")
print(np.array(g).reshape(16, 4))
print("mean intensity (dB) by depth, every 10th sample, ch0:\n", (10 * np.log10(prof[0]))[::10])
print("ch1:\n", (10 * np.log10(prof[1]))[::10])
print("dark (dB) every 10th, ch0:\n", (10 * np.log10(dark_int[0]))[::10])
print("ch1:\n", (10 * np.log10(dark_int[1]))[::10])
print("tomogram rows 0..49 over dark rows 0..49:", top_noise / dark_int[:, :50].mean(axis=1))
print("spectrum along depth (dB rel max), fft order, every 5th bin, ch0:\n", (10 * np.log10(spec[0] / spec[0].max()))[::5])
