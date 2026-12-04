import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import layers as L
from fit_layers import MEAN_EYE
eye = MEAN_EYE
fig, ax = plt.subplots(1, 3, figsize=(19, 5.5))
xs = np.linspace(-9, 8, 341); ys = np.linspace(-7, 7, 281)
X, Y = np.meshgrid(xs, ys)
nfl = 1e3 * L.nfl_thickness(X, Y, eye)
im = ax[0].imshow(nfl, extent=(xs[0], xs[-1], ys[0], ys[-1]), origin="lower", vmin=0, vmax=160, cmap="viridis")
ax[0].contour(X, Y, nfl, levels=[17.9, 48], colors=["w", "r"], linewidths=0.8)
plt.colorbar(im, ax=ax[0]); ax[0].set_title("NFL um (white 17.9, red 48)")
x = np.linspace(-8, 3.6, 1161)
lay = L.layers(x, 0 * x, eye)
for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe"):
    ax[1].plot(x, 1e3 * lay[k], label=k)
ax[1].invert_yaxis(); ax[1].legend(); ax[1].set_title("horizontal meridian, depth um")
x = np.linspace(-1.6, 1.6, 641)
lay = L.layers(x, 0 * x, eye)
for k in ("nfl", "gcl", "ipl", "inl", "opl", "inner"):
    ax[2].plot(x, 1e3 * lay[k], label=k)
ax[2].axhline(67, color="k", lw=0.5); ax[2].legend(); ax[2].set_title("thickness near the fovea")
fig.tight_layout(); fig.savefig("cache/layers_mean_eye.png", dpi=70)
r = np.array([0.2, 0.295, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 6.0, 7.0, 8.0, 10.0])
lay = L.layers(-r, 0 * r, eye)
print("temporal r:", r)
for k in ("nfl", "gcl", "ipl", "inl", "opl", "inner", "z_rpe", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl"):
    print(k, np.round(1e3 * lay[k], 1))
print("zone radius mean eye", L.zone_radius(np.deg2rad(np.arange(0, 360, 45)), eye))
print(L.pit_metrics(eye))
