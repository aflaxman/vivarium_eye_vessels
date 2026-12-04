import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
names = (("x10_4242_chain_0.npz", "border capillaries beside kept arteries as specified (unbroken chains)"), ("x10_4242_chain_50.npz", "half of those border edges taken out by a hash"), ("x10_4242_chain_100.npz", "all of them taken out"))
fig, ax = plt.subplots(2, 3, figsize=(21, 14))
for k, (f, title) in enumerate(names):
    pic = np.load(f)["picture"]
    ax[0, k].imshow(pic, cmap="gray", vmin=0, vmax=255); ax[0, k].set_title(title, fontsize=11); ax[0, k].axis("off")
    h, w = pic.shape; a0, a1, b0, b1 = int(0.08 * h), int(0.48 * h), int(0.52 * w), int(0.92 * w)
    ax[1, k].imshow(pic[a0:a1, b0:b1], cmap="gray", vmin=0, vmax=255, interpolation="nearest"); ax[1, k].set_title("the same, 1.2 x 1.2 mm above and nasal of the fovea, enlarged", fontsize=11); ax[1, k].axis("off")
fig.suptitle("Eye 4242, superficial bed with sleeves beside kept arteries only; instrument prototype, triton_3mm, superficial slab, no artifacts", fontsize=13)
fig.tight_layout(); fig.savefig("x10_4242_chains.png", dpi=75)
