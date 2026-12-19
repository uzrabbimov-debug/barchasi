#!/usr/bin/env bash
# Geografiya: Telegram to'plamlaridan 6 486 kalitli yopiq savol (MS bloklari T1–T14) — 12.10.2026 tayyorlandi.
# FAQAT egasining aniq ruxsati bilan. Serverda: cd /root/uzzehn && bash migrations/geografiya_tg_testlar_deploy.sh [mashq|jonli]
# Oldin serverga ko'chiriladi (lokaldan): migrations/geografiya_tg_test_yukla.py, migrations/geografiya_tg_testlar_deploy.sh,
#   data/geografiya_tg/ (items.json + 88 rasmli karta, ~15 MB). Kod o'zgarmaydi, restart shart emas.
#   mashq — production bazasining NUSXASIda (/tmp): yozish, takror (0), orqaga; jonli bazaga tegmaydi
#   jonli — zaxira -> yozish -> tekshiruv
# Orqaga: venv/bin/python migrations/geografiya_tg_test_yukla.py --baza data/ai_ustoz.db --orqaga
#         (urinish bo'lgan savollar o'chirilmaydi — is_published=0; mavzular geo: savollari bilan umumiy, tegilmaydi)
set -euo pipefail
cd /root/uzzehn
PY=venv/bin/python
REJIM=${1:-mashq}
Z=/root/backups/uzzehn_geografiya_tg_$(date +%Y%m%d_%H%M%S)
df -h / | tail -1

if [ "$REJIM" = mashq ]; then
  rm -rf /tmp/geotg_rep && mkdir -p /tmp/geotg_rep
  $PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('/tmp/geotg_rep/db.db');a.backup(b);b.close()"
  $PY migrations/geografiya_tg_test_yukla.py --baza /tmp/geotg_rep/db.db
  $PY migrations/geografiya_tg_test_yukla.py --baza /tmp/geotg_rep/db.db        # takror: 0 yozilishi kerak
  $PY - <<'PY'
import os, sqlite3
d = sqlite3.connect('/tmp/geotg_rep/db.db')
q = lambda s, *a: d.execute(s, a).fetchall()
print("geotg savol:", q("select count(*) from tests where source like 'geotg:%'"))
print("mavzu bo'yicha:", q("select p.code, count(*) from tests t join topics p on p.id=t.topic_id "
                           "where t.source like 'geotg:%' group by 1 order by 1"))
im = [r[0] for r in q("select image_path from tests where source like 'geotg:%' and image_path is not null")]
print("karta:", len(im), "diskda:", sum(os.path.isfile(x) for x in im))
PY
  $PY migrations/geografiya_tg_test_yukla.py --baza /tmp/geotg_rep/db.db --orqaga
  rm -rf /tmp/geotg_rep
  echo "MASHQ OK"; exit 0
fi

[ "$REJIM" = jonli ] || { echo "rejim: mashq | jonli"; exit 2; }
mkdir -p $Z
$PY -c "import sqlite3;a=sqlite3.connect('data/ai_ustoz.db');b=sqlite3.connect('$Z/ai_ustoz.db');a.backup(b);b.close()"
echo "zaxira: $Z/ai_ustoz.db"
$PY migrations/geografiya_tg_test_yukla.py --baza data/ai_ustoz.db
$PY -c "
import sqlite3; d=sqlite3.connect('data/ai_ustoz.db')
print('geotg:', d.execute(\"select count(*) from tests where source like 'geotg:%' and is_published=1\").fetchone())"
journalctl -u uzzehn_bot --since "-1 min" --no-pager | grep -iE "error|traceback" | tail -5 || true
