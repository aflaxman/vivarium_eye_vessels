import numpy as np
from PIL import Image, ImageDraw
import assemble as A
res = A.make(2001, (2.0, 0.0), 1.0, 0.7)
out, hyd = res["out"], res["hydraulics"]
net = out["net"]; links = net.links
S = 900
def px(x, y): return ((x - 1.5) * S, (0.5 - y) * S)
img = Image.new("RGB", (S, S), (0, 0, 0)); d = ImageDraw.Draw(img)
bed, role, a, b = links["bed"], links["role"], links["a"], links["b"]
act = hyd["active"]
for i in np.flatnonzero((bed == 1)):
    col = (255, 255, 255) if role[i] == 0 else ((0, 200, 0) if act[i] else (255, 0, 0))
    if role[i] == 0: col = (255, 120, 120) if links["kind"][i] == 1 else (120, 120, 255)
    w = max(1, int(round(2 * links["radius"][i] * S))) if role[i] == 0 else 1
    d.line([px(net.x[a[i]], net.y[a[i]]), px(net.x[b[i]], net.y[b[i]])], fill=col, width=w)
bn = out["bed_nodes"]["svp"]
for q in bn["xy"]:
    u, v = px(*q); d.ellipse((u - 1.5, v - 1.5, u + 1.5, v + 1.5), fill=(255, 255, 0))
for u_ in out["units"]:
    if "S" in u_["pattern"]:
        c = (255, 0, 0) if u_["vtype"] == 1 else (0, 128, 255)
        for n_ in u_["svp_places"]:
            uu, vv = px(out["plan"]["x"][n_], out["plan"]["y"][n_]); d.ellipse((uu - 4, vv - 4, uu + 4, vv + 4), outline=c)
for node in out["spare_drains"]:
    uu, vv = px(net.x[node], net.y[node]); d.rectangle((uu - 4, vv - 4, uu + 4, vv + 4), outline=(0, 255, 255))
img.save("cache/dbg_void.png")
m = (bed == 1) & (role != 0)
print("svp links", m.sum(), "active", (m & act).sum(), "removed as blind", (m & ~act).sum(), "mesh points", len(bn["xy"]))
print("units in box:", [(u["pattern"], u["vtype"], round(u["x"], 2), round(u["y"], 2), len(u["svp_places"])) for u in out["units"] if abs(u["x"] - 2) < 0.5 and abs(u["y"]) < 0.5])
