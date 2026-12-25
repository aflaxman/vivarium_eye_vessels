import json
f=json.load(open("/dev/shm/look2/dn20.json")); y=json.load(open("/dev/shm/look2/dn18.json"))["Y4"]; a={"p:deep_line_around":.6,"p:deep_line_around_mm":3.0}
V={"C1":{**f["F3"],**a},"C2":{**f["F1"],**a},"C3":{**f["F5"],**a},"C4":{**y,**a},"C5":{**f["F3"],**a,"p:deep_line_edge_level":.45}}
json.dump(V,open("/dev/shm/look2/dn21.json","w")); print(list(V))
