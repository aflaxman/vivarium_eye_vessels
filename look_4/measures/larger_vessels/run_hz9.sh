#!/bin/bash
cd /dev/shm/look2; export OMP_NUM_THREADS=1
/opt/vev/bin/python -B haze_lab2.py keep 0.7 186,187,188,190,192,194 && /opt/vev/bin/python -B haze_lab2.py keep 0.4 186,187,188,190,192,194 && /opt/vev/bin/python -B haze_fit2.py hz9.json hz9_out.json 186,187,188,190,192,194
