#!/bin/bash
# Fetch PMC article pages as HTML, one directory per article, and convert them to text.
# Usage: gethtml.sh OUTROOT PMCID [...]
set -u
here="$(cd "$(dirname "$0")" && pwd)"
outroot="$1"; shift
for id in "$@"; do
  mkdir -p "$outroot/$id"
  code=$(curl -sS -L -m 120 -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36" \
    -o "$outroot/$id/$id.html" -w "%{http_code} %{size_download}" "https://pmc.ncbi.nlm.nih.gov/articles/$id/")
  python3 -I "$here/html2text.py" "$outroot/$id/$id.html" "$outroot/$id/$id.html.txt"
  echo "$id: $code chars=$(wc -c < "$outroot/$id/$id.html.txt") title=$(grep -m1 -o '<title>[^<]*' "$outroot/$id/$id.html" | head -c 120)"
  sleep 4
done
