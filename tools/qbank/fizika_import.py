# -*- coding: utf-8 -*-
"""Fizika mock savollarini partiya bo'yicha bazaga kiritadi.

Agent (yoki mutaxassis) har savol uchun FAQAT hal qilinishi kerak bo'lgan
narsani beradi — qolganini bu skript qiladi:

    {"raqam": 1, "usul": 2155, "javob": "A",
     "sabab": "S = v*t bevosita qo'llanadi",
     "yechim": "S = v*t = 6*2 = 12 m",
     "qiyinlik": "oson"}

Skript o'zi bajaradi: matn va variantlarni DOCX dan olish, LaTeX ga
aylantirish, manba kaliti bilan SOLISHTIRISH, render, saqlash.

Javob solishtiruvi — QC ning yuragi. Agent bergan javob manba kaliti bilan
mos kelmasa savol `needs_human` bo'ladi va IKKALA javob `qc_notes` ga
yoziladi. Kitob kalitida ham xato bo'ladi, ajratishdagi buzilish ham aynan
shu yerda ushlanadi.

Usul topilmasa `"usul": null` va `"taklif": {...}` beriladi — savol
karantinga tushadi (`usul_karantin.py` ga qarang).

    python tools/qbank/fizika_import.py partiya.json
    python tools/qbank/fizika_import.py partiya.json --dry-run
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import docx_extract as D  # noqa: E402
import docx_import as DI  # noqa: E402
import fizika_latex as FL  # noqa: E402
import gates as G  # noqa: E402
import store as ST  # noqa: E402

QIYINLIK = {"oson": "oson", "o'rta": "o'rta", "qiyin": "qiyin"}


def _kalit_solishtir(berilgan: str, manba, ochiq: bool) -> tuple[bool, str]:
    """Agent javobi manba kaliti bilan mos keladimi."""
    if manba is None:
        return True, "manba kaliti yo'q"
    if ochiq:
        m = f"a={manba.get('a')!r} b={manba.get('b')!r}"
        return None, f"ochiq savol, manba: {m}"
    mos = str(berilgan).strip().upper() == str(manba).strip().upper()
    return mos, f"agent={berilgan} manba={manba}"


def _sabab(yozuv: dict, mos: bool | None,
           chizma_kutmoqda: bool = False,
           variant_shubhali: bool = False) -> str | None:
    """`needs_human` sababi — aniq va bir-biridan ajratilgan.

    Uch xil muammo bir xil yorliq ostida qolmasligi kerak, chunki har biri
    BOSHQA navbatga boradi:
      * usul topilmadi        -> karantin (`usul_karantin.py`)
      * javob kalitga mos emas -> ekspert ko'rigi
      * chizma yo'q            -> TikZ kutubxonasi ishi
    """
    sabablar = []
    if mos is False:
        sabablar.append(
            f"javob nizosi: mustaqil yechim {yozuv.get('javob')!r}, "
            f"manba kaliti boshqa")
    if chizma_kutmoqda:
        sabablar.append("chizma_kutilmoqda")
    # Variant ichida boshqa variant markeri qolgan — manbada harf takrorlangan
    # yoki tushib qolgan (`A) 13 B) 5 D) 14 D) 10`). Savol yo'qolmaydi, lekin
    # variant matni buzuq bo'ladi va bu ILGARI `qc_passed` bo'lib toza
    # ko'rinardi — javob harfini to'g'ri variantga bog'lab bo'lmaydi.
    if variant_shubhali:
        sabablar.append("variant_buzuq")
    if not yozuv.get("usul"):
        sabablar.append("usul_yoq")
    return "; ".join(sabablar) or None


def _taklif_yoz(conn: sqlite3.Connection, yozuv: dict, subject_id: int = 4) -> int | None:
    """Agent taklif qilgan usulni karantin jadvaliga yozadi.

    Bularsiz `usul: null` bo'lgan savol shunchaki «usul_yoq» bo'lib qolardi
    va agent nima taklif qilgani FAQAT partiya JSON faylida yashab qolardi —
    `usul_karantin.py royxat` bo'sh chiqardi va birlashtirish bosqichi
    umuman ishga tushmasdi.
    """
    taklif = yozuv.get("taklif")
    if not taklif or not yozuv.get("qism"):
        return None
    nom = (taklif.get("nom") or "").strip() if isinstance(taklif, dict) else str(taklif).strip()
    if not nom:
        return None
    shablon = taklif.get("shablon") if isinstance(taklif, dict) else None

    qism = yozuv["qism"]
    mavjud = conn.execute(
        "SELECT id FROM method_type_proposals WHERE subtopic_id=? AND proposed_name=?",
        (qism, nom[:300])).fetchone()
    if mavjud:
        return mavjud[0]
    cur = conn.execute(
        """INSERT INTO method_type_proposals
               (subject_id, topic_id, subtopic_id, proposed_name,
                canonical_template, rationale, proposer)
           VALUES (?,?,?,?,?,?,?)""",
        (subject_id, yozuv.get("mavzu"), qism, nom[:300], shablon,
         yozuv.get("sabab"), yozuv.get("_proposer")))
    return cur.lastrowid


def import_qil(partiya_yoli: Path, yoz: bool) -> dict:
    partiya = json.loads(partiya_yoli.read_text(encoding="utf-8"))

    # Manba ikki xil bo'lishi mumkin: DOCX (`"docx": "..."`) yoki
    # PDF (`"pdf": "..."`). Ajratish moduli boshqa, qolgan yo'l bir xil.
    test_raqami = int(partiya.get("test", 1))
    # Manba turi hisobotlarda ajralib turishi kerak: DOCX korpusi va PDF
    # korpusi sifat jihatidan boshqacha (PDF da kalit ko'pincha yo'q,
    # formula rasm bo'lishi mumkin).
    if partiya.get("pdf"):
        manba_turi = "fizika_mock_pdf"
    else:
        manba_turi = "fizika_mock"      # yo'l aniqlangach quyida qayta baholanadi
    if partiya.get("pdf"):
        import pdf_extract as P  # noqa: E402
        yol = P.topish(partiya["pdf"])
        # Bir PDF da bir necha test bo'lishi mumkin (`1-5 (j.b)` — 5 ta) va
        # har birining raqamlashi 1 dan boshlanadi. Oddiy lug'at qurilsa
        # OXIRGI test g'olib chiqadi va agentning 1-test uchun yechgan
        # javoblari 5-test MATNIGA biriktirilardi — jimgina, sezilmay.
        # `eng_kam_test` — yangi testni tan olish uchun oldingi testda
        # kamida shuncha savol bo'lishi sharti. Sukut 20; Innova
        # fayllarida 15 kerak, aks holda kichik bo'limdan keyingi
        # bo'limning 1..N savollari ajratuvchida UMUMAN paydo bo'lmaydi
        # va ularga mos `test` raqami ham bo'lmaydi (`tg-52`: shu sababli
        # `Innova AzerUz` da 38 savol bloklangan edi). Butun korpus uchun
        # yagona qiymat yo'q — `pdf_extract.savollar` izohiga qara.
        savollar_xom = P.savollar(
            yol, eng_kam_test=int(partiya.get("eng_kam_test", 20)))
        if partiya.get("bolimlar"):
            # KITOB ko'rinishidagi to'plamlar (`Innova AzerUz` — 17 bo'lim,
            # har biri o'z 1..N raqamlashi va oxirida kalit jadvali bilan).
            # `testlarga_ajrat` raqam KAMAYISHIGA tayanadi, shuning uchun
            # kichik bo'limlarni (8-18 savol) oldingisiga yopishtirib
            # yuboradi va savollar yo'qoladi. `bolim_chegaralari` esa
            # hujjat TUZILISHIGA (kalit jadvaliga) tayanadi.
            bloklar = P.bolimlarga_ajrat(yol, savollar_xom)
        else:
            bloklar = P.testlarga_ajrat(savollar_xom)
        # SKANERLANGAN fayl: matn qatlami yo'q, `savollar()` bo'sh qaytaradi
        # va `testlarga_ajrat` ham bo'sh ro'yxat beradi. Bo'sh blok
        # qo'shilmasa import «0 ta test bor» deb to'xtardi va savollarni
        # `"qolgan"` maydoni orqali kiritishning iloji bo'lmasdi — holbuki
        # skanerlangan fayl uchun boshqa yo'l yo'q (`tg-25` topdi).
        if not bloklar:
            # Bir nechta testli skanerlangan fayl: `savollar()` hech narsa
            # bermagani uchun test SONINI ham aniqlab bo'lmaydi. Ilgari
            # bitta bo'sh blok qo'yilardi va `"test": 2` da import
            # «1 ta test bor» deb to'xtardi — ya'ni faylning 1-testidan
            # keyingi hammasi kiritilmasdi (`tg-41`: IMPERATORABRORPHYSICS
            # ning 42 beti shu sababli bloklangan edi). Skanerlangan
            # faylda savollar baribir `"qolgan"` orqali qo'lda kiritiladi,
            # shuning uchun so'ralgan test raqamigacha bo'sh blok ochamiz.
            bloklar = [[] for _ in range(max(1, test_raqami))]
        if test_raqami > len(bloklar):
            raise SystemExit(
                f"{yol.name}: {len(bloklar)} ta test bor, "
                f"{test_raqami}-si so'raldi")
        blok = bloklar[test_raqami - 1]
        # Test ichida ham raqam takrorlanishi mumkin: ajratuvchi savol ichidagi
        # «1. 2. 3.» qism-bandlarini yangi savol deb oladi (18.pdf da shunday).
        # Lug'at qurilsa ular HAQIQIY 1-, 2-, 3-savollarni jimgina bosib
        # yozadi va agent boshqa savol matniga javob bergan bo'lib chiqadi.
        takrorlar = [r for r in {q["raqam"] for q in blok}
                     if sum(1 for q in blok if q["raqam"] == r) > 1]
        # Agent takror raqamli savolni O'ZI to'liq bergan bo'lsa
        # (`matn_almashtirildi` + `qolgan`), ajratuvchining matni umuman
        # ishlatilmaydi va noto'g'ri biriktirish xavfi yo'q. Shunday
        # savollar tekshiruvdan chiqariladi — aks holda ikki bo'lim
        # qo'shilib ketgan blok (kitobda kalit jadvali yo'qligi sababli)
        # BUTUNLAY import qilinmasdi: bir kitobda 47 savol shu holatda.
        oz_bergan = {y["raqam"] for y in partiya["savollar"]
                     if y.get("matn_almashtirildi") and y.get("qolgan")}
        takrorlar = [r for r in takrorlar if r not in oz_bergan]
        if takrorlar:
            raise SystemExit(
                f"{yol.name} (t{test_raqami}): raqam takrorlangan {sorted(takrorlar)}. "
                f"Ajratuvchi savol ichidagi bandlarni savol deb olgan bo'lishi "
                f"mumkin — import to'xtatildi, aks holda noto'g'ri matn saqlanardi.")
        savollar = {q["raqam"]: q for q in blok}
        kalitlar = P.kalitlar(yol)
        kitob = "Mock " + yol.stem.replace("Milliy sertifikat", "").strip()
        if len(bloklar) > 1:
            kitob += f" (t{test_raqami})"
    else:
        yol = DI._topish(partiya["docx"])
        xom_savollar = D.savollar(yol)
        # TAKROR RAQAM — jimgina buzilishning eng xavfli turi: lug'atda
        # oxirgisi g'olib chiqadi va agent BOSHQA savolga bergan javob
        # saqlanadi. PDF yo'lida bu tekshiruv bor edi, DOCX yo'lida yo'q edi
        # (3.docx da ajratuvchi ikkita «7-savol» bergan).
        korilgan: dict[int, str] = {}
        takrorlar = []
        for q in xom_savollar:
            if q["raqam"] in korilgan:
                takrorlar.append(q["raqam"])
            korilgan[q["raqam"]] = q["matn"]
        if takrorlar:
            raise SystemExit(
                f"{yol.name}: takror savol raqami {sorted(set(takrorlar))} — "
                "ajratish buzuq, import to'xtatildi")
        savollar = {q["raqam"]: q for q in xom_savollar}
        kalitlar = D.kalitlar_inline(yol)
        # Kalit bloki ham, alohida fayl ham bo'lmasa: ko'p manbada TO'G'RI
        # VARIANT HARFI QIZIL RANGDA terilgan. Usiz bu korpuslarda hech
        # qanday solishtiruv bo'lmasdi — agent javobi yagona manba bo'lib,
        # xatosi ushlanmasdan bankka kirardi.
        if not kalitlar:
            kalitlar = D.kalitlar_rangdan(yol)
        kitob = DI.kitob_nomi(yol)
    # «Mavzular bo'yicha testlar» da kalit ALOHIDA faylda («… KALITLARI.docx»),
    # shuning uchun `kalitlar_inline` bo'sh qaytadi va solishtiruv umuman
    # ishga tushmasdi — har savol jimgina `qc_answer='pass'` bo'lardi.
    # Partiyada `"kalitlar": {"21": "C", …}` berilsa u ustun turadi.
    if partiya.get("kalitlar"):
        kalitlar = dict(kalitlar)
        for k, v in partiya["kalitlar"].items():
            kalitlar[int(k) if str(k).isdigit() else k] = v
    manba = DI.nisbiy(yol)
    # «Fizika testlar» korpusi mock'dan ajralib tursin: sifat va tuzilishi
    # boshqacha (kalit ko'pincha yo'q, savol soni har xil).
    if "Fizika testlar" in manba:
        manba_turi = "fizika_testlar"

    n = {"jami": 0, "saqlandi": 0, "needs_human": 0, "takror": 0,
         "xato": 0, "xabarlar": []}

    for yozuv in partiya["savollar"]:
        n["jami"] += 1
        raqam = yozuv["raqam"]
        q = savollar.get(raqam)
        # MATNNI ATAYLAB ALMASHTIRISH. Ba'zi manbalarda ajratuvchi savolni
        # BERADI, lekin matni buzuq: daraja/indeks alohida qatorga tushgan
        # (`(m/s²)` -> `2 (m/s )`), kolontitul yopishgan, kasr yo'qolgan.
        # `P.betdan_matn()` uni tiklaydi, ammo `qolgan` faqat savol UMUMAN
        # topilmaganda ishlagani uchun tiklangan matnni kiritib bo'lmasdi —
        # bir kitobda savollarning 40-50% i shu sababdan tashlab ketilardi
        # (`tg-21` ko'rsatdi). Bayroq ATAYLAB alohida: tasodifan haqiqiy
        # savol matnini almashtirib yubormaslik uchun.
        if yozuv.get("matn_almashtirildi") and yozuv.get("qolgan"):
            q = None
        if q is None and yozuv.get("qolgan"):
            # QO'LDA KIRITILGAN SAVOL. Ba'zi fayllarda muallif raqamni
            # buzgan (1.11 da 29 dan keyin «27», 2.5 da 29 o'rniga «19»),
            # shuning uchun ajratuvchi savolni umuman bermaydi — u yerda
            # tiklab bo'ladigan naqsh yo'q, faqat odam o'qib yozadi.
            # Bunday savol MATNI partiyadan olinadi, lekin manba kaliti
            # bilan solishtiruvdan ozod QILINMAYDI va `qc_notes` da
            # qo'lda kiritilgani ochiq yoziladi — keyin ajratib bo'ladi.
            qolgan = yozuv["qolgan"]
            if not qolgan.get("matn"):
                n["xato"] += 1
                n["xabarlar"].append(f"#{raqam}: `qolgan.matn` bo'sh")
                continue
            q = {
                "raqam": raqam,
                "matn": qolgan["matn"],
                "variantlar": qolgan.get("variantlar") or {},
                "moslashtirish": False,
                "rasm_bor": bool(qolgan.get("rasm_fayllari")),
                "rasm_fayllari": list(qolgan.get("rasm_fayllari") or []),
                "manba_javob": qolgan.get("manba_javob"),
                "qolda": True,
            }
        if q is None:
            n["xato"] += 1
            n["xabarlar"].append(f"#{raqam}: DOCX da yo'q")
            continue

        ochiq = not q["variantlar"]
        manba_kalit = ({"a": kalitlar.get(f"{raqam}a"), "b": kalitlar.get(f"{raqam}b")}
                       if ochiq else kalitlar.get(raqam))
        mos, izoh = _kalit_solishtir(yozuv.get("javob"), manba_kalit, ochiq)

        qc_answer = "pass" if mos else "fail"
        qc_notes = f"javob solishtiruvi: {izoh}"
        if q.get("qolda"):
            # Matn ajratuvchidan emas, odamdan kelgan — bu bazada
            # KO'RINIB TURSIN. Manba raqamlashi buzuq bo'lgani ham shu
            # yerda qoladi, keyin qidirib topish oson bo'ladi.
            qc_notes += "; QO'LDA KIRITILGAN (manba raqamlashi buzuq)"
        if mos is None:                       # ochiq savol — qo'lda tasdiqlanadi
            qc_answer = "pass" if yozuv.get("javob_tasdiqlandi") else "fail"

        # Rasmli savol: chizma `materials/tikz/fizika.tex` da hali yo'q bo'lsa
        # savol YO'QOTILMAYDI — javobi va usuli bilan saqlanadi, lekin
        # `needs_human` bo'lib turadi. TikZ kutubxonasi tayyor bo'lgach
        # chizma qo'shilib `qc_passed` ga o'tadi. Agentning yechish ishi
        # behuda ketmaydi.
        tikz = yozuv.get("tikz")
        # PDF manbalarida rasm SAHIFA darajasida turadi, shuning uchun
        # `pdf_extract` `rasm_bor` ni har doim `False` qiladi va bu shart
        # hech qachon ishga tushmasdi: «Rasmda … berilgan» deydigan savol
        # chizmasiz `qc_passed` bo'lib bankka kirardi. Matnning O'ZIDAN
        # ham aniqlaymiz — darvoza (`chizmaga_murojaat`) bilan bir xil
        # qoida, shunda import va darvoza bir-biriga zid bo'lmaydi.
        chizmaga_tayanadi = bool(
            G.CHIZMAGA_MUROJAAT.search(q["matn"] or ""))
        chizma_kutmoqda = (q["rasm_bor"] or chizmaga_tayanadi) and not tikz

        # Usul taklifi karantin jadvaliga SAVOLDAN OLDIN yoziladi — savolga
        # `method_proposal_id` bog'lanishi kerak, aks holda birlashtirish
        # bosqichi qaysi savollarni yangilashni bilmaydi.
        taklif_id = None
        if yoz and not yozuv.get("usul") and yozuv.get("taklif"):
            _conn = sqlite3.connect(ST.DB_PATH, timeout=120)
            try:
                yozuv.setdefault("_proposer", partiya_yoli.stem)
                taklif_id = _taklif_yoz(_conn, yozuv)
                _conn.commit()
            except sqlite3.IntegrityError:
                pass
            finally:
                _conn.close()

        # Ko'p testli PDF da raqam yolg'iz o'zi noyob emas —
        # `UNIQUE (source_pdf, source_page, source_number)` bo'yicha
        # 5 ta test bir-birini o'chirib yuborardi. Test siljishi ledger
        # bilan bir xil: t1 -> 1..45, t2 -> 101..145 va h.k.
        siljish = (test_raqami - 1) * 100
        data = {
            "source_pdf": manba,
            "source_page": raqam + siljish,
            "source_number": (str(raqam) if test_raqami == 1
                              else f"t{test_raqami}-{raqam}"),
            "source_kind": manba_turi,
            # Slot to'qnashuvi qo'riqchisi (`store.save_question`) shu
            # bayroqni ko'radi: agent ataylab mavjud qatorning matnini
            # almashtirayotgan bo'lsa, tekshiruv chetlab o'tiladi.
            # Bayroq uzatilmasa qonuniy TUZATISH ham rad etilardi
            # (`tg-58`: `partiya-tg-58-1b.json` shu sababli yiqilgan).
            "matn_almashtirildi": bool(yozuv.get("matn_almashtirildi")),
            "source_book": kitob,
            "latex_body": FL.savol_latex(q["matn"], q["variantlar"], tikz),
            "stem_text": FL.stem_text(q["matn"]),
            "options": q["variantlar"] or None,
            "answer_key": yozuv["javob"],
            "answer_explanation": yozuv.get("yechim"),
            "answer_kind": "ochiq" if ochiq else "mcq",
            "figure_kind": "tikz" if (tikz or q["rasm_bor"]) else "none",
            "method_type_id": yozuv.get("usul"),
            "method_proposal_id": taklif_id,
            "subtopic_id": yozuv.get("qism"),
            "topic_id": yozuv.get("mavzu"),
            "classify_reason": yozuv.get("sabab"),
            "difficulty_level": QIYINLIK.get(yozuv.get("qiyinlik", "")),
            "qc_visual": "pass",
            "qc_answer": qc_answer,
            "qc_classify": "pass" if yozuv.get("usul") else "fail",
            "qc_notes": qc_notes,
            # Sabab ANIQ bo'lishi shart: karantin `usul_yoq` bo'yicha qidiradi.
            # Javob nizosini «usul_yoq» deb belgilash uni noto'g'ri navbatga
            # yuborardi va usul taklifi kutilib qolardi.
            "needs_human_reason": _sabab(
                yozuv, mos, chizma_kutmoqda,
                D.variant_shubhali(q["variantlar"])),
        }

        if not yoz:
            belgi = ("OK" if mos else
                     "ochiq (qo'lda tasdiq)" if mos is None else "KALIT FARQI")
            n["xabarlar"].append(f"#{raqam}: {belgi} — {izoh}")
            continue

        try:
            natija = ST.save_question(data)
        except Exception as e:                       # noqa: BLE001
            n["xato"] += 1
            n["xabarlar"].append(f"#{raqam}: {type(e).__name__}: {str(e)[:110]}")
            continue

        if natija["status"] == "duplicate":
            n["takror"] += 1
            n["xabarlar"].append(f"#{raqam}: takror — {natija['reason']}")
        elif natija["status"] == "needs_human":
            n["needs_human"] += 1
            n["xabarlar"].append(f"#{raqam}: needs_human — {natija.get('reason')}")
        else:
            n["saqlandi"] += 1

        if yoz:
            _bet_belgila(manba, raqam, natija["status"])
    return n


def _bet_belgila(manba: str, raqam: int, holat: str) -> None:
    conn = sqlite3.connect(ST.DB_PATH, timeout=120)
    try:
        conn.execute(
            """UPDATE qbank_pages SET status=?, questions_found=1,
                      questions_saved=?, updated_at=datetime('now')
                WHERE source_pdf=? AND page_no=?""",
            ("done", 1 if holat != "duplicate" else 0, manba, raqam))
        conn.commit()
    finally:
        conn.close()


def main() -> int:
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    p = argparse.ArgumentParser(description="Fizika mock partiyasini kiritish")
    p.add_argument("partiya", type=Path)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    n = import_qil(a.partiya, yoz=not a.dry_run)
    print("Rejim:", "QURUQ YURISH" if a.dry_run else "BAJARILDI")
    print(f"  jami        : {n['jami']}")
    print(f"  saqlandi    : {n['saqlandi']}")
    print(f"  needs_human : {n['needs_human']}")
    print(f"  takror      : {n['takror']}")
    print(f"  xato        : {n['xato']}")
    for x in n["xabarlar"]:
        print(f"    {x}")
    return 1 if n["xato"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
