"""The rule of the intermediate bed in the trials and in the package, field by field"""
import sys, json, dataclasses, subprocess
if sys.argv[1]=="trial":
    import os; os.environ["LOOK2_SRC"]="/dev/shm/look2/src_x"; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p","/dev/shm/look2"]
    from deep_search_s import *  # noqa
    from pathlib import Path
    D=json.loads(Path("tw1_design.json").read_text()); old=json.loads(Path(D["design"]).read_text()); tup=lambda d:{k:(tuple(v) if isinstance(v,list) else v) for k,v in d.items()}; fixed={n[2:]:v for n,v in D["net"].items()}
    from vivarium_eye_vessels.retina import capillaries, bed_params
    p=bed_params.parameters({**{k:v for k,v in {**old["above"],**tup(fixed)}.items() if k in bed_params.PARAMS},"side_trees":1}); r=capillaries._line_rule(p,capillaries._INTERMEDIATE)
else:
    sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"]
    from vivarium_eye_vessels.retina import capillaries, bed_params
    p=bed_params.parameters({"side_trees":1}); r=capillaries._line_rule(p,capillaries._INTERMEDIATE)
print(json.dumps(dataclasses.asdict(r)))
