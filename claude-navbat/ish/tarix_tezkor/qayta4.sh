#!/bin/bash
# Asosiy yurish (yurgiz.sh) tugagach xato bergan 4 tarix mavzusini qayta ishlaydi.
# TEZKOR_OSON="" — barcha darajalar opus (Sonnet xavfsizlik filtri bergan 11_035 uchun ham).
cd /opt/claude-navbat/ish/tarix_tezkor || exit 1
while pgrep -f "yurgiz.sh" >/dev/null || pgrep -f "tezkor.py tarix --chiqish /opt/claude-navbat/ish/tarix_tezkor/natija/tarix --mavzular trd_6_001" >/dev/null; do sleep 60; done
echo "$(date '+%F %T') asosiy yurish tugadi: $(cat TUGADI)" >> qayta4.log
cp tezkor_holat.json tezkor_holat_asosiy.json
for i in 1 2 3 4 5 6; do
  TEZKOR_OSON="" python3 /opt/claude-navbat/manba/test/tezkor.py tarix --chiqish /opt/claude-navbat/ish/tarix_tezkor/natija/tarix \
    --mavzular trd_7_050,trd_9_024,trd_11_034,trd_11_035 --parallel 2 >> qayta4.log 2>&1
  rc=$?
  if [ $rc -eq 75 ]; then echo "$(date '+%F %T') limit — 30 daqiqa kutish" >> qayta4.log; sleep 1800; continue; fi
  break
done
echo "$(date '+%F %T') qayta4 tugadi rc=$rc" >> qayta4.log
python3 -c "
import json; h=json.load(open('tezkor_holat.json'))
print('QAYTA4:', {k:h.get(k) for k in ['trd_7_050','trd_9_024','trd_11_034','trd_11_035']})
print('JAMI OK:', sum(1 for v in h.values() if v=='OK'), '/ 341')" >> qayta4.log 2>&1
touch QAYTA4_TUGADI
