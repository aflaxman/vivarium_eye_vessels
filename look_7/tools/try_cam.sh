# try_cam.sh OUTNAME IN_PATTERN EYES NAME=JSON ... : camera numbers of plex_3mm_export tried on networks that are there; draws, measures (deep), sets beside the real scans
S=SCRATCH; cd $S; N=$1; IN=$2; E=$3; shift 3; export OMP_NUM_THREADS=1
JOBS=${J:-3} /opt/vev/bin/python -B tools_real/draw.py ${PRESET:-plex_3mm_export} "$IN" /dev/shm/d/real/cam_$N $E "$@" | tail -n 1; A=(); for a in "$@"; do n=${a%%=*}; A+=("$n=/dev/shm/d/real/cam_$N/$n/pk_*_deep.png:$E"); done
JOBS=${J:-3} /opt/vev/bin/python -B tools_real/shape.py /dev/shm/d/real/cam_$N.json "${A[@]}" | tail -n 1
