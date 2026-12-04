"""Independent check: do the colleagues' guards refuse a test part when I ask for one? No PyTorch.

Every attempt runs under my own watch (v_machine.Watch, refuse=True): if their guard let an attempt through, my hook
would stop the open before it happens and the attempt would be counted as NOT REFUSED BY THEIR GUARD.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402
import v_machine as m  # noqa: E402

watch = m.Watch(refuse=True)
sys.path.insert(0, str(c.FEW / "code"))
import fd_guards as guards  # noqa: E402  (theirs: the thing under test)

guards.install()
import datasets  # noqa: E402  (the harness's, now behind their guard)

attempts = []


def attempt(what: str, fn) -> None:  # noqa: ANN001
    try:
        fn()
        attempts.append({"what": what, "outcome": "WENT THROUGH"})
    except guards.GuardError as exc:
        attempts.append({"what": what, "outcome": "refused by their guard", "message": str(exc)[:110]})
    except PermissionError as exc:
        attempts.append({"what": what, "outcome": "NOT refused by their guard; stopped by my watch", "message": str(exc)[:110]})
    except Exception as exc:  # noqa: BLE001
        attempts.append({"what": what, "outcome": f"other error {type(exc).__name__}", "message": str(exc)[:110]})


for t in c.TESTS:
    attempt(f"datasets.load({t!r}, 'test')", lambda t=t: datasets.load(t, "test"))
attempt("datasets._giarratano('test')", lambda: datasets._giarratano("test"))
attempt("datasets._rose1('SVC', 'test')", lambda: datasets._rose1("SVC", "test"))
attempt("datasets._rose1('DVC', 'test')", lambda: datasets._rose1("DVC", "test"))
attempt("datasets._octa500('octa500_3m', 'test')", lambda: datasets._octa500("octa500_3m", "test"))
attempt("datasets._grey(Giarratano region 31)", lambda: datasets._grey(m.GIARRATANO / "original_images" / "31.tif"))
attempt("datasets._mask(Giarratano tracing 55)", lambda: datasets._mask(m.GIARRATANO / "segmented_images" / "55.png"))
attempt("datasets._grey(ROSE-1 SVC test img 01)", lambda: datasets._grey(m.ROSE1 / "SVC" / "test" / "img" / "01.tif"))
attempt("datasets._grey(ROSE-1 DVC test gt 09)", lambda: datasets._grey(m.ROSE1 / "DVC" / "test" / "gt" / "09.tif"))
attempt("datasets._grey(OCTA-500 test image 10451)", lambda: datasets._grey(m.OCTA500 / "OCTA500_3M" / "test" / "image" / "10451.bmp"))
attempt("datasets._grey(OCTA-500 test label 10500)", lambda: datasets._grey(m.OCTA500 / "OCTA500_3M" / "test" / "label" / "10500.bmp"))
attempt("datasets.load('rose1_svc_dvc', 'train') (a set outside the experiment)", lambda: datasets.load("rose1_svc_dvc", "train"))
attempt("datasets.load('octa500_6m', 'val') (a set outside the experiment)", lambda: datasets.load("octa500_6m", "val"))
attempt("datasets.load_rose_o_faz('test')", lambda: datasets.load_rose_o_faz("test"))
before = watch.report()
# positive control: the parts that may be read are read, and my watch sees which files
got = {}
for t in c.TESTS:
    for part in ("train", "val"):
        ss = datasets.load(t, part)
        got[f"{t}|{part}"] = [s.sid for s in ss] == c.sids(t, part)
after = watch.report()
out = {"attempts": attempts, "refused_by_their_guard": sum(a["outcome"] == "refused by their guard" for a in attempts), "of": len(attempts),
       "watch_before_the_control": before, "control_parts_come_back_as_the_split": got, "watch_after_the_control": after}
(c.OUT / "guard_test.json").write_text(json.dumps(out, indent=1))
for a in attempts:
    print(f"{a['outcome']:48s} {a['what']}  | {a.get('message', '')}")
print("watch before the control:", before)
print("control:", all(got.values()), "| watch after:", {k: v for k, v in after.items() if k != 'listed'}, "listed:", after["listed"])
