#!/bin/bash
# Codex limiti tiklangach (23:16 dan keyin) bir marta ishga tushadi; limit bo'lsa 30 daqiqada qayta urinadi (eng ko'pi 6 marta)
cd /opt/claude-navbat/ish/tarix_audit_1206 || exit 1
CX=/root/.codex/packages/app-server-daemon/releases/0.174.0-x86_64-unknown-linux-musl/bin/codex
T=$(date -d "23:20" +%s); N=$(date +%s); [ $T -gt $N ] && sleep $((T-N))
for i in 1 2 3 4 5 6; do
  [ -f TUGADI ] && break
  $CX exec --skip-git-repo-check -s workspace-write -C /opt/claude-navbat/ish/tarix_audit_1206 - < PROMPT.md > codex_$i.log 2>&1
  grep -q "usage limit" codex_$i.log && { sleep 1800; continue; }
  break
done
echo "$(date '+%F %T') kutib_yurgiz tugadi" >> holat.log
