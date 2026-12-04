#!/bin/bash
# usage: fetch.sh OUTDIR URL FILENAME [MD5]
# Downloads URL to OUTDIR/FILENAME with curl -L --fail, resumes, verifies an MD5 when given.
set -u
outdir="$1"; url="$2"; name="$3"; md5="${4:-}"
mkdir -p "$outdir"
for attempt in 1 2 3 4 5; do
  if curl -L --fail -sS -C - --retry 3 --retry-delay 5 -o "$outdir/$name" "$url"; then
    break
  fi
  echo "attempt $attempt failed for $name" >&2
  sleep 5
done
size=$(stat -c %s "$outdir/$name" 2>/dev/null || echo 0)
sum=$(md5sum "$outdir/$name" 2>/dev/null | cut -d' ' -f1)
status="unverified"
if [ -n "$md5" ]; then
  if [ "$sum" = "$md5" ]; then status="md5 ok"; else status="MD5 MISMATCH (expected $md5)"; fi
fi
echo "$(date -u +%FT%TZ) $name size=$size md5=$sum $status url=$url"
