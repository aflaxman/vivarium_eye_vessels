#!/bin/bash
# fetch.sh NAME URL [extra curl args]: one page into pages/NAME, with status, final address and type.
# A generic client name; no private detail goes into any request.
P=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/verify/pages
name="$1"; url="$2"; shift 2
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
out="$P/$name"
line=$(nice -n 15 curl -sS -L --max-redirs 8 --max-time 90 --max-filesize 60000000 -A "$UA" \
  -H "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf;q=0.8,*/*;q=0.5" \
  -H "Accept-Language: en-US,en;q=0.8" \
  -o "$out" -w '%{http_code} %{content_type} %{size_download} %{url_effective}' "$@" "$url" 2>&1)
echo "$name | $line"
echo "$(date -u +%FT%TZ) | $name | $url | $line" >> "$P/_fetch_log.txt"
