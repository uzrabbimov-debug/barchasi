#!/usr/bin/env bash
# 13.10: (1) 12.10 «Baza» savollaridagi matn qoldiqlari tuzatish (53: bio 7 / tarix 44 / geo 2) + yangi kartalar;
#        (2) Geografiya ZIP 12.10 — 1 045 yangi savol (baza:geografiya:zip12:). FAQAT egasining aniq «ha»si bilan.
# Paket /root/uzzehn ga ochiladi: data/baza/{biologiya,tarix,geografiya}/items.json, kartalar, qoldiq_tuzatish.json,
#   migrations/baza_qoldiq_tuzat.py, migrations/baza_test_yukla.py, migrations/baza_geografiya_test_yukla.py
# Serverda: bash deploy_zip12.sh quruq  — production NUSXASIda yozish+takror+orqaga
#           bash deploy_zip12.sh jonli  — zaxira -> qoldiq tuzatish -> zip12 yozish -> SELECT
# Restart shart emas. Orqaga: zaxira bazani tiklash yoki
#   venv/bin/python migrations/baza_qoldiq_tuzat.py --baza data/ai_ustoz.db --orqaga
#   (zip12 uchun --orqaga BARCHA baza:geografiya ni o'chiradi — zaxiradan tiklash afzal)
set -euo pipefail
cd /root/uzzehn
PY=venv/bin/python
REJIM=${1:-quruq}
Q=migrations/baza_qoldiq_tuzat.py
M=migrations/baza_geografiya_test_yukla.py
df -h / | tail -1
$PY $Q --baza data/ai_ustoz.db --quruq
$PY $M --baza data/ai_ustoz.db --quruq | grep -v "mavzu bo'yicha"

if [ "$REJIM" = quruq ]; then
  REP=/tmp/baza_zip12_rep
  mkdir -p "$REP"
  $PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('$REP/db.db');a.backup(b);b.close()"
  $PY $Q --baza "$REP/db.db"
  $PY $Q --baza "$REP/db.db"            # takror: 0
  $PY $M --baza "$REP/db.db" | grep -v "mavzu bo'yicha"
  $PY $M --baza "$REP/db.db" | grep -v "mavzu bo'yicha"   # takror: 0
  $PY -c "import sqlite3;print('integrity', sqlite3.connect('$REP/db.db').execute('pragma integrity_check').fetchone()[0])"
  rm -f "$REP"/db.db "$REP"/db.*.bak
  rmdir "$REP"
  echo "QURUQ OK"; exit 0
fi

[ "$REJIM" = jonli ] || { echo "rejim: quruq | jonli"; exit 2; }
Z=/root/backups/uzzehn_baza_zip12_$(date +%Y%m%d_%H%M%S)
mkdir -p "$Z"
$PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('$Z/ai_ustoz.db');a.backup(b);b.close()"
echo "zaxira: $Z/ai_ustoz.db"
$PY $Q --baza data/ai_ustoz.db
$PY $M --baza data/ai_ustoz.db | grep -v "mavzu bo'yicha"
$PY - <<'PY'
import sqlite3
d = sqlite3.connect('data/ai_ustoz.db')
print('integrity', d.execute('pragma integrity_check').fetchone()[0])
print('zip12', d.execute("select count(*) from tests where source like 'baza:geografiya:zip12:%' and is_published=1").fetchone()[0])
print('baza:geografiya', d.execute("select count(*) from tests where source like 'baza:geografiya:%' and is_published=1").fetchone()[0])
import os
yoq = [p for (p,) in d.execute("select image_path from tests where source like 'baza:%' and image_path is not null")
       if not os.path.exists(p)]
print('karta fayli yo\'q', len(yoq))
PY
journalctl -u uzzehn_bot --since "-2 min" --no-pager | grep -iE "error|traceback" | tail -5 || true
