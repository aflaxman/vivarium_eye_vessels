"""remake.py: the edited scripts of 26 Dec once more (search16, 17, 18, grain_fit2, lift, mink_up)"""
def edit(src, dst, pairs):
    t = open(src).read()
    for a, b in pairs:
        assert t.count(a) == 1, (src, t.count(a), a[:70]); t = t.replace(a, b)
    open(dst, "w").write(t)
D = "/dev/shm/look2/"
edit(D + "search15.py", D + "search16.py", [
    ("import tiers_now, patch_now, chains, centre_law, centre_deep, under_wide, clusters, deep_lines\n", "import tiers_now, patch_now, chains, centre_law, centre_deep, under_wide, clusters, deep_lines, mink\nMI=[i for i,h in enumerate(mink.H) if 'holes' not in h or ' p50' in h or ' p60' in h]; MZ={z:[j for j,i in enumerate(MI) if mink.H[i].startswith(z)] for z in mink.ZONES}   # the shapes at thresholds of the ranks, by zone\n"),
    ("clusters=np.array(clusters.row(p),float),each=np.array(deep_lines.row(p),float)[EACH])", "clusters=np.array(clusters.row(p),float),each=np.array(deep_lines.row(p),float)[EACH],mink=mink.row(p)[MI])"),
    ('    o["level"]=abs(g-LEVEL[0])/LEVEL[1]', '    a=np.array([x["mink"] for x in PM]); mm=a.mean(0); zz=np.clip((np.nanmean([r[5]["mink"] for r in rows],0)-mm)/np.maximum(a.std(0,ddof=1),.04*np.abs(mm)+1e-6),-5,5)\n    for z,ix in MZ.items(): o["shape "+z]=float(np.sqrt(np.mean(zz[ix]**2)))\n    o["level"]=abs(g-LEVEL[0])/LEVEL[1]'),
    ('clusters=2.,each=3.)', 'clusters=2.,each=3.,**{"shape middle":3.,"shape rim":2.,"shape field":3.})'),
    ('"clusters","each","grey level")', '"clusters","each","shape middle","shape rim","shape field","grey level")')])
edit(D + "search16.py", D + "search18.py", [('("noffset",.45,.7,-8.,4.)', '("noffset",.45,4.,-40.,4.)'), ('("power",.0,.15,.0,1.2)', '("power",.0,.25,-1.5,1.2)'), ('("nscale",1.6,.15,.3,5.)', '("nscale",1.6,.15,.2,5.)')])
edit(D + "lift.py", D + "lift.py", [("import search16 as s", "import search18 as s"), ('"search16.py", "kKd"', '"search18.py", "kKd"')])
edit(D + "mink_up.py", D + "mink_up.py", [("import sys, glob; A = sys.argv[1:]; sys.argv", "import sys, glob; MINE = sys.argv[1:]; sys.argv"), ("\nfor a in A: n, d", "\nfor a in MINE: n, d")])
edit(D + "grain_fit.py", D + "grain_fit2.py", [
    ("cl_um=(20., 90., 1), rows=(0., .15, 0))", "cl_um=(20., 90., 1), rows=(0., .15, 0), along=(.4, 4., 1), across=(.0, .8, 0), mix=(0., 1., 0))\nWAYS = np.pi * np.arange(12) / 12; FX, FY = np.meshgrid(np.fft.rfftfreq(300), np.fft.fftfreq(300))\ndef lined(p, along, across, mix):\n    \"\"\"the picture mixed with the largest, over twelve directions, of its means along a short line (Gaussian: sigma along and across, pixels)\"\"\"\n    if mix <= 0: return p\n    F = np.fft.rfft2(p); best = None\n    for w in WAYS:\n        u, v = FX * np.cos(w) + FY * np.sin(w), -FX * np.sin(w) + FY * np.cos(w); q = np.fft.irfft2(F * np.exp(-2 * np.pi ** 2 * ((along * u) ** 2 + (across * v) ** 2)), s=p.shape); best = q if best is None else np.maximum(best, q)\n    return (1 - mix) * p + mix * best"),
    ('q = acquire.processed(N_, disp, 1.0, 10.0, None)', 'N_ = lined(N_, v["along"], v["across"], v["mix"]); q = acquire.processed(N_, disp, 1.0, 10.0, None)')])
print("made")
