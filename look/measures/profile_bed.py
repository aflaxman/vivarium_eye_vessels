import cProfile, json, pstats, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import build_field as bf
from vivarium_eye_vessels.retina import capillaries, network, wiring
eye, params = sys.argv[1], json.loads(sys.argv[2])
state = bf.state_of(eye)
nodes = network.vessel_network(state, int(state["seed"]))
layers = capillaries.eye_layers(state, None)
grown = capillaries._box_of_the_trees
def near(build):
    x0, x1, y0, y1 = grown(build); u0, u1, v0, v1 = build.box
    return (max(x0, u0 - 0.6), min(x1, u1 + 0.6), max(y0, v0 - 0.6), min(y1, v1 + 0.6))
capillaries._box_of_the_trees = near
plan = wiring.eye_plan(state, nodes, capillaries.parameters(params), layers)
build = capillaries._begin(state, nodes, (0.0, 0.0), 3.0, params, None, plan, False, None)
for step in capillaries._STEPS[:4]:
    build = step(build)
pr = cProfile.Profile(); pr.enable(); capillaries._superficial_bed(build); pr.disable()
pstats.Stats(pr).sort_stats("tottime").print_stats(22)
