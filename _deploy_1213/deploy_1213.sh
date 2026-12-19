#!/bin/bash
# 13.12.2026 01:35 Toshkent: UZZEHN tunggi joylash (zaxira + o'zgartirish + restart + tekshiruv + orqaga qaytish)
D=/root/uzzehn/_deploy_1213; B=/root/backup/deploy_1213; L=$D/deploy.log
exec >>$L 2>&1; echo "=== $(date) ==="
cd /root/uzzehn
FILES="bot/handlers/umumiy/common.py bot/handlers/oquv/fan_tanlash.py bot/main.py bot/services/umumiy/notifier.py"
mkdir -p $B && for f in $FILES; do mkdir -p $B/$(dirname $f); cp -p $f $B/$f; done
cp -p data/ai_ustoz.db $B/ai_ustoz.db.bak 2>/dev/null
TOK=$(grep -E '^BOT_TOKEN=' .env | head -1 | cut -d= -f2- | tr -d '"'"'"'')
xabar() { curl -s -o /dev/null "https://api.telegram.org/bot$TOK/sendMessage" --data-urlencode chat_id=8309493312 --data-urlencode "text=$1"; }
qaytar() { for f in $FILES; do cp -p $B/$f $f; done; rm -f bot/handlers/umumiy/tezkor3.py bot/handlers/umumiy/challenge30.py; systemctl restart uzzehn_bot; xabar "⚠️ UZZEHN tunggi joylash orqaga qaytarildi: $1. Bot eski holatda ishlayapti."; exit 1; }
venv/bin/python $D/patch_1213.py /root/uzzehn || qaytar "patch xatosi"
venv/bin/python -m py_compile bot/handlers/umumiy/tezkor3.py bot/handlers/umumiy/challenge30.py bot/handlers/umumiy/common.py bot/main.py || qaytar "sintaksis"
T0=$(date '+%Y-%m-%d %H:%M:%S')
systemctl restart uzzehn_bot; sleep 45
systemctl is-active --quiet uzzehn_bot || qaytar "servis ishga tushmadi"
if journalctl -u uzzehn_bot --since "$T0" --no-pager | grep -q -E "Traceback|ImportError|SyntaxError"; then qaytar "ishga tushishda xato"; fi
# kunlik challenge va sinov premium taymerlari
cat > /etc/systemd/system/uzzehn-ch30.service <<U
[Unit]
Description=UZZEHN 30 kunlik challenge kunlik vazifa
[Service]
Type=oneshot
WorkingDirectory=/root/uzzehn
ExecStart=/root/uzzehn/venv/bin/python /root/uzzehn/tools/challenge30_kunlik.py
U
cat > /etc/systemd/system/uzzehn-ch30.timer <<U
[Timer]
OnCalendar=*-*-* 08:00:00 Asia/Tashkent
Persistent=false
[Install]
WantedBy=timers.target
U
mkdir -p tools && cp $D/challenge30_kunlik.py tools/challenge30_kunlik.py
systemctl daemon-reload && systemctl enable --now uzzehn-ch30.timer
xabar "✅ UZZEHN tunggi joylash tugadi: tezkor 3 savol, 30 kunlik challenge (/challenge, ?start=a30), kunlik eslatma 20:00. Zaxira: $B"
echo DONE
