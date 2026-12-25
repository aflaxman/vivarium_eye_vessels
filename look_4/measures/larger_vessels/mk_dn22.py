import json
y=json.load(open("/dev/shm/look2/dn18.json"))["Y4"]
V={"G1":{"p:crown_long":.24},"G2":{"p:crown_fans":.80},"G3":{"p:crown_wander_deg":11.0,"p:crown_bend_deg":35.0},"G4":{"p:crown_unequal":.40},"G5":{"p:crown_arms":[7.0,11.0]}}
json.dump({q:{**y,**v} for q,v in V.items()},open("/dev/shm/look2/dn22.json","w")); print(list(V))
