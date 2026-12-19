#!/bin/bash
# 07.12: Geografiya — qolgan mavzular Codex (ChatGPT Plus limiti) bilan; Claude limiti ishlatilmaydi.
# Limit tugasa (rc 75) 30 daqiqa kutib davom etadi; tayyor mavzular qayta yozilmaydi.
D=/opt/claude-navbat/ish/geografiya_codex
mkdir -p $D/natija/geografiya/json && cd $D || exit 1
M=$(python3 -c "import json; d=json.load(open('/opt/claude-navbat/ish/geografiya_tezkor/tezkor_holat.json')); print(','.join(sorted(k for k,v in d.items() if v!='OK')))")
echo "$(date '+%F %T') boshlandi: $(echo $M | tr ',' '\n' | wc -l) mavzu" >> yurish.log
while true; do
  python3 -I /opt/uzzehn-codex-sinov/tezkor_codex.py geografiya --chiqish $D/natija/geografiya --mavzular "$M" --parallel 3 >> yurish.log 2>&1
  rc=$?
  if [ $rc -eq 75 ]; then echo "$(date '+%F %T') codex limiti — 30 daqiqa kutish" >> yurish.log; sleep 1800; continue; fi
  echo "$(date '+%F %T') tugadi rc=$rc" >> yurish.log; touch TUGADI; break
done
