#!/bin/bash
# 14.11: Geografiya testlari — barcha mavzular (geo_ms — botda testlari bor va qo‘llanma manbasi yo‘q, chiqarilgan), 5 parallel.
# Claude limiti tugasa (kod 75) — 30 daqiqa kutib davom etadi. Tayyor mavzular qayta qilinmaydi.
cd /opt/claude-navbat/ish/geografiya_tezkor || exit 1
M=$(python3 /opt/claude-navbat/manba/test/mavzular.py geografiya | python3 -c "import json,sys; print(\",\".join(m[\"mavzu_kodi\"] for m in json.load(sys.stdin) if not m[\"mavzu_kodi\"].startswith(\"geo_ms\")))")
echo "$(date "+%F %T") boshlandi: $(echo "$M" | tr "," "\n" | wc -l) mavzu" >> yurish.log
while true; do
  python3 /opt/claude-navbat/manba/test/tezkor.py geografiya --chiqish /opt/claude-navbat/ish/geografiya_tezkor/natija/geografiya --mavzular "$M" --parallel 5 >> yurish.log 2>&1
  rc=$?
  if [ $rc -eq 75 ]; then echo "$(date "+%F %T") limit — 30 daqiqa kutish" >> yurish.log; sleep 1800; continue; fi
  echo "$(date "+%F %T") tugadi rc=$rc" >> yurish.log; break
done
