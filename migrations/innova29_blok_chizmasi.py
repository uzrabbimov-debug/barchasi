# -*- coding: utf-8 -*-
"""29-bo'lim 103 va 104-savol chizmasidagi joylashuv xatosini tuzatadi.

Ikkala chizmada ham g'altakdan osilgan yuk qiya tekislikning VERTIKAL
yuzasiga tegib turibdi. Bu shunchaki chirkin emas -- masala shartini
BUZADI: tegib turgan jismga tayanch reaksiyasi va (agar ishqalanish
bo'lsa) ishqalanish kuchi ta'sir qiladi, holbuki masala uni erkin
osilgan deb hisoblaydi. O'quvchi chizmaga qarab noto'g'ri kuchlar
sxemasini quradi.

  103-savol (id 31366), 2-rasm: K yuk x=3.91 dan boshlanadi, devor
      esa x=3.9 da -- ular tegib turibdi.
  104-savol (id 31388): 3 kg yuk x=5.1 dan boshlanadi, devor x=5.2 da
      -- yuk devorga KIRIB ketgan.

Tuzatish: g'altak va osilgan yuk o'ngga suriladi, ip ham g'altakning
yangi urinma nuqtalariga ulanadi. Qiya tekislik va undagi jism
tegilmaydi -- ular to'g'ri joyda.

Uchinchi nuqson, o'sha 103-savolda: `mK/mL` -- indekslar oddiy harf
bo'lib qolgan, `m_{K}/m_{L}` bo'lishi kerak. Hozirgi ko'rinishda u
`m`, `K`, `m`, `L` ko'paytmasiga o'xshaydi.

    venv/Scripts/python.exe migrations/innova29_blok_chizmasi.py --quruq
    venv/Scripts/python.exe migrations/innova29_blok_chizmasi.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# ── 103-savol: 2-rasmdagi g'altak va K yuk ───────────────────────
# Devor x=3.9 da. Yuk chapki chekkasi 3.91 -> 4.31 (0.41 birlik oraliq).
K_ESKI = """    \\draw[thick] (2.1,1.45) -- (3.82,2.44);
    \\fzblok{4.05}{2.55}{0.26}
    \\draw[thick] (4.31,2.55) -- (4.31,1.75);
    \\draw[thick, fill=tzoch] (3.91,1.05) rectangle (4.71,1.75);
    \\node[font=\\scriptsize, right] at (4.79,1.4) {K};"""

K_YANGI = """    % Ip qiya tekislik yo'nalishida (30 daraja) g'altakning yuqori
    % urinma nuqtasiga keladi, vertikal ip esa o'ng urinmasidan tushadi.
    \\draw[thick] (2.1,1.45) -- (4.32,2.78);
    \\fzblok{4.45}{2.55}{0.26}
    \\draw[thick] (4.71,2.55) -- (4.71,1.75);
    % K yuk devordan (x=3.9) uzoqda: u ERKIN osilib turadi.
    \\draw[thick, fill=tzoch] (4.31,1.05) rectangle (5.11,1.75);
    \\node[font=\\scriptsize, right] at (5.19,1.4) {K};"""

# ── 104-savol: g'altak va 3 kg yuk ───────────────────────────────
# Devor x=5.2 da. Yuk chapki chekkasi 5.1 (devorga kirgan) -> 5.55.
Y_ESKI = """  \\draw[thick] (1.85,1.62) -- (5.05,4.02);
  \\node[font=\\scriptsize, above] at (3.1,2.5) {T};
  \\fzblok{5.3}{4.15}{0.3}
  \\draw[thick] (5.6,4.15) -- (5.6,2.2);
  % 3 kg yuk
  \\draw[thick, fill=tzoch] (5.1,1.2) rectangle (6.1,2.2);
  \\node[font=\\scriptsize, right] at (6.18,1.7) {$3$ kg};
  \\draw[thick] (0,0) -- (6.3,0);"""

Y_YANGI = """  % Ip qiya tekislik yo'nalishida (37 daraja) g'altakning yuqori
  % urinma nuqtasiga keladi.
  \\draw[thick] (1.85,1.62) -- (5.57,4.39);
  \\node[font=\\scriptsize, above] at (3.1,2.5) {T};
  \\fzblok{5.75}{4.15}{0.3}
  \\draw[thick] (6.05,4.15) -- (6.05,2.2);
  % 3 kg yuk devordan (x=5.2) uzoqda: u ERKIN osilib turadi.
  \\draw[thick, fill=tzoch] (5.55,1.2) rectangle (6.55,2.2);
  \\node[font=\\scriptsize, right] at (6.63,1.7) {$3$ kg};
  \\draw[thick] (0,0) -- (6.8,0);"""

TUZATISH = [
    (31366, "latex_body", "nisbati mK/mL ni",
     "nisbati $m_{K}/m_{L}$ ni", "103-savol: mK/mL -> m_K/m_L"),
    (31366, "stem_text", "mK/mL", "m_{K}/m_{L}",
     "103-savol manba matni"),
    (31366, "latex_body", K_ESKI, K_YANGI,
     "103-savol 2-rasm: K yuk devordan ajratildi"),
    (31388, "latex_body", Y_ESKI, Y_YANGI,
     "104-savol: 3 kg yuk devordan ajratildi"),
]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    kesh: dict[tuple[int, str], str] = {}
    topilmadi = []

    for sid, ustun, eski, yangi, izoh in TUZATISH:
        kalit = (sid, ustun)
        if kalit not in kesh:
            r = db.execute("SELECT %s AS q FROM question_bank_v2 WHERE id=?"
                           % ustun, (sid,)).fetchone()
            if r is None:
                topilmadi.append("%d: savol yo'q" % sid)
                continue
            kesh[kalit] = r["q"] or ""
        if eski not in kesh[kalit]:
            topilmadi.append("%d.%s: «%s» -- eski matn topilmadi"
                             % (sid, ustun, izoh))
            continue
        kesh[kalit] = kesh[kalit].replace(eski, yangi)
        print("  %6d %-13s %s" % (sid, ustun, izoh))

    if topilmadi:
        print("\nOGOHLANTIRISH:")
        for x in topilmadi:
            print("   ", x)

    print("\nyozuv: %d maydon" % len(kesh))
    if quruq:
        print("quruq -- bazaga yozilmadi")
        return 0
    if not kesh:
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for (sid, ustun), matn in kesh.items():
        db.execute("UPDATE question_bank_v2 SET %s=? WHERE id=?" % ustun,
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
