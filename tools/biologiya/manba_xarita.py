# -*- coding: utf-8 -*-
"""Savol -> darslik beti bog'lanishlari (question_source_refs).

Bitta savolga bitta § ni majburan «asosiy manba» deb yozish
noto'g'ri: nmt02 savollarining bir qismi bir nechta oila yoki
bo'limni taqqoslashni so'raydi. Shuning uchun har savol uchun
BIR NECHTA bog'lanish saqlanadi:

    relation_type = PRIMARY        eng kuchli mos kelgan bet
                    SUPPORTING     savolga hissa qo'shadigan boshqa bet
                    BOUNDARY_PAGE  § bet o'rtasida almashadigan bet
                    CITATION_ONLY  darslik ko'rsatilgan, bet topilmadi

MATN MANBASI
  * matn qatlami bor darsliklar — PDF ning o'z matni;
  * skan darsliklar (drs06a, drs08a) — `06_ocr/` dagi OCR_DRAFT.
Ikkinchisida `ocr_based = true` va bet darajasidagi tasdiq
`OCR_DRAFT` ga tayanadi, ya'ni kanonik emas.

USUL
Savolning NODIR atamalari qidiriladi. Ball — nodirlik yig'indisi
(1/df): «xlamidomonada» bitta betda, «hujayra» o'nlab betda
uchraydi, shuning uchun birinchisi manbani aniqlaydi.

    venv/Scripts/python.exe tools/biologiya/manba_xarita.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
OCR_PAPKA = FAN / "06_ocr"
MOCK = FAN / "04_mock" / "_mock_savollar.json"
MUNDARIJA_MATN = FAN / "05_taksonomiya" / "_darslik_mundarija.json"
MANBALAR = FAN / "05_taksonomiya" / "_darslik_manbalari.json"
CHIQISH = OCR_PAPKA / "_savol_manba_refs.json"

# Havoladagi sinf -> darslik kodlari (kanonik birinchi)
SINF_KITOB = {
    6: ["drs06a"],
    7: ["drs07a"],
    8: ["drs08a", "drs08b"],     # 2019 kanonik, 2014 REFERENCE_ONLY
    9: ["drs09a", "drs09b"],
    10: ["drs10a"],
    11: ["drs11a"],
}
KANONIK = {6: "drs06a", 7: "drs07a", 8: "drs08a", 9: "drs09a",
           10: "drs10a", 11: "drs11a"}
SKAN = {"drs06a", "drs08a"}

MAKS_DF = 10
MINIMAL_ATAMA = 2

SHOVQIN = {
    "quyida", "berilgan", "berilganlardan", "aniqlang", "javobni", "javobda",
    "qaysi", "uchun", "hamda", "bo‘lgan", "bo‘lib", "ko‘rsatilgan",
    "to‘g‘ri", "xususiyatlarni", "xususiyatlar", "belgilari", "fikrlar",
    "tartibida", "joylashtiring", "o‘simliklarning", "o‘simliklar",
    "o‘simlik", "mansubligi", "soni", "ortib", "borishi", "xos", "faqat",
    "ular", "hisoblanadi", "ega", "hamma", "biologiya", "sinf", "darslik",
    "toshkent", "boshqalar", "o‘quvchilari", "o‘zbekiston", "manba",
    "haqidagi", "keltirilgan", "belgilang", "misollar", "organizmlar",
}

SINF_RE = re.compile(r"(\d{1,2})\s*[-–]\s*sinf", re.IGNORECASE)


def _yassila(s: str) -> str:
    s = s.lower()
    for x in "‘’'`´ʻʼ′‵‛^*°“”\"":
        s = s.replace(x, "")
    return s


FAQAT_SON = re.compile(r"^\s*(\d{1,3})\s*$", re.MULTILINE)


def _betlar(kod: str) -> dict[int, str]:
    """Kitobning bet matnlari: PDF beti -> yassilangan matn."""
    if kod in SKAN:
        natija = {}
        for yol in sorted((OCR_PAPKA / kod).glob("p*.json")):
            y = json.loads(yol.read_text(encoding="utf-8"))
            natija[y["pdf_bet"]] = _yassila(
                " ".join(b["normal_text"] for b in y["bloklar"]))
        return natija

    import fitz
    d = fitz.open(FAN / "01_pdf" / f"{kod}.pdf")
    natija = {i + 1: _yassila(d[i].get_text()) for i in range(d.page_count)}
    d.close()
    return natija


def _ofset(kod: str) -> int:
    """PDF beti va kitobning o'z bet raqami orasidagi farq.

    Mundarija KITOB betini ko'rsatadi, qidiruv esa PDF betida boradi.
    Ikkalasini aralashtirish § ni bir necha o'ringa siljitadi, shuning
    uchun ofset sahifa oyog'idagi raqamlardan hisoblanadi: har betdagi
    yolg'iz turgan son nomzod, natija — mediana (bitta betdagi tasodifiy
    son butun kitobni buzmasin).
    """
    nomzod: list[int] = []
    if kod in SKAN:
        for yol in sorted((OCR_PAPKA / kod).glob("p*.json")):
            y = json.loads(yol.read_text(encoding="utf-8"))
            sonlar = [int(b["normal_text"].strip())
                      for b in y["bloklar"]
                      if re.fullmatch(r"\d{1,3}", b["normal_text"].strip())]
            for n in sonlar:
                if abs(y["pdf_bet"] - n) <= 12:
                    nomzod.append(y["pdf_bet"] - n)
    else:
        import fitz
        d = fitz.open(FAN / "01_pdf" / f"{kod}.pdf")
        for i in range(d.page_count):
            for m in FAQAT_SON.finditer(d[i].get_text()):
                n = int(m.group(1))
                if abs(i + 1 - n) <= 12:
                    nomzod.append(i + 1 - n)
        d.close()
    if not nomzod:
        return 0
    nomzod.sort()
    return nomzod[len(nomzod) // 2]


def _mundarija(kod: str) -> list[dict]:
    """§ ro'yxati: OCR mundarijasi yoki matnli mundarija."""
    ocr = OCR_PAPKA / f"{kod}_mundarija.json"
    if ocr.exists():
        return json.loads(ocr.read_text(encoding="utf-8"))
    return [{"belgi": b["belgi"], "nom": b["nom"], "kitob_bet": b["bet"]}
            for b in json.loads(MUNDARIJA_MATN.read_text(encoding="utf-8"))
            if b["darslik"] == kod and b["tur"] == "paragraf"]


def _paragraf(bet: int, mund: list[dict]):
    eng = None
    for b in mund:
        if b.get("kitob_bet") and b["kitob_bet"] <= bet:
            if eng is None or b["kitob_bet"] >= eng["kitob_bet"]:
                eng = b
    return eng


def _chegarami(bet: int, mund: list[dict]) -> bool:
    return any(b.get("kitob_bet") == bet for b in mund)


def _atamalar(matn: str) -> list[str]:
    matn = re.sub(r"Manba\s*:.*$", "", matn, flags=re.DOTALL)
    natija, korilgan = [], set()
    for s in re.findall(r"[a-zа-яA-ZА-Я‘’']{5,}", matn):
        if s.lower() in SHOVQIN:
            continue
        o = _yassila(s)[:7]
        if o in korilgan:
            continue
        korilgan.add(o)
        natija.append(s)
    return natija


def xarita() -> list[dict]:
    mock = json.loads(MOCK.read_text(encoding="utf-8"))
    manbalar = {m["kod"]: m for m in
                json.loads(MANBALAR.read_text(encoding="utf-8"))}

    kesh_bet: dict[str, dict[int, str]] = {}
    kesh_mund: dict[str, list[dict]] = {}
    kesh_ofset: dict[str, int] = {}

    refs: list[dict] = []
    for s in mock:
        if s["manba_fayl"] != "nmt02.pdf" or not s["darslik_manbasi"]:
            continue
        qid = f"NMT02-Q{s['raqam']:02d}"
        sinflar = sorted({int(m.group(1))
                          for m in SINF_RE.finditer(s["darslik_manbasi"])})
        atamalar = _atamalar(s["matn_toliq"])

        for sinf in sinflar:
            for kod in SINF_KITOB.get(sinf, []):
                if kod not in kesh_bet:
                    kesh_bet[kod] = _betlar(kod)
                    kesh_mund[kod] = _mundarija(kod)
                    kesh_ofset[kod] = _ofset(kod)
                betlar, mund = kesh_bet[kod], kesh_mund[kod]
                ofset = kesh_ofset[kod]
                if not betlar:
                    continue

                ogirlik = {}
                for a in atamalar:
                    o = _yassila(a)[:7]
                    df = sum(1 for m in betlar.values() if o in m)
                    if 0 < df <= MAKS_DF:
                        ogirlik[a] = (o, 1.0 / df)

                ballar = []
                for bet, matn in betlar.items():
                    mos = [a for a, (o, _) in ogirlik.items() if o in matn]
                    if len(mos) >= MINIMAL_ATAMA:
                        ballar.append((sum(ogirlik[a][1] for a in mos),
                                       bet, mos))
                ballar.sort(key=lambda x: (-x[0], x[1]))

                if not ballar:
                    refs.append({
                        "question_id": qid, "source_book_id": kod,
                        "sinf": sinf, "nashr": manbalar.get(kod, {}).get("yil"),
                        "page": None, "paragraph": None, "paragraph_nom": None,
                        "relation_type": "CITATION_ONLY",
                        "ball": 0.0, "mos_atama": [],
                        "ocr_based": kod in SKAN,
                        "kanonik": kod == KANONIK.get(sinf),
                        "izoh": "bet topilmadi — atamalar matnda uchramadi",
                    })
                    continue

                eng = ballar[0][0]
                for ball, bet, mos in ballar:
                    if ball < eng * 0.5:
                        break
                    kitob_bet = bet - ofset
                    par = _paragraf(kitob_bet, mund)
                    chegara = _chegarami(kitob_bet, mund)
                    tur = ("PRIMARY" if bet == ballar[0][1]
                           else "SUPPORTING")
                    refs.append({
                        "question_id": qid, "source_book_id": kod,
                        "sinf": sinf, "nashr": manbalar.get(kod, {}).get("yil"),
                        "page": kitob_bet, "pdf_page": bet,
                        "bet_ofset": ofset,
                        "paragraph": par["belgi"] if par else None,
                        "paragraph_nom": par["nom"] if par else None,
                        "relation_type": tur,
                        "boundary_page": chegara,
                        "ball": round(ball, 3), "mos_atama": mos[:10],
                        "ocr_based": kod in SKAN,
                        "kanonik": kod == KANONIK.get(sinf),
                        "izoh": ("§ shu betda almashadi — § darajasida ±1 "
                                 "noaniqlik" if chegara else ""),
                    })
                    if chegara:
                        refs[-1]["relation_type"] = (
                            "BOUNDARY_PAGE" if tur == "SUPPORTING" else tur)
    return refs


def main() -> int:
    r = xarita()
    CHIQISH.write_text(json.dumps(r, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}  ({len(r)} bog'lanish)")
    savollar = sorted({x["question_id"] for x in r})
    print(f"   savol: {len(savollar)}")
    for q in savollar:
        shu = [x for x in r if x["question_id"] == q]
        asosiy = [x for x in shu if x["relation_type"] == "PRIMARY"]
        print(f"   {q}  {len(shu):2d} ref  " + "; ".join(
            f"{x['source_book_id']} {x['page']}-bet {x['paragraph'] or '?'}"
            for x in asosiy))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
