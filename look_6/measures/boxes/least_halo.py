"""Which halo does the package refuse, and by which rule: with the default numbers of a field with
side trees, and with crowns so short that what drains through a vessel is what counts."""
import fields_of as f

c = f.capillaries


def answer(**given):
    try:
        with f.np.errstate(all="ignore"):
            c.check_parameters({"side_trees": 1, **given})
        return "taken"
    except ValueError as error:
        return f"refused: {error}"


for halo in (1.0, 1.29, 1.3, 1.31, 1.4, 1.45, 1.47, 1.48, 1.49, 1.5):
    print(halo, answer(halo=halo)[:260])
