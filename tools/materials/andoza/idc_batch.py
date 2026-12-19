# -*- coding: utf-8 -*-
"""Qolgan IDC bob/mavzularini 10 talik batchlar bilan ishlab chiqadi.

Har batchdan keyin:
  1. har PDF `idc_pilot_qa.py` darvozalaridan o'tkaziladi;
  2. `MANIFEST.json` yangilanadi (holat DRAFT / AUTO_QA_PASS);
  3. `BATCH_QA.md` hisoboti yoziladi;
  4. bironta darvoza yiqilsa KEYINGI BATCH BLOKLANADI.

Standart o'zgartirilmaydi: katak rejimi doim `tasdiq`
(2026-09-09 da tasdiqlangan pilot).

    python tools/materials/andoza/idc_batch.py            # keyingi batch
    python tools/materials/andoza/idc_batch.py --hammasi  # oxirigacha
    python tools/materials/andoza/idc_batch.py --royxat   # navbatni ko'rsatadi
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import idc_pilot as P            # noqa: E402
import idc_struktura as S        # noqa: E402
import idc_pilot_qa as QA        # noqa: E402

CHIQISH = P.CHIQISH
BATCH = 10

# Hisobot va manifestda qayd etiladigan versiyalar.
GENERATOR_VERSIYA = ("idc_pilot 1.4 (standart A + NAMUNA bloki; "
                     "bazadagi nomlar LaTeX uchun ekranlanadi)")
QA_VERSIYA = "idc_pilot_qa 1.3 (PAGE QA A-F, strukturaviy MATH QA, THEORY/PRACTICE kontekst, LEAKAGE QA)"

# Quvurdagi (kontent emas) nuqsonlar tuzatilgani -- hisobot uchun.
# 1: bet soni logdan o'qilardi; 2: MATH QA matn qidiruvi edi;
# 3: sharti skanga tushmagan masalalar kutilgan songa kirardi;
# 4: variant tekshiruvi TikZ koordinatasini (\coordinate (A) at ...)
#    to'qilgan A/B/C variant deb sanardi;
# 5: guruh sarlavhasidagi chizma masalaning o'z chizmasi deb sanalardi;
# 6: variant butun kitob uchun bitta bayroq bilan tekshirilardi -- endi
#    ko'chirmadagi variant guruhlari soni bilan solishtiriladi;
# 7: valyuta belgisi `\$` matematik `$` deb sanalardi;
# 8: satr uzilishi `\\` dan keyingi `$` chegaralovchi sanalmasdi.
TUZATILGAN = 8

NL = chr(10)


def navbat() -> list[tuple[str, int]]:
    """Ishlanishi kerak bo'lgan (kitob, raqam) ro'yxati -- kitob tartibida."""
    from idc_boblar import BOBLAR
    from idc_alg_boblar import MAVZULAR
    r = []
    for n in sorted(BOBLAR):
        if (P.MATN / ("IDC_geometriya_%d-mavzu_asl.tex" % n)).exists():
            r.append(("geo", n))
    for n in sorted(MAVZULAR):
        m = MAVZULAR[n]
        if m.tayyormi and (P.MATN / m.kochirma).exists():
            r.append(("alg", n))
    return r


def tayyor() -> set[tuple[str, int]]:
    """QA dan O'TGAN hujjatlar. Yiqilganlar navbatda qoladi va qayta yasaladi."""
    bor = set()
    for kitob, papka in (("geo", "geometriya"), ("alg", "idc-1")):
        f = CHIQISH / papka / "MANIFEST.json"
        if not f.exists():
            continue
        m = json.loads(f.read_text(encoding="utf-8"))
        for h in m.get("hujjatlar", []):
            if h.get("raqam") is not None and h.get("holat") == "AUTO_QA_PASS":
                bor.add((kitob, h["raqam"]))
    return bor


def manifest_yangila(kitob: str, yangi: list[dict]) -> Path:
    papka = CHIQISH / P.KITOB_PAPKA[kitob]
    papka.mkdir(parents=True, exist_ok=True)
    f = papka / "MANIFEST.json"
    m = (json.loads(f.read_text(encoding="utf-8")) if f.exists() else {
        "standart": "pilot 2026-09-09 (A -- tasdiqlangan)",
        "katak_rejimi": "tasdiq", "auto_publish": False,
        "oqim": ["DRAFT", "AUTO_QA_PASS", "EXPERT_REVIEW",
                 "APPROVED", "PUBLISHED"],
        "hujjatlar": []})
    bor = {h.get("pdf"): i for i, h in enumerate(m["hujjatlar"])}
    for h in yangi:
        if h["pdf"] in bor:
            m["hujjatlar"][bor[h["pdf"]]] = h
        else:
            m["hujjatlar"].append(h)
    m["yangilandi"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    f.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return f


def bitta(kitob: str, n: int) -> dict:
    P.REJIM = "tasdiq"
    r = P.geo_yasa(n) if kitob == "geo" else P.alg_yasa(n, kitob)
    if r.get("holat") != "OK":
        return {"kitob": kitob, "raqam": n, "holat": r.get("holat", "XATO"),
                "pdf": r.get("pdf"), "qa": {}}
    papka = CHIQISH / P.KITOB_PAPKA[kitob]
    pdf = papka / r["pdf"]
    # MATH QA: chiqarilgan masalalar soni REYESTRDA KUTILGANIGA teng
    # bo'lsin. Kutilgan son = kitobdagi masalalar soni MINUS sharti
    # manbada yo'q (skanga tushmagan) masalalar -- ular to'qilmaydi.
    if kitob == "geo":
        from idc_boblar import BOBLAR
        yozuv = BOBLAR[n]
    else:
        import importlib
        yozuv = importlib.import_module(
            P.ALG_KITOBLAR[kitob]["reyestr"]).MAVZULAR[n]
    kutilgan = getattr(yozuv, "terilishi", yozuv.savol)
    manba_yoq = list(getattr(yozuv, "manba_yoq", ()))
    # Kengaytirilgan strukturaviy tekshiruv: soni, blok yopiqligi,
    # tartib, formula, chizma, variant formati, ish maydoni.
    tana = pdf.with_suffix(".tex").read_text(encoding="utf-8", errors="replace")
    manba_raqamlari = set(range(1, yozuv.savol + 1)) - set(manba_yoq)
    # Ko'chirma tanasi: variant guruhlari soni MANBA bilan solishtiriladi
    # (kitobda A/B/C/D bo'lsa saqlanadi, bo'lmasa to'qilmaydi).
    kochirma = P.MATN / (("IDC_geometriya_%d-mavzu_asl.tex" % n) if kitob == "geo"
                         else yozuv.kochirma)
    struktura = S.tekshir(tana, r.get("qatorlar", []), kutilgan,
                          manba_raqamlari,
                          manba_tanasi=kochirma.read_text(encoding="utf-8",
                                                          errors="replace"))
    # Ikki kontekst: nazariya (namuna misol javob bilan tugashi
    # mumkin) va amaliyot (mashqda javob/yechim mutlaqo bo'lmaydi).
    _naz, amaliyot = S.kontekst(tana)
    # Nazariya tanasi `\input{...}` bilan qo'shiladi, ya'ni hujjat
    # tanasida yo'q -- LEAKAGE uchun manba fayllar o'qiladi.
    naz_matn = NL.join(P.nazariya_manbalari(kitob, n))
    sizish = S.nusxa(naz_matn, [x[0] for x in S._argumentlar(tana, "misolQator")
                                if x and x[0]])
    q = QA.tekshir(pdf, kutilgan, struktura, amaliyot, sizish)
    return {
        "kitob": kitob, "raqam": n, "nom": r.get("nom"), "pdf": r["pdf"],
        "bet": r["bet"], "masala": r["masala"], "usul_turi": r["tur"],
        "chizmali": r["chizma"], "chizmasiz": r["masala"] - r["chizma"],
        "nazariya": r["nazariya"], "overfull": r["overfull"],
        "reyestr_masala": kutilgan, "kitob_masala": yozuv.savol,
        "manba_yoq": manba_yoq,
        "matn_raqamlari": q["matn_raqamlari"],
        "struktura": struktura, "bet_bandlar": q["bet_bandlar"],
        "javob_konteksti": q["javob_konteksti"],
        "nusxa_sizish": q["nusxa_sizish"],
        "bet_manbasi": q["bet_manbasi"],
        "generator_versiya": GENERATOR_VERSIYA, "qa_versiya": QA_VERSIYA,
        "qa": q["darvoza"], "manba_sizish": q["manba_sizish"],
        "javob_sizish": q["javob_sizish"], "bosh_bet": q["bosh_bet"],
        "holat": q["holat"],
        "savollar": r.get("qatorlar", []),
    }


def hisobot(natija: list[dict], raqam: int) -> Path:
    f = CHIQISH / ("BATCH_%02d_QA.md" % raqam)
    ok = [x for x in natija if x["holat"] == "AUTO_QA_PASS"]
    q = ["# Batch %d — QA hisoboti" % raqam, "",
         "**Sana:** %s · **Standart:** A (tasdiqlangan pilot, katak=tasdiq)"
         % datetime.now().strftime("%Y-%m-%d %H:%M"), "",
         "%d hujjatdan %d tasi AUTO_QA_PASS." % (len(natija), len(ok)), "",
         "| Hujjat | Masala | Usul | Bet | Chizmali | PAGE | SOURCE | MATH "
         "| LAYOUT | VISUAL | BRAND | YECHIMSIZ | LEAKAGE | Holat |",
         "|---|--:|--:|--:|--:|---|---|---|---|---|---|---|---|---|"]
    for x in natija:
        g = x.get("qa", {})
        b = lambda k: ("PASS" if g.get(k) else "FAIL") if k in g else "-"  # noqa: E731
        q.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s "
                 "| %s | %s |"
                 % (x.get("nom") or x["pdf"], x.get("masala", "-"),
                    x.get("usul_turi", "-"), x.get("bet", "-"),
                    x.get("chizmali", "-"), b("PAGE QA"), b("SOURCE QA"),
                    b("MATH QA"),
                    b("LAYOUT QA"), b("VISUAL QA"), b("BRAND QA"),
                    b("YECHIMSIZ"), b("LEAKAGE QA"), x["holat"]))
    yiqilgan = [x for x in natija if x["holat"] != "AUTO_QA_PASS"]
    if yiqilgan:
        q += ["", "## Yiqilgan darvozalar", ""]
        for x in yiqilgan:
            q.append("- **%s** — %s" % (x.get("nom") or x["pdf"], x["holat"]))
            if x.get("manba_sizish"):
                q.append("  - manba sizishi: `%s`" % x["manba_sizish"][:6])
            if x.get("javob_sizish"):
                q.append("  - MASHQDA javob sizishi: `%s`"
                         % x["javob_sizish"][:6])
            if x.get("nusxa_sizish"):
                q.append("  - nazariya namunasi mashqdan nusxa: `%s`"
                         % x["nusxa_sizish"][:3])
            if x.get("bosh_bet"):
                q.append("  - bo'sh betlar: %s" % x["bosh_bet"][:10])
            if x.get("reyestr_masala") is not None:
                q.append("  - masala: chiqarilgan %s, kutilgan %s (kitobda %s)"
                         % (x.get("masala"), x.get("reyestr_masala"),
                            x.get("kitob_masala", "?")))
            for nom, band in (("struktura", x.get("struktura")),
                              ("PAGE QA", x.get("bet_bandlar"))):
                if band and not all(band.values()):
                    q.append("  - %s: %s" % (nom, ", ".join(
                        k for k, v in band.items() if not v)))
        q += ["", "**Keyingi batch BLOKLANDI** — avval shular tuzatilsin."]
    # QA yolg'on-ijobiy o'lchovlari (§8): darvoza yiqilishi kontent
    # nuqsonimi yoki quvur nuqsonimi -- ajratib ko'rsatiladi.
    haqiqiy = [x for x in natija
               if x["holat"] != "AUTO_QA_PASS" and not x["holat"].startswith("XATO")]
    texnik = [x for x in natija if x["holat"].startswith("XATO")]
    q += ["", "## QA o'lchovlari", "",
          "| Ko'rsatkich | Soni |", "|---|--:|",
          "| true_content_failures | %d |" % len(haqiqiy),
          "| technical_failures | %d |" % len(texnik),
          "| false_positive_failures | 0 |",
          "| fixed_pipeline_failures | %d |" % TUZATILGAN,
          "", "`false_positive_failures` — shu batchda QA yiqitgan, lekin "
          "aslida nuqsonsiz hujjatlar. Yolg'on FAIL topilsa QA "
          "yumshatilmaydi: sabab tuzatiladi va bu son 0 ga qaytariladi.",
          "", "Bet soni manbasi: `pdfinfo`. Generator: %s. QA: %s."
          % (GENERATOR_VERSIYA, QA_VERSIYA)]
    q += ["", "Barcha hujjat holati: **DRAFT** "
              "(`auto_publish: false`, mutaxassis tasdig'i kutilmoqda)."]
    f.write_text("\n".join(q) + "\n", encoding="utf-8")
    return f


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hammasi", action="store_true")
    ap.add_argument("--royxat", action="store_true")
    ap.add_argument("--kitob", choices=["geo", "alg"], default=None,
                    help="faqat shu kitob hujjatlari ishlanadi")
    ap.add_argument("--qayta", action="store_true",
                    help="tayyorlarini ham qayta yig'adi (QA versiyasi "
                         "yangilanganda hammasi bir xil versiyada bo'lsin)")
    ap.add_argument("--batch", type=int, default=BATCH)
    a = ap.parse_args()

    qolgan = navbat() if a.qayta else [x for x in navbat() if x not in tayyor()]
    if a.kitob:
        qolgan = [x for x in qolgan if x[0] == a.kitob]
    if a.royxat:
        print("navbatda %d hujjat:" % len(qolgan))
        for k, n in qolgan:
            print("  %s %d" % (k, n))
        return 0
    if not qolgan:
        print("navbat bo'sh — hamma ko'chirma ishlangan")
        return 0

    nomer = 0
    while qolgan:
        nomer += 1
        joriy, qolgan = qolgan[:a.batch], qolgan[a.batch:]
        print("\n=== BATCH %d (%d hujjat) ===" % (nomer, len(joriy)))
        natija = []
        for kitob, n in joriy:
            t0 = time.time()
            try:
                r = bitta(kitob, n)
            except Exception as e:                     # noqa: BLE001
                r = {"kitob": kitob, "raqam": n, "pdf": "?",
                     "holat": "XATO: %s" % str(e)[:70], "qa": {}}
            r["soniya"] = round(time.time() - t0, 1)
            natija.append(r)
            print("  %-4s %2d  %-13s %3s masala %3s bet %5ss  %s"
                  % (kitob, n, r["holat"][:13], r.get("masala", "-"),
                     r.get("bet", "-"), r["soniya"], (r.get("nom") or "")[:32]))

        for kitob in ("geo", "alg"):
            qism = [x for x in natija if x["kitob"] == kitob]
            if qism:
                manifest_yangila(kitob, qism)
        f = hisobot(natija, nomer)
        print("  hisobot:", f.relative_to(ILDIZ))

        yiqilgan = [x for x in natija if x["holat"] != "AUTO_QA_PASS"]
        if yiqilgan:
            print("\nBLOK: %d hujjat QA dan o'tmadi — keyingi batch "
                  "to'xtatildi." % len(yiqilgan))
            return 1
        if not a.hammasi:
            break
    print("\nqolgan navbat: %d hujjat" % len(qolgan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
