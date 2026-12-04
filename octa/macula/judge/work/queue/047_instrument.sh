# single straight lumens of 10 to 40 um under the chain (form VL), two devices, four scenes; real records by class of apparent width
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
harness/py.sh code/instrument.py real > work/queue/log/instrument_real.txt
harness/py.sh code/instrument.py synth 1 2 3 4
harness/py.sh code/instrument.py table > work/queue/log/instrument_table.txt
