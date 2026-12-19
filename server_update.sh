#!/usr/bin/env bash
# Serverda yangilash — BITTA buyruq bilan.
# Foydalanish (loyiha papkasida, uzzehn_deploy.zip yuklangach):
#     bash server_update.sh
#
# Bajaradi: zaxira → unzip → paketlar → migratsiya+seed → import → restart → holat.
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"   # skript joylashgan papka = loyiha papkasi
ZIP="uzzehn_deploy.zip"
PY="$APP_DIR/venv/bin/python"
PIP="$APP_DIR/venv/bin/pip"
BACKUP="/root/backups/$(date +%Y%m%d_%H%M%S)"

cd "$APP_DIR"
echo "▶ Loyiha papkasi: $APP_DIR"

# 1) ZAXIRA — .env va data/ (zipda YO'Q, shuning uchun xavfsiz)
mkdir -p "$BACKUP"
[ -f .env ]      && cp .env "$BACKUP/" && echo "  ✓ .env zaxiralandi"
[ -d data ]      && cp -r data "$BACKUP/" && echo "  ✓ data/ zaxiralandi"
echo "▶ Zaxira: $BACKUP"

# 2) UNZIP — .env va data/ zipda yo'q, ustiga yozilmaydi
if [ ! -f "$ZIP" ]; then echo "✗ $ZIP topilmadi. Avval WinSCP bilan yuklang."; exit 1; fi
unzip -o "$ZIP" >/dev/null && echo "▶ Kod yangilandi (unzip -o)"

# 3) PAKETLAR (o'zgargan bo'lsa)
"$PIP" install -q -r requirements.txt && echo "▶ Paketlar tekshirildi"

# 4) MIGRATSIYA + SEED (yangi jadvallar, 2140 usul turi)
"$PY" -c "import asyncio; from bot.database import init_db; asyncio.run(init_db())" && echo "▶ init_db (jadvallar) OK"
"$PY" -m migrations.seed_method_types && echo "▶ Usul turlari seed OK"

# 5a) IDC RASMLARI (alohida arxiv — bo'lsa data/idc_images/ ga ochamiz)
if [ -f idc_images.zip ]; then
  mkdir -p data/idc_images
  unzip -o -q idc_images.zip -d data/ && echo "▶ IDC rasmlari ochildi ($(ls data/idc_images 2>/dev/null | wc -l) ta)"
fi

# 5b) SAVOL BANKASI import (mock + IDC — PDF/embeddings kerak emas)
if [ -f migrations/bank_export.json.gz ]; then
  "$PY" -m migrations.import_bank && echo "▶ Savol bankasi import OK"
else
  echo "  ! bank_export.json.gz yo'q — savol bankasi o'tkazildi"
fi

# 6) RESTART
systemctl restart uzzehn_bot 2>/dev/null && echo "▶ uzzehn_bot qayta ishga tushdi" || echo "  ! uzzehn_bot service topilmadi"
systemctl restart uzzehn_web 2>/dev/null && echo "▶ uzzehn_web qayta ishga tushdi" || echo "  ! uzzehn_web service topilmadi"

# 7) HOLAT
sleep 2
echo "───────── HOLAT ─────────"
systemctl is-active uzzehn_bot 2>/dev/null && echo "bot: ishlayapti ✅" || echo "bot: ❌ (jurnal: journalctl -u uzzehn_bot -n 30)"
systemctl is-active uzzehn_web 2>/dev/null && echo "web: ishlayapti ✅" || echo "web: ❌ (jurnal: journalctl -u uzzehn_web -n 30)"
echo "✅ Yangilash tugadi."
