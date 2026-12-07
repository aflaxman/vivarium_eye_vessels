#!/bin/bash
# search_range.sh NUMBERS_AS_A_PATTERN
# Prints every place where a number of the pattern is written as a number of its own, or glued to eye, seed, e or _
# (eye444001, seed_444001, e444001_ffovea), in the text files (.py .md .json .txt .sh .js .html .yaml .rst up to 5 MB)
# of the repository and of the whole scratch space, and then the count of the lines found.  Not entered: .git,
# node_modules, venv, venvs, site-packages, __pycache__, tmp; the closed folders and every folder of their names
# (round3, eval, octa/data, exp1_kept, depth_forms, answers_own, test_answers_own, cache_few, runs_trial,
# kept_for_the_record, harness/cache, harness/runs); the backups (backup, backup_tmp), which hold copies; and
# three_d/seeds, where the register itself names the numbers.  It reads; it writes nothing.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
N="$1"
nice -n 19 find "$S" /home/user/vivarium_eye_vessels \
  \( -name .git -o -name node_modules -o -name venv -o -name venvs -o -name site-packages -o -name __pycache__ -o -name tmp \
     -o -name round3 -o -name eval -o -name exp1_kept -o -name depth_forms -o -name answers_own -o -name test_answers_own \
     -o -name cache_few -o -name runs_trial -o -name kept_for_the_record -o -path '*/octa/data' -o -path '*/harness/cache' \
     -o -path '*/harness/runs' -o -path "$S/backup" -o -path "$S/backup_tmp" -o -path "$S/three_d/seeds" \) -prune \
  -o -type f \( -name '*.py' -o -name '*.md' -o -name '*.json' -o -name '*.txt' -o -name '*.sh' -o -name '*.js' \
     -o -name '*.html' -o -name '*.yaml' -o -name '*.rst' \) -size -5000k -print0 2>/dev/null \
  | xargs -0 -r nice -n 19 grep -nHoP "(?:(?<![0-9A-Za-z.])|(?i:(?<=eye)|(?<=eyes)|(?<=seed)|(?<=seeds)|(?<=_)|(?<=(?<![A-Za-z])e)))(?:${N})(?![0-9A-Za-z]|\.[0-9]|,[0-9]{3}(?![0-9]))" \
  | awk '{print} END {print "lines found: " NR}'
