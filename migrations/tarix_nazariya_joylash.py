"""Tarix nazariya varaqlarini bot ko'radigan papkaga joylaydi.

Bot nazariyani FAYL NOMI orqali topadi (`bot/services/kontent/nazariya_pdf.py:40`):

    data/nazariya_tex/qism-<subtopic_id>_<slug>.pdf

Shu sababli bot kodiga o'zgarish kerak emas — varaqni to'g'ri nom bilan
qo'ysak kifoya. Moslik `data/tarix_qism_moslik.json` da (uni
`tools/qollanma/qism_moslik.py` yasaydi).

BIR QISMGA BIR NECHA VARAQ. `qism_fayli()` glob bilan BITTA fayl qaytaradi,
shuning uchun bitta qism mavzuga tushgan varaqlar bitta PDFga birlashtiriladi
(varaq raqami tartibida). Masalan 8+9+10-varaqlar -> qism 725.

    python migrations/tarix_nazariya_joylash.py --korish   # faqat ko'rsatadi
    python migrations/tarix_nazariya_joylash.py --yoz      # yozadi
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import sys
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
MOSLIK = ILDIZ / "data" / "tarix_qism_moslik.json"
VARAQLAR = ILDIZ / "data" / "qollanma_varaqlari"
CHIQISH = ILDIZ / "data" / "nazariya_tex"

# Chegarani botning O'ZIDAN olamiz. Qo'lda takrorlansa, biri o'zgarganda
# ikkinchisi eskirib qoladi va ogohlantirish yolg'on bo'ladi.
sys.path.insert(0, str(ILDIZ))
from bot.services.kontent.nazariya_pdf import MAKS_BET  # noqa: E402


def slug(matn: str) -> str:
    """`tools/materials/qism_mavzular.py:31` bilan bir xil (matematika
    fayllari ham shu shaklda nomlangan)."""
    matn = matn.replace("’", "").replace("'", "").replace("`", "")
    matn = unicodedata.normalize("NFKD", matn)
    matn = "".join(c for c in matn if not unicodedata.combining(c))
    matn = re.sub(r"[^0-9A-Za-z]+", "-", matn).strip("-").lower()
    return re.sub(r"-{2,}", "-", matn)[:58]


def guruhla() -> dict[int, dict]:
    """{subtopic_id: {"qism": nom, "varaqlar": [(raqam, pdf_yo'li), ...]}}"""
    xom = json.loads(MOSLIK.read_text(encoding="utf-8"))
    guruh: dict[int, dict] = {}
    for q in xom["qatorlar"]:
        sid = q.get("subtopic_id")
        if not sid:
            continue
        pdf = VARAQLAR / (q["fayl"] + ".pdf")
        if not pdf.exists():
            print(f"  ! PDF yo'q: {pdf.name} (varaq {q['raqam']})")
            continue
        g = guruh.setdefault(sid, {"qism": q["qism"], "varaqlar": []})
        g["varaqlar"].append((q["raqam"], pdf))
    for g in guruh.values():
        g["varaqlar"].sort(key=lambda x: x[0])
    return guruh


def birlashtir(yollar: list[Path], nishon: Path) -> int:
    import fitz

    hujjat = fitz.open()
    for y in yollar:
        with fitz.open(y) as manba:
            hujjat.insert_pdf(manba)
    bet = hujjat.page_count
    hujjat.save(nishon)
    hujjat.close()
    return bet


def bet_soni(yol: Path) -> int:
    import fitz

    with fitz.open(yol) as h:
        return h.page_count


def darslik_guruhla(baza: Path) -> dict[int, dict]:
    """DARSLIK daraxti uchun: {topic_id: {...}} — dars bo'yicha.

    05.09.2026 dan tarix bazada darslik tuzilmasida turadi
    (`migrations/seed_tarix_darslik.py`), ya'ni varaq endi MS qism
    mavzusiga emas, o'z DARSIga tushadi. Moslik jadvalidagi `mavzu` —
    darslikdagi dars nomining o'zi, shuning uchun bog'lash nom bo'yicha
    qilinadi (o'lchandi: 40 varaqning 40 tasi 6-sinf darsiga 0.85 dan
    yuqori ball bilan tushdi).

    Nazariya dars darajasida bo'lgani uchun o'sha darsning HAMMA qism
    mavzusiga tegishli — indeks shuning uchun kerak.
    """
    sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))
    from usul_oxshash import yaqinlik            # noqa: E402

    db = sqlite3.connect(baza)
    darslar = db.execute(
        "SELECT id, name_uz_lat FROM topics WHERE code LIKE 'trd\\_%' "
        "ESCAPE '\\'").fetchall()
    qismlar: dict[int, list[int]] = {}
    for sid, tid in db.execute(
            "SELECT s.id, s.topic_id FROM subtopics s JOIN topics t "
            "ON t.id=s.topic_id WHERE t.code LIKE 'trd\\_%' ESCAPE '\\' "
            "ORDER BY s.\"order\", s.id"):
        qismlar.setdefault(tid, []).append(sid)
    db.close()

    xom = json.loads(MOSLIK.read_text(encoding="utf-8"))
    guruh: dict[int, dict] = {}
    for q in xom["qatorlar"]:
        pdf = VARAQLAR / (q["fayl"] + ".pdf")
        if not pdf.exists():
            print(f"  ! PDF yo'q: {pdf.name} (varaq {q['raqam']})")
            continue
        eng = max(darslar, key=lambda t: yaqinlik(q["mavzu"], t[1]))
        ball = yaqinlik(q["mavzu"], eng[1])
        if ball < 0.85:
            print(f"  ! dars topilmadi: {q['mavzu'][:50]} (eng yaqini "
                  f"{eng[1][:40]}, {ball:.2f})")
            continue
        g = guruh.setdefault(eng[0], {"qism": eng[1], "varaqlar": [],
                                      "qism_idlar": qismlar.get(eng[0], [])})
        g["varaqlar"].append((q["raqam"], pdf))
    for g in guruh.values():
        g["varaqlar"].sort(key=lambda x: x[0])
    return guruh


def darslik_yoz(a) -> int:
    """`mavzu-<topic_id>_<slug>.pdf` + `qism_indeks.json`."""
    guruh = darslik_guruhla(Path(a.baza))

    eskilar = {}
    for f in CHIQISH.glob("mavzu-*.pdf"):
        m = re.match(r"mavzu-(\d+)_", f.name)
        if m:
            eskilar.setdefault(int(m.group(1)), []).append(f)

    indeks: dict[str, str] = {}
    uzun, yozilgan = [], 0
    for tid in sorted(guruh):
        g = guruh[tid]
        yollar = [y for _, y in g["varaqlar"]]
        nom = f"mavzu-{tid}_{slug(g['qism'])}.pdf"
        nishon = CHIQISH / nom
        raqamlar = ",".join(str(r) for r, _ in g["varaqlar"])

        if a.yoz:
            if len(yollar) == 1:
                shutil.copy2(yollar[0], nishon)
                bet = bet_soni(nishon)
            else:
                bet = birlashtir(yollar, nishon)
            for eski in eskilar.get(tid, []):
                if eski.name != nom:
                    eski.unlink()
            yozilgan += 1
        else:
            bet = sum(bet_soni(y) for y in yollar)

        for sid in g["qism_idlar"]:
            indeks[str(sid)] = nom
        if bet > MAKS_BET:
            uzun.append((nom, bet))
        belgi = "+" if len(yollar) > 1 else " "
        print(f" {belgi} {nom:<62} varaq {raqamlar:<10} {bet} bet, "
              f"{len(g['qism_idlar'])} qism")

    if a.yoz:
        # Indeks bot uchun: `nazariya_pdf._indeks()` shu fayldan o'qiydi.
        (CHIQISH / "qism_indeks.json").write_text(
            json.dumps(indeks, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"\nDars: {len(guruh)}   varaq: "
          f"{sum(len(g['varaqlar']) for g in guruh.values())}   "
          f"indeksdagi qism: {len(indeks)}")
    if a.yoz:
        print(f"Yozildi: {yozilgan} fayl + indeks -> {CHIQISH}")
    else:
        print("(quruq ishga tushirish — hech narsa yozilmadi)")
    if uzun:
        print(f"\nDIQQAT: {MAKS_BET} betdan uzun:")
        for nom, bet in uzun:
            print(f"   {nom}  {bet} bet")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="fayllarni yozadi")
    p.add_argument("--korish", action="store_true", help="quruq ishga tushirish")
    p.add_argument("--darslik", action="store_true",
                   help="darslik daraxtiga (mavzu-<topic_id>_*.pdf + indeks)")
    p.add_argument("--baza", default=str(ILDIZ / "data" / "ai_ustoz.db"))
    a = p.parse_args()
    if not (a.yoz or a.korish):
        p.error("--korish yoki --yoz bering")

    CHIQISH.mkdir(parents=True, exist_ok=True)

    if a.darslik:
        return darslik_yoz(a)
    guruh = guruhla()

    # ESKI FAYLLARNI TOZALASH. Qayta ishga tushirilganda qism mavzu
    # o'zgargan bo'lsa, eski nomdagi fayl qolib ketmasin.
    eskilar = {}
    for f in CHIQISH.glob("qism-*.pdf"):
        m = re.match(r"qism-(\d+)_", f.name)
        if m:
            eskilar.setdefault(int(m.group(1)), []).append(f)

    uzun, yozilgan = [], 0
    for sid in sorted(guruh):
        g = guruh[sid]
        yollar = [y for _, y in g["varaqlar"]]
        nom = f"qism-{sid}_{slug(g['qism'])}.pdf"
        nishon = CHIQISH / nom
        belgi = "+" if len(yollar) > 1 else " "
        raqamlar = ",".join(str(r) for r, _ in g["varaqlar"])

        if a.yoz:
            if len(yollar) == 1:
                shutil.copy2(yollar[0], nishon)
                bet = bet_soni(nishon)
            else:
                bet = birlashtir(yollar, nishon)
            for eski in eskilar.get(sid, []):
                if eski.name != nom:
                    eski.unlink()
            yozilgan += 1
        else:
            bet = sum(bet_soni(y) for y in yollar)

        if bet > MAKS_BET:
            uzun.append((nom, bet))
        print(f" {belgi} {nom:<62} varaq {raqamlar:<10} {bet} bet")

    print(f"\nQism mavzu: {len(guruh)}   varaq: "
          f"{sum(len(g['varaqlar']) for g in guruh.values())}")
    if a.yoz:
        print(f"Yozildi: {yozilgan} fayl -> {CHIQISH}")
    else:
        print("(quruq ishga tushirish — hech narsa yozilmadi)")

    if uzun:
        print(f"\nDIQQAT: {MAKS_BET} betdan uzun — botda oxirgi betlar "
              "ko'rinmaydi:")
        for nom, bet in uzun:
            print(f"   {nom}  {bet} bet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
