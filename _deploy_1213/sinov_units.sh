mkdir -p /root/uzzehn/tools && cp /root/uzzehn/_deploy_1213/sinov_premium.py /root/uzzehn/tools/sinov_premium.py
cat > /etc/systemd/system/uzzehn-sinov.service <<U
[Unit]
Description=UZZEHN 1 kunlik sinov Premium
[Service]
Type=oneshot
WorkingDirectory=/root/uzzehn
ExecStart=/root/uzzehn/venv/bin/python /root/uzzehn/tools/sinov_premium.py
U
cat > /etc/systemd/system/uzzehn-sinov.timer <<U
[Timer]
OnCalendar=*:0/15
Persistent=false
[Install]
WantedBy=timers.target
U
cat > /etc/systemd/system/uzzehn-deploy1213.service <<U
[Unit]
Description=UZZEHN tunggi joylash 13.12
[Service]
Type=oneshot
ExecStart=/bin/bash /root/uzzehn/_deploy_1213/deploy_1213.sh
U
cat > /etc/systemd/system/uzzehn-deploy1213.timer <<U
[Timer]
OnCalendar=2026-12-13 01:35:00 Asia/Tashkent
Persistent=false
[Install]
WantedBy=timers.target
U
systemctl daemon-reload && systemctl enable --now uzzehn-sinov.timer uzzehn-deploy1213.timer >/dev/null 2>&1
systemctl list-timers --no-pager | grep -E "sinov|deploy1213"
