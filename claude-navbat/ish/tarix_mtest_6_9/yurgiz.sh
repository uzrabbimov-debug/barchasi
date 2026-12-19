#!/bin/bash
# Tarix 6–9-sinf mavzulashgan testlar: Codex navbati. Audit (Topshiriq 5) tugashini kutadi, so'ng ishlaydi.
cd /opt/claude-navbat/ish/tarix_mtest_6_9 || exit 1
CX=/root/.codex/packages/app-server-daemon/releases/0.174.0-x86_64-unknown-linux-musl/bin/codex
log(){ echo "$(date '+%F %T') $*" >> holat.log; }
log "navbat boshlandi"
while pgrep -f kutib_yurgiz.sh >/dev/null; do sleep 120; done
log "audit navbati bo'shadi"
END=$(( $(date +%s) + 16*3600 ))
i=0
while [ ! -f TUGADI ] && [ $(date +%s) -lt $END ]; do
  i=$((i+1)); before=$(ls data/*/*.json 2>/dev/null | wc -l)
  $CX exec --skip-git-repo-check -s workspace-write -C /opt/claude-navbat/ish/tarix_mtest_6_9 - < PROMPT.md > codex_$i.log 2>&1
  after=$(ls data/*/*.json 2>/dev/null | wc -l)
  log "run $i: mavzular $before -> $after"
  bash chiz_hammasi.sh >> holat.log 2>&1
  if grep -q "usage limit" codex_$i.log; then log "limit — 30 daqiqa kutish"; sleep 1800; continue; fi
  [ "$after" -eq "$before" ] && { nz=$((nz+1)); [ ${nz:-0} -ge 3 ] && { log "3 marta o'sish yo'q — to'xtadi"; break; }; } || nz=0
  sleep 20
done
log "navbat tugadi"
