#!/bin/bash
# UZZEHN agent 1-bosqich o'rnatish (root). Token so'ralmaydi — uni egasi keyin `uzzehn-agent-token` bilan kiritadi.
set -euo pipefail
id uzagent >/dev/null 2>&1 || useradd --system --home-dir /var/lib/uzzehn-agent --shell /usr/sbin/nologin uzagent
install -d -m 750 -o root -g uzagent /etc/uzzehn-agent
install -d -m 750 -o uzagent -g uzagent /var/lib/uzzehn-agent /var/log/uzzehn-agent
install -m 755 -o root -g root uzzehn_agent_exec.py /usr/local/bin/uzzehn_agent_exec.py
cat > /usr/local/sbin/uzzehn-agent-token <<'T'
#!/bin/bash
# Egasi ishga tushiradi: bot tokenini yashirin kiritadi, keyin xizmatni yoqadi.
set -e
read -rsp "@uzzehn_bot tokenini kiriting (ekranda ko'rinmaydi): " TK; echo
BID=${TK%%:*}
umask 027
printf 'BOT_TOKEN=%s\nBOT_ID=%s\nCHAT_ID=8309493312\nDEFAULT_TIMEOUT=240\nMAX_TIMEOUT=1800\n' "$TK" "$BID" > /etc/uzzehn-agent/agent.env
chown root:uzagent /etc/uzzehn-agent/agent.env; chmod 640 /etc/uzzehn-agent/agent.env
systemctl enable --now uzzehn-agent-exec.service uzzehn-agent-watchdog.timer
sleep 4; systemctl is-active uzzehn-agent-exec && echo "TAYYOR: ijro moduli ishlayapti"
T
chmod 700 /usr/local/sbin/uzzehn-agent-token
cat > /etc/systemd/system/uzzehn-agent-exec.service <<'U'
[Unit]
Description=UZZEHN agent — xavfsiz ijro moduli (1-bosqich)
After=network-online.target
Wants=network-online.target
ConditionPathExists=/etc/uzzehn-agent/agent.env
[Service]
User=uzagent
Group=uzagent
ExecStart=/usr/bin/python3 /usr/local/bin/uzzehn_agent_exec.py
Restart=always
RestartSec=5
Nice=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/lib/uzzehn-agent /var/log/uzzehn-agent
[Install]
WantedBy=multi-user.target
U
cat > /usr/local/sbin/uzzehn-agent-watchdog.sh <<'W'
#!/bin/bash
[ -f /etc/uzzehn-agent/agent.env ] || exit 0
hb=$(cat /var/lib/uzzehn-agent/heartbeat 2>/dev/null || echo 0)
if [ $(( $(date +%s) - hb )) -gt 90 ]; then systemctl restart uzzehn-agent-exec; echo "$(date '+%F %T') watchdog restart" >> /var/log/uzzehn-agent/watchdog.log; fi
W
chmod 750 /usr/local/sbin/uzzehn-agent-watchdog.sh
cat > /etc/systemd/system/uzzehn-agent-watchdog.service <<'U'
[Unit]
Description=UZZEHN agent watchdog
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/uzzehn-agent-watchdog.sh
U
cat > /etc/systemd/system/uzzehn-agent-watchdog.timer <<'U'
[Unit]
Description=UZZEHN agent watchdog — har 2 daqiqada
[Timer]
OnBootSec=2min
OnUnitActiveSec=2min
[Install]
WantedBy=timers.target
U
systemctl daemon-reload
echo "O'RNATILDI. Tokenni egasi kiritadi: uzzehn-agent-token"
