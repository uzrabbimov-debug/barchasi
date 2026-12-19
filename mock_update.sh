#!/usr/bin/env bash
# Serverda MOCK TEST yangilanishi — BITTA buyruq bilan.
#
# Foydalanish (loyiha papkasida, mock_update.zip yuklangach):
#     unzip -o mock_update.zip mock_update.sh    # skript zip ichida
#     bash mock_update.sh
#
# MUHIM: bu yangilanish mavjud fayllarni ALMASHTIRMAYDI.
# Faqat yangi fayllar qo'shiladi, `bot/main.py` va `webapp/server.py` ga
# esa bir necha qator ulanadi (`migrations/mock_wire.py`). Sabab: serverdagi
# kod bu repodagidan eskiroq bo'lishi mumkin — mavjud fayllarni almashtirish
# ishlab turgan botni sindiradi.
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
ZIP="mock_update.zip"
PY="$APP_DIR/venv/bin/python"
BACKUP="/root/backups/mock_$(date +%Y%m%d_%H%M%S)"

# Versiya belgisi — qaysi skript ishlayotgani birinchi qatordanoq ko'rinsin.
# v1 mavjud fayllarni almashtirardi va serverni buzdi; v2 faqat ulaydi.
VERSIYA="v2 — mavjud fayllar almashtirilmaydi, faqat ulanadi"

cd "$APP_DIR"
echo "▶ Mock yangilanishi: $VERSIYA"
echo "▶ Loyiha papkasi: $APP_DIR"

if [ ! -f "$ZIP" ]; then
  echo "✗ $ZIP topilmadi. Avval WinSCP/scp bilan shu papkaga yuklang."
  exit 1
fi
if [ ! -x "$PY" ]; then
  echo "✗ venv topilmadi: $PY"
  exit 1
fi

# 1) ZAXIRA — baza va ulanadigan ikki fayl
mkdir -p "$BACKUP"
[ -f .env ] && cp .env "$BACKUP/"
[ -d data ] && cp -r data "$BACKUP/data"
for f in bot/main.py webapp/server.py; do
  [ -f "$f" ] && mkdir -p "$BACKUP/$(dirname "$f")" && cp "$f" "$BACKUP/$f"
done
echo "▶ Zaxira: $BACKUP"

# 2) UNZIP — .env va data/ zipda yo'q, ustiga yozilmaydi
unzip -o "$ZIP" >/dev/null
echo "▶ Yangi fayllar ochildi"

# 3) ULASH — mavjud fayllarga bir necha qator qo'shiladi (idempotent)
"$PY" -m migrations.mock_wire

# 4) BAZA — fanlar, mock jadvallari va ustunlari + variantlar importi
# Fanlar qo'shilmasa ham yangilanish davom etadi — mock ishlashi
# uchun fan ro'yxati shart emas, faqat tanlov kamroq bo'ladi.
"$PY" -m migrations.fanlar_qosh || echo "  ! fanlar_qosh o'tkazildi (yuqoridagi xato)"
"$PY" -m migrations.import_mock

# 5) SINTAKSIS TEKSHIRUVI — restartdan OLDIN.
#    Bot ishga tushmay qolgandan ko'ra, xato shu yerda ushlangani yaxshi.
if ! "$PY" -c "import bot.main" 2>/tmp/mock_import_xato.txt; then
  echo "✗ bot/main.py yuklanmadi — ulanish bekor qilinadi:"
  cat /tmp/mock_import_xato.txt
  cp "$BACKUP/bot/main.py" bot/main.py 2>/dev/null && echo "  ↩ bot/main.py zaxiradan tiklandi"
  exit 1
fi
echo "▶ bot.main yuklandi ✅"

if [ -f webapp/server.py ]; then
  if ! "$PY" -c "import webapp.server" 2>/tmp/mock_web_xato.txt; then
    echo "  ! webapp/server.py yuklanmadi — Mini App varaqasi ishlamaydi:"
    cat /tmp/mock_web_xato.txt
    cp "$BACKUP/webapp/server.py" webapp/server.py 2>/dev/null && echo "  ↩ tiklandi"
  else
    echo "▶ webapp.server yuklandi ✅"
  fi
fi

# 6) RESTART
systemctl restart uzzehn_bot 2>/dev/null && echo "▶ uzzehn_bot qayta ishga tushdi" \
  || echo "  ! uzzehn_bot service topilmadi"
systemctl restart uzzehn_web 2>/dev/null && echo "▶ uzzehn_web qayta ishga tushdi" \
  || echo "  ! uzzehn_web service topilmadi"

# 7) HOLAT
sleep 3
"$PY" - <<'PYEOF'
import sqlite3
from pathlib import Path
from bot.config import settings

yol = Path(settings.DATABASE_URL.split("///")[-1])
db = sqlite3.connect(yol)
mock = db.execute("SELECT COUNT(*) FROM mock_tests").fetchone()[0]
item = db.execute("SELECT COUNT(*) FROM mock_test_items").fetchone()[0]
ochiq = db.execute("SELECT COUNT(*) FROM mock_tests WHERE is_published = 1").fetchone()[0]
print("───────── MOCK HOLATI ─────────")
print(f"Variantlar: {mock} ta (topshiriqlar: {item})")
print(f"E'lon qilingan: {ochiq} ta")
if ochiq == 0:
    print("!! Hech bir variant e'lon qilinmagan — o'quvchilar ko'rmaydi.")
    print("   Botda /mockadmin -> variantni tanlang -> «🟢 E'lon qilish».")
for r in db.execute("SELECT slug, is_published, timer_mode, access_level FROM mock_tests ORDER BY id"):
    print(f"  {'🟢' if r[1] else '⚪️'} {r[0]:24} {r[2]:8} {r[3]}")
PYEOF

systemctl is-active uzzehn_bot >/dev/null 2>&1 \
  && echo "bot: ishlayapti ✅" \
  || echo "bot: ❌ (jurnal: journalctl -u uzzehn_bot -n 40)"

echo "✅ Mock yangilanishi tugadi."
echo "   Keyingi qadam: botda /mockadmin — taymer, bepul/premium va e'lonni belgilang."
