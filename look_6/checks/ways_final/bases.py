from kit import *
for seed, centre, side, keep in ((11, (0.0, 0.0), 1.8, "b11_18"), (12, (0.0, 0.0), 3.0, "b12_30")):
    t = time.time(); b = begun(seed, centre, side, keep=keep)
    print(keep, round(time.time() - t), "s", os.path.getsize(f"{HOME}/out/{keep}.pkl") // 10**6, "MB", flush=True)
