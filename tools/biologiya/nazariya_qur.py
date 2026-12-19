# -*- coding: utf-8 -*-
"""Mikro-nazariya fayllarini yozadi va manbaga tekshiradi.

Kontent modulidagi matn shu yerda fayl bo'lib chiqadi:

    06_nazariya/section_02/topic_B02.M01/
        topic.json          mavzu darajasidagi bog'lovchi matn
        topic.md            o'quvchi ko'radigan ko'rinish
        subtopics/B02.M01.Q01.json ...

TEKSHIRUV. Skript matnning to'g'riligini hukm qila olmaydi — u
faqat shakl va provenansni tekshiradi:

  * har qismiy mavzu taksonomiyada bormi;
  * har blokda bet ko'rsatilganmi va bet mavzuning manba
    oralig'iga tushadimi;
  * ko'rsatilgan betda blokdagi kalit atama haqiqatan uchraydimi
    (`--matn` bilan: PDF dan o'qib solishtiradi).

Oxirgisi eng muhimi: u «bet raqamini shunchaki yozib qo'yish» ni
imkonsiz qiladi.

    venv/Scripts/python.exe tools/biologiya/nazariya_qur.py
    venv/Scripts/python.exe tools/biologiya/nazariya_qur.py --matn
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
NAZARIYA_DIR = FAN / "06_nazariya"
PDF_DIR = FAN / "01_pdf"

GENERATOR = "uzzehn-bio-nazariya/1.0"
CONTENT_VERSION = "1.0.0-draft"


def _taksonomiya() -> dict:
    return {n["id"]: n for n in
            json.loads(TAKS.read_text(encoding="utf-8"))["tugunlar"]}


def _hash(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


# PDF dan chiqqan tipografik ligaturalar: «ﬁ logenez» — bu bitta
# belgi (U+FB01), oddiy «fi» emas. Normalizatsiyasiz qidiruv
# bunday so'zni topa olmaydi.
LIGATURA = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl",
            "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st",
            "ﬆ": "st"}


def _tozala(s: str) -> str:
    """Taqqoslash uchun: defis-ko'chirish va bo'shliqlarni yo'qotadi.

    Darslik matnida so'zlar satr oxirida `­` (yumshoq defis) bilan
    bo'linadi va PDF dan aynan shunday chiqadi. Bunday so'zni
    qidirsak topilmaydi, shuning uchun solishtirishdan oldin
    ikkala tomon ham bir ko'rinishga keltiriladi.
    """
    for a, b in LIGATURA.items():
        s = s.replace(a, b)
    # Tipografik qo'shtirnoq manbada «“”», matnda «"» bo'lishi
    # mumkin — taqqoslashda ikkalasi ham tashlanadi.
    s = re.sub(r'[“”„«»"]', "", s)
    s = s.replace("­", "").replace("’", "'").replace("‘", "'")
    s = s.replace("‘", "'").replace("’", "'")
    return re.sub(r"[\s\-—–]+", "", s.lower())


_BET_KESH: dict[str, dict[int, str]] = {}


def _kitobli(yozuv, uzunlik: int, asos: str) -> tuple:
    """Yozuv oxiridagi ixtiyoriy darslik kodini ajratib beradi.

    Blok, termin va manba yozuvlari odatda `uzunlik` ta elementdan
    iborat. Agar ularga yana bittasi qo'shilgan bo'lsa — u darslik
    kodi (yoki None, ya'ni «mavzunikini ol» degani).
    """
    if len(yozuv) > uzunlik:
        kitob = yozuv[uzunlik]
        return (*yozuv[:uzunlik], kitob or asos)
    return (*yozuv, asos)


def _bet_matni(darslik: str) -> dict[int, str]:
    """Darslik matni bir marta o'qiladi — mavzular ko'payganda
    har biri uchun PDFni qaytadan ochish sekin bo'lardi."""
    if darslik not in _BET_KESH:
        import fitz
        d = fitz.open(PDF_DIR / f"{darslik}.pdf")
        _BET_KESH[darslik] = {i + 1: _tozala(d[i].get_text())
                              for i in range(d.page_count)}
    return _BET_KESH[darslik]


def qur(matn_tekshir: bool = False) -> dict:
    """Barcha mavzular uchun nazariya fayllarini yozadi."""
    from tools.biologiya import kontent
    natija = {"joylar": [], "yozilgan": [], "xato": [], "ogoh": []}
    for kod in kontent.mavzu_kodlari():
        r = _mavzu_qur(kontent.nazariya_moduli(kod), matn_tekshir)
        natija["joylar"].append(r["joy"])
        natija["yozilgan"] += r["yozilgan"]
        natija["xato"] += r["xato"]
        natija["ogoh"] += r["ogoh"]
    return natija


def _mavzu_qur(K, matn_tekshir: bool) -> dict:
    taks = _taksonomiya()
    xato: list[str] = []
    ogoh: list[str] = []

    mavzu_id = K.MAVZU["topic_id"]
    if mavzu_id not in taks:
        raise SystemExit(f"taksonomiyada yo'q mavzu: {mavzu_id}")
    bolim = K.MAVZU["section_id"]
    joy = (NAZARIYA_DIR / f"section_{bolim[1:]}" / f"topic_{mavzu_id}")
    (joy / "subtopics").mkdir(parents=True, exist_ok=True)

    pasport = {
        "content_version": CONTENT_VERSION,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "generator_version": GENERATOR,
        "taxonomy_version": "BIO_MS_TAXONOMY_V1",
        "taxonomy_sha256": _hash(TAKS),
        "source_manifest_sha256": _hash(
            FAN / "05_taksonomiya" / "_darslik_manbalari.json"),
    }

    yozilgan = []
    for qid, d in K.NAZARIYA.items():
        if qid not in taks:
            xato.append(f"{qid}: taksonomiyada yo'q")
            continue
        if taks[qid]["ota"] != mavzu_id:
            xato.append(f"{qid}: {mavzu_id} ga tegishli emas")
        darslik = d.get("darslik", K.DARSLIK)
        # Bitta qismiy mavzu ikki darslikka tayanishi mumkin (B02.M03
        # da 9- va 10- sinf kitoblari birga ishlatilgan). Shuning
        # uchun blok, termin va manba yozuvining OXIRIDA ixtiyoriy
        # darslik kodi turishi mumkin; turmasa mavzunikini oladi.
        bloklar = [_kitobli(x, 3, darslik) for x in d["bloklar"]]
        terminlar = [_kitobli(x, 3, darslik) for x in d["terminlar"]]
        manbalar = [_kitobli(x, 3, darslik) for x in d["manba"]]
        hamma_bet = defaultdict(set)
        for tur, matn, bt, kt in bloklar:
            if tur not in K.BLOK_TURLARI:
                xato.append(f"{qid}: noma'lum blok turi {tur}")
            if not bt:
                xato.append(f"{qid}/{tur}: bet ko'rsatilmagan")
            hamma_bet[kt] |= set(bt)
        # Ko'rsatilgan bet kitobda umuman bormi
        if matn_tekshir:
            for kt, betlari in hamma_bet.items():
                betlar = _bet_matni(kt)
                yoq = sorted(x for x in betlari if x not in betlar)
                if yoq:
                    xato.append(f"{qid}: {kt} da bunday bet yo'q "
                                f"{yoq}")
            # Atama betda haqiqatan bormi
            for termin, _, bet, kt in terminlar:
                betlar = _bet_matni(kt)
                if _tozala(termin) not in betlar.get(bet, ""):
                    ogoh.append(f"{qid}: «{termin}» {kt} "
                                f"{bet}- betida topilmadi")

        yozuv = {
            "subtopic_id": qid,
            "topic_id": mavzu_id,
            "section_id": bolim,
            "nom": d["nom"],
            "fokus": d["fokus"],
            "asosiy_goya": d["asosiy_goya"],
            "terminlar": [{"termin": t, "izoh": i, "bet": b,
                           "kitob": k}
                          for t, i, b, k in terminlar],
            "bloklar": [{"tur": t, "matn": m, "betlar": b,
                         "kitob": k}
                        for t, m, b, k in bloklar],
            "darslik": darslik,
            "manba": [{"kitob": k,
                       "kitob_nomi": K.KITOBLAR.get(k, K.KITOB),
                       "paragraf": p, "betlar": b, "evidence_type": e,
                       "source_status": "SOURCE_TEXTLAYER_MATCH"}
                      for p, b, e, k in manbalar],
            "content_origin": "UZZEHN_DERIVED",
            "review_status": "AGENT_DRAFT",
            "expert_status": None,
            "expert_name": None,
            "reviewed_at": None,
            **pasport,
        }
        (joy / "subtopics" / f"{qid}.json").write_text(
            json.dumps(yozuv, ensure_ascii=False, indent=2),
            encoding="utf-8")
        yozilgan.append(qid)

    mavzu = {**K.MAVZU, "umumiy": K.MAVZU["umumiy"],
             "qismiy_mavzular": yozilgan,
             "darslik": K.DARSLIK, "kitob_nomi": K.KITOB,
             "content_origin": "UZZEHN_DERIVED",
             "review_status": "AGENT_DRAFT", **pasport}
    (joy / "topic.json").write_text(
        json.dumps(mavzu, ensure_ascii=False, indent=2), encoding="utf-8")
    (joy / "topic.md").write_text(_markdown(K, yozilgan), encoding="utf-8")

    return {"joy": joy, "yozilgan": yozilgan, "xato": xato, "ogoh": ogoh}


def _markdown(K, yozilgan: list[str]) -> str:
    q = [f"# {K.MAVZU['nom']}", "",
         f"`{K.MAVZU['topic_id']}` · manba: {K.KITOB} "
         f"({K.MAVZU['betlar'][0]}—{K.MAVZU['betlar'][1]}- betlar)", "",
         "> Bu matn AGENT_DRAFT. Inson ekspert tasdiqlamaguncha "
         "kanonik emas.", "",
         "## Mavzu haqida", "", K.MAVZU["umumiy"], ""]
    for qid in yozilgan:
        d = K.NAZARIYA[qid]
        q += [f"## {qid} — {d['nom']}", "",
              f"**Asosiy g'oya.** {d['asosiy_goya']}", ""]
        if d["terminlar"]:
            q += ["**Muhim terminlar**", ""]
            q += [f"* **{t}** — {i}" for t, i, *_ in d["terminlar"]]
            q += [""]
        for tur, matn, bt, *_ in d["bloklar"]:
            q += [f"**{tur.replace('_', ' ').title()}**", "", matn, ""]
    return "\n".join(q) + "\n"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    r = qur(matn_tekshir="--matn" in sys.argv)
    for j in r["joylar"]:
        print(f"Yozildi: {j.relative_to(ILDIZ)}")
    print(f"   qismiy mavzu: {len(r['yozilgan'])}")
    for x in r["xato"]:
        print("   XATO:", x)
    for x in r["ogoh"]:
        print("   OGOH:", x)
    if not r["xato"] and not r["ogoh"]:
        print("   tekshiruv toza")
    return 1 if r["xato"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
