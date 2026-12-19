"""Fizika mock DOCX ajratish — Faza 3.

Mavjud `test_docx_extract.py` mavzulashtirilgan testlar korpusini tekshiradi.
Bu fayl **mock testlar** korpusini oladi: 14 fayl x 45 birlik.

TEST-001 · TEST-002 · TEST-003 · TEST-004 · TEST-005 · TEST-006 · TEST-007
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import docx_extract as D  # noqa: E402

MOCK = (ILDIZ / "mavzularboyicha" / "fizika" /
        "Ruziyev Akram Fizika milliy sertifikat" / "Fizika Mock testlar" /
        "Milliy sertifikat doc")

# Word vaqtinchalik fayllari `~$` bilan boshlanadi — raqamli naqsh ularni chetlab o'tadi
NAQSH = "[0-9]*.docx"

pytestmark = pytest.mark.skipif(not MOCK.exists(), reason="mock DOCX korpusi yo'q")

M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


def _fayllar() -> list[Path]:
    return sorted(MOCK.glob(NAQSH))


def _omml_teglari(yol: Path) -> set[str]:
    xml = zipfile.ZipFile(yol).read("word/document.xml")
    return {el.tag[len(M):] for el in ET.fromstring(xml).iter()
            if el.tag.startswith(M)}


@pytest.fixture(scope="module")
def hammasi() -> dict[Path, list[dict]]:
    return {p: D.savollar(p) for p in _fayllar()}


def _butun_matn(savollar: list[dict]) -> str:
    """Savol matni + variantlar. Formula ko'pincha aynan variantda bo'ladi
    (masalan `A) 0  B) -\\vec{F_2}`), shuning uchun ikkisi birga qaraladi."""
    bolaklar = []
    for q in savollar:
        bolaklar.append(q["matn"])
        bolaklar.extend(q["variantlar"].values())
    return " ".join(bolaklar)


# ─────────────────────────── TEST-007 ───────────────────────────

def test_har_fayl_45_birlik(hammasi):
    """TEST-007: 14 fayl, har birida 45 savol o'rni, bo'sh matn yo'q."""
    assert len(hammasi) == 14, f"{len(hammasi)} fayl topildi"
    xato = []
    for yol, s in hammasi.items():
        if len(s) != 45:
            xato.append(f"{yol.name}: {len(s)} birlik")
        if [q["raqam"] for q in s] != list(range(1, 46)):
            xato.append(f"{yol.name}: raqamlar ketma-ket emas")
        for q in s:
            if not q["matn"].strip():
                xato.append(f"{yol.name} #{q['raqam']}: matn bo'sh")
    assert not xato, xato[:10]


def test_mcq_va_ochiq_nisbati(hammasi):
    """TEST-007: har mock 35 variantli + 10 ochiq savol.

    14 x 35 = 490 MCQ, 14 x 10 = 140 ochiq. Bu sonlar manbaning haqiqiy
    tuzilishidan kelib chiqadi; ular buzilsa ajratishda xato bor degani.
    """
    mcq = ochiq = 0
    for s in hammasi.values():
        for q in s:
            if q["variantlar"]:
                mcq += 1
            else:
                ochiq += 1
    assert (mcq, ochiq) == (490, 140), f"MCQ={mcq}, ochiq={ochiq}"


def test_moslashtirish_savollari(hammasi):
    """TEST-007: 33-35 moslashtirish savollari — umumiy shart va A-F variantlar.

    Manbada uch savol bitta A-F ro'yxatini va bitta umumiy shartni baham
    ko'radi. Tuzatilmasa 33 va 34 variantsiz va shartsiz qolardi.
    """
    mosl = [q for s in hammasi.values() for q in s if q.get("moslashtirish")]
    assert len(mosl) == 42, f"{len(mosl)} moslashtirish savoli (kutilgan 14x3=42)"
    for q in mosl:
        assert len(q["variantlar"]) == 6, \
            f"#{q['raqam']}: {len(q['variantlar'])} variant (A-F kutilgan)"
        assert set(q["variantlar"]) == set("ABCDEF")

    # Guruhdagi uch savol bir xil variantlar to'plamiga ega bo'lishi shart
    for s in hammasi.values():
        guruh = [q for q in s if q.get("moslashtirish")]
        if guruh:
            birinchi = guruh[0]["variantlar"]
            for q in guruh[1:]:
                assert q["variantlar"] == birinchi, \
                    f"#{q['raqam']}: variantlar guruhdagilardan farq qiladi"


def test_birlik_qavsi_variant_deb_olinmaydi(hammasi):
    """Savol matnidagi o'lchov birligi qavsi variant emas.

    «...qancha tok kuchini (A) o'lchash mumkin?» da `(A)` — amper birligi.
    Ilgari u A varianti deb olinardi va savol matni variantga tushib ketardi.
    """
    yomon = []
    for yol, s in hammasi.items():
        for q in s:
            if q["matn"].rstrip().endswith("("):
                yomon.append(f"{yol.name} #{q['raqam']}")
    assert not yomon, f"savol matni '(' bilan tugadi: {yomon[:5]}"


# ─────────────────────────── TEST-001 ───────────────────────────

def test_izotop_yozuvi_buzilmaydi(hammasi):
    """TEST-001: `m:sPre` (oldingi indeks) yassilanmaydi.

    Manbada radiy izotopi ²²⁵₈₈Ra deb yozilgan. `m:sPre` ishlanmasa
    «88225Ra» chiqadi — element belgisidan oldin yalang'och raqamlar
    ketma-ketligi. Fizikada bu savolni buzadi.
    """
    yalangoch = re.compile(r"\d{4,}\s*(Ra|Rn|Th|Pu|Ur|U|Po|Pb|He|Li|Be|Na|Mg|Al)\b")
    topilgan = []
    for yol, s in hammasi.items():
        for q in s:
            m = yalangoch.search(q["matn"] + " " + " ".join(q["variantlar"].values()))
            if m:
                topilgan.append(f"{yol.name} #{q['raqam']}: {m.group(0)!r}")
    assert not topilgan, f"izotop yozuvi yassilangan: {topilgan[:5]}"


def test_spre_ishlangan(hammasi):
    """TEST-001: `m:sPre` bor fayllarda natijada indeks belgilari ko'rinadi."""
    tekshirildi = 0
    for yol, s in hammasi.items():
        if "sPre" not in _omml_teglari(yol):
            continue
        tekshirildi += 1
        matnlar = _butun_matn(s)
        assert "^{" in matnlar and "_{" in matnlar, \
            f"{yol.name}: sPre bor, lekin indeks yozuvi chiqmadi"
    assert tekshirildi, "sPre ishlatilgan fayl topilmadi — fikstura kutilganidek emas"


# ─────────────────────────── TEST-002 ───────────────────────────

def test_urgu_belgisi_saqlanadi(hammasi):
    """TEST-002: `m:acc` — vektor/o'rtacha belgisi asos harfni yo'qotmaydi.

    `m:acc` savol matnida ham, javob kaliti blokida ham uchraydi (12.10.2024
    faylida impuls formulasi aynan kalitda). Ikkalasi ham bir xil `_omml()`
    yo'lidan o'tadi, shuning uchun birga tekshiriladi.
    """
    tekshirildi = 0
    for yol, s in hammasi.items():
        if "acc" not in _omml_teglari(yol):
            continue
        tekshirildi += 1
        matnlar = _butun_matn(s) + " " + (D.kalit_bloki(yol) or "")
        assert re.search(r"\\(vec|bar|hat|dot)\{", matnlar), \
            f"{yol.name}: acc bor, lekin urg'u yozuvi chiqmadi"
    assert tekshirildi, "acc ishlatilgan fayl topilmadi — fikstura kutilganidek emas"


# ─────────────────────────── TEST-003 ───────────────────────────

def test_qavsli_ifoda_buzilmaydi(hammasi):
    """TEST-003: `m:d` — cheklovchi qavslar matnda saqlanadi."""
    tekshirildi = 0
    for yol, s in hammasi.items():
        if "d" not in _omml_teglari(yol):
            continue
        tekshirildi += 1
        matnlar = _butun_matn(s)
        ochiq = sum(matnlar.count(c) for c in "([{")
        yopiq = sum(matnlar.count(c) for c in ")]}")
        assert ochiq and yopiq, f"{yol.name}: m:d bor, lekin qavs chiqmadi"
    assert tekshirildi, "m:d ishlatilgan fayl topilmadi — fikstura kutilganidek emas"


# ─────────────────────────── TEST-004 ───────────────────────────

def test_rasm_oz_savoliga_biriktiriladi(hammasi):
    """TEST-004: har rasmli savol FAQAT o'z rasmlarini oladi.

    Eski xatti-harakat: `rasm_fayllari` ga butun hujjatning media ro'yxati
    qo'yilardi, ya'ni qaysi rasm qaysi savolniki — noma'lum edi.
    """
    for yol, s in hammasi.items():
        media = D.rasmlar(yol)
        if len(media) < 2:
            continue
        rasmli = [q for q in s if q["rasm_bor"]]
        assert rasmli, f"{yol.name}: media bor, lekin rasmli savol yo'q"

        for q in rasmli:
            assert q["rasm_fayllari"], f"{yol.name} #{q['raqam']}: rasm biriktirilmagan"
            assert len(q["rasm_fayllari"]) < len(media), (
                f"{yol.name} #{q['raqam']}: butun media ro'yxati berilgan "
                f"({len(media)} ta) — savolga xoslashtirilmagan")

        # Ikki savol bitta media faylini ulashishi MUMKIN va bu to'g'ri:
        # Word bir xil rasmni bitta `word/media/imageN.png` ga birlashtiradi.
        # Masalan 03.12.2023 faylida 23 va 24-savol ayni chizma haqida.
        # Tekshiriladigan haqiqiy xossa — savol o'ziga tegishli rasmni oladi,
        # butun ro'yxatni emas (yuqorida), va hech kim ortiqcha rasm olmaydi.
        for q in rasmli:
            assert len(q["rasm_fayllari"]) <= 3, (
                f"{yol.name} #{q['raqam']}: {len(q['rasm_fayllari'])} ta rasm — "
                f"paragraf chegarasi noto'g'ri aniqlangan bo'lishi mumkin")


def test_rasmli_savol_soni(hammasi):
    """TEST-004: rasmli savollar soni.

    Dastlab 98 edi. Moslashtirish guruhining (33-35) UMUMIY chizmasi
    ilgari faqat 32-savolga (marker oldidagi savolga) yopishardi;
    `_moslashtirish_tuzat` uni guruhga ko'chirgach uchala savol ham
    rasmli bo'ldi — shuning uchun son 116 ga chiqdi. Bu tuzatishning
    kutilgan natijasi, regressiya emas.
    """
    n = sum(1 for s in hammasi.values() for q in s if q["rasm_bor"])
    assert n == 116, f"{n} ta rasmli savol (kutilgan 116)"


# ─────────────────────────── TEST-005 / TEST-006 ───────────────────────────

def test_kalit_savol_matnidan_ajratiladi(hammasi):
    """TEST-005: hujjat oxiridagi JAVOBLAR bloki oxirgi savolga yopishmaydi."""
    for yol, s in hammasi.items():
        oxirgi = s[-1]
        assert "JAVOBLAR" not in oxirgi["matn"].upper(), \
            f"{yol.name} #{oxirgi['raqam']}: kalit bloki savol matnida qolgan"


def test_kalitlar_inline_mcq(hammasi):
    """TEST-005: MCQ kalitlari 1-35 uchun to'liq chiqadi."""
    for yol in hammasi:
        k = D.kalitlar_inline(yol)
        mcq = {n: v for n, v in k.items() if isinstance(n, int)}
        assert len(mcq) >= 35, f"{yol.name}: {len(mcq)} ta MCQ kaliti"
        # 1-32 oddiy test (A-D). 33-35 moslashtirish savollari — savol matni
        # aytadi: «javob variant (A – F) larini o'zaro to'g'ri moslashtiring».
        for n in range(1, 33):
            assert mcq.get(n) in ("A", "B", "C", "D"), \
                f"{yol.name}: {n}-savol kaliti {mcq.get(n)!r}"
        for n in range(33, 36):
            assert mcq.get(n) in ("A", "B", "C", "D", "E", "F"), \
                f"{yol.name}: {n}-savol kaliti {mcq.get(n)!r}"


def test_kalitlar_inline_ochiq_ab(hammasi):
    """TEST-006: ochiq savol kalitlari a/b bo'yicha ajraladi."""
    jami_ab = 0
    for yol in hammasi:
        k = D.kalitlar_inline(yol)
        ab = {n: v for n, v in k.items() if isinstance(n, str)}
        assert ab, f"{yol.name}: ochiq savol kaliti umuman yo'q"
        for nom in ab:
            assert re.fullmatch(r"\d{2}[ab]", nom), f"{yol.name}: g'alati kalit {nom!r}"
        jami_ab += sum(1 for n in ab if n.endswith("b"))
    assert jami_ab >= 100, f"a/b juftliklari juda kam: {jami_ab}"


def test_maxsus_shrift_glifi_qolmaydi(hammasi):
    """Private Use Area belgisi ajratishdan keyin qolmasligi kerak.

    Word maxsus shriftdagi (Symbol) glifni U+F0xx kodi bilan yozadi. Belgi
    yo'qolmaydi, lekin LaTeX'da renderlanmaydi va ko'p shriftda BO'SH
    ko'rinadi — savol jimgina buziladi. Mock korpusida U+F010 = π,
    9 marta, 3 savolda (22-savol javobi M1/M2 = 4/π bilan tasdiqlandi).
    """
    qolgan = []
    for yol, s in hammasi.items():
        for q in s:
            bolaklar = [q["matn"]] + list((q["variantlar"] or {}).values())
            for b in bolaklar:
                for ch in b:
                    if 0xE000 <= ord(ch) <= 0xF8FF:
                        qolgan.append(f"{yol.name} #{q['raqam']}: U+{ord(ch):04X}")
                        break
    assert not qolgan, f"PUA belgisi qoldi: {qolgan[:5]}"
