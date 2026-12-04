#!/bin/bash
# (second agent) THE BARE TIP OF EYE 6701 AT 6 mm UNDER F: is it there under G too? One build, the rows, the tip; then the network is dropped.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
jrun() { local dir=$1; shift; ( ulimit -v 4000000; PROTO=$dir flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
out=$J/nets/x/G_e6701_f6
[ -s $J/rec/break/G_e6701_f6.tip.txt ] && exit 0
PYTHONHASHSEED=0 jrun $J/proto $J/code/jb_build.py 6701 0 0 6 $out '{"bed0_order": "first", "bed0_in_graph": "may_go"}' > $J/rec/break/G_e6701_f6.build.txt 2>> $J/work/more.err || exit 1
cp $out.build.json $J/rec/break/G_e6701_f6.build.json
jrun $J/code_b $J/code_d/jd_rows.py G_e6701_f6 $out $J/rec/break/G_e6701_f6.rows.json > $J/rec/break/G_e6701_f6.rows.txt 2>> $J/work/more.err
jrun $J/proto $J/code/jc_baretip.py $out $J/nets/A/e6701_f6 > $J/rec/break/G_e6701_f6.tip.txt 2>> $J/work/more.err
jrun $J/proto $J/code/jc_baretip.py $J/nets/F/e6701_f6 $J/nets/A/e6701_f6 > $J/rec/break/F_e6701_f6.tip.txt 2>> $J/work/more.err
rm -f ${out}_nodes.parquet ${out}_segments.parquet ${out}_layers.npz $out.json $out.build.json
echo "$(date -u +%H:%M:%S) G 6701 f6 done" >> $J/work/more.log
