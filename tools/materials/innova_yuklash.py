# -*- coding: utf-8 -*-
"""Innova to'plamidan ko'chirilgan savollarni bankka yuklaydi.

Nega ko'chirish QO'LDA (ko'z bilan) qilindi. Innova PDF ida sonlar va
formulalar matn sifatida yotmaydi: `pdftotext` «Oyning massasi m,
Yerning massasi M» o'rniga «Oyning massasi , Yerning massasi .»
qaytaradi, variantlar esa «A) 2. B) 2. C) . D) 2. E) 2.» bo'lib
chiqadi. Avtomatik o'qish aynan shu loyihada tuzatilgan nuqsonlarni
qaytadan yaratardi. Shuning uchun betlar RASM sifatida o'qildi.

Har savol ikki marta tekshirilgan: ko'chiruvchi uni mustaqil yechgan,
keyin kitobning o'z kalit jadvali bilan solishtirilgan. Kelishmagan
joyda kalit EMAS, yechim ustun turadi -- kitobning o'zida xato bor
(29-bo'limda 5 ta shunday holat topildi).

Variantlar BESHTA (A-E): Innova formati shunday. Milliy Sertifikat
bazasi 4 variantli, shuning uchun bu savollar `variant_soni = 5`
belgisi bilan yuklanadi va aralashib ketmaydi.

    python tools/materials/innova_yuklash.py --quruq
    python tools/materials/innova_yuklash.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
XOM = Path(r"C:\Users\acer\AppData\Local\Temp\claude"
           r"\d--soxb-testyangiloyiha\2e5dad86-3863-4d0b-8afa-8f975aaac328"
           r"\scratchpad")

# Innova bo'limi -> (Excel qism-mavzu kodi, ai_ustoz subtopic_id, fayllar)
BOLIMLAR = {
    25: ("0109", 239, ["innova_25a.json", "innova_25b.json"]),
    26: ("0206", 247, ["innova_26.json"]),
    29: ("0212", 253, ["innova_29a.json", "innova_29b.json",
                       "innova_29c.json", "innova_29d.json"]),
}
TOPIC_ID = 268
SUBJECT_ID = 4
MANBA_PDF = "Innova to'plam 2023 (3).pdf"
MANBA_KITOB = "Innova to'plam 2023"

HARFLAR = ("A", "B", "C", "D", "E")


def variant_jadvali(variantlar: dict) -> str:
    """A-E variantlarini ikki ustunli jadval qilib teradi.

    Beshinchi variant yolg'iz qoladi -- u oxirgi qatorda chap ustunda
    turadi. `&` siz yozilsa `tabular` ustunlar sonini buzadi.
    """
    q = [f"{h}) {variantlar[h]}" for h in HARFLAR if variantlar.get(h)]
    juftlar = []
    for i in range(0, len(q), 2):
        juftlar.append(" & ".join(q[i:i + 2]) if len(q) - i > 1
                       else q[i] + " &")
    return ("\\par\\medskip\n\\noindent\\begin{tabular}"
            "{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
            + " \\\\[1.6ex]\n".join(juftlar)
            + "\n\\end{tabular}")


def holat(s: dict) -> tuple[str, str]:
    """(status, qc_notes). Nuqsonli savol `qc_passed` BO'LMAYDI."""
    izoh = []
    if s.get("XATO"):
        return "chala", f"ko'chirishda: {s['XATO']}"
    nizo = s.get("nizo") or s.get("kalit_mos_emas")
    if nizo:
        izoh.append(f"kitob kaliti bilan nizo: {nizo if isinstance(nizo, str) else ''}")
    if s.get("shubha"):
        izoh.append(f"shubha: {s['shubha']}")
    if s.get("kitob_xatosi"):
        izoh.append(f"kitob xatosi: {s['kitob_xatosi']}")
    if not s.get("variantlar") or len(s["variantlar"]) != 5:
        return "chala", "variantlar to'liq emas (A-E kerak)"
    if not (s.get("javob") or s.get("kalit")):
        return "chala", "javob yo'q"
    # Nizo -- savolning o'zi yaroqli, faqat kalit shubhali. Shuning
    # uchun `shubha`: mutaxassis ko'rigidan keyin `qc_passed` bo'ladi.
    if s.get("nizo") or s.get("kalit_mos_emas") or s.get("shubha"):
        return "shubha", " | ".join(izoh)
    return "qc_passed", " | ".join(izoh)


def yuk(fayllar: list[str]) -> list[dict]:
    natija = []
    for nom in fayllar:
        yol = XOM / nom
        if not yol.exists():
            print(f"   OGOH: {nom} yo'q, o'tkazildi")
            continue
        d = json.loads(yol.read_text(encoding="utf-8"))
        natija.extend(d.get("savollar", []))
    return natija


def tanla(savollar: list[dict]) -> list[dict]:
    """Bir raqamli savol ikki faylda uchrasa, TO'LIQrog'ini oladi.

    Bet chegarasidagi savol (56, 112) ikki agentga ham tushgan: biriga
    yarim, ikkinchisiga to'liq. Ikkalasi ham yuklansa hujjatda savol
    ikki marta chiqadi va biri chala bo'ladi.
    """
    eng: dict[int, dict] = {}
    for s in savollar:
        r = s.get("raqam")
        if r is None:
            continue
        oldingi = eng.get(r)
        if oldingi is None:
            eng[r] = s
            continue
        # Chala belgisi bo'lgani yutqazadi; teng bo'lsa uzunrog'i.
        def ball(x):
            return (0 if x.get("XATO") else 1,
                    len(x.get("variantlar") or {}),
                    len(str(x.get("matn") or "")))
        if ball(s) > ball(oldingi):
            eng[r] = s
    return [eng[r] for r in sorted(eng)]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    # Allaqachon yuklangan savol QAYTA yuklanmaydi. Skript bir necha
    # marta ishga tushiriladi (yangi bo'lim qo'shilganda), himoya
    # bo'lmasa har safar butun bo'lim ikkilanadi.
    bor = {r[0] for r in db.execute(
        "SELECT dedup_key FROM question_bank_v2 "
        "WHERE source_kind = 'innova'")}
    yozuv = []
    for bolim, (kod, subtopic_id, fayllar) in BOLIMLAR.items():
        savollar = tanla(yuk(fayllar))
        raqamlar = sorted(s["raqam"] for s in savollar if s.get("raqam"))
        uzilish = [r for r in range(1, max(raqamlar) + 1)
                   if r not in set(raqamlar)] if raqamlar else []
        hisob = {}
        otib = 0
        for s in savollar:
            imzo0 = hashlib.sha1(
                f"innova{bolim}-{s.get('raqam')}".encode()).hexdigest()[:8]
            if f"innova{bolim}-q{s.get('raqam')}-{imzo0}" in bor:
                otib += 1
                continue
            st, izoh = holat(s)
            hisob[st] = hisob.get(st, 0) + 1
            matn = s.get("matn", "")
            if s.get("variantlar"):
                matn = matn + "\n" + variant_jadvali(s["variantlar"])
            # Ko'chiruvchi agentlar javob maydonini har xil atagan.
            # BIZNING yechim birinchi o'rinda: kitob kaliti bilan
            # nizo bo'lsa yechim ustun turadi (kalitga moslashtirish
            # man etilgan), nizo bo'lmasa ikkalasi baribir bir xil.
            kalit = ""
            for maydon in ("javob", "mening_javobim", "mening_yechimim",
                           "kalit"):
                q = s.get(maydon)
                if isinstance(q, str) and q.strip():
                    kalit = q
                    break
            imzo = hashlib.sha1(
                f"innova{bolim}-{s.get('raqam')}".encode()).hexdigest()[:8]
            yozuv.append({
                "source_pdf": MANBA_PDF,
                "source_page": s.get("bet") or 0,
                "source_kind": "innova",
                "latex_body": matn,
                "stem_text": s.get("matn", "")[:400],
                "options_json": json.dumps(s.get("variantlar") or {},
                                           ensure_ascii=False),
                "answer_key": str(kalit).strip().upper()[:1],
                "answer_explanation": (s.get("yechim") or s.get("izoh_yechim")
                                   or ""),
                "figure_kind": "tikz" if s.get("chizma") else "none",
                "status": st,
                "qc_notes": izoh,
                "qc_visual": "pass" if not s.get("chizma") else "kutilmoqda",
                "qc_answer": "pass" if st == "qc_passed" else "fail",
                "qc_classify": "kutilmoqda",
                "topic_id": TOPIC_ID,
                "subtopic_id": subtopic_id,
                "method_type_id": None,
                "subject_id": SUBJECT_ID,
                "source_book": MANBA_KITOB,
                "source_page_book": s.get("bet"),
                "dedup_key": f"innova{bolim}-q{s.get('raqam')}-{imzo}",
                "answer_kind": "mcq",
                "classify_level": "kutilmoqda",
                "priority": 2,
                "chizma_tavsifi": s.get("chizma_tavsifi") or "",
            })
        print(f"{bolim}-bo'lim ({kod}, subtopic {subtopic_id}): "
              f"{len(savollar)} savol")
        if otib:
            print(f"   allaqachon bankda: {otib} -- o'tkazildi")
        print(f"   holat: {hisob}")
        if uzilish:
            print(f"   DIQQAT -- yetishmayotgan raqam: {uzilish}")

    print(f"\njami: {len(yozuv)}")
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv:
        return 1

    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")

    # Chizma tavsifi bankda ustun emas -- alohida faylda saqlanadi,
    # TikZ qurilgandan keyin `latex_body` ga qo'yiladi.
    # Tavsiflar fayli QO'SHIB boriladi, ustidan yozilmaydi: skript har
    # yangi bo'lim uchun qayta ishga tushadi va ustidan yozilsa oldingi
    # bo'limlarning tavsiflari YO'QOLADI -- chizma quruvchi agent ularsiz
    # qoladi va faqat kitob rasmiga tayanishga majbur bo'ladi.
    tavsif_yol = XOM / "innova_chizma_tavsif.json"
    tavsiflar = {}
    if tavsif_yol.exists():
        tavsiflar = json.loads(tavsif_yol.read_text(encoding="utf-8"))
    for y in yozuv:
        q = y.pop("chizma_tavsifi")
        if q:
            tavsiflar[y["dedup_key"]] = q
    tavsif_yol.write_text(json.dumps(tavsiflar, ensure_ascii=False, indent=1),
                          encoding="utf-8")

    ustunlar = list(yozuv[0])
    db.executemany(
        f"INSERT INTO question_bank_v2 ({','.join(ustunlar)}) "
        f"VALUES ({','.join('?' * len(ustunlar))})",
        [tuple(y[u] for u in ustunlar) for y in yozuv])
    db.commit()
    print(f"{len(yozuv)} savol yuklandi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
