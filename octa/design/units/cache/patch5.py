from pathlib import Path
P = Path("proto")
def sub(path, old, new, count=1):
    text = (P / path).read_text()
    assert text.count(old) == count, (path, old[:70], text.count(old))
    (P / path).write_text(text.replace(old, new))
sub("assemble.py", "    mesh = np.isin(role, (MESH, BORDER)) & active\n    wide = radius >= 0.5 * eye_lumen * p[\"a1\"]\n    arterial = mesh & wide & (links[\"side\"] == 1)\n    venous = mesh & wide & (links[\"side\"] == 2)\n",
    "    # A wide vessel of a mesh is a precapillary arteriole when it hangs, through wide vessels, on an\n"
    "    # arteriole, and a postcapillary venule when it hangs on a venule; a wide vessel between two\n"
    "    # capillaries stays a capillary (a thoroughfare).\n"
    "    mesh = np.isin(role, (MESH, BORDER)) & active\n    wide = radius >= 0.5 * eye_lumen * p[\"a1\"]\n"
    "    cand = np.flatnonzero(mesh & wide)\n    on_artery, on_vein = np.zeros(n, bool), np.zeros(n, bool)\n"
    "    for flag, vessel in ((on_artery, ARTERY), (on_vein, VEIN)):\n        given = (links[\"kind\"] == vessel) & (active | (role == TREE))\n        flag[a[given]] = True\n        flag[b[given]] = True\n"
    "    _, group = connected_components(coo_matrix((np.ones(len(cand)), (a[cand], b[cand])), shape=(n, n)), directed=False)\n"
    "    with_artery, with_vein = np.zeros(group.max() + 1, bool), np.zeros(group.max() + 1, bool)\n"
    "    with_artery[group[on_artery]] = True\n    with_vein[group[on_vein]] = True\n"
    "    g = group[a[cand]]\n    side_c = links[\"side\"][cand]\n"
    "    arterial, venous = np.zeros(len(a), bool), np.zeros(len(a), bool)\n"
    "    arterial[cand] = with_artery[g] & (~with_vein[g] | (side_c == 1))\n"
    "    venous[cand] = with_vein[g] & (~with_artery[g] | (side_c == 2)) & ~arterial[cand]\n")
print("patched 5")
