# -*- coding: utf-8 -*-
"""Innova 29-bo'lim bosma ko'rigida topilgan yozuv nuqsonlarini tuzatadi.

Hammasi JIM nuqson: xelatex xato bermaydi, hujjat teriladi, faqat
noto'g'ri o'qiladi. Shuning uchun ular faqat bosma nusxani ko'z bilan
tekshirganda topildi (2026-09-04).

Uch sinf:

  1. KO'RSATKICH YO'QOLGAN. `4t2` -- import paytida `^` tushib qolgan,
     varaqda «4t2» deb chiqadi. To'g'risi `4t^{2}`.

  2. KASR CHIZIG'I YO'QOLGAN. `N s kg` va `v0 gt` -- bo'luvchi `/`
     tushib qolgan. Bunda savolning MA'NOSI o'zgaradi: `N·s·kg` bilan
     `N·s/kg` butunlay boshqa kattalik. O'quvchi to'g'ri javobni
     topa olmaydi.

  3. YUNON HARFI LOTINCHA QOLGAN. `mu`, `alfa` -- ko'chirishda
     `μ`, `α` o'rniga so'z sifatida yozilgan. O'quvchi `mu` ni
     ikkita o'zgaruvchining ko'paytmasi deb o'qiydi.

Bundan tashqari `TJY` qisqartmasi ochib yoziladi -- variantda
qisqartma turishi kerak emas.

Har tuzatish ANIQ id va ANIQ matn bo'yicha: qidiruv naqshi yo'q,
shuning uchun boshqa savol tasodifan o'zgarmaydi. Matn topilmasa
tuzatish qo'llanmaydi va ogohlantirish chiqadi.

    venv/Scripts/python.exe migrations/innova29_yozuv_tuzatish.py --quruq
    venv/Scripts/python.exe migrations/innova29_yozuv_tuzatish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# (savol id, ustun, eski matn, yangi matn, izoh)
TUZATISH = [
    # ── 1. Ko'rsatkich ────────────────────────────────────────────
    (31061, "latex_body", "$4$t$2$", "$4t^{2}$", "3-savol: 4t2 -> 4t^2"),
    (31061, "stem_text", "4t2", "4t^{2}", "3-savol manba matni"),
    (31083, "latex_body", "$2$t$2$", "$2t^{2}$", "5-savol: 2t2 -> 2t^2"),
    (31083, "stem_text", "2t2", "2t^{2}", "5-savol manba matni"),

    # ── 2. Kasr chizig'i ──────────────────────────────────────────
    (31023, "latex_body", "N∙s kg ifoda", "$N\cdot s/kg$ ifoda",
     "19-savol: N s kg -> N*s/kg"),
    (31023, "stem_text", "N∙s kg", "N·s/kg", "19-savol manba matni"),
    (30701, "latex_body", "v$0$ gt ifoda", "$v_{0}/(gt)$ ifoda",
     "40-savol: v0 gt -> v0/(gt)"),
    (30701, "stem_text", "v0 gt", "v_{0}/(gt)", "40-savol manba matni"),

    # ── 3. Yunon harflari ─────────────────────────────────────────
    # 61-savol: mu -> \mu (matnda ham, beshta variantda ham)
    (38293, "latex_body", "koeffitsiyenti mu ga teng",
     "koeffitsiyenti $\mu$ ga teng", "61-savol matni"),
    (38293, "latex_body", "$m=g/[mu\cdot k\cdot x]$",
     "$m=g/[\mu\cdot k\cdot x]$", "61-savol A"),
    (38293, "latex_body", "$m=k\cdot x/[mu\cdot g]$",
     "$m=k\cdot x/[\mu\cdot g]$", "61-savol B"),
    (38293, "latex_body", "$m=mu\cdot k\cdot x/g$",
     "$m=\mu\cdot k\cdot x/g$", "61-savol C"),
    (38293, "latex_body", "$m=mu\cdot g/[k\cdot x]$",
     "$m=\mu\cdot g/[k\cdot x]$", "61-savol D"),
    (38293, "latex_body", "$m=g\cdot k\cdot x/mu$",
     "$m=g\cdot k\cdot x/\mu$", "61-savol E"),
    (38293, "stem_text", "koeffitsiyenti mu ga teng",
     "koeffitsiyenti μ ga teng", "61-savol manba matni"),
    (38293, "options_json", "mu·", "μ·", "61-savol variantlari (mu.)"),
    (38293, "options_json", "/mu", "/μ", "61-savol variantlari (/mu)"),

    # 72-savol: alfa -> \alpha. Import `alfa_{1}` ni `alf`+`$a_{1}$`
    # qilib bo'lib yuborgan, shuning uchun eski matn shunday ko'rinadi.
    (37337, "latex_body", "burchaklari alf$a_{1}$ va alf$a_{2}$",
     "burchaklari $\alpha_{1}$ va $\alpha_{2}$", "72-savol matni"),
    (37337, "latex_body", "cos(alf$a_{2}$)/cos(alf$a_{1}$)",
     "$\cos\alpha_{2}/\cos\alpha_{1}$", "72-savol A"),
    (37337, "latex_body", "sin(alf$a_{2}$)/sin(alf$a_{1}$)",
     "$\sin\alpha_{2}/\sin\alpha_{1}$", "72-savol B"),
    (37337, "latex_body", "tg(alf$a_{1}$)", "$\tg\alpha_{1}$", "72-savol C"),
    (37337, "latex_body", "ctg(alf$a_{2}$)", "$\ctg\alpha_{2}$", "72-savol D"),
    (37337, "latex_body", "cos(alf$a_{1}$)/cos(alf$a_{2}$)",
     "$\cos\alpha_{1}/\cos\alpha_{2}$", "72-savol E"),
    (37337, "stem_text", "alfa_{1}", "α_{1}", "72-savol manba matni 1"),
    (37337, "stem_text", "alfa_{2}", "α_{2}", "72-savol manba matni 2"),
    (37337, "options_json", "alfa_{1}", "α_{1}", "72-savol variantlari 1"),
    (37337, "options_json", "alfa_{2}", "α_{2}", "72-savol variantlari 2"),

    # 79-savol: mu va alfa ikkalasi ham matn rejimida qolgan
    (38643, "latex_body", "Ishqalanish koeffitsiyenti mu.",
     "Ishqalanish koeffitsiyenti $\mu$.", "79-savol boshi"),
    (38643, "latex_body",
     "$1$) mu=tg(alfa); $2$) mu>tg(alfa); $3$) mu<tg(alfa)?",
     "$1$) $\mu=\tg\alpha$; $2$) $\mu>\tg\alpha$; "
     "$3$) $\mu<\tg\alpha$?", "79-savol shartlari"),
    (38643, "latex_body", "Bu yerda alfa - qiya",
     "Bu yerda $\alpha$ - qiya", "79-savol izohi"),
    (38643, "stem_text", "koeffitsiyenti mu.",
     "koeffitsiyenti μ.", "79-savol manba matni 1"),
    (38643, "stem_text", "mu=tg(alfa); 2) mu>tg(alfa); 3) mu<tg(alfa)",
     "μ=tg(α); 2) μ>tg(α); 3) μ<tg(α)",
     "79-savol manba matni 2"),
    (38643, "stem_text", "Bu yerda alfa -", "Bu yerda α -",
     "79-savol manba matni 3"),

    # ── 4. Qisqartma ──────────────────────────────────────────────
    (35749, "latex_body", "E) $TJY$ &", "E) To'g'ri javob yo'q &",
     "4-savol E varianti"),
    (35749, "options_json", '"E": "TJY"', '"E": "To\'g\'ri javob yo\'q"',
     "4-savol E varianti (manba)"),
]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    kesh: dict[tuple[int, str], str] = {}
    tegdi, topilmadi = 0, []

    for sid, ustun, eski, yangi, izoh in TUZATISH:
        kalit = (sid, ustun)
        if kalit not in kesh:
            r = db.execute(
                f"SELECT {ustun} AS q FROM question_bank_v2 WHERE id=?",
                (sid,)).fetchone()
            if r is None:
                topilmadi.append(f"{sid}: savol yo'q")
                continue
            kesh[kalit] = r["q"] or ""
        matn = kesh[kalit]
        if eski not in matn:
            topilmadi.append(f"{sid}.{ustun}: «{izoh}» -- eski matn topilmadi")
            continue
        kesh[kalit] = matn.replace(eski, yangi)
        tegdi += 1
        print(f"  {sid:6d} {ustun:13s} {izoh}")

    print()
    if topilmadi:
        print("OGOHLANTIRISH -- qo'llanmagan tuzatishlar:")
        for x in topilmadi:
            print("   ", x)
        print()
    print(f"tuzatish: {tegdi} ta, yozuv: {len(kesh)} ta maydon")

    if quruq:
        print("quruq -- bazaga yozilmadi")
        return 0
    if not tegdi:
        print("o'zgarish yo'q")
        return 0

    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    for (sid, ustun), matn in kesh.items():
        db.execute(f"UPDATE question_bank_v2 SET {ustun}=? WHERE id=?",
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
