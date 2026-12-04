#!/bin/bash
# Usage: get_arxiv.sh OUT_DIR SCRIPT_DIR ID [ID ...]
# Tries arxiv.org/html/ID, then ar5iv, then the PDF; writes ID.html/ID.pdf and ID.txt into OUT_DIR.
out="$1"; shift
scripts="$1"; shift
for id in "$@"; do
  got=""
  for url in "https://arxiv.org/html/$id" "https://ar5iv.labs.arxiv.org/html/$id"; do
    code=$(curl -sS -L -m 90 -A "Mozilla/5.0 (research fetch)" -o "$out/$id.html" -w "%{http_code}" "$url")
    size=$(stat -c %s "$out/$id.html" 2>/dev/null || echo 0)
    if [ "$code" = "200" ] && [ "$size" -gt 60000 ] && grep -q -i "ltx_page_main\|ltx_document" "$out/$id.html"; then
      python3 -I "$scripts/h2t.py" "$out/$id.html" "$out/$id.txt" >/dev/null
      got="html ($url, $size bytes)"
      break
    fi
  done
  if [ -z "$got" ]; then
    code=$(curl -sS -L -m 180 -A "Mozilla/5.0 (research fetch)" -o "$out/$id.pdf" -w "%{http_code}" "https://arxiv.org/pdf/$id")
    if [ "$code" = "200" ]; then
      pdftotext -layout "$out/$id.pdf" "$out/$id.txt"
      got="pdf ($(stat -c %s "$out/$id.pdf") bytes)"
    else
      got="FAILED ($code)"
    fi
  fi
  echo "$id: $got; text lines: $(wc -l < "$out/$id.txt" 2>/dev/null)"
  sleep 1
done
