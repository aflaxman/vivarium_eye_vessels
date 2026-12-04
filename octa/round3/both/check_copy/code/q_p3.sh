#!/bin/bash
# point 3: order A (the probe's defaults) on eyes that the stage did not build: A4 by my counters, A1 in pairs, A2, A3 with halos 0.6 and 1.5
. $(dirname $0)/qlib.sh
waitfor "q_p14 done"
A='{}'
# A2 (two fresh processes, two hash seeds, one with hooks and one without) and A3 (halos) on eye 6931, 3 mm at the fovea
probe A_6931_3 431 6931 0 0 3 "$A"; a4 A_6931_3 --solve
plain A_6931_3b 777 6931 0 0 3 "$A"; drop A_6931_3b
probe A_6931_3_h06 432 6931 0 0 3 "$A" 0.6; a4 A_6931_3_h06; same A_6931_3 A_6931_3_h06; drop A_6931_3_h06
probe A_6931_3_h15 433 6931 0 0 3 "$A" 1.5; a4 A_6931_3_h15; same A_6931_3 A_6931_3_h15; drop A_6931_3_h15
dropdump A_6931_3
probe A_6802_3 434 6802 0 0 3 "$A"; a4 A_6802_3; drop A_6802_3
probe A_6932_m4 435 6932 -0.6 0.7 4 "$A"; a4 A_6932_m4; drop A_6932_m4
probe A_6804_m4 436 6804 0.8 -0.5 4 "$A"; a4 A_6804_m4; drop A_6804_m4
# A1: concentric, shifted and odd fields in a 6 mm field
probe A_6933_6 437 6933 0 0 6 "$A"; a4 A_6933_6
probe A_6933_3 438 6933 0 0 3 "$A"; a4 A_6933_3; same A_6933_3 A_6933_6; dropdump A_6933_3
probe A_6933_s3 439 6933 1.2 0.9 3 "$A"; a4 A_6933_s3; same A_6933_s3 A_6933_6; same A_6933_3 A_6933_s3; drop A_6933_s3; drop A_6933_3
probe A_6934_6 440 6934 0 0 6 "$A"; a4 A_6934_6
probe A_6934_odd 441 6934 -0.83 1.31 2.37 "$A"; a4 A_6934_odd; same A_6934_odd A_6934_6; drop A_6934_odd
echo "q_p3 done $(date -u +%H:%M:%S)" >> $C/rec/build.out
