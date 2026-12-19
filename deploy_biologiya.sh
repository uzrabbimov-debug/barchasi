#!/usr/bin/env bash
# «Baza» — biologiya: kalitli yopiq savollar + kartalar (prefiks baza:biologiya:). FAQAT egasining aniq «ha»si bilan.
# Oldin lokaldan serverga (/root/uzzehn ga) ko'chiriladi:
#   data/baza/biologiya/ (items.json + rasm/), migrations/baza_test_yukla.py, migrations/baza_biologiya_test_yukla.py, deploy_biologiya.sh
# Serverda: cd /root/uzzehn && bash deploy_biologiya.sh quruq   — production NUSXASIda yozish+takror+orqaga, jonli bazaga tegmaydi
#           cd /root/uzzehn && bash deploy_biologiya.sh jonli   — zaxira -> yozish -> mavzu bo'yicha SELECT
# Bot restart shart emas. Orqaga: venv/bin/python migrations/baza_biologiya_test_yukla.py --baza data/ai_ustoz.db --orqaga
set -euo pipefail
cd /root/uzzehn
PY=venv/bin/python
REJIM=${1:-quruq}
M=migrations/baza_biologiya_test_yukla.py
REP=/tmp/baza_biologiya_rep
df -h / | tail -1
$PY $M --baza data/ai_ustoz.db --quruq

if [ "$REJIM" = quruq ]; then
  mkdir -p "$REP"
  $PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('$REP/db.db');a.backup(b);b.close()"
  $PY $M --baza "$REP/db.db"
  $PY $M --baza "$REP/db.db"           # takror: 0 yozilishi kerak
  $PY $M --baza "$REP/db.db" --orqaga
  rm -f "$REP"/db.db "$REP"/db.db.baza_biologiya_*.bak
  rmdir "$REP"
  echo "QURUQ OK"; exit 0
fi

[ "$REJIM" = jonli ] || { echo "rejim: quruq | jonli"; exit 2; }
Z=/root/backups/uzzehn_baza_biologiya_$(date +%Y%m%d_%H%M%S)
mkdir -p "$Z"
$PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('$Z/ai_ustoz.db');a.backup(b);b.close()"
echo "zaxira: $Z/ai_ustoz.db"
$PY $M --baza data/ai_ustoz.db
$PY - <<'PY'
import sqlite3
d = sqlite3.connect('data/ai_ustoz.db')
for r in d.execute("select p.code, count(*) from tests t join topics p on p.id=t.topic_id "
                   "where t.source like 'baza:biologiya:%' and t.is_published=1 group by 1 order by 1"):
    print(*r)
PY
journalctl -u uzzehn_bot --since "-2 min" --no-pager | grep -iE "error|traceback" | tail -5 || true
