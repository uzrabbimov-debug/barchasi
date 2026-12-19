#!/bin/bash
# Tarix testlari: tezkor.py, 2 parallel. Claude limiti tugasa (kod 75) — 30 daqiqa kutib davom etadi.
# 81 (8-sinf O‘zbekiston) va 92 (9-sinf Jahon) bo‘limlari OCR tugagach alohida ishga tushiriladi.
cd /opt/claude-navbat/ish/tarix_tezkor || exit 1
M=$(python3 /opt/claude-navbat/manba/test/mavzular.py tarix | python3 -c "import json,sys; print(','.join(m['mavzu_kodi'] for m in json.load(sys.stdin)))")
while true; do
  python3 /opt/claude-navbat/manba/test/tezkor.py tarix --chiqish /opt/claude-navbat/ish/tarix_tezkor/natija/tarix --mavzular "$M" --parallel 2 >> yurish.log 2>&1
  rc=$?
  if [ $rc -eq 75 ]; then echo "$(date '+%F %T') limit — 30 daqiqa kutish" >> yurish.log; sleep 1800; continue; fi
  echo "$(date '+%F %T') tugadi rc=$rc" >> yurish.log; break
done
