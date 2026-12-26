"""docs/model.md, 13.7, The white of a display is asked of no vessel: where the copy that the removal of projections leaves is at least half its most, how many pixels of the deep picture are white, and how many of those that no visible vessel has are black. white_of_copy.py SCANS EYE [...]"""
from common import *
own = presets.PRESETS["plex_3mm_matched"]; white = own.display.white_grey
for eye in sys.argv[2:]:
    scene = scene_of(load(f"{eye}_f3"), own)
    for seed in range(1, int(sys.argv[1]) + 1):
        shot = acq.acquire(scene, seed, Acquisition(), ["superficial", "deep"]); made = lab.labels(scene, shot, ["deep"], policies=False); grey = np.asarray(shot.record["grey_of_removal"]["deep"], float); pic = np.asarray(shot.images["deep"]); seen = np.asarray(made["visible_deep"]) > 0
        if grey.shape != pic.shape: print("shapes", grey.shape, pic.shape); from PIL import Image; grey = np.asarray(Image.fromarray(grey.astype("f4")).resize(pic.shape[::-1], Image.BILINEAR))
        at = grey >= 0.5 * grey.max(); print(f"eye {eye} scan {seed}: most {grey.max():.3f} V; at half of it or more {100 * at.mean():.2f} % of the pixels; white among them {int((pic[at] >= white).sum())}, without a visible vessel {int((pic[at & ~seen] >= white).sum())} of {int((at & ~seen).sum())}; black without a visible vessel {100 * (pic[at & ~seen] == 0).mean():.1f} %; a tenth V or more {100 * (grey >= 0.1).mean():.2f} %", flush=True)
