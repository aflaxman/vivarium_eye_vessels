# the harness's own quick tests in the judge's copy (with its two changes)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/harness
for t in test_real.py test_table.py test_network.py test_flow.py "test_rules.py toy"; do
  echo "== $t"; ./py.sh tests_orig/$t 2>&1 | tail -n 1
done
