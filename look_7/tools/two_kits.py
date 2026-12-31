"""two_kits.py SEED LINES_OUT PIECES_OUT NEW_PATTERN EYES: two kits for eight readers, twelve pictures each (six of saved deep scans of eyes
that no other reader gets, six simulated), with three more that are known to be of real scans.
Lines: the lines that shape.py finds, at one length a mm2 outside the dark middle, all drawn alike (white, 12 um wide, on black).
Pieces: 0.9 mm out of a corner of the picture, away from the dark middle, enlarged eight times, the greys as they are."""
import glob, json, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import shape as Z

S = "SCRATCH"; COVER, READERS, EACH, KNOWN = 30, 8, 6, 3; Z.LENGTH = 15.0; FRAME = 8


def grey(p): return np.asarray(Image.open(p).convert("L"), np.uint8)


def without_border(a):
    """The two outer rows and columns take the greys of the third: those of saved scans are 5 to 13 % brighter than the next."""
    a = a.copy(); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; return a


def paths_of(sk):
    """Steps between neighbouring pixels of a skeleton, a slanting one only where no step along the axes joins the two."""
    s = sk; out = []
    for dr, dc in ((0, 1), (1, 0)):
        a = s[: s.shape[0] - dr, : s.shape[1] - dc] & s[dr:, dc:]; r, c = np.nonzero(a); out += [(x, y, x + dr, y + dc) for x, y in zip(r, c)]
    a = s[1:, 1:] & s[:-1, :-1] & ~(s[1:, :-1] | s[:-1, 1:]); r, c = np.nonzero(a); out += [(x, y, x + 1, y + 1) for x, y in zip(r, c)]
    a = s[1:, :-1] & s[:-1, 1:] & ~(s[1:, 1:] | s[:-1, :-1]); r, c = np.nonzero(a); out += [(x, y + 1, x + 1, y) for x, y in zip(r, c)]
    return out


def drawing(path):
    a = without_border(grey(path)).astype(float); a[:COVER, :COVER] = 0; b = nd.zoom(a, 2, order=3, mode="nearest"); k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k)
    away = nd.distance_transform_edt(~dark) * 5.0; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; edge[: 2 * COVER + 10, : 2 * COVER + 10] = False
    sk, q = Z.lines_of(k, t, ~dark & (away > 450) & edge); sk = Z.remove_small_objects(sk & ~(dark & (nd.distance_transform_edt(dark) * 5.0 > 80)), 10, connectivity=2); sk[: 2 * COVER, : 2 * COVER] = False; sk[:FRAME] = sk[-FRAME:] = False; sk[:, :FRAME] = sk[:, -FRAME:] = False
    n = 4; im = Image.new("L", (600 * n, 600 * n), 0); d = ImageDraw.Draw(im); w = int(2.4 * n)
    for r0, c0, r1, c1 in paths_of(sk): d.line([(c0 + 0.5) * n, (r0 + 0.5) * n, (c1 + 0.5) * n, (r1 + 0.5) * n], fill=255, width=w); d.ellipse([(c0 + 0.5) * n - w / 2, (r0 + 0.5) * n - w / 2, (c0 + 0.5) * n + w / 2, (r0 + 0.5) * n + w / 2], fill=255)
    x = nd.gaussian_filter(np.asarray(im, float), 4.0); x = np.clip((x - 90) * 6, 0, 255).astype(np.uint8)  # the stairs of the pixels are rounded off
    return np.asarray(Image.fromarray(x).resize((900, 900), Image.LANCZOS))


def piece(path, corner):
    a = grey(path).copy(); r, c = [(18, 192), (192, 18), (192, 192), (18, 192)][corner]; p = a[r:r + 90, c:c + 90]
    return np.asarray(Image.fromarray(p).resize((720, 720), Image.BICUBIC))


def whole(path):
    """The picture as it is, enlarged three times, without its border and with a black square over one corner."""
    a = without_border(grey(path)); a[:COVER, :COVER] = 0; return np.asarray(Image.fromarray(a).resize((900, 900), Image.BICUBIC))


def main():
    seed, lines_out, pieces_out, pattern, eyes = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5].split(","); rng = np.random.default_rng(seed)
    real = {os.path.basename(p)[:7]: p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_deep.png"))}; real.pop("good062"); names = rng.permutation(sorted(real)).tolist()
    known, names = names[:KNOWN], names[KNOWN:]
    for kind, out in (("lines", lines_out), ("pieces", pieces_out)):
        order = rng.permutation(names).tolist(); key, jobs = [], []; os.makedirs(out + "/key")
        for reader in range(1, READERS + 1):
            os.makedirs(f"{out}/reader_{reader}"); some = [eyes[(reader - 1 + k * 2 + (reader - 1) // 4) % len(eyes)] for k in range(EACH)]; assert len(set(some)) == EACH
            shown = [("real", n) for n in order[(reader - 1) * EACH:reader * EACH]] + [("simulated", f"NEW_{e}") for e in some]
            for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
                what, name = shown[k]; e = name.split("_")[-1]; used = sum(1 for x in key if x["name"] == name)
                key.append({"reader": reader, "picture": number, "is": what, "name": name, "turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": int(rng.integers(3)) if what == "real" else (used + eyes.index(e)) % 3})
                jobs.append((kind, real[name] if what == "real" else pattern.replace("*", e).replace("#", str(used % 2)), key[-1], f"{out}/reader_{reader}/picture_{number}.png"))
            for i, n in enumerate(known, 1): jobs.append((kind, real[n], {"turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": i - 1}, f"{out}/reader_{reader}/known_{i}.png"))
        json.dump(key, open(out + "/key/key.json", "w"), indent=1)
        with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(make, jobs, chunksize=4)
        print(kind, len(key), {w: sum(x["is"] == w for x in key) for w in ("real", "simulated")}, "corners", [sum(x["corner"] == c for x in key if x["is"] == "simulated") for c in range(3)], [sum(x["corner"] == c for x in key if x["is"] == "real") for c in range(3)])


def make(job):
    kind, path, how, to = job; p = drawing(path) if kind == "lines" else whole(path) if kind == "whole" else piece(path, how["corner"]); p = np.rot90(p, how["turn"]); p = np.fliplr(p) if how["mirror"] else p; Image.fromarray(np.ascontiguousarray(p)).save(to)


if __name__ == "__main__": main()
