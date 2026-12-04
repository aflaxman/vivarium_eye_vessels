"""Section 1.3: "`provenance` as `network.provenance` gives it". Does the format take that as it is?
And: is 0.085 / 0.010 exactly 8.5 (5.1: "halves to the even number: 8 for 0.085 mm")?"""
import pickle

from vivarium_eye_vessels.retina import interchange as ix
from vivarium_eye_vessels.retina import layers, network

OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
with open(f"{OCTA}/round3/combined/cache/eye6001.pkl", "rb") as handle:
    state, nodes = pickle.load(handle)
given = network.provenance(state, 6001)
print("network.provenance(state, seed):", ix._not_json(given, "provenance") or "what a JSON file gives back as it is")
print("nodes.attrs['metadata']:", ix._not_json(nodes.attrs.get("metadata"), "metadata") or "what a JSON file gives back as it is")
print("nodes.attrs['anat']:", ix._not_json(nodes.attrs.get("anat"), "anat") or "what a JSON file gives back as it is")
print("state has 'seed':", "seed" in state)
try:
    model = layers.Layers.of_state(state)
    print("Layers.describe():", ix._not_json(model.describe(), "describe") or "what a JSON file gives back as it is")
    print("Layers.traits:", ix._not_json(dict(model.traits), "traits") or "what a JSON file gives back as it is")
except Exception as error:  # noqa: BLE001
    print("Layers.of_state(cached state):", type(error).__name__, str(error)[:200])
    model = layers.Layers.of_seed(6001)
    print("Layers.of_seed(6001).describe():", ix._not_json(model.describe(), "describe") or "what a JSON file gives back as it is")
print("0.085 / 0.010 =", repr(0.085 / 0.010), "round:", round(0.085 / 0.010), "; 0.3 / 0.010 =", repr(0.3 / 0.010))
