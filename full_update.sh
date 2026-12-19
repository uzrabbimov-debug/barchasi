#!/usr/bin/env bash
# TO'LIQ yangilanish — butun kod almashtiriladi (bot/, webapp/, migrations/).
#
# Foydalanish (loyiha papkasida, uzzehn_deploy.zip yuklangach):
#     unzip -o uzzehn_deploy.zip full_update.sh
#     bash full_update.sh
#
# Nega to'liq. QA tuzatishlari `premium.py`, `placement.py`,
# `middlewares.py`, `main.py` kabi MAVJUD fayllarga tegadi. Ularni
# qisman almashtirish eski va yangi kodni aralashtirib yuboradi —
# aynan shu bot ikki marta ishga tushmay qolgan edi. To'liq almashtirish
# bunday nomuvofiqlikni yo'q qiladi.
#
# Himoya: restartdan OLDIN kod yuklanishi tekshiriladi. Yuklanmasa —
# hamma narsa zaxiradan tiklanadi va bot eski holida ishlashda davom etadi.
#
# TEGILMAYDI: .env, data/ (jonli baza), venv/
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
ZIP="uzzehn_deploy.zip"
PY="$APP_DIR/venv/bin/python"
PIP="$APP_DIR/venv/bin/pip"
BACKUP="/root/backups/full_$(date +%Y%m%d_%H%M%S)"

cd "$APP_DIR"
echo "▶ To'liq yangilanish"
echo "▶ Loyiha papkasi: $APP_DIR"

[ -f "$ZIP" ] || { echo "✗ $ZIP topilmadi. Avval WinSCP bilan yuklang."; exit 1; }
[ -x "$PY" ]  || { echo "✗ venv topilmadi: $PY"; exit 1; }

# ── 1) ZAXIRA ───────────────────────────────────────────────────────────
mkdir -p "$BACKUP"
[ -f .env ]        && cp .env "$BACKUP/"
[ -d data ]        && cp -r data "$BACKUP/data"
for d in bot webapp migrations; do
  [ -d "$d" ] && cp -r "$d" "$BACKUP/$d"
done
echo "▶ Zaxira: $BACKUP"

# ── 2) KOD ──────────────────────────────────────────────────────────────
# Paket eskimi? Bu eng ko'p vaqt yeydigan xato bo'lgan: server eski
# zip ni qayta-qayta ochib, «yangilandi» deb yozardi — aslida kod
# o'zgarmasdi. Shuning uchun paket sanasi va versiyasi ko'rsatiladi.
echo "▶ Paket: $(ls -la "$ZIP" | awk '{print $5" bayt · "$6" "$7" "$8}')"

unzip -o "$ZIP" >/dev/null
echo "▶ Kod ochildi"
[ -f VERSION ] && echo "▶ Kod versiyasi: $(cat VERSION)"

"$PIP" install -q -r requirements.txt && echo "▶ Paketlar tekshirildi"

# ── 2b) SHRIFT ──────────────────────────────────────────────────────────
# Savol rasmlari Pillow bilan chiziladi. Serverda TTF shrift bo'lmasa
# Pillow ~10 pikselli bitmap shriftga tushadi va o'quvchi BO'SH kulrang
# rasm oladi. Shuning uchun shrift bor-yo'qligi tekshiriladi.
if ! "$PY" -c "from bot.services.kontent.latex_render import shrift_bormi; import sys; sys.exit(0 if shrift_bormi() else 1)" 2>/dev/null; then
  echo "▶ Shrift topilmadi — o'rnatilmoqda"
  (apt-get install -y -qq fonts-dejavu-core >/dev/null 2>&1     || apt-get update -qq >/dev/null 2>&1 && apt-get install -y -qq fonts-dejavu-core >/dev/null 2>&1) || true
  if "$PY" -c "from bot.services.kontent.latex_render import shrift_bormi; import sys; sys.exit(0 if shrift_bormi() else 1)" 2>/dev/null; then
    echo "  ✅ Shrift o'rnatildi"
  else
    echo "  ⚠️ SHRIFT YO'Q — savollar rasm o'rniga MATN bo'lib chiqadi."
    echo "     Tuzatish: apt-get install -y fonts-dejavu-core"
  fi
else
  echo "▶ Shrift joyida"
fi

# ── 3) BAZA ─────────────────────────────────────────────────────────────
# Savol bankasi importi ATAYLAB o'tkazib yuboriladi: u jonli bankni
# almashtiradi va bu yangilanishning maqsadi emas. Kerak bo'lsa:
#     venv/bin/python -m migrations.import_bank
"$PY" -c "import asyncio; from bot.database import init_db; asyncio.run(init_db())" \
  && echo "▶ init_db OK"

"$PY" -m migrations.fanlar_qosh || echo "  ! fanlar_qosh o'tkazildi"
"$PY" -m migrations.import_mock || echo "  ! import_mock o'tkazildi"
# Tarix ro'yxatda ochiq qolsin: `fanlar_qosh` uni nofaol qilib
# qo'shadi va qaytib tegmaydi, uni yoquvchi `uch_fan` esa bu
# quvurda yo'q edi — tarix shu sabab oylab ko'rinmay qolgan.
"$PY" -m migrations.tarix_yoqish || echo "  ! tarix_yoqish o'tkazildi"
# Eskirgan namuna variantlarni olib tashlaymiz (idempotent)
"$PY" -m migrations.mock_ochir || echo "  ! mock_ochir o'tkazildi"
# Ro'yxatdagi Telegram ID larga rol beradi (birinchi admin uchun)
"$PY" -m migrations.rol_qosh || echo "  ! rol_qosh o'tkazildi"
# Savol bankasida fan bog'lanishini mavzudan tiklaydi
"$PY" -m migrations.fan_bogla --yoz || echo "  ! fan_bogla o'tkazildi"
# Modelga qo'shilgan yangi ustunlar (init_db ularni qo'shmaydi)
"$PY" -m migrations.ustun_qosh || echo "  ! ustun_qosh o'tkazildi"
# Eski rol nomlari yangisiga (expert -> video)
"$PY" -m migrations.rol_kochir || echo "  ! rol_kochir o'tkazildi"
# Mock bir marta ishlanadi — eski mocklarga chegarani qo'yadi (bir martalik)
"$PY" -m migrations.urinish_chegarasi || echo "  ! urinish_chegarasi o'tkazildi"
# O'QUV BAZASI (fan -> mavzu -> qism -> usul -> savol).
#
# NEGA BU YERDA. `data/` zaxiradan tashqari TEGILMAYDI, ya'ni yangi
# savollar shunchaki zip bilan bormaydi. 2026-09-05 da aynan shu
# sezildi: lokalda tarixdan 174 ta test bor edi, serverda 104 ta —
# deploy «muvaffaqiyatli» tugagan bo'lsa ham. `baza_import` qo'shimcha
# qiladi, hech narsani o'chirmaydi va mavjud savol matnini qayta
# yozmaydi (moduldagi «XAVFSIZLIK QOIDALARI» ga qarang).
"$PY" -m migrations.baza_import --apply || echo "  ! baza_import o'tkazildi"
# Tarix: «har mavzu 20 test» to'plami (6-sinf, 49 dars, 980 savol).
#
# NEGA ALOHIDA. Savollar `baza_import` dan kelmaydi: ular docx dan
# terilgan va `data/tarix_har_mavzu_20.json` da turadi. Ro'yxatga
# qo'shilmasa, serverni zaxiradan tiklashda 980 savol jimgina
# yo'qolardi. Migratsiya takror yozmaydi: (mavzu, savol matni)
# juftligi bo'yicha mavjudini o'tkazib yuboradi.
"$PY" -m migrations.tarix_har_mavzu_20_yukla --yoz || echo "  ! tarix_har_mavzu_20 o'tkazildi"
# O'sha to'plamning 7-sinf davomi (O'zbekiston 600 + Jahon 460 savol),
# manbasi `data/tarix_7sinf_har_mavzu_20.json`. Xuddi shunday takror
# yozmaydi.
"$PY" -m migrations.tarix_7sinf_har_mavzu_20_yukla --yoz || echo "  ! tarix_7sinf_har_mavzu_20 o'tkazildi"

# ── 4) TEKSHIRUV (restartdan OLDIN) ────────────────────────────────────
tiklash() {
  echo "✗ Kod yuklanmadi — zaxiradan tiklanmoqda:"
  cat /tmp/full_update_xato.txt
  for d in bot webapp migrations; do
    [ -d "$BACKUP/$d" ] && rm -rf "$d" && cp -r "$BACKUP/$d" "$d"
  done
  systemctl restart uzzehn_bot uzzehn_web 2>/dev/null || true
  echo "↩ Eski kod tiklandi, bot qayta ishga tushirildi."
  exit 1
}

"$PY" -c "import bot.main" 2>/tmp/full_update_xato.txt || tiklash
echo "▶ bot.main yuklandi ✅"
"$PY" -c "import webapp.server" 2>>/tmp/full_update_xato.txt || tiklash
echo "▶ webapp.server yuklandi ✅"

# ── 5) RESTART ──────────────────────────────────────────────────────────
systemctl restart uzzehn_bot 2>/dev/null && echo "▶ uzzehn_bot qayta ishga tushdi" \
  || echo "  ! uzzehn_bot service topilmadi"
systemctl restart uzzehn_web 2>/dev/null && echo "▶ uzzehn_web qayta ishga tushdi" \
  || echo "  ! uzzehn_web service topilmadi"

# ── 6) HOLAT ────────────────────────────────────────────────────────────
sleep 6
echo "───────── HOLAT ─────────"
if systemctl is-active uzzehn_bot >/dev/null 2>&1; then
  echo "bot: ishlayapti ✅"
else
  echo "bot: ❌ — jurnal:"
  journalctl -u uzzehn_bot -n 20 --no-pager
  echo "Tiklash uchun:  cp -r $BACKUP/bot $APP_DIR/ && systemctl restart uzzehn_bot"
fi
systemctl is-active uzzehn_web >/dev/null 2>&1 \
  && echo "web: ishlayapti ✅" || echo "web: ❌ (journalctl -u uzzehn_web -n 20)"

"$PY" - <<'PYEOF'
import sqlite3
from pathlib import Path
from bot.config import settings
db = sqlite3.connect(Path(settings.DATABASE_URL.split("///")[-1]))
try:
    mock = db.execute("SELECT COUNT(*) FROM mock_tests").fetchone()[0]
    ochiq = db.execute("SELECT COUNT(*) FROM mock_tests WHERE is_published=1").fetchone()[0]
    print(f"Mock variantlar: {mock} ta · e'lon qilingan: {ochiq} ta")
    if not ochiq:
        print("  → /mockadmin dan «🟢 E'lon qilish» bosing")
except Exception as e:
    print("Mock jadvallari o'qilmadi:", e)
PYEOF

echo "✅ Yangilanish tugadi. Zaxira: $BACKUP"
