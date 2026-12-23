"""Changes of the net (its lines; the trees of an eye are grown once) and of the camera, and what the second order numbers and the
older set say of them. python net_grid.py SETTINGS.json CHANGES.json EYE,EYE [OUT_FOLDER]"""
import json, sys, time, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
import chain
from PIL import Image
from make_tiles import grey
from numbers11 import numbers11, targets_11
from scatter8 import GROUPS, scatter, targets8
from uneven import at_the_tissue
from specmatch import spectrum
from scipy import ndimage as nd
_R = str(HERE.parent.parent) + "/"
_W = [spectrum(at_the_tissue(grey(_R + q), grey(_R + "controls_19/terheyden.png")).astype(float)) for q in ("look10_reader_kit/real/real_1.png", "look10_reader_kit/real/real_2.png", "controls_19/terheyden.png", "controls_19/zheng.png")]
_F, _WANT = _W[0][0], np.exp(np.mean([np.log(w[1]) for w in _W], axis=0))
_k = np.fft.fftfreq(300); _RR = np.hypot(*np.meshgrid(_k, _k, indexing="ij"))


def tissue_of(raw):
    return at_the_tissue(raw, grey(_R + "controls_19/terheyden.png")).astype(float)


def off_the_spectrum(p):
    """dB by which the spectrum of a picture (greys of the tissue) lies above that of the prints: rms over 0.05 to 0.47 cycles a pixel."""
    g, have = spectrum(p); d = 10 * np.log10(have / _WANT); ok = (g > 0.05) & (g < 0.47)
    return float(np.sqrt(np.mean(d[ok] ** 2)))


def with_the_spectrum(p):
    for _ in range(3):
        g, have = spectrum(p)
        gain = np.clip(nd.gaussian_filter1d(0.5 * np.log(_WANT / have), 1.0), -0.9, 0.9)
        H = np.exp(np.interp(_RR, _F, gain)); H[0, 0] = 1.0
        q = np.fft.ifft2(np.fft.fft2(p) * H).real
        p = tissue_of(np.clip(np.round(q), 0, 255).astype(np.uint8))
    return p
chain.REUSE = True
reference = grey(str(HERE.parent.parent / "controls_19" / "terheyden.png"))
s, changes, eyes = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3].split(",")
out = Path(sys.argv[4]) if len(sys.argv) > 4 else None
if out: out.mkdir(exist_ok=True)
names, mean, sd = targets8(); m, d, groups = targets_11()
along = [k for k, n in enumerate(names) if n.startswith(("3.0 by", "4.2 by", "6.0 by")) and n.endswith(("67", "90"))]
print(f"{'':26s} old set | " + " ".join(f"{g[3:]:>7s}" for g in GROUPS) + " | along  p3.0  p4.2  u6.0 | s")
made = {}
for name, change in changes.items():
    t = {**s, **change}; chain.VIA = int(round(t.get("via", 512))); rows, olds, began, even, db = [], [], time.time(), [], []
    for e in eyes:
        net = chain.built(e, t)
        raw = chain.as_print(chain.scanned(net, t, 77))
        if out: Image.fromarray(raw).save(out / f"{name.replace(' ', '_')}_{e}.png")
        rows.append((scatter(at_the_tissue(raw, reference).astype(float) / 255.0)[0] - mean) / sd)
        tis_ = at_the_tissue(raw, reference).astype(float); even.append((scatter(with_the_spectrum(tis_) / 255.0)[0] - mean) / sd); db.append(off_the_spectrum(tis_))
        n = numbers11(raw, reference); olds.append(np.mean([np.sqrt(np.mean(np.clip((np.array(n[g]) - m[g]) / d[g], -5, 5) ** 2)) for g in groups]))
    a = np.mean(rows, axis=0)
    m2 = " ".join(f"{np.mean([np.sqrt(np.mean(np.clip(r[q], -8, 8) ** 2)) for r in even]):5.2f}" for q in GROUPS.values()); m3 = np.mean(even, axis=0)[along].mean()
    print(f"{name:26s} {np.mean(olds):7.2f} | " + " ".join(f"{np.mean([np.sqrt(np.mean(np.clip(r[q], -8, 8) ** 2)) for r in rows]):7.2f}" for q in GROUPS.values()) + f" | {a[along].mean():5.2f} {a[0]:5.1f} {a[1]:5.1f} {a[12]:5.1f} | {time.time() - began:.0f} | dB {np.mean(db):4.2f} | evened spectrum: {m2} along {m3:5.2f}", flush=True)
