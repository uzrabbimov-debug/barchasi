#!/usr/bin/env bash
# FAQAT KOD yangilanadi — BAZAGA UMUMAN TEGILMAYDI.
#
# Foydalanish (loyiha papkasida, uzzehn_deploy.zip yuklangach):
#     unzip -o uzzehn_deploy.zip kod_yangilash.sh
#     bash kod_yangilash.sh
#
# Skriptning o'zi zipdan avval audit vositasini chiqaradi — u
# serverda hali bo'lmasligi mumkin.
#
# NEGA ALOHIDA SKRIPT. `server_update.sh` va `full_update.sh` ikkalasi
# ham bazaga YOZADI: `init_db`, `seed_method_types`, `fanlar_qosh`,
# `baza_import --apply`, `fan_bogla --yoz` va boshqalar. Ular odatdagi
# yangilanish uchun to'g'ri, lekin «kodni yangila, bazaga tegma»
# talabiga mos kelmaydi.
#
# Bu skript bazaga bitta ham so'rov yubormaydi:
#   zaxira → unzip → kod yuklanishini tekshirish → restart → holat.
#
# QACHON ISHLATILADI. Faqat SXEMA O'ZGARMAGAN yangilanishda. Agar
# yangi ustun yoki jadval qo'shilgan bo'lsa, kod eski bazada
# yiqiladi — o'shanda `full_update.sh` va tegishli ko'chirma kerak.
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
ZIP="uzzehn_deploy.zip"
PY="$APP_DIR/venv/bin/python"
BACKUP="/root/backups/kod_$(date +%Y%m%d_%H%M%S)"

cd "$APP_DIR"
echo "▶ Loyiha papkasi: $APP_DIR"
echo "▶ BAZAGA TEGILMAYDI — faqat kod almashtiriladi."

# ── 0) AUDIT + TEKSHIRILGAN DB ZAXIRASI ────────────────────────────────
# 2-band: «Backup PASS bo'lmasa: DEPLOYNI TO'XTAT». Shuning uchun bu
# birinchi qadam: yiqilsa hech narsa almashtirilmaydi.
#
# Zaxira faqat fayl nusxalash emas — nusxaning O'ZIDAN qator sanoqlari
# qayta o'qiladi va manba bilan solishtiriladi. Buzuq nusxa ham
# to'g'ri hajmda bo'lishi mumkin, shuning uchun hajm yetarli mezon emas.
#
# Bu qadam bazaga FAQAT O'QISH uchun ulanadi (`mode=ro`).
#
# Vositaning O'ZI zipdan oldin chiqariladi: serverda hali eski versiya
# turgan yoki umuman yo'q bo'lishi mumkin. Bu `bot/` va `webapp/` ga
# tegmaydi — ular 2-qadamda, zaxiradan keyin almashtiriladi.
if [ ! -f "$ZIP" ]; then
  echo "✗ $ZIP topilmadi. Avval WinSCP bilan yuklang."
  exit 1
fi
unzip -o "$ZIP" 'tools/supurgi/server_audit.py' 'migrations/_zaxira.py' >/dev/null

echo "───────── AUDIT VA ZAXIRA ─────────"
if ! "$PY" -m tools.supurgi.server_audit; then
  echo "✗ Audit/zaxira PASS bo'lmadi — DEPLOY TO'XTATILDI. Kodga tegilmadi."
  exit 1
fi

# ── 1) KOD ZAXIRASI ─────────────────────────────────────────────────────
# Kod papkalari zaxiralanadi: tekshiruv yiqilsa shulardan tiklaymiz.
# `data/` ham nusxalanadi — unga tegmaymiz, lekin qaytish nuqtasi
# bo'lgani yaxshi.
mkdir -p "$BACKUP"
for d in bot webapp migrations; do
  [ -d "$d" ] && cp -r "$d" "$BACKUP/"
done
[ -f .env ] && cp .env "$BACKUP/"
[ -d data ] && cp -r data "$BACKUP/" && echo "  ✓ data/ zaxiralandi (tegilmaydi)"
echo "▶ Zaxira: $BACKUP"

# ── 2) UNZIP ────────────────────────────────────────────────────────────
# `.env` va `data/` zipda YO'Q — ular ustiga yozilmaydi.
if [ ! -f "$ZIP" ]; then
  echo "✗ $ZIP topilmadi. Avval WinSCP bilan yuklang."
  exit 1
fi
unzip -o "$ZIP" >/dev/null && echo "▶ Kod yangilandi"

# ── 3) TEKSHIRUV (restartdan OLDIN) ────────────────────────────────────
tiklash() {
  echo "✗ Kod yuklanmadi — zaxiradan tiklanmoqda:"
  cat /tmp/kod_yangilash_xato.txt
  for d in bot webapp migrations; do
    [ -d "$BACKUP/$d" ] && rm -rf "$d" && cp -r "$BACKUP/$d" "$d"
  done
  systemctl restart uzzehn_bot uzzehn_web 2>/dev/null || true
  echo "↩ Eski kod tiklandi, bot qayta ishga tushirildi."
  exit 1
}

"$PY" -c "import bot.main" 2>/tmp/kod_yangilash_xato.txt || tiklash
echo "▶ bot.main yuklandi ✅"
"$PY" -c "import webapp.server" 2>>/tmp/kod_yangilash_xato.txt || tiklash
echo "▶ webapp.server yuklandi ✅"

# ── 4) RESTART ──────────────────────────────────────────────────────────
systemctl restart uzzehn_bot 2>/dev/null && echo "▶ uzzehn_bot qayta ishga tushdi" \
  || echo "  ! uzzehn_bot service topilmadi"
systemctl restart uzzehn_web 2>/dev/null && echo "▶ uzzehn_web qayta ishga tushdi" \
  || echo "  ! uzzehn_web service topilmadi"

# ── 5) HOLAT ────────────────────────────────────────────────────────────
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

# ── 6) BAZA TEGILMAGANINI ISBOTLASH (29, 30-band) ──────────────────────
# «Tegmadim» degan so'z dalil emas. Deploydan oldingi surat bilan
# hozirgi holat solishtiriladi: sxema farqi 0 va qator kamayishi 0
# bo'lishi shart.
echo "───────── BAZA TEKSHIRUVI ─────────"
if ! "$PY" -m tools.supurgi.server_audit --tekshir; then
  echo "✗ BAZA O'ZGARGAN — kutilmagan holat. Zaxira: backup/ ichidagi oxirgi papka"
  exit 1
fi

echo "✅ Kod yangilandi. Bazaga tegilmadi. Kod zaxirasi: $BACKUP"
