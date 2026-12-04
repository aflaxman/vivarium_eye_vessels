#!/bin/bash
# For the halo builds whose saved network differs from the default build in the bed or in a vessel between beds (judge B's
# same_tissue.py): the same build again, held piece by piece with the second judge's jm_other.py, which tells the bed and its
# links from the other beds. Runs when the last queue has ended. Frozen copy proto_final2.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_final2
while pgrep -f q_final_b.sh > /dev/null; do sleep 10; done
W=$B/work/nets/fin_halo2; M=$B/work/m/fin
for line in $(/opt/vev/bin/python - <<'PY'
import glob, json, os
B = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build"
for p in sorted(glob.glob(B + "/work/m/fin/same_halo_*_saved.json")):
    d = json.load(open(p))
    beds = set(d["a_in_b"]["by_bed (pieces that are not drawn)"]) and {k for way in ("a_in_b", "b_in_a") for k, v in d[way]["by_bed (pieces that are not drawn)"].items() if v["without"] or v["another_lumen"]}
    if beds & {"nerve fibre layer", "connecting"}:
        print(os.path.basename(p)[len("same_halo_"):-len("_saved.json")])
PY
); do
  e=${line:0:4}; rest=${line:5}; h=${rest##*_h}; kind=${rest%_h*}
  case $kind in
    fovea) name=eye${e}_3mm_fovea_h$h; args="3.0 --halo $h"; ref=$B/networks/eye${e}_3mm_fovea;;
    dense) name=eye${e}_3mm_dense_h$h; args="3.0 --centre 1.45 0.45 --halo $h"; ref=$W/eye${e}_3mm_dense
           [ -f ${ref}_segments.parquet ] || HASHSEED=$e ./work/run.sh work/make.py $ref $e 3.0 --centre 1.45 0.45 > $ref.out 2>&1;;
    disc) name=eye${e}_4p5mm_disc_h$h; args="4.5 --disc --halo $h"; ref=$B/networks/eye${e}_4p5mm_disc;;
  esac
  mkdir -p $W
  [ -f $M/other_halo_$line.json ] && continue
  HASHSEED=$e ./work/run.sh work/make.py $W/$name $e $args > $W/$name.out 2>&1
  MEM_KB=3500000 ./work/run.sh jcode/jm_other.py $W/$name $ref $M/other_halo_$line.json > $M/other_halo_$line.out 2>&1
  echo "$(date -u +%H:%M:%S) other_halo_$line exit $?"
  rm -f $W/${name}_nodes.parquet $W/${name}_segments.parquet $W/${name}_layers.npz
done
rm -f $W/eye6001_3mm_dense_nodes.parquet $W/eye6001_3mm_dense_segments.parquet $W/eye6001_3mm_dense_layers.npz $W/eye6002_3mm_dense_nodes.parquet $W/eye6002_3mm_dense_segments.parquet $W/eye6002_3mm_dense_layers.npz
echo "$(date -u +%H:%M:%S) q_halo_split done"
