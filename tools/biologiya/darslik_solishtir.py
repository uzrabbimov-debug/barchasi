# -*- coding: utf-8 -*-
"""8-sinf: 2019 skan (kanonik) va 2014 matnli nusxani solishtiradi.

NEGA
Kanonik manba — 2019-nashr (`drs08a`), chunki namunaviy test aynan
unga havola qiladi. 2014-nashr (`drs08b`) da matn qatlami bor va u
OCR natijasini tekshirishga yordam beradi, LEKIN u kanonik matnni
almashtirmaydi: `REFERENCE_ONLY`.

AVTOMATIK EKVIVALENTLIK QABUL QILINMAYDI
Ikki nashr § tartibi ham, nomi ham, matni ham farq qilishi mumkin.
Shuning uchun har § bo'yicha alohida tekshiriladi:

    nom bir xilmi
    § tartibi bir xilmi
    bet raqami qanchaga siljigan
    atamalar qanchalik mos

Faqat nom ham, atamalar ham yetarlicha mos bo'lsa
`TEXT_REFERENCE_MATCH = true`. Provenansi baribir 2019 bo'lib
qoladi.

CHIQISH: `06_ocr/drs08_solishtirish.json`

    venv/Scripts/python.exe tools/biologiya/darslik_solishtir.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
OCR_PAPKA = FAN / "06_ocr"

KANONIK = "drs08a"      # 2019, skan
HAVOLA = "drs08b"       # 2014, matnli

MUND_OCR = OCR_PAPKA / f"{KANONIK}_mundarija.json"
MUND_MATN = FAN / "05_taksonomiya" / "_darslik_mundarija.json"
CHIQISH = OCR_PAPKA / "drs08_solishtirish.json"

# Nom mosligi shu balldan past bo'lsa — nomlar boshqa deb hisoblanadi
NOM_CHEGARA = 0.60


def _yassila(s: str) -> str:
    s = s.lower()
    for x in "‘’'`´ʻʼ′‵‛^*°“”\"":
        s = s.replace(x, "")
    return re.sub(r"\s+", " ", s).strip()


def _sozlar(s: str) -> set[str]:
    return {w[:6] for w in re.findall(r"[a-zа-я]{4,}", _yassila(s))}


def _moslik(a: str, b: str) -> float:
    x, y = _sozlar(a), _sozlar(b)
    if not x or not y:
        return 0.0
    return len(x & y) / max(len(x), len(y))


def solishtir() -> list[dict]:
    ocr = json.loads(MUND_OCR.read_text(encoding="utf-8"))
    matnli = [b for b in json.loads(MUND_MATN.read_text(encoding="utf-8"))
              if b["darslik"] == HAVOLA and b["tur"] == "paragraf"]

    # § RAQAMI BO'YICHA SOLISHTIRIB BO'LMAYDI: 2019-nashrda yangi
    # § qo'shilgan va butun raqamlash siljigan (2014-dagi 3-§ =
    # «To'qimalar…», 2019-dagi 3-§ = «Hujayra xossalari»). Shuning
    # uchun moslik NOM bo'yicha qidiriladi.
    natija = []
    for b in ocr:
        eng, eng_ball = None, 0.0
        for h in matnli:
            ball = _moslik(b["nom"], h["nom"])
            if ball > eng_ball:
                eng, eng_ball = h, ball
        mos = eng is not None and eng_ball >= NOM_CHEGARA
        raqam_2019 = int(b["belgi"].split("-")[0])
        raqam_2014 = (int(re.match(r"(\d+)", eng["belgi"]).group(1))
                      if mos else None)
        siljish = (b["kitob_bet"] - eng["bet"]
                   if mos and b["kitob_bet"] and eng["bet"] else None)
        izoh = []
        if not mos:
            izoh.append("2014-nashrda mos § topilmadi — yo yangi mavzu, "
                        "yo nomi butunlay o'zgargan")
        else:
            if raqam_2014 != raqam_2019:
                izoh.append(f"§ raqami boshqa: 2014-da {raqam_2014}-§")
            if siljish not in (None, 0):
                izoh.append(f"bet {siljish:+d} ga siljigan")
        natija.append({
            "paragraf_2019": b["belgi"], "paragraf_2014":
                (eng["belgi"] if mos else None),
            "nom_2019": b["nom"], "nom_2014": eng["nom"] if mos else None,
            "bet_2019": b["kitob_bet"], "bet_2014": eng["bet"] if mos else None,
            "nom_moslik": round(eng_ball, 2), "bet_siljish": siljish,
            "raqam_siljigan": bool(mos and raqam_2014 != raqam_2019),
            # Matn mazmuni hali solishtirilmagan: 2019 matni OCR_DRAFT.
            # Shuning uchun bu bayroq faqat NOM darajasida.
            "TEXT_REFERENCE_MATCH": mos,
            "izoh": "; ".join(izoh) or "nom va raqam mos",
        })
    return natija


def main() -> int:
    if not MUND_OCR.exists():
        raise SystemExit(f"avval OCR mundarijasi kerak: {MUND_OCR}")
    d = solishtir()
    CHIQISH.write_text(json.dumps(d, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    mos = sum(1 for x in d if x["TEXT_REFERENCE_MATCH"])
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}")
    print(f"   § jami {len(d)}, nom mos {mos}, farqli {len(d) - mos}")
    siljigan = sum(1 for x in d if x["raqam_siljigan"])
    print(f"   § raqami siljigan: {siljigan}")
    for x in d[:8]:
        print(f"   {x['paragraf_2019']:6s} -> "
              f"{x['paragraf_2014'] or '—':6s} {x['nom_moslik']:4.2f}  "
              f"{x['nom_2019'][:44]}")
    yoq = [x['paragraf_2019'] for x in d if not x["TEXT_REFERENCE_MATCH"]]
    if yoq:
        print(f"   mos topilmagan: {', '.join(yoq)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
