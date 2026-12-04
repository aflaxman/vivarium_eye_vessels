import inspect, importlib, dataclasses, sys
mods = ["presets", "surfaces", "raster", "scene", "randomise", "acquire"]
for m in mods:
    mod = importlib.import_module("vivarium_eye_vessels.octa." + m)
    print("=" * 20, m, mod.__file__)
    names = getattr(mod, "__all__", None)
    if names is None:
        names = [n for n in dir(mod) if not n.startswith("_")]
    for n in names:
        o = getattr(mod, n)
        if inspect.ismodule(o):
            continue
        if getattr(o, "__module__", mod.__name__) != mod.__name__ and (inspect.isfunction(o) or inspect.isclass(o)):
            print("  (imported)", n, "from", o.__module__)
            continue
        if inspect.isfunction(o):
            print("  def", n, inspect.signature(o))
        elif inspect.isclass(o):
            if dataclasses.is_dataclass(o):
                print("  dataclass", n, [(f.name, str(f.type), (f.default if f.default is not dataclasses.MISSING else "<req>")) for f in dataclasses.fields(o)])
            else:
                fields = getattr(o, "_fields", None)
                pub = [a for a in dir(o) if not a.startswith("_")]
                print("  class", n, "fields=" + str(fields) if fields else "", "attrs=", pub)
        else:
            r = repr(o)
            print("  const", n, "=", r[:300] + ("..." if len(r) > 300 else ""))
