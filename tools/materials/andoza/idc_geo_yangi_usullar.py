# -*- coding: utf-8 -*-
"""IDC "Geometriya" da bor, taksonomiyada yo'q usullarni qo'shadi.

IDC to'plamining boblari bizdagi qism mavzularga quyidagicha tushadi:

    1. Burchaklar va masofalar ......... 3-11   -> subtopic 153
    2. Parallel to'g'ri chiziqlarda .... 12-20  -> subtopic 154
    3. Uchburchakda burchaklar ......... 21-38  -> subtopic 155
    4. Uchburchak tengsizligi .......... 39-49  -> subtopic 156
    5. To'g'ri burchakli uchburchak .... 50-63  -> subtopic 157, 158
    6. Sinuslar va kosinuslar teoremasi  64-79  -> subtopic 159, 160

Shu boblardagi 19 ta savol hech bir mavjud usulga tushmagani uchun
`needs_human` holatida qolib ketgan edi. Ular olti xil aniq usulni
tashkil qiladi -- usullar shu qism mavzular ichiga qo'shiladi.
MAVZU va QISM MAVZU o'zgarmaydi (ular Excel mundarijasidan).

Skript qayta ishga tushirilsa takror yaratmaydi: usul nomi bo'yicha
tekshiriladi, savollar esa id bo'yicha yangilanadi.

Ishlatish:
    python tools/materials/andoza/idc_geo_yangi_usullar.py
    python tools/materials/andoza/idc_geo_yangi_usullar.py --tekshir
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# (subtopic_id, nom, shablon, namuna, qiyinlik, chastota, [savol id lari])
USULLAR = [
    (153,
     "To'g'ri chiziqdagi nuqtalar hosil qilgan kesmalar to'plami",
     "n ta nuqta C(n,2) ta kesma beradi; qo'shni bo'laklar g1, g2, ... "
     "orqali barcha uzunliklar yig'indi ko'rinishida yoziladi",
     "Savol: To'g'ri chiziqdagi A, B, C, D nuqtalarning 6 ta kesmasi "
     "1, 2, 3, 4, 5, 6 bo'la oladimi? Yechim: qo'shni bo'laklar 1, 3, 2 "
     "bo'lsa uzunliklar 1, 3, 2, 4, 5, 6 - talab bajariladi. Javob: ha.",
     "Qiyin (4/5)", "Past", [4987]),

    (153,
     "Berilgan burchakni takroran qo'yib yangi burchak hosil qilish",
     "a*k = b (mod 360) tenglamasi; yechim mavjudligi EKUB(a,360) ga bog'liq",
     "Savol: 19 gradusli burchak yordamida 1 gradusli burchakni necha marta "
     "qo'yib hosil qilamiz? Yechim: 19k = 1 (mod 360); 19*19 = 361 = 360+1, "
     "demak k = 19. Javob: 19 marta.",
     "Qiyin (4/5)", "Past", [4989, 4990]),

    (156,
     "To'rtburchak tengsizligi: tomon uchun oraliq",
     "Har bir tomon qolgan uchtasining yig'indisidan kichik: 0 < x < a+b+c",
     "Savol: ABCD to'rtburchakda AB=9, BC=8, CD=10, AD=x. x ning qiymatlari? "
     "Yechim: x < 9+8+10 = 27 va x > 0. Javob: 0 < x < 27.",
     "O'rta (3/5)", "O'rta", [5187, 5188]),

    (156,
     "Mediana orqali tomon (yoki mediana) uchun oraliq",
     "Medianani ikki barobar uzaytirish: |b-c| < 2m < b+c",
     "Savol: ABC da AD - mediana, AD=10, AC=12, AB=x. x ning qiymatlari? "
     "Yechim: medianani uzaytirsak AA1 = 2AD = 20 va uchburchak "
     "tengsizligidan 20-12 < x < 20+12. Javob: 8 < x < 32.",
     "Qiyin (4/5)", "O'rta", [5204, 5205]),

    (156,
     "Ichki kesma bilan bo'lingan uchburchaklar perimetrlari munosabati",
     "P(ABD) + P(BDC) = P(ABC) + 2*BD; teng yonli holda "
     "P(ABD) - P(BDC) = AC",
     "Savol: D nuqta AC da, P(ABD)=10, P(BDC)=18, P(ABC)=24. BD=? "
     "Yechim: 10+18 = 24 + 2BD, 2BD = 4. Javob: BD = 2.",
     "O'rta (3/5)", "O'rta", [5212, 5213, 5214, 5215, 5216]),

    (156,
     "Perimetri berilgan, tomonlari natural uchburchaklar sonini topish",
     "a < b < c, a+b+c = P va a+b > c dan c < P/2; c ni kamaytirib sanaladi",
     "Savol: Perimetri 20, tomonlari natural, turli tomonli uchburchaklar "
     "soni? Yechim: c < 10; c=9 da (3;8;9), (4;7;9), (5;6;9); c=8 da (5;7;8). "
     "Javob: 4 ta.",
     "Qiyin (5/5)", "Past", [5232, 5233]),

    (157,
     "Diagonallari perpendikulyar to'rtburchakda qarama-qarshi tomonlar",
     "AC perp BD bo'lsa AB^2 + CD^2 = BC^2 + AD^2",
     "Savol: AC perp BD; AB=3, BC=4, CD=5, AD=x. Yechim: 9+25 = 16+x^2, "
     "x^2 = 18. Javob: x = 3*sqrt(2).",
     "Qiyin (4/5)", "O'rta", [5268, 5269, 5270, 5271]),

    (159,
     "Uchburchak uchidan ortomarkazgacha masofa",
     "AH = 2R*cos A; R sinuslar teoremasidan topiladi",
     "Savol: ABC da A=45, B=75, AB=sqrt(6). A dan ortomarkazgacha masofa? "
     "Yechim: C=60, 2R = AB/sin C = 2*sqrt(2); AH = 2R*cos A = "
     "2*sqrt(2)*sqrt(2)/2. Javob: 2.",
     "Qiyin (5/5)", "Past", [5432]),
]


def ulan(baza):
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    return db


def qo_sh(baza: Path | str = BAZA, tekshir: bool = False) -> dict:
    db = ulan(baza)
    try:
        yangi = mavjud = savol = 0
        for (sub, nom, shab, namuna, qiy, chas, idlar) in USULLAR:
            s = db.execute('SELECT id, topic_id, section_no, '
                           'MAX("order") oxirgi FROM method_types '
                           "WHERE subtopic_id=?", (sub,)).fetchone()
            if not s or s["id"] is None:
                raise SystemExit(f"XATO: {sub}-qism mavzu usullari topilmadi")

            bor = db.execute("SELECT id FROM method_types "
                             "WHERE subtopic_id=? AND name=?",
                             (sub, nom)).fetchone()
            if bor:
                usul_id = bor["id"]
                mavjud += 1
            else:
                if tekshir:
                    print(f"  + sub{sub}: {nom}")
                    yangi += 1
                    continue
                cur = db.execute(
                    'INSERT INTO method_types (subtopic_id, topic_id, '
                    'section_no, name, canonical_template, sample_solved, '
                    'difficulty, frequency, "order", created_at, name_locked) '
                    "VALUES (?,?,?,?,?,?,?,?,?,datetime('now'),1)",
                    (sub, s["topic_id"], s["section_no"], nom, shab, namuna,
                     qiy, chas, (s["oxirgi"] or 0) + 1))
                usul_id = cur.lastrowid
                yangi += 1

            if tekshir:
                continue
            for qid in idlar:
                r = db.execute("SELECT id FROM question_bank_v2 WHERE id=?",
                               (qid,)).fetchone()
                if not r:
                    print(f"  OGOH: {qid} savoli topilmadi")
                    continue
                db.execute(
                    "UPDATE question_bank_v2 SET method_type_id=?, "
                    "subtopic_id=?, topic_id=?, section_no=?, "
                    "status='qc_passed', qc_visual='pass', qc_answer='pass', "
                    "qc_classify='pass', needs_human_reason=NULL, "
                    "classify_reason=? WHERE id=?",
                    (usul_id, sub, s["topic_id"], s["section_no"],
                     "IDC bobiga mos yangi usulga biriktirildi: " + nom, qid))
                savol += 1
        if not tekshir:
            db.commit()
        return {"yangi_usul": yangi, "mavjud_usul": mavjud,
                "yangilangan_savol": savol}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="IDC dagi yangi usullarni qo'shadi")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true",
                   help="bazaga yozmasdan nima qo'shilishini ko'rsatadi")
    a = p.parse_args()
    n = qo_sh(a.db, a.tekshir)
    print(f"Yangi usul: {n['yangi_usul']}, allaqachon bor: {n['mavjud_usul']}, "
          f"yangilangan savol: {n['yangilangan_savol']}")


if __name__ == "__main__":
    main()
