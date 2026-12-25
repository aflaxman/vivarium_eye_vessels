import json
z={**json.load(open("/dev/shm/look2/dn18.json"))["Z"],"p:deep_line_distance_sd":.27,"p:deep_line_uneven":.12}
n={"p:deep_line_edge_lumen":0.0}
V={"F1":n,"F2":{**n,"fade":[.80,.12,0.0,.35]},"F3":{**n,"fade":[.65,.16,0.0,.35],"p:deep_edge_farther":.045},"F4":{**n,"fade":[.80,.12,0.0,.35],"p:deep_line_wiggle_deg":27.0},"F5":{**n,"fade":[.80,.12,0.0,.35],"p:deep_line_distance_sd":.20,"p:deep_line_uneven":.06}}
json.dump({q:{**z,**v} for q,v in V.items()},open("/dev/shm/look2/dn20.json","w")); print(list(V))
