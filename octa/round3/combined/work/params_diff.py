"""params_diff.py : every default of the prototype's parameters that differs between v1/proto and proto (beds.PARAMS and sprout.GROW)."""
import importlib.util, json, sys
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
def load(folder, name):
    sys.path.insert(0, R + folder)
    for m in ("beds", "sprout", "hashing"):
        sys.modules.pop(m, None)
    spec = importlib.util.spec_from_file_location(name + folder.replace("/", "_"), R + folder + "/" + name + ".py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    sys.path.pop(0)
    return mod
def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, pre + str(k) + "."))
        else:
            out[pre + str(k)] = v
    return out
for name, attr in (("beds", "PARAMS"), ("sprout", "GROW")):
    old, new = flat(getattr(load("v1/proto", name), attr)), flat(getattr(load("proto", name), attr))
    print("==", name, attr)
    for k in sorted(set(old) | set(new)):
        a, b = old.get(k, "(absent)"), new.get(k, "(absent)")
        if repr(a) != repr(b):
            print(f"  {k}: v1 {a!r} -> now {b!r}")
