"""The network of an eye as the package on the development branch builds it, kept as a pickle. python cross_net.py EYE_PICKLE OUT.pkl"""
import pickle, sys
sys.path.insert(0, "/home/user/vivarium_eye_vessels/src")
from vivarium_eye_vessels.retina import capillaries, network
import vivarium_eye_vessels; assert "/home/user/vivarium_eye_vessels/src" in vivarium_eye_vessels.__file__
state = pickle.load(open(sys.argv[1], "rb")); state = state if isinstance(state, dict) and "anat" in state else state["state"]
nodes = network.vessel_network(state, int(state["seed"]))
pickle.dump(capillaries.network(state, nodes, (0.0, 0.0), 3.0), open(sys.argv[2], "wb"), protocol=5); print(sys.argv[2])
