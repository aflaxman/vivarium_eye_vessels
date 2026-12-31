#!/bin/bash
# try_means.sh EYES NAME ... : two scans an eye of the layouts /dev/shm/d/lay/NAME with camera CAM and the spread of the tests -> cam/t/NAME, their means of two scans, all numbers of both (fit/all_NAME.npz, fit/mean_NAME.npz)
cd SCRATCH; E=$1; shift
for N in "$@"; do
  mkdir -p /dev/shm/d/cam/t
  TREE=$PWD/trial2 JOBS=${JOBS:-2} OMP_NUM_THREADS=1 /opt/vev/bin/python -B tools_real/drawn_spread.py ${CAM:-/dev/shm/d/cam/reg4.json} ${STEPS:-/dev/shm/d/fit/steps_b.json} /dev/shm/d/fit/spread_c14_0.3.json "/dev/shm/d/lay/$N/pk_*.pkl" /dev/shm/d/cam/t/$N${TAG} $E 2 ${SHARE:-1.0} cov > /dev/shm/d/cam/t_$N${TAG}.log 2>&1
  JOBS=${JOBS:-2} OMP_NUM_THREADS=1 /opt/vml/bin/python -B tools_real/repeats_mean.py /dev/shm/d/real_means $N${TAG}=/dev/shm/d/cam/t/$N${TAG} > /dev/shm/d/cam/m_$N${TAG}.log 2>&1
  JOBS=${JOBS:-2} OMP_NUM_THREADS=1 /opt/vml/bin/python -B tools_real/all_stats.py /dev/shm/d/fit/mean_$N${TAG}.npz "/dev/shm/d/real_means/$N${TAG}/*_deep.png" >> /dev/shm/d/cam/m_$N${TAG}.log 2>&1
  [ -n "$ALL" ] && JOBS=${JOBS:-2} OMP_NUM_THREADS=1 /opt/vml/bin/python -B tools_real/all_stats.py /dev/shm/d/fit/all_$N${TAG}.npz "/dev/shm/d/cam/t/$N${TAG}/*_deep.png" >> /dev/shm/d/cam/m_$N${TAG}.log 2>&1
  echo $N${TAG} $(date -u +%H:%M:%S)
done
