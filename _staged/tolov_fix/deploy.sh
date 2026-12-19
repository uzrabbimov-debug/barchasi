#!/bin/bash
# UZZEHN to'lov oqimi tuzatishi (19.12.2026). Faqat 01:30–05:00 da, tasdiqdan keyin ishga tushiriladi.
set -e
cd /root/uzzehn
TS=$(date +%Y%m%d_%H%M)
cp bot/handlers/sotuv/premium.py backup/premium.py.bak_tolov_$TS
cp _staged/tolov_fix/premium.py bot/handlers/sotuv/premium.py
cp _staged/tolov_fix/tolov_eslatma_avto.py tolov_eslatma_avto.py
venv/bin/python -m py_compile bot/handlers/sotuv/premium.py tolov_eslatma_avto.py
cat > /etc/systemd/system/uzzehn-tolov-eslatma.service <<'U'
[Unit]
Description=UZZEHN to'lov eslatmasi (1 soat / 24 soat)
[Service]
Type=oneshot
WorkingDirectory=/root/uzzehn
ExecStart=/root/uzzehn/venv/bin/python -I /root/uzzehn/tolov_eslatma_avto.py --yubor
U
cat > /etc/systemd/system/uzzehn-tolov-eslatma.timer <<'U'
[Unit]
Description=UZZEHN to'lov eslatmasi har 30 daqiqada
[Timer]
OnCalendar=*:05,35
Persistent=false
[Install]
WantedBy=timers.target
U
systemctl daemon-reload
systemctl restart uzzehn_bot.service
sleep 8
systemctl is-active uzzehn_bot.service
systemctl enable --now uzzehn-tolov-eslatma.timer
git add bot/handlers/sotuv/premium.py tolov_eslatma_avto.py && git commit -qm "To'lov oqimi: kurs/intensiv uchun karta va chek bot ichida; 1 soat va 24 soatlik avtomatik eslatma" && git log --oneline | head -1
echo DEPLOY_OK
