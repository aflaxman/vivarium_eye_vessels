# grow the six eyes into the judge's own cache (harness copy: work/eyes); skips those that are there
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/harness
for seed in 6001 6002 6003 6004 6103 6104; do
  ./py.sh -c "import sys; sys.path.insert(0,'.'); import mh_net as N; s,n=N.grown($seed); print($seed, len(n), 'rows; sites', len(s['pts']))"
done
