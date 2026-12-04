#!/bin/bash
# table.md: the harness's tables of the delivered design (final/), by the harness's table.py.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
D=$O/macula/dissolve; H=$O/macula/harness
cd $H
./py.sh table.py $D/final/table_6001_start_and_dissolve.md out/bed_generator_6001.json="bed generator as specified (the harness's start line, two acquisitions)" $D/final/dissolve_6001.json="dissolve (two acquisitions)" --spread
ID=$D/work/out; F=$D/final
./py.sh table.py $D/final/table_other_eyes_pictures.md $ID/r3_id_6002.json="6002 as specified" $F/dissolve_6002.json="6002 dissolve" $ID/r3_id_6003.json="6003 as specified" $F/dissolve_6003.json="6003 dissolve" $ID/r3_id_6004.json="6004 as specified" $F/dissolve_6004.json="6004 dissolve" --parts pictures
./py.sh table.py $D/final/table_other_eyes_network.md $ID/r3_id_6002.json="6002 as specified" $F/dissolve_6002.json="6002 dissolve" $ID/r3_id_6003.json="6003 as specified" $F/dissolve_6003.json="6003 dissolve" $ID/r3_id_6004.json="6004 as specified" $F/dissolve_6004.json="6004 dissolve" --parts network
./py.sh table.py $D/final/table_other_eyes_flow.md $ID/r3_id_6002_flow.json="6002 as specified" $F/dissolve_6002.json="6002 dissolve" $ID/r3_id_6003_flow.json="6003 as specified" $F/dissolve_6003.json="6003 dissolve" $ID/r3_id_6004_flow.json="6004 as specified" $F/dissolve_6004.json="6004 dissolve" --parts flow
