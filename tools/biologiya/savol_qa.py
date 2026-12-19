# -*- coding: utf-8 -*-
"""Draft savol banki uchun avtomatik QA.

Bu skript savolni TASDIQLAMAYDI. U faqat mexanik tekshirishlarni
o'tkazadi va natijani `AUTO_QA_PASS` yoki `AUTO_QA_FAIL` deb
yozadi. AUTO_QA_PASS — texnik darvoza, publish emas (§66):
eligibility bayroqlari baribir `false` bo'lib qoladi.

TEKSHIRUVLAR

  MANBA        savol izohidagi «...» ichidagi iqtibos ko'rsatilgan
               darslik betida haqiqatan bormi (eng muhim tekshiruv:
               bet raqamini shunchaki yozib qo'yishni imkonsiz qiladi)
  HISOB        calculation savollarning javobi manbadagi sonlardan
               qayta hisoblab chiqadimi
  NAZARIYA     savol tekshirayotgan bilim shu qismiy mavzu
               nazariyasida yoki manbada bormi
  TAKROR       aynan va yaqin takror, variantlari aralashtirilgan
               takror
  SIZIB_CHIQISH savol matnidagi so'z faqat to'g'ri variantda
               takrorlanib, javobni oshkor qilmayaptimi
  UZUNLIK      to'g'ri variant qolganlaridan sezilarli uzunmi
  BALANS       A—E javob o'rni taqsimoti
  INKOR        «EMAS» tipidagi savollar ulushi
  TARIF        bir xil «X nima?» qolipining takrorlanishi
  TIL          kirill harflar, qo'sh bo'shliq, tinish belgilari
  BLUEPRINT    reja bilan haqiqiy bank farqi

    venv/Scripts/python.exe tools/biologiya/savol_qa.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
PDF_DIR = FAN / "01_pdf"
CHIQISH = FAN / "03_test_baza" / "_qa_natija.json"

KIRILL = re.compile(r"[Ѐ-ӿ]")
IQTIBOS = re.compile(r"«([^»]{12,})»")
INKOR = re.compile(r"\b(EMAS|NOTO'G'RI|KIRMAYDI|BO'LMAYDI|YO'Q)\b")
TARIF_QOLIP = re.compile(r"^(\S+)\s+(nima|nima\?|nimani|ta'rifi)",
                         re.IGNORECASE)

# Bir savolda ham stem, ham variantda uchrashi TABIIY bo'lgan so'zlar:
# ular mavzuning o'zagi, javobni oshkor qilmaydi.
UMUMIY = {"hujayra", "hujayrasi", "hujayralar", "hujayraning",
          "hujayralarning", "qanday", "qaysi", "nima", "uchun",
          "bo'ladi", "bo'lgan", "bilan", "haqida", "asosiy",
          "vazifasi", "tuzilishi", "darslik", "biri", "qismi"}


# PDF dan chiqqan tipografik ligaturalar: «ﬁ logenez» — bu bitta
# belgi (U+FB01), oddiy «fi» emas. Normalizatsiyasiz qidiruv
# bunday so'zni topa olmaydi.
LIGATURA = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl",
            "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st",
            "ﬆ": "st"}


def _tozala(s: str) -> str:
    for a, b in LIGATURA.items():
        s = s.replace(a, b)
    # Tipografik qo'shtirnoq manbada «“”», matnda «"» bo'lishi
    # mumkin — taqqoslashda ikkalasi ham tashlanadi.
    s = re.sub(r'[“”„«»"]', "", s)
    s = s.replace("­", "").replace("’", "'").replace("‘", "'")
    return re.sub(r"[\s\-—–]+", "", s.lower())


def _sozlar(s: str) -> set[str]:
    s = s.replace("’", "'").replace("‘", "'").lower()
    return {w for w in re.findall(r"[a-z'‘’oʻ]{4,}", s)
            if w not in UMUMIY}


def _ozak(s: str) -> str:
    """So'zning qo'shimchasiz qismi — taxminan birinchi 7 harf."""
    t = _tozala(s)
    return t[:7] if len(t) > 8 else t


_BET_KESH: dict[str, dict[int, str]] = {}


def _betlar(darslik: str) -> dict[int, str]:
    if darslik not in _BET_KESH:
        import fitz
        d = fitz.open(PDF_DIR / f"{darslik}.pdf")
        _BET_KESH[darslik] = {i + 1: _tozala(d[i].get_text())
                              for i in range(d.page_count)}
    return _BET_KESH[darslik]


def _hamma_betlar() -> dict[str, dict[int, str]]:
    """Bankda uchraydigan har darslik uchun bet matni."""
    from tools.biologiya import kontent
    return {kontent.nazariya_moduli(k).DARSLIK: None
            for k in kontent.mavzu_kodlari()}


# ----------------------------------------------------------------
def _manba_tekshir(b: list[dict], betlar=None) -> list[str]:
    """Izohdagi iqtibos ko'rsatilgan betda haqiqatan bormi.

    Savol qaysi kitobga tayanganini o'zi aytadi (`source_refs.kitob`),
    shuning uchun bir bankda bir nechta darslik bo'lishi mumkin.
    """
    xato = []
    for q in b:
        ref = q["source_refs"][0]
        iqtiboslar = IQTIBOS.findall(ref["source_fact"])
        if not iqtiboslar:
            continue          # iqtibossiz bayon — bu tekshiruvdan tashqari
        kitob = _betlar(ref["kitob"])
        matn = "".join(kitob.get(x, "") for x in ref["betlar"])
        for iq in iqtiboslar:
            # uzun iqtibos ellipsis bilan bo'linadi, har bo'lak alohida
            for bolak in re.split(r"…|\.\.\.", iq):
                bolak = bolak.strip(" ,;:")
                if len(_tozala(bolak)) < 12:
                    continue
                if _tozala(bolak) not in matn:
                    xato.append(f"{q['question_id']}: iqtibos "
                                f"{ref['betlar']}- betda topilmadi — "
                                f"«{bolak[:60]}…»")
    return xato


def _hisob_tekshir(b: list[dict]) -> list[str]:
    """calculation savollar javobi manbadagi sonlardan chiqadimi."""
    xato = []
    for q in b:
        if q["answer_type"] != "calculation":
            continue
        fakt = q["source_refs"][0]["source_fact"]
        sonlar = [int(x.replace(" ", "")) for x in
                  re.findall(r"\d[\d\s]*", fakt.replace(" ", " "))
                  if x.strip()]
        javob = q["options"][q["correct_answer"]]
        kutilgan = {int(x.replace(" ", "")) for x in
                    re.findall(r"\d[\d\s]*", javob) if x.strip()}
        mumkin = set()
        for i, a in enumerate(sonlar):
            for c in sonlar[i + 1:]:
                mumkin.add(abs(a - c))
                if c and a % c == 0:
                    mumkin.add(a // c)
                if a and c % a == 0:
                    mumkin.add(c // a)
        if not (kutilgan & mumkin):
            xato.append(f"{q['question_id']}: javob {kutilgan} "
                        f"manbadagi sonlardan ({sonlar}) qayta "
                        f"hisoblab chiqmadi")
    return xato


def _nazariya_tekshir(b: list[dict], betlar=None) -> list[str]:
    """§45 — savoldagi bilim nazariyada yoki manbada bormi."""
    naz_dir = FAN / "06_nazariya"
    naz = {}
    for p in naz_dir.rglob("subtopics/*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        matn = " ".join([d["asosiy_goya"]]
                        + [t["termin"] + " " + t["izoh"]
                           for t in d["terminlar"]]
                        + [x["matn"] for x in d["bloklar"]])
        naz[d["subtopic_id"]] = _tozala(matn)
    xato = []
    for q in b:
        if q["answer_type"] == "calculation":
            # Hisob savolining javobi — son. U nazariyada so'z
            # bo'lib turmaydi, to'g'riligini `_hisob_tekshir`
            # manbadagi sonlardan qayta hisoblab isbotlaydi.
            continue
        agar = naz.get(q["subtopic_id"])
        if agar is None:
            xato.append(f"{q['question_id']}: qismiy mavzu nazariyasi "
                        f"yo'q — savol nazariyasiz tekshirmoqda")
            continue
        javob = q["options"][q["correct_answer"]]
        kitob = _betlar(q["source_refs"][0]["kitob"])
        sahifa = "".join(kitob.get(x, "")
                         for x in q["source_refs"][0]["betlar"])
        # To'g'ri javobdagi eng uzun mazmunli so'z nazariyada yoki
        # manba betida bo'lishi kerak
        # O'zak bo'yicha solishtiriladi: o'zbek tilida qo'shimcha
        # so'z shaklini o'zgartiradi (genomlari / genomlarining),
        # lekin bu boshqa tushuncha degani emas.
        soz = sorted(_sozlar(javob), key=len, reverse=True)[:3]
        if soz and not any(_ozak(w) in agar or _ozak(w) in sahifa
                           for w in soz):
            xato.append(f"{q['question_id']}: to'g'ri javobdagi "
                        f"{soz} na nazariyada, na {q['source_refs'][0]['betlar']}- "
                        f"betda uchramadi")
    return xato


def _takror_tekshir(b: list[dict]) -> tuple[list[str], list[str]]:
    aynan, yaqin = [], []
    korilgan = {}
    for q in b:
        kalit = _tozala(q["question_text"])
        if kalit in korilgan:
            aynan.append(f"{q['question_id']} == {korilgan[kalit]}")
        korilgan[kalit] = q["question_id"]
    # variantlari aralashtirilgan takror
    variant = defaultdict(list)
    for q in b:
        variant[frozenset(_tozala(v) for v in q["options"].values())] \
            .append(q["question_id"])
    matn = {q["question_id"]: _sozlar(q["question_text"]) for q in b}
    for k, v in variant.items():
        if len(v) < 2:
            continue
        # Variantlar to'plami bir xil bo'lishi o'z-o'zidan takror
        # EMAS: «Bitta/Ikkita/Uchta…» javoblari har xil savolga mos
        # kelaveradi. Takror deb faqat savol matni ham yaqin bo'lsa
        # hisoblanadi.
        for i, a in enumerate(v):
            for c in v[i + 1:]:
                sa, sc = matn[a], matn[c]
                if sa and sc and len(sa & sc) / len(sa | sc) >= 0.30:
                    aynan.append(f"variantlari va matni yaqin: {a}, {c}")
    # yaqin takror — so'z ustma-ustligi
    ro = list(b)
    for i, a in enumerate(ro):
        sa = _sozlar(a["question_text"])
        for c in ro[i + 1:]:
            sc = _sozlar(c["question_text"])
            if not sa or not sc:
                continue
            j = len(sa & sc) / len(sa | sc)
            if j >= 0.60:
                yaqin.append(f"{a['question_id']} ~ {c['question_id']} "
                             f"({j:.0%})")
    return aynan, yaqin


def _sizib_chiqish(b: list[dict]) -> list[str]:
    """Savol matnidagi so'z javobni oshkor qilyaptimi.

    Har qanday umumiy so'z emas: «hosil», «ko'p», «qiladi» kabi
    so'zlar bank bo'ylab o'nlab savolda uchraydi va hech nimani
    oshkor qilmaydi. Ma'noga ega bo'lgani — KAM uchraydigan,
    ya'ni shu mavzuning o'ziga xos atamasi. Shuning uchun so'z
    bank bo'yicha 3 tadan ko'p savolda uchrasa, e'tiborga
    olinmaydi.
    """
    df = Counter()
    for q in b:
        df.update(_sozlar(q["question_text"])
                  | set().union(*[_sozlar(v)
                                  for v in q["options"].values()]))
    xato = []
    for q in b:
        stem = _sozlar(q["question_text"])
        togri = _sozlar(q["options"][q["correct_answer"]])
        boshqa = set()
        for h, v in q["options"].items():
            if h != q["correct_answer"]:
                boshqa |= _sozlar(v)
        ochiq = {w for w in (stem & togri) - boshqa if df[w] <= 3}
        if ochiq:
            xato.append(f"{q['question_id']}: «{', '.join(sorted(ochiq))}» "
                        f"savolda ham, faqat to'g'ri variantda ham bor")
    return xato


def _uzunlik(b: list[dict]) -> list[str]:
    xato = []
    for q in b:
        u = {h: len(v) for h, v in q["options"].items()}
        t = u[q["correct_answer"]]
        qolgan = [v for h, v in u.items() if h != q["correct_answer"]]
        if t > 2.0 * max(qolgan):
            xato.append(f"{q['question_id']}: to'g'ri variant "
                        f"{t} belgi, eng uzun noto'g'risi "
                        f"{max(qolgan)} — uzunlik javobni bildiradi")
    return xato


def _til(b: list[dict]) -> list[str]:
    xato = []
    for q in b:
        # Manba iqtibosi ham tekshiriladi: darslik PDF'ida ayrim
        # so'zlar kirill «Т» bilan terilgan («Тuban», «Тoza») va u
        # ko'chirib olinganda sezilmay o'tib ketadi.
        matnlar = [q["question_text"], *q["options"].values(),
                   q["explanation"], *q["why_others_wrong"].values(),
                   *(r["source_fact"] for r in q["source_refs"])]
        for m in matnlar:
            if KIRILL.search(m):
                xato.append(f"{q['question_id']}: kirill harf — "
                            f"«{KIRILL.search(m).group(0)}»")
            if "  " in m:
                xato.append(f"{q['question_id']}: qo'sh bo'shliq")
        if not q["question_text"].rstrip().endswith(("?", ":", ".")):
            xato.append(f"{q['question_id']}: savol tinish belgisisiz "
                        f"tugagan")
    return xato


def _terish_xatosi(b: list[dict]) -> list[str]:
    """Darslik terish xatosi o'quvchiga ko'rinmasin.

    Siyosat: `TERMIN_LUGAT` da `maqom = SOURCE_TYPO` deb qayd
    etilgan shakl `source_fact` iqtibosida qolishi mumkin — u
    provenans, o'zgartirilsa manba bilan aloqasi uziladi. Lekin
    savol matni, variantlar va izoh o'quvchiga o'qitadi: u yerda
    tasdiqlanmagan shakl turmasin.

    Kanonik to'g'ri shakl manba bilan isbotlanmagan bo'lsa
    (`qaror = TERMINOLOGY_REVIEW_REQUIRED`), uning o'rniga taxmin
    yozilmaydi — atama o'quvchiga ko'rinadigan matndan butunlay
    chiqariladi va qaror ekspertga qoladi.
    """
    from tools.biologiya import kontent
    shakllar = []
    for kod in kontent.mavzu_kodlari():
        lugat = getattr(kontent.nazariya_moduli(kod),
                        "TERMIN_LUGAT", {})
        for atama, v in lugat.items():
            # `SOURCE_TYPO` variant har qanday holatdagi yozuvda
            # bo'lishi mumkin: atamaning o'zi CONFLICT bo'lib,
            # ayni paytda bir betda xato terilgan bo'lishi ham
            # mumkin.
            for var in v["variantlar"]:
                if var.get("maqom") == "SOURCE_TYPO":
                    shakllar.append((var["shakl"], "darslik terish "
                                                  "xatosi"))
            if v.get("qaror") == "TERMINOLOGY_REVIEW_REQUIRED":
                shakllar.append((atama, "kanonik shakli "
                                        "isbotlanmagan atama"))
    xato = []
    for q in b:
        matn = " ".join([q["question_text"], *q["options"].values(),
                         q["explanation"], q["why_correct"],
                         *q["why_others_wrong"].values()]).lower()
        for shakl, sabab in shakllar:
            if shakl.lower() in matn:
                xato.append(f"{q['question_id']}: o'quvchiga "
                            f"ko'rinadigan matnda «{shakl}» — "
                            f"{sabab}")
    return xato


def _blueprint_farqi(b: list[dict]) -> list[str]:
    from tools.biologiya import kontent
    farq = []
    guruh = defaultdict(list)
    for q in b:
        guruh[q["subtopic_id"]].append(q)
    reja_hammasi = {}
    maqsad_hammasi = {}
    for kod in kontent.mavzu_kodlari():
        bp = kontent.blueprint_moduli(kod)
        for k, v in bp.BLUEPRINT.items():
            reja_hammasi[k] = v
            maqsad_hammasi[k] = bp.MAQSAD
    for qid, reja in reja_hammasi.items():
        MAQSAD = maqsad_hammasi[qid]
        ro = guruh.get(qid, [])
        if len(ro) != MAQSAD["savol"]:
            farq.append(f"{qid}: {len(ro)} savol, reja "
                        f"{MAQSAD['savol']}")
        qiy = Counter(x["difficulty_author_estimate"] for x in ro)
        for d in ("EASY", "MEDIUM", "HARD"):
            if qiy.get(d, 0) != MAQSAD[d]:
                farq.append(f"{qid}: {d} {qiy.get(d, 0)}, reja "
                            f"{MAQSAD[d]}")
        ishlatilgan = {x["skill_id"] for x in ro}
        ortiqcha = ishlatilgan - set(reja["mahoratlar"])
        if ortiqcha:
            farq.append(f"{qid}: rejada yo'q mahorat {sorted(ortiqcha)}")
        turlar = {x["answer_type"] for x in ro}
        if turlar - set(reja["turlar"]):
            farq.append(f"{qid}: rejada yo'q savol turi "
                        f"{sorted(turlar - set(reja['turlar']))}")
        rasm = sum(1 for x in ro if x["image_dependent"])
        if reja["rasm_kerak"] and not rasm:
            farq.append(f"{qid}: rasm savoli rejalashtirilgan, yo'q")
        if not reja["rasm_kerak"] and rasm:
            farq.append(f"{qid}: rejasiz rasm savoli")
    return farq


# ----------------------------------------------------------------
def tekshir() -> dict:
    from tools.biologiya.savol_qur import oqi

    b = oqi()
    aynan, yaqin = _takror_tekshir(b)

    natija = {
        "manba_fidelity": _manba_tekshir(b),
        "hisob": _hisob_tekshir(b),
        "nazariya_alignment": _nazariya_tekshir(b),
        "aynan_takror": aynan,
        "yaqin_takror": yaqin,
        "javob_sizib_chiqishi": _sizib_chiqish(b),
        "uzunlik_sizib_chiqishi": _uzunlik(b),
        "til": _til(b),
        "terish_xatosi": _terish_xatosi(b),
        "blueprint_farqi": _blueprint_farqi(b),
    }

    # Balans va ulushlar — xato emas, ko'rsatkich
    inkor = [q["question_id"] for q in b
             if INKOR.search(q["question_text"])]
    tarif = [q["question_id"] for q in b
             if TARIF_QOLIP.search(q["question_text"].strip())]
    olchov = {
        "javob_orni": dict(sorted(Counter(
            x["correct_answer"] for x in b).items())),
        "qiyinlik": dict(Counter(
            x["difficulty_author_estimate"] for x in b)),
        "mahorat": dict(sorted(Counter(x["skill_id"] for x in b).items())),
        "savol_turi": dict(sorted(Counter(
            x["answer_type"] for x in b).items())),
        "inkor_savollar": len(inkor),
        "tarif_qolipi": len(tarif),
        "rasmga_bogliq": sum(1 for x in b if x["image_dependent"]),
    }
    if olchov["inkor_savollar"] > len(b) * 0.25:
        natija.setdefault("ogohlantirish", []).append(
            f"inkor savollar ulushi yuqori: {len(inkor)}/{len(b)}")
    if olchov["tarif_qolipi"] > len(b) * 0.25:
        natija.setdefault("ogohlantirish", []).append(
            f"«X nima?» qolipi ko'p: {len(tarif)}/{len(b)}")

    qattiq = ["manba_fidelity", "hisob", "nazariya_alignment",
              "aynan_takror", "javob_sizib_chiqishi",
              "uzunlik_sizib_chiqishi", "til", "terish_xatosi"]
    xato_soni = sum(len(natija[k]) for k in qattiq)
    return {
        "savol": len(b),
        "olchov": olchov,
        "tekshiruv": natija,
        "qattiq_xato": xato_soni,
        "auto_qa": "AUTO_QA_PASS" if xato_soni == 0 else "AUTO_QA_FAIL",
        "eslatma": "AUTO_QA_PASS publish emas. Eligibility "
                   "bayroqlari inson ekspert ko'rigigacha false.",
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    r = tekshir()
    CHIQISH.write_text(json.dumps(r, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"Savol: {r['savol']} · {r['auto_qa']} "
          f"(qattiq xato: {r['qattiq_xato']})")
    for k, v in r["tekshiruv"].items():
        if not v:
            continue
        print(f"  [{k}] {len(v)}")
        for x in v[:8]:
            print("     -", x)
        if len(v) > 8:
            print(f"     … yana {len(v) - 8}")
    print("  o'lchov:", json.dumps(r["olchov"], ensure_ascii=False))
    print(f"  yozildi: {CHIQISH.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
