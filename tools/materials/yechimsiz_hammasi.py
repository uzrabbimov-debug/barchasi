# -*- coding: utf-8 -*-
"""Yechimsiz (faqat savolli) qo'llanmalarni yasab nazariyaga joylaydi.

Ikki xil hujjat bir manbadan chiqadi:
    fanlar/fizika/yechimlar/  -- savol + qadamli yechim (o'qituvchi/tekshirish)
    fanlar/fizika/nazariya/   -- faqat savol + variantlar (o'quvchi ishlaydi)

Yechimsizida yechim ustuni bo'sh qolmasin uchun ikki savol yonma-yon
teriladi -- shuning uchun bet soni taxminan ikki barobar kam.

    python tools/materials/yechimsiz_hammasi.py
    python tools/materials/yechimsiz_hammasi.py magnit kvant
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "migrations"))
from bolimni_belgilash import BOLIMLAR  # noqa: E402

sys.path.insert(0, str(ILDIZ / 'tools' / 'materials'))
from nazariya_papkalar import QOLLANMA_MOSLIGI  # noqa: E402

HUJJATLAR = ILDIZ / "data" / "fzikayangibaza" / "hujjatlar"
NAZARIYA = ILDIZ / "fanlar" / "fizika" / "nazariya"


def nazariya_yoli(tartib: int, kalit: str) -> Path:
    """Qo'llanma qaysi mavzu papkasiga tushishi kerak.

    Nazariya Excel dagi 22 mavzu bo'yicha ochilgan, kitob esa 16
    bo'limga bo'lingan -- moslik `nazariya_papkalar.QOLLANMA_MOSLIGI`
    da. Papka topilmasa nazariya ildiziga tushadi (papkalar hali
    ochilmagan holat).
    """
    mavzu = QOLLANMA_MOSLIGI.get(kalit, [None])[0]
    if mavzu is not None:
        moslar = sorted(NAZARIYA.glob(f"{mavzu:02d}-*"))
        if moslar and moslar[0].is_dir():
            return moslar[0] / f"{tartib:02d}-{kalit}.pdf"
    return NAZARIYA / f"{tartib:02d}-{kalit}.pdf"


def main() -> int:
    tanlov = set(sys.argv[1:])
    NAZARIYA.mkdir(parents=True, exist_ok=True)
    print(f"{'BO`LIM':<18}{'SAVOL':>7}{'CHIZMA':>8}{'BET':>6}")
    print("-" * 39)
    xatoli, jami_bet = [], 0
    for tartib, kalit, sarlavha, *_ in BOLIMLAR:
        if tanlov and kalit not in tanlov:
            continue
        nom = f"{kalit}_yechimsiz"
        r = subprocess.run(
            [sys.executable, "tools/materials/yangibaza_hujjat.py",
             "--bolim", kalit, "--nom", nom, "--sarlavha", sarlavha,
             "--yechimsiz"],
            cwd=ILDIZ, capture_output=True, text=True,
            encoding="utf-8", errors="replace")
        chiqish = (r.stdout or "") + (r.stderr or "")
        m_s = re.search(r"(\d+) savol, (\d+) chizma", chiqish)
        m_x = re.search(r"LaTeX xato: (\d+)", chiqish)
        m_b = re.search(r"\((\d+) bet\)", chiqish)
        if not m_s or not m_x or int(m_x.group(1)):
            xatoli.append(kalit)
            oxirgi = chiqish.strip().splitlines()
            print(f"!{kalit:<17} {oxirgi[-1][:44] if oxirgi else 'chiqish yo`q'}")
            continue
        bet = int(m_b.group(1)) if m_b else 0
        jami_bet += bet
        manba = HUJJATLAR / f"{nom}.pdf"
        if manba.exists():
            nishon = nazariya_yoli(tartib, kalit)
            try:
                shutil.copy2(manba, nishon)
            except PermissionError:
                # PDF ko'ruvchida ochiq turgan bo'lishi mumkin
                xatoli.append(f"{kalit} (fayl band)")
                print(f"!{kalit:<17} nishon fayl band -- yopib qayta uring")
                continue
        print(f" {kalit:<17}{m_s.group(1):>7}{m_s.group(2):>8}{bet:>6}",
              flush=True)
    print("-" * 39)
    print(f"{'JAMI BET':<33}{jami_bet:>6}")
    if xatoli:
        print(f"\nmuammoli: {', '.join(xatoli)}")
        return 1
    print(f"nazariya: {NAZARIYA.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
