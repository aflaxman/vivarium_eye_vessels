cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_look
./py.sh code/mkspec.py U Bs && diff specs/U.yaml ../build/specs/U.yaml && diff specs/Bs.yaml ../build/specs/Bs.yaml && echo "my specifications equal those of the build"
