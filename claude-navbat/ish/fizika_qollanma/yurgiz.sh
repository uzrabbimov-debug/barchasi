#!/bin/bash
D=/opt/claude-navbat/ish/fizika_qollanma; cd $D
C=/opt/uzzehn-codex/node_modules/@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl/bin/codex
for i in 1 2 3 4 5 6 7 8; do
  [ -f natija/TUGADI ] && break
  echo "$(date '+%F %T') urinish $i" >> yurish.log
  $C exec -s workspace-write --skip-git-repo-check -C $D -c model_reasoning_effort=high \
    "VAZIFA.md ni to'liq o'qi va bajar. natija/ da tayyor bo'lganlarini qayta yozma, davom ettir. Oxirida natija/TUGADI yarat." >> yurish.log 2>&1 < /dev/null
  rc=$?; echo "$(date '+%F %T') rc=$rc" >> yurish.log
  [ $rc -eq 75 ] && sleep 1800
done
