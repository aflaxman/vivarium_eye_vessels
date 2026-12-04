"""The rows of the start table as a list (work/structured_rows.json), from the four result files under out/.

One entry per quantity: the real value, the network as specified (sprouts 6001 as delivered and the bed
generator's eye 6001), the probe of each, and the file the real value comes from. A picture quantity is one
entry per form with both devices in it. Every number is read from the results; cells of pictures are means
of two acquisitions.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import mh_paths as P  # noqa: E402
import mh_pictures as MP  # noqa: E402
import mh_real as MR  # noqa: E402
import mh_table as MT  # noqa: E402

names = ["sprouts_6001", "sprouts_6001__probe", "bed_generator_6001", "bed_generator_6001__probe"]
cols = [json.loads((HERE / "out" / f"{n}.json").read_text()) for n in names]
ref = MR.reference()
short = lambda path: "octa/" + str(Path(path).resolve().relative_to(P.OCTA.resolve()))  # noqa: E731
SOURCE = {
    "pictures": f"{short(P.REAL_RECORDS['angiovue_3mm'])} (ROSE-1 training, 30 scans) and {short(P.REAL_RECORDS['triton_3mm'])} (OCTAGON, 36 eyes); through harness/real_reference.json",
    "spokes": f"{short(P.REAL_SPOKES)} (the same two sets); through harness/real_reference.json",
    "mycount": f"{short(P.REAL_BOTH_COUNTERS)} (the same two sets); through harness/real_reference.json",
}
DEVICE = {"AngioVue 3 mm": "AngioVue", "Triton 3 mm": "Triton"}

rows = []
pictures: dict = {}
for sec, name, real, cells, kind in MT.picture_rows(cols, ref, brackets=False):
    device = DEVICE[sec.split(", ")[1]]
    form = sec.split("form ")[1].split(" ")[0]
    entry = pictures.setdefault((form, name), {"kind": kind, "real": [], "spec": {"sprouts 6001": [], "bed generator 6001": []}, "probe": {"sprouts 6001": [], "bed generator 6001": []}})
    entry["real"].append(f"{device} {real}")
    entry["spec"]["sprouts 6001"].append(f"{device} {cells[0]}")
    entry["probe"]["sprouts 6001"].append(f"{device} {cells[1]}")
    entry["spec"]["bed generator 6001"].append(f"{device} {cells[2]}")
    entry["probe"]["bed generator 6001"].append(f"{device} {cells[3]}")
for (form, name), e in pictures.items():
    join = lambda block: "; ".join(f"{who}: {', '.join(v)}" for who, v in block.items())  # noqa: E731
    rows.append({"quantity": f"[pictures, form {form}] {name}", "real": "; ".join(e["real"]), "as_specified": join(e["spec"]), "probe_no_drawn_under_15_no_nfl": join(e["probe"]), "source_of_real": SOURCE[e["kind"]]})
for sec, name, real, cells, kind in MT.network_rows(cols) + MT.flow_rows(cols) + MT.rules_rows(cols):
    text, source = MT.PUBLISHED.get(kind, ("", ""))
    rows.append({"quantity": f"[{sec.split(':')[0].split(' by ')[0].lower()}] {name}", "real": "none" if real == "-" else real, "as_specified": f"sprouts 6001: {cells[0]}; bed generator 6001: {cells[2]}",
                 "probe_no_drawn_under_15_no_nfl": "no such row (a probe has pictures only)", "source_of_real": source or "no real value"})  # fmt: skip
(HERE / "work" / "structured_rows.json").write_text(json.dumps(rows, indent=1) + "\n")
print(len(rows), "rows,", sum(len(json.dumps(r)) for r in rows), "characters")
