#!/usr/bin/env bash
# Geografiyani botda ochish (06.10.2026). Serverda: cd /root/uzzehn && bash migrations/geografiya_ochish_20261006.sh [mashq|jonli]
#   mashq  — production bazasining NUSXASIda (/tmp) ikkala migratsiya; jonli bazaga tegmaydi
#   jonli  — zaxira -> nazariya (434 dars) -> testlar (1286) -> kod (2 qoida) -> fan ochiladi -> restart
# Orqaga: venv/bin/python migrations/geografiya_test_yukla.py --baza data/ai_ustoz.db --orqaga
#         venv/bin/python -m migrations.geografiya_premium_qollanma --baza data/ai_ustoz.db --orqaga
#         Z=/root/backups/uzzehn_geografiya_20261006; cp -p $Z/fan_qoidasi.py bot/services/oquv/;
#         cp -p $Z/namuna_oquv.py bot/services/oquv/namuna.py; cp -p $Z/namuna.py bot/services/namuna.py
#         venv/bin/python -c "import sqlite3;d=sqlite3.connect('data/ai_ustoz.db');d.execute('update subjects set is_active=0 where id=9');d.commit()"
#         systemctl restart uzzehn_bot uzzehn_web
set -euo pipefail
cd /root/uzzehn
PY=venv/bin/python
REJIM=${1:-mashq}
Z=/root/backups/uzzehn_geografiya_20261006

if [ "$REJIM" = mashq ]; then
  rm -rf /tmp/geo_rep && mkdir -p /tmp/geo_rep/naz
  $PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('/tmp/geo_rep/db.db');a.backup(b);b.close()"
  cp data/nazariya_tex/qism_indeks.json /tmp/geo_rep/naz/
  $PY -m migrations.geografiya_premium_qollanma --baza /tmp/geo_rep/db.db --nazariya /tmp/geo_rep/naz --yoz
  $PY migrations/geografiya_test_yukla.py --baza /tmp/geo_rep/db.db
  $PY migrations/geografiya_test_yukla.py --baza /tmp/geo_rep/db.db           # takror: 0 yozilishi kerak
  $PY - <<'PY'
import json, os, sqlite3
d = sqlite3.connect('/tmp/geo_rep/db.db')
q = lambda s, *a: d.execute(s, a).fetchall()
print("mavzu:", q("select count(*) from topics where subject_id=9"), "savol:", q("select count(*) from tests t join topics p on p.id=t.topic_id where p.subject_id=9"))
ix = json.load(open('/tmp/geo_rep/naz/qism_indeks.json'))
sids = [str(r[0]) for r in q("select s.id from subtopics s join topics t on t.id=s.topic_id where t.subject_id=9 and t.section_no<141")]
print("nazariya fayli bor:", sum(1 for s in sids if s in ix and os.path.isfile('/tmp/geo_rep/naz/' + ix[s])), "/", len(sids))
print("karta fayli bor:", sum(os.path.isfile(r[0]) for r in q("select image_path from tests where source like 'geo:%'")))
PY
  rm -rf /tmp/geo_rep
  echo "MASHQ OK"; exit 0
fi

[ "$REJIM" = jonli ] || { echo "rejim: mashq | jonli"; exit 2; }
mkdir -p $Z
cp -p bot/services/oquv/fan_qoidasi.py $Z/fan_qoidasi.py
cp -p bot/services/oquv/namuna.py $Z/namuna_oquv.py
cp -p bot/services/namuna.py $Z/namuna.py
cp -p data/nazariya_tex/qism_indeks.json $Z/qism_indeks.json
$PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('$Z/ai_ustoz.db');a.backup(b);b.close()"
$PY -m migrations.geografiya_premium_qollanma --baza data/ai_ustoz.db --yoz
$PY migrations/geografiya_test_yukla.py --baza data/ai_ustoz.db
cp migrations/geografiya_ochish_20261006_fan_qoidasi.py bot/services/oquv/fan_qoidasi.py
for f in bot/services/oquv/namuna.py bot/services/namuna.py; do
  grep -q '^NAMUNASIZ_FANLAR = {5} ' $f
  sed -i 's/^NAMUNASIZ_FANLAR = {5} .*$/NAMUNASIZ_FANLAR = {5, 9}       # 5 — tarix, 9 — geografiya (06.10.2026)/' $f
done
$PY -c "
from bot.services.oquv import fan_qoidasi as F, namuna as N
q = F.ol('geography'); assert not q.progressiya_qulfi and q.erkin_navigatsiya, q
assert 9 in N.NAMUNASIZ_FANLAR; print('kod OK')"
$PY -c "import sqlite3;d=sqlite3.connect('data/ai_ustoz.db');d.execute('update subjects set is_active=1 where id=9');d.commit()"
systemctl restart uzzehn_bot uzzehn_web
sleep 8
systemctl is-active uzzehn_bot uzzehn_web
journalctl -u uzzehn_bot --since "-1 min" --no-pager | grep -iE "error|traceback" | tail -5 || true
echo "JONLI OK"
