#!/bin/bash
# Usage: getpmc.sh PMCID [PMCID ...]   Europe PMC full-text XML; if the publisher forbids XML, the PMC HTML page. Flattens to text.txt
DL=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/dl_imaging
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/tools_imaging
UA="Mozilla/5.0 (X11; Linux x86_64) research-reader"
for id in "$@"; do
  d="$DL/$id"; mkdir -p "$d"
  if [ ! -s "$d/text.txt" ]; then
    if [ ! -s "$d/full.xml" ]; then
      curl -sS -m 40 -o "$d/full.xml" "https://www.ebi.ac.uk/europepmc/webservices/rest/$id/fullTextXML" || true
    fi
    if grep -q "<body" "$d/full.xml" 2>/dev/null; then
      python3 -I "$T/xml2txt.py" "$d/full.xml" "$d/text.txt" >/dev/null
      echo "$id: from XML"
    else
      if [ -z "$HTML" ]; then echo "$id: no XML (publisher forbids); use WebFetch or HTML=1"; continue; fi
      sleep 20
      code=$(curl -sS -m 60 -L -A "$UA" -o "$d/page.html" -w "%{http_code}" "https://pmc.ncbi.nlm.nih.gov/articles/$id/")
      if [ "$code" = "200" ] && grep -q "<section" "$d/page.html"; then
        python3 -I "$T/html2txt.py" "$d/page.html" "$d/text.txt" >/dev/null
        echo "$id: from PMC HTML"
      else
        echo "$id: FAILED (html http=$code)"
      fi
    fi
  fi
  [ -s "$d/text.txt" ] && echo "$id: $(grep -c "" "$d/text.txt") lines, $(wc -c < "$d/text.txt") chars" && [ -z "$QUIET" ] && grep -n "^## " "$d/text.txt" | head -70
done
