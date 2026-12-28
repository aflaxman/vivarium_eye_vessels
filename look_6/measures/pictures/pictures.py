"""The pictures by name: PAIRS["published"] and PAIRS["nine"], each NAME: (superficial, deep). Read only."""
R = "SCRATCH/real"; N9 = "/dev/shm/d/out/N9"
FOUR = ("sacconi", "singer", "terheyden", "zheng"); EYES = (355, 357, 369, 377, 382, 384, 387, 393, 399)
PAIRS = {"published": {k: (f"{R}/up/{k}.png", f"{R}/deep/{k}.png") for k in FOUR}, "nine": {str(e): (f"{N9}/pk_{e}.png", f"{N9}/pk_{e}_deep.png") for e in EYES}}
