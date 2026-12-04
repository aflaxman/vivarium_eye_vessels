#!/bin/bash
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:../../kit PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
rm -f run_plex.done
/opt/vev/bin/python ../proto/build_sim.py build plex_3mm > build_sim3.log 2>&1
/opt/vev/bin/python -I ../proto/peak_by_width.py build > peak.log 2>&1
/opt/vev/bin/python -I ../proto/vessel_grain.py build > grain.log 2>&1
/opt/vev/bin/python ../proto/motion_lines.py build real_measures.json plex_3mm > motion_lines3.log 2>&1
/opt/vev/bin/python -I ../proto/build_measured.py build real_measures.json rose_labels.json aroma_grades.json ../measured.json table.md > measured.log 2>&1
/opt/vev/bin/python -I ../proto/sheets_pictures.py build ../sheets ../../../restricted/_sheets/physics > sheets_pictures.log 2>&1
/opt/vev/bin/python ../proto/sheets_charts.py build real_measures.json ../sheets > sheets_charts.log 2>&1
/opt/vev/bin/python ../proto/sheets_more.py build ../sheets > sheets_more.log 2>&1
echo done > run_plex.done
