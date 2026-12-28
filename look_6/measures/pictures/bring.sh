#!/bin/bash
# bring.sh SOURCE.py [NAME.py] : a script of the snapshot into this folder, with the paths of the machine that is gone mended
D=SCRATCH/agents/pictures/scripts
OLD=OLD_SCRATCH/capillary_look
NEW=SCRATCH/real
n=${2:-$(basename $1)}
sed -e "s#$OLD/tiles/port#$D#g" -e "s#$OLD/tiles#$D#g" -e "s#$OLD/look2p#$D#g" -e "s#$OLD#$NEW#g" -e "s#/dev/shm/look2#$D#g" \
    -e 's#/look10_reader_kit/real/#/up/#g' -e 's#look10_reader_kit/real/#up/#g' -e 's#real_1\.png#sacconi.png#g' -e 's#real_2\.png#singer.png#g' \
    -e 's#/controls_19/#/up/#g' -e 's#controls_19/#up/#g' -e 's#/controls_deep/#/deep/#g' "$1" > "$D/$n"
echo "$n from $1"
