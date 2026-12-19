# -*- coding: utf-8 -*-
"""Barcha bo'limlar uchun PDF qo'llanma yasaydi.

Bo'lim ro'yxati `migrations/bolimni_belgilash.py` dan olinadi -- ro'yxat
IKKI joyda saqlanmasin, aks holda ular vaqt o'tib bir-biridan uzoqlashadi.

    python tools/materials/yangibaza_hammasi.py
    python tools/materials/yangibaza_hammasi.py magnit kvant   # tanlab
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "migrations"))
from bolimni_belgilash import BOLIMLAR  # noqa: E402


def main() -> int:
    tanlov = set(sys.argv[1:])
    jami_savol = jami_bet = 0
    xatoli = []
    for _, kalit, sarlavha, *_ in BOLIMLAR:
        if tanlov and kalit not in tanlov:
            continue
        r = subprocess.run(
            [sys.executable, "tools/materials/yangibaza_hujjat.py",
             "--bolim", kalit, "--sarlavha", sarlavha],
            cwd=ILDIZ, capture_output=True, text=True,
            encoding="utf-8", errors="replace")
        chiqish = (r.stdout or "") + (r.stderr or "")
        m_s = re.search(r"(\d+) savol, (\d+) chizma", chiqish)
        if not m_s:
            oxirgi = chiqish.strip().splitlines()
            print(f"  ?    {kalit}: {oxirgi[-1][:60] if oxirgi else 'chiqish yo`q'}")
            xatoli.append(kalit)
            continue
        savol, chizma = int(m_s.group(1)), int(m_s.group(2))
        m_x = re.search(r"LaTeX xato: (\d+)", chiqish)
        m_b = re.search(r"\((\d+) bet\)", chiqish)
        xato = int(m_x.group(1)) if m_x else -1
        bet = int(m_b.group(1)) if m_b else 0
        jami_savol += savol
        jami_bet += bet
        if xato:
            xatoli.append(kalit)
        print(f"  {'ok  ' if xato == 0 else 'XATO'} {kalit:<16} {savol:>3} savol, "
              f"{chizma:>3} chizma, {bet:>3} bet", flush=True)

    print(f"\njami: {jami_savol} savol, {jami_bet} bet")
    if xatoli:
        print(f"LaTeX xatosi bor: {', '.join(xatoli)}")
    return 1 if xatoli else 0


if __name__ == "__main__":
    raise SystemExit(main())
