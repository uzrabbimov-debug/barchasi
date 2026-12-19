#!/bin/bash
# Kino bot bazasining kunlik zaxirasi (19.12.2026). Oxirgi 14 ta nusxa saqlanadi.
set -euo pipefail
D=/root/backup/kino
mkdir -p "$D"
TS=$(date +%Y%m%d_%H%M)
/root/kinobot/movie_bot/venv/bin/python -I -c "import sqlite3,sys;s=sqlite3.connect('file:/root/kinobot/movie_bot/data/movies.db?mode=ro',uri=True);d=sqlite3.connect(sys.argv[1]);s.backup(d);d.close()" "$D/movies_$TS.db"
gzip -f "$D/movies_$TS.db"
chmod 600 "$D/movies_$TS.db.gz"
ls -1t "$D"/movies_*.db.gz | tail -n +15 | xargs -r rm -f
