#!/bin/bash
# join_again.sh: the two working trees joined anew in the clone /dev/shm/join; the result is the commit HEAD there
N=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
set -e
rm -rf /dev/shm/join; git clone -q --shared /home/user/vivarium_eye_vessels /dev/shm/join; cd /dev/shm/join
git config user.name "rehearsal"; git config user.email "none@example.org"
for w in camera joined; do
  git checkout -q -B $w 87426e1
  (cd $N/wt/$w && git diff --binary 87426e1) | git apply --index -
  (cd $N/wt/$w && git ls-files --others --exclude-standard) | while read -r f; do mkdir -p "$(dirname "$f")"; cp "$N/wt/$w/$f" "$f"; git add "$f"; done
  git commit -q -m "$w"
done
git merge camera > /dev/null 2>&1 || /opt/vev/bin/python -I -B $N/capillary_look/package_v2/join/resolve.py /dev/shm/join
git add -A; git commit -q -m "joined"; git log --oneline -1; git diff --stat 87426e1 HEAD | tail -1
