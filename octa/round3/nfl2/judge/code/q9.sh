#!/bin/bash
# Q9: trying to break it. PROBES on a drawn table without its thinnest twigs (12 and 15 um): the three wiring counts, the ends, the
# same tissue of a 3 mm field in a 4 mm field; a field at and beyond the temporal edge of the finely meshed tissue; a 12 mm field of a
# judging eye as four tiles of 6 mm (the three wiring counts on each tile, the pieces that two tiles both save).
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q9.log
P=$N/nfl2
thin() { # least seed side name [--centre X Y]
  local d=$1 e=$2 side=$3 name=$4; shift 4
  TLIMIT=900 run $N/probe_thin$d/$name.build.json jw_probe_thin.py $J/build/nfl2/proto $e $side $N/probe_thin$d/$name --least-um $d "$@"
}
for d in 12 15; do
  for e in 6001 6005; do
    if ! have $W/w/probe_thin${d}_${e}_fovea3.json $W/own/probe_thin${d}_${e}_fovea3.json $W/ends/probe_thin${d}_${e}_fovea3.json $W/same/probe_thin${d}_${e}_fovea3_in_m4_saved.json $W/bed/probe_thin${d}_${e}_fovea3.json; then
      thin $d $e 3.0 ${e}_fovea3
      thin $d $e 4.0 ${e}_m4 --centre 0.5 0.0
      run $W/w/probe_thin${d}_${e}_fovea3.json jm_wiring3.py probe_thin${d}_${e}_fovea3 $N/probe_thin$d/${e}_fovea3 $W/w/probe_thin${d}_${e}_fovea3.json
      run $W/own/probe_thin${d}_${e}_fovea3.json jw_own.py probe_thin${d}_${e}_fovea3 $N/probe_thin$d/${e}_fovea3 $W/own/probe_thin${d}_${e}_fovea3.json
      run $W/ends/probe_thin${d}_${e}_fovea3.json jm_ends.py $N/probe_thin$d/${e}_fovea3 $W/ends/probe_thin${d}_${e}_fovea3.json
      run $W/bed/probe_thin${d}_${e}_fovea3.json jm_bed.py $N/probe_thin$d/${e}_fovea3 $W/bed/probe_thin${d}_${e}_fovea3.json
      run $W/same/probe_thin${d}_${e}_fovea3_in_m4_saved.json same_tissue.py $N/probe_thin$d/${e}_fovea3 $N/probe_thin$d/${e}_m4 $W/same/probe_thin${d}_${e}_fovea3_in_m4_saved.json --region saved
      run $W/w/probe_thin${d}_${e}_m4.json jm_wiring3.py probe_thin${d}_${e}_m4 $N/probe_thin$d/${e}_m4 $W/w/probe_thin${d}_${e}_m4.json
      run $W/own/probe_thin${d}_${e}_m4.json jw_own.py probe_thin${d}_${e}_m4 $N/probe_thin$d/${e}_m4 $W/own/probe_thin${d}_${e}_m4.json
    fi
    drop probe_thin$d/${e}_fovea3 probe_thin$d/${e}_m4
  done
done
# the nerve head on a drawn table without its thinnest twigs (eye 6002, 12 um)
if ! have $W/w/probe_thin12_6002_disc45.json $W/own/probe_thin12_6002_disc45.json $W/head/probe_thin12_6002_disc45.json $W/ties/probe_thin12_6002_disc45.json; then
  thin 12 6002 4.5 6002_disc45 --centre 4.583872236645949 0.6728996794113589
  run $W/w/probe_thin12_6002_disc45.json jm_wiring3.py probe_thin12_6002_disc45 $N/probe_thin12/6002_disc45 $W/w/probe_thin12_6002_disc45.json
  run $W/own/probe_thin12_6002_disc45.json jw_own.py probe_thin12_6002_disc45 $N/probe_thin12/6002_disc45 $W/own/probe_thin12_6002_disc45.json
  PROTO=nfl2 run $W/head/probe_thin12_6002_disc45.json jm_head.py $N/probe_thin12/6002_disc45 $W/head/probe_thin12_6002_disc45.json
  run $W/ties/probe_thin12_6002_disc45.json jw_ties.py $N/probe_thin12/6002_disc45 $W/ties/probe_thin12_6002_disc45.json
fi
drop probe_thin12/6002_disc45
# the temporal edge of the finely meshed tissue (semi-axes 11.2 and 8.8 mm about (0.8, 0)), and beyond it
while read -r name e cx cy; do
  if ! have $W/w/$name.json $W/own/$name.json $W/bed/now_$name.json; then
    bld nfl2 $((e+77)) $e 3.0 $name --centre $cx $cy
    if [ -f $P/${name}_segments.parquet ]; then
      wir $name $P/$name
      run $W/bed/now_$name.json jm_bed.py $P/$name $W/bed/now_$name.json
    fi
  fi
done <<'LIST'
6802_temporal_a 6802 -4.24 4.24
6802_temporal_b 6802 -8.5 0.0
6802_temporal_c 6802 -11.5 0.0
6802_superior_d 6802 0.0 7.3
LIST
if have $W/w/6802_temporal_a.json; then
  bld nfl2 9911 6802 3.0 6802_temporal_a2 --centre -4.0 4.0
  same 6802_temporal_a2 6802_temporal_a 6802_temporal_a2_and_a
fi
drop nfl2/6802_temporal_a nfl2/6802_temporal_a2 nfl2/6802_temporal_b nfl2/6802_temporal_c nfl2/6802_superior_d
# a 12 mm field of eye 6801 as four tiles of 6 mm (each saves 6.8 mm; neighbours share a strip of 0.8 mm)
for t in "nw -3.0 3.0" "ne 3.0 3.0" "sw -3.0 -3.0" "se 3.0 -3.0"; do
  set -- $t
  bld nfl2 $((9000 + RANDOM % 900)) 6801 6.0 6801_tile_$1 --centre $2 $3
  wir 6801_tile_$1 $P/6801_tile_$1
done
run $W/overlap/6801_nw_ne.json jw_overlap.py $P/6801_tile_nw $P/6801_tile_ne $W/overlap/6801_nw_ne.json
run $W/overlap/6801_sw_se.json jw_overlap.py $P/6801_tile_sw $P/6801_tile_se $W/overlap/6801_sw_se.json
run $W/overlap/6801_nw_sw.json jw_overlap.py $P/6801_tile_nw $P/6801_tile_sw $W/overlap/6801_nw_sw.json
run $W/overlap/6801_ne_se.json jw_overlap.py $P/6801_tile_ne $P/6801_tile_se $W/overlap/6801_ne_se.json
run $W/overlap/6801_nw_se.json jw_overlap.py $P/6801_tile_nw $P/6801_tile_se $W/overlap/6801_nw_se.json
drop nfl2/6801_tile_nw nfl2/6801_tile_ne nfl2/6801_tile_sw nfl2/6801_tile_se
echo "$(date -u +%H:%M:%S) Q9 done; folder $(du -sm $J | cut -f1) MB" >> $LOG
