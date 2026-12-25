import json
z=json.load(open("/dev/shm/look2/dn18.json"))["Z"]
V={"A1":{"p:deep_line_around":.45,"p:deep_line_around_mm":2.0},"A2":{"p:deep_line_around":.8,"p:deep_line_around_mm":1.6},"A3":{"p:deep_line_around":.8,"p:deep_line_around_mm":3.0},"A4":{"p:deep_line_around":1.4,"p:deep_line_around_mm":2.0}}
json.dump({n:{**z,**v} for n,v in V.items()},open("/dev/shm/look2/dn19.json","w")); print(list(V))
