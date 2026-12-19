#!/bin/bash
# Test vizuallari (PDF / grafik rasmi / kanal kartochkasi) — Playwright konteynerida, TARMOQSIZ.
#   bash chiz.sh pdf   /opt/claude-navbat/ish/1/natija/fizika [--mavzular fzi_001,fzi_002]
#   bash chiz.sh rasm  /opt/claude-navbat/ish/1/natija/fizika
#   bash chiz.sh karta /opt/claude-navbat/ish/1/natija/fizika/json/fzi_001.json 3 47
set -e
IMG=uzzehn-chiz:1
cmd="$1"; yol=$(readlink -f "$2"); shift 2
case "$yol" in /opt/claude-navbat/*) ;; *) echo "Faqat /opt/claude-navbat ichidagi yo'l"; exit 1;; esac
docker run --rm --network none --memory 2g --cpus 2 -e FONT_DIR=/opt/claude-navbat/manba/test/shrift \
  -v /opt/claude-navbat:/opt/claude-navbat -w /opt/claude-navbat/manba/test "$IMG" \
  python3 /opt/claude-navbat/manba/test/chiz.py "$cmd" "$yol" "$@" < /dev/null | while read -r a b c; do
  if [ "$a" = "qism" ]; then out="${b%.muqova}"; pdfunite "$b" "$c" "$out" && rm -f "$b" "$c" && echo "✓ $out"; else echo "$a $b $c"; fi
done
