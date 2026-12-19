"""Fizika qism mavzu misollari — har qism uchun bir xil tekshiruvlar.

Yangi qism mavzu qo'shilganda `QISMLAR` ga bitta qator qo'shiladi —
barcha tekshiruvlar avtomatik unga ham qo'llanadi.
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import pytest

from yordam import ulan

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
sys.path.insert(0, str(ILDIZ / "tools" / "materials" / "andoza"))

from migrations import seed_physics_full, seed_physics_method_types  # noqa: E402

# subtopic source_id -> (modul nomi, usullar soni, eng kam misol)
QISMLAR = {
    10001: "fizika_qism1_bazaga_qosh",
    10002: "fizika_qism2_bazaga_qosh",
    10003: "fizika_qism3_bazaga_qosh",
    10004: "fizika_qism4_bazaga_qosh",
    10005: "fizika_qism5_bazaga_qosh",
    10006: "fizika_qism6_bazaga_qosh",
}

KAMIDA = 2        # har usulga kamida shuncha misol

# Loyiha bazasidagi to'liq qoplangan qism mavzular. Taksonomiya tashqaridan
# kengaytirilgach (usullar 14 -> 19..62) 1-5 qismlar ortda qolgan; ular
# to'ldirilgunicha shu ro'yxatga kirmaydi.
TOLIQ = {10006}


@pytest.fixture(params=sorted(QISMLAR), ids=lambda s: f"qism{s - 10000}")
def qism(request, baza, tmp_path):
    """(source_id, modul, baza, yechim yo'li) — har qism uchun alohida."""
    src = request.param
    modul = importlib.import_module(QISMLAR[src])
    seed_physics_full.seed(baza)
    seed_physics_method_types.seed(baza)
    yechim = tmp_path / "topic-267.json"
    modul.yoz(baza, yechim_yoli=yechim)
    return src, modul, baza, yechim


def _misollar(db, src: int):
    return db.execute(
        "SELECT q.* FROM question_bank_v2 q JOIN method_types m ON m.id=q.method_type_id "
        "JOIN subtopics s ON s.id=m.subtopic_id WHERE s.source_id=?", (src,)).fetchall()


# ─────────────────── metama'lumot ───────────────────

def test_metamalumot_toliq(qism):
    src, _modul, baza, _ = qism
    db = ulan(baza)
    qatorlar = _misollar(db, src)
    db.close()

    assert qatorlar, "birorta misol yozilmadi"
    kerakli = ("topic_id", "subtopic_id", "method_type_id", "section_no",
               "source_pdf", "source_kind", "source_book", "source_page_book",
               "difficulty_ball", "difficulty_level", "dedup_key",
               "answer_key", "options_json", "latex_body", "stem_text")
    for r in qatorlar:
        for maydon in kerakli:
            assert r[maydon] not in (None, ""), \
                f"misol {r['id']}: `{maydon}` to'ldirilmagan"
        assert r["status"] == "qc_passed", f"misol {r['id']}: status {r['status']}"
        for gate in ("qc_visual", "qc_answer", "qc_classify"):
            assert r[gate] == "pass", f"misol {r['id']}: {gate} = {r[gate]}"
        assert r["answer_key"] in ("A", "B", "C", "D")
        assert sorted(json.loads(r["options_json"])) == ["A", "B", "C", "D"]


def test_har_usulga_kamida_ikkita(qism):
    src, _modul, baza, _ = qism
    db = ulan(baza)
    qatorlar = db.execute(
        'SELECT m.id, m."order", m.name, '
        "(SELECT COUNT(*) FROM question_bank_v2 q WHERE q.method_type_id=m.id "
        "AND q.status='qc_passed') n "
        "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
        'WHERE s.source_id=? ORDER BY m."order"', (src,)).fetchall()
    db.close()

    # Skript o'zi tegmagan usullar bu yerda tekshirilmaydi: ularni ommaviy
    # import to'ldiradi, bu fikstura esa toza bazada faqat skriptni chopadi.
    tegilgan = [r for r in qatorlar if r["n"]]
    assert tegilgan, "skript birorta usulga misol yozmadi"
    kam = [(r["order"], r["name"], r["n"]) for r in tegilgan if r["n"] < KAMIDA]
    assert not kam, f"kam misolli usullar: {kam}"


def test_qiyinlik_diapazoni(qism):
    src, _modul, baza, _ = qism
    db = ulan(baza)
    ballar = sorted({int(r["difficulty_ball"]) for r in _misollar(db, src)})
    db.close()
    assert 1 in ballar, f"1/5 daraja yo'q: {ballar}"
    assert 5 in ballar, f"5/5 daraja yo'q: {ballar}"


def test_qayta_yozish_takror_yaratmaydi(qism):
    src, modul, baza, yechim = qism
    db = ulan(baza)
    oldin = len(_misollar(db, src))
    db.close()

    modul.yoz(baza, yechim_yoli=yechim)

    db = ulan(baza)
    keyin = _misollar(db, src)
    db.close()
    assert len(keyin) == oldin, "qayta ishga tushirish takror qator yaratdi"
    kalitlar = [r["dedup_key"] for r in keyin]
    assert len(set(kalitlar)) == len(kalitlar), "dedup_key takrorlanmoqda"


def test_har_misolning_yechimi_bor(qism):
    src, _modul, baza, yechim = qism
    db = ulan(baza)
    qatorlar = _misollar(db, src)
    db.close()

    yech = json.loads(yechim.read_text(encoding="utf-8"))["yechimlar"]
    yoq = [r["id"] for r in qatorlar if not yech.get(str(r["id"]))]
    assert not yoq, f"yechimi yo'q misollar: {yoq}"
    qisqa = [r["id"] for r in qatorlar if len(yech[str(r["id"])]) < 3]
    assert not qisqa, f"yechimi 3 qadamdan kam: {qisqa}"


# ─────────────────── javob to'g'riligi ───────────────────

def test_javoblar_mustaqil_hisoblab_tekshirilgan(qism):
    """Kutilgan qiymat misol matnidan emas, formuladan qayta hisoblanadi.

    Shu sababli noto'g'ri harf biriktirilgan yoki arifmetikasi xato misol
    aynan shu yerda tutiladi.
    """
    src, modul, baza, _ = qism
    db = ulan(baza)
    qatorlar = {r["dedup_key"]: r for r in _misollar(db, src)}
    db.close()

    # Har misol tekshirilgan bo'lishi kerak (ildizli/algebraiklardan tashqari)
    assert len(modul.TEKSHIRUV) >= len(modul.M) - 3, \
        (f"tekshiruvsiz qolgan misollar ko'p: "
         f"{len(modul.TEKSHIRUV)}/{len(modul.M)}")
    for kalit, kutilgan in modul.TEKSHIRUV.items():
        r = qatorlar.get(kalit)
        assert r is not None, f"tekshiruv ro'yxatidagi misol bazada yo'q: {kalit}"
        javob = json.loads(r["options_json"])[r["answer_key"]]
        # LaTeX bezaklari: `\,` — raqam ajratkichi, `{,}` — o'nlik vergul
        sof = (javob.replace("\\,", "").replace("{,}", ",")
               .translate(str.maketrans("", "", "${}\\ ")))
        for bolak in kutilgan:
            assert bolak in sof, \
                f"{kalit}: javobda `{bolak}` yo'q (javob: {javob!r} -> {sof!r})"


def test_algebraik_javoblar_togri(qism):
    """Sonli bo'lmagan javoblar (ildiz, nisbat, uchrashmaslik) — tenglik bilan."""
    _src, modul, _baza, _ = qism
    modul._algebraik_tekshiruv()


# ─────────────────── chiqarilgan savollar ───────────────────

def test_yaroqsiz_savollar_kiritilmagan(qism):
    """`CHIQARILGAN` ro'yxatidagi savollar bazaga tushmagan."""
    src, modul, baza, _ = qism
    db = ulan(baza)
    matnlar = " ".join(r["stem_text"] for r in _misollar(db, src))
    db.close()

    taqiq = {
        10001: ["rasmda ko'rsatilganidek", "Mototsiklchi sharqqa",
                "qiyalik bo'ylab", "deb ataladi"],
        #  "tezlanish" ibora sifatida juda keng edi -- u oddiy
        #  fizika so'zi va yangi qonuniy misollarga ham tushardi.
        10002: ["Quyida keltirilgan grafikning tenglamasini",
                "qadamlab"],
        10003: ["burchak ostida kesishuvchi", "aravacha",
                "Ikkita bir xil uzunlikdagi avtomobil"],
        10004: ["Quyidagi fikrlarning qaysi biri", "urinma o'tkazildi"],
        10005: ["harakat tipini tavsiflang", "bo'lgan harakat?"],
        10006: ["Ushbu tezlik grafigidan", "Rasmda bir yo'nalishda"],
    }[src]
    for ibora in taqiq:
        assert ibora not in matnlar, f"chiqarilishi kerak bo'lgan savol bor: {ibora}"


def test_grafikli_misollar_belgilangan(qism):
    """Grafik chizmasi bor misol `figure_kind='tikz'` bilan belgilanadi."""
    src, _modul, baza, _ = qism
    db = ulan(baza)
    notogri = [r["id"] for r in _misollar(db, src)
               if ("\\shakl" in r["stem_text"]) != (r["figure_kind"] == "tikz")]
    db.close()
    assert not notogri, f"figure_kind mos emas: {notogri}"


# ── Tozalash bosqichi begona savollarga tegmasligi ───────────────
#  Skriptning tozalash bosqichi bir marta qism mavzu bo'yicha KENG
#  qidirib, ommaviy import qilingan 97 ta savolni o'chirib yuborgan.
#  Endi u faqat o'z `dedup_key` prefiksi bo'yicha ishlaydi.

def test_tozalash_import_savollarini_ochirmaydi(qism):
    src, modul, baza, yechim = qism
    db = ulan(baza)
    usul = db.execute(
        "SELECT m.id FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
        "WHERE s.source_id=?", (src,)).fetchone()["id"]

    # Sxema o'zgarib turadi -- majburiy ustunlar ish paytida aniqlanadi.
    qiymat = {"method_type_id": usul, "dedup_key": "import-begona-1",
              "stem_text": "Import qilingan savol",
              "latex_body": "Import qilingan savol",
              "source_pdf": "import.pdf", "source_page": 1,
              "source_kind": "import", "answer_kind": "mcq",
              "status": "qc_passed", "qc_visual": "pass", "qc_answer": "pass"}
    ustunlar = {r["name"]: r for r in db.execute(
        "PRAGMA table_info(question_bank_v2)")}
    kerak = {u: v for u, v in qiymat.items() if u in ustunlar}
    for nom, r in ustunlar.items():
        if r["notnull"] and r["dflt_value"] is None and nom not in kerak                 and nom != "id":
            kerak[nom] = 0
    db.execute("INSERT INTO question_bank_v2 (%s) VALUES (%s)"
               % (",".join(kerak), ",".join("?" * len(kerak))),
               list(kerak.values()))
    db.commit()
    db.close()

    modul.yoz(baza, yechim_yoli=yechim)      # ikkinchi marta -- tozalash ishlaydi

    db = ulan(baza)
    qoldi = db.execute(
        "SELECT COUNT(*) c FROM question_bank_v2 WHERE dedup_key='import-begona-1'"
    ).fetchone()["c"]
    db.close()
    assert qoldi == 1, "tozalash begona savolni o'chirib yubordi"


def test_javob_harfi_bir_joyda_qotmagan(qism):
    """To'g'ri javob doim A) bo'lib qolmasin.

    Misol yozilganda to'g'ri variant birinchi bo'lib yoziladi, shuning
    uchun aralashtirishsiz butun hujjatda javob A) bo'lib qoladi va
    o'quvchi mazmunni bilmasdan, taxmin bilan yechib ketadi.
    """
    src, _modul, baza, _yechim = qism
    db = ulan(baza)
    olingan = [r["answer_key"] for r in db.execute(
        "SELECT answer_key FROM question_bank_v2 WHERE dedup_key LIKE ?",
        ("fz267-q%d-%%" % (src - 10000),))]
    db.close()
    assert olingan, "misollar bazaga yozilmagan"
    ulush = max(olingan.count(h) for h in "ABCD") / len(olingan)
    assert ulush <= 0.6, (
        "javoblarning %.0f%% i bitta harfda (%d misol)"
        % (ulush * 100, len(olingan)))
