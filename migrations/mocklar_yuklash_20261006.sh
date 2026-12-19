#!/usr/bin/env bash
# 06.10.2026 tayyorlangan mocklarni botga yuklash. Serverda: cd /root/uzzehn && bash migrations/mocklar_yuklash_20261006.sh [mashq|jonli]
#   PREMIUM: fizika №11–21 (21 = MS 30.09.2026), tarix №15–24          — 21 ta
#   MS MOCK №01–20: matematika, fizika, tarix, geografiya                — 80 ta
# Faqat aniq --slug ro'yxati (--faqat boshqa mocklarni ham ushlab, qayta yozishi mumkin).
# Yuklagich o'zi zaxira oladi; orqaga: venv/bin/python -m migrations.premium_mock_yukla --orqaga
set -euo pipefail
cd /root/uzzehn
PY=venv/bin/python
SLUGLAR="uzzehn-premium-fizika-11,uzzehn-premium-fizika-12,uzzehn-premium-fizika-13,uzzehn-premium-fizika-14,uzzehn-premium-fizika-15,uzzehn-premium-fizika-16,uzzehn-premium-fizika-17,uzzehn-premium-fizika-18,uzzehn-premium-fizika-19,uzzehn-premium-fizika-20,uzzehn-premium-fizika-21,uzzehn-premium-tarix-15,uzzehn-premium-tarix-16,uzzehn-premium-tarix-17,uzzehn-premium-tarix-18,uzzehn-premium-tarix-19,uzzehn-premium-tarix-20,uzzehn-premium-tarix-21,uzzehn-premium-tarix-22,uzzehn-premium-tarix-23,uzzehn-premium-tarix-24,uzzehn-ms-matematika-01,uzzehn-ms-matematika-02,uzzehn-ms-matematika-03,uzzehn-ms-matematika-04,uzzehn-ms-matematika-05,uzzehn-ms-matematika-06,uzzehn-ms-matematika-07,uzzehn-ms-matematika-08,uzzehn-ms-matematika-09,uzzehn-ms-matematika-10,uzzehn-ms-matematika-11,uzzehn-ms-matematika-12,uzzehn-ms-matematika-13,uzzehn-ms-matematika-14,uzzehn-ms-matematika-15,uzzehn-ms-matematika-16,uzzehn-ms-matematika-17,uzzehn-ms-matematika-18,uzzehn-ms-matematika-19,uzzehn-ms-matematika-20,uzzehn-ms-fizika-01,uzzehn-ms-fizika-02,uzzehn-ms-fizika-03,uzzehn-ms-fizika-04,uzzehn-ms-fizika-05,uzzehn-ms-fizika-06,uzzehn-ms-fizika-07,uzzehn-ms-fizika-08,uzzehn-ms-fizika-09,uzzehn-ms-fizika-10,uzzehn-ms-fizika-11,uzzehn-ms-fizika-12,uzzehn-ms-fizika-13,uzzehn-ms-fizika-14,uzzehn-ms-fizika-15,uzzehn-ms-fizika-16,uzzehn-ms-fizika-17,uzzehn-ms-fizika-18,uzzehn-ms-fizika-19,uzzehn-ms-fizika-20,uzzehn-ms-tarix-01,uzzehn-ms-tarix-02,uzzehn-ms-tarix-03,uzzehn-ms-tarix-04,uzzehn-ms-tarix-05,uzzehn-ms-tarix-06,uzzehn-ms-tarix-07,uzzehn-ms-tarix-08,uzzehn-ms-tarix-09,uzzehn-ms-tarix-10,uzzehn-ms-tarix-11,uzzehn-ms-tarix-12,uzzehn-ms-tarix-13,uzzehn-ms-tarix-14,uzzehn-ms-tarix-15,uzzehn-ms-tarix-16,uzzehn-ms-tarix-17,uzzehn-ms-tarix-18,uzzehn-ms-tarix-19,uzzehn-ms-tarix-20,uzzehn-ms-geografiya-01,uzzehn-ms-geografiya-02,uzzehn-ms-geografiya-03,uzzehn-ms-geografiya-04,uzzehn-ms-geografiya-05,uzzehn-ms-geografiya-06,uzzehn-ms-geografiya-07,uzzehn-ms-geografiya-08,uzzehn-ms-geografiya-09,uzzehn-ms-geografiya-10,uzzehn-ms-geografiya-11,uzzehn-ms-geografiya-12,uzzehn-ms-geografiya-13,uzzehn-ms-geografiya-14,uzzehn-ms-geografiya-15,uzzehn-ms-geografiya-16,uzzehn-ms-geografiya-17,uzzehn-ms-geografiya-18,uzzehn-ms-geografiya-19,uzzehn-ms-geografiya-20"
REJIM=${1:-mashq}
# kod to'qnashuvi: KODLAR dagi kod bazada BOSHQA slug bilan band bo'lmasin
$PY - "$SLUGLAR" <<'PY'
import sqlite3, sys
from migrations.premium_mock_yukla import KODLAR
d = sqlite3.connect('file:data/ai_ustoz.db?mode=ro', uri=True)
sl = sys.argv[1].split(',')
band = [(s, KODLAR[s], r[0]) for s in sl for r in d.execute('select slug from mock_tests where code=?', (KODLAR[s],)) if r[0] != s]
bor = [r[0] for s in sl for r in d.execute('select slug from mock_tests where slug=?', (s,))]
print(f"slug {len(sl)}; bazada allaqachon bor: {bor}; kod to'qnashuvi: {band}")
sys.exit(1 if band else 0)
PY
if [ "$REJIM" = mashq ]; then
  $PY -m migrations.premium_mock_yukla --quruq --slug "$SLUGLAR" | grep -v '^\s*$' | tail -8
  echo "MASHQ OK"; exit 0
fi
[ "$REJIM" = jonli ] || { echo "rejim: mashq | jonli"; exit 2; }
$PY -m migrations.premium_mock_yukla --slug "$SLUGLAR" | grep -v '^\s*$' | tail -6
$PY - "$SLUGLAR" <<'PY'
import asyncio, sys
from bot.database import SessionLocal
from bot.services.mock import mock_store as store
from migrations.premium_mock_yukla import KODLAR
sl = sys.argv[1].split(',')
async def m():
    async with SessionLocal() as s:
        yoq = [x for x in sl if not await store.kod_bilan_top(s, KODLAR[x])]
    print(f"kod_bilan_top: {len(sl) - len(yoq)}/{len(sl)}", yoq)
asyncio.run(m())
PY
echo "JONLI OK"
