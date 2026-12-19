# -*- coding: utf-8 -*-
"""Yechim daftaridan javob kalitini chiqaradi.

NEGA: «Fizika telegramdan yigilganlar» korpusida savol fayllari juft
keladi — `04-qism_ortacha-tezlik.pdf` va `04-qism_yechim_ortacha-tezlik.pdf`.
Ikkinchisi kalit JADVALI emas: har savolning to'liq ishlangan yechimi va
uning oxirida `Javob: C`. Bu fayllarda boshqa kalit manbai YO'Q, shuning
uchun agentning javobi solishtiriladigan yagona mustaqil manba shu.

Chiqish `fizika_import.py` ning `"kalitlar"` maydoniga to'g'ridan-to'g'ri
tushadi.

BU VOSITA QORALAMA BERADI, KALIT EMAS. Amalda tekshirilganda u XATO
kalit chiqargan: `04-qism` uchun 4-savolga `C` bergan, aslida `B`;
9-savolga `A`, aslida `B`; 1, 2, 3, 8, 23 ni umuman topmagan. Sabab —
yechim fayllarida yechim QADAMLARI ham raqamlangan («1) tezliklarni
belgilang, 2) …»), shuning uchun blok chegarasi siljiydi va butun fayl
noto'g'ri belgilanadi.

Shuning uchun chiqishni HAR DOIM savol matni bilan solishtiring va
javoblarni mustaqil yeching. Agent `tg-08` aynan shunday qilib to'liq
va to'g'ri kalit oldi; `tg-06` ham `03-qism` da (bu vosita u yerda 0
kalit qaytargan). Vosita faqat qayerga qarashni ko'rsatadi.

    python tools/qbank/yechim_kaliti.py "04-qism_yechim_ortacha"
    python tools/qbank/yechim_kaliti.py "<nom>" --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pdf_extract as P            # noqa: E402

# Yechim bloki boshi: qator boshida «12.» yoki «12)».
BLOK_BOSHI = re.compile(r"(?m)^\s*(\d{1,3})\s*[.)]\s")
# Blok oxiridagi javob: «Javob: C», «Javob : B», «Javob – D».
JAVOB = re.compile(r"Javob\s*[:\-–—]?\s*([A-FА-Е])\b", re.IGNORECASE)
KIRILL = {"А": "A", "В": "B", "С": "C", "Е": "E"}


def kalit(yol: Path) -> dict[int, str]:
    """`{savol_raqami: 'C'}`. Blokda javob topilmasa raqam tushiriladi."""
    matn = P.xom_matn(yol)
    joylar = [(int(m.group(1)), m.start()) for m in BLOK_BOSHI.finditer(matn)]
    # Raqamlar ketma-ket o'sishi kerak — matn ichidagi tasodifiy «5.» ni
    # yechim bloki deb olmaslik uchun. Sakrash <= 3 (PDF raqam yutishi
    # mumkin), 1 ga qaytish yangi bo'lim degani.
    tanlangan, oxirgi = [], 0
    for raqam, bosh in joylar:
        if raqam == oxirgi + 1 or oxirgi < raqam <= oxirgi + 3:
            tanlangan.append((raqam, bosh))
            oxirgi = raqam
    natija: dict[int, str] = {}
    for i, (raqam, bosh) in enumerate(tanlangan):
        chek = tanlangan[i + 1][1] if i + 1 < len(tanlangan) else len(matn)
        m = JAVOB.search(matn[bosh:chek])
        if not m:
            continue
        h = m.group(1).upper()
        natija[raqam] = KIRILL.get(h, h)
    return natija


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("nom", help="fayl nomining bir bo'lagi")
    p.add_argument("--json", action="store_true",
                   help="partiyaga qo'yish uchun tayyor JSON")
    a = p.parse_args(argv)
    yol = P.topish(a.nom)
    k = kalit(yol)
    if a.json:
        print(json.dumps({str(n): h for n, h in sorted(k.items())},
                         ensure_ascii=False))
        return 0
    print(f"{yol.name}: {len(k)} kalit")
    if k:
        eng = max(k)
        yoq = [n for n in range(1, eng + 1) if n not in k]
        print("  ", {n: k[n] for n in sorted(k)})
        if yoq:
            print("   javobi topilmagan raqamlar:", yoq)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
