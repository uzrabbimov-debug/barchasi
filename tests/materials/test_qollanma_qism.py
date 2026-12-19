"""Generator — ko'p fanlilik va qism mavzu darajasi. TEST-007..010."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from yordam import ulan

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))

import qollanma  # noqa: E402


@pytest.fixture()
def fizika(baza, monkeypatch):
    """Ikki qism mavzuli fizika mavzusi + matematika (etalon) bir bazada."""
    db = ulan(baza)
    db.execute("INSERT INTO subjects (id, code, name_uz_lat, name_uz_cyr, icon, "
               '"order", is_active) VALUES (4, ?, ?, ?, ?, 4, 0)',
               ("physics", "Fizika", "Физика", "⚛️"))
    db.execute('INSERT INTO topics (id, code, name_uz_lat, name_uz_cyr, subject_id, '
               'section_no, section, "order") VALUES (900, ?, ?, ?, 4, 1, ?, 1)',
               ("fz01_001", "1. Kinematika", "1. Kinematika", "I. Mexanika"))
    for sid, tartib, nom in ((900, 1, "Mexanik harakat va ko'chish"),
                             (901, 2, "To'g'ri chiziqli tekis harakat")):
        db.execute('INSERT INTO subtopics (id, topic_id, name, "order", source_id) '
                   "VALUES (?, 900, ?, ?, ?)", (sid, nom, tartib, 10000 + tartib))
    db.execute("INSERT INTO method_types (id, subtopic_id, topic_id, section_no, name, "
               '"order", source_id, difficulty) VALUES (900, 900, 900, 1, ?, 1, 10001, ?)',
               ("Yo'l va ko'chish tengligi", "Oson (1/5)"))
    db.execute("INSERT INTO method_types (id, subtopic_id, topic_id, section_no, name, "
               '"order", source_id, difficulty) VALUES (901, 901, 900, 1, ?, 1, 10002, ?)',
               ("Tezlikni topish", "O'rta (3/5)"))
    db.commit()
    db.close()
    monkeypatch.setattr(qollanma, "BAZA", baza)
    return baza


# ─────────────────── TEST-008 · VC-017, VC-018 ───────────────────

def test_fan_papkasi_ajraladi(fizika):
    db = qollanma.ulan()
    assert qollanma.fan_papkasi(db, 900) == "fizika"
    assert qollanma.fan_papkasi(db, 173) == "matematika"
    db.close()


def test_papka_tuzilmasi(fizika):
    """Qism berilganda `<NN>-mavzu_<slug>/<NN>-qism_<slug>/`."""
    db = qollanma.ulan()
    qism = db.execute("SELECT * FROM subtopics WHERE id=900").fetchone()
    papka, asos = qollanma.chiqish_papkasi(db, 900, qism)
    db.close()

    nisbiy = papka.relative_to(qollanma.ILDIZ / "oquv_materiallari").as_posix()
    assert nisbiy == "fizika/01-mavzu_1-kinematika/01-qism_mexanik-harakat-va-kochish"
    assert asos.startswith("01-qism|")


def test_qismsiz_papka_avvalgidek(fizika):
    """VC-016: `--qism` berilmasa mavzu darajasidagi eski tuzilma saqlanadi."""
    db = qollanma.ulan()
    papka, asos = qollanma.chiqish_papkasi(db, 173, None)
    db.close()
    nisbiy = papka.relative_to(qollanma.ILDIZ / "oquv_materiallari").as_posix()
    assert nisbiy.startswith("matematika/")
    assert "-qism_" not in nisbiy
    assert asos.startswith("01-mavzu|")


# ─────────────────── TEST-009 · VC-019 ───────────────────

def test_tartib_fan_ichida(fizika):
    """Fizika 1-mavzusi `01` prefiksini oladi — matematika sanoqqa qo'shilmaydi."""
    db = qollanma.ulan()
    assert qollanma.tartib_raqami(db, 900) == 1
    db.close()


# ─────────────────── TEST-010 · VC-020, VC-021 ───────────────────

def test_qism_qoidalar_fayli_topiladi(fizika, tmp_path, monkeypatch):
    monkeypatch.setattr(qollanma, "QOIDALAR", tmp_path)
    (tmp_path / "topic-900-qism-1.tex").write_text("% qism", encoding="utf-8")
    (tmp_path / "topic-900.tex").write_text("% butun mavzu", encoding="utf-8")

    assert qollanma.qoidalar_manbai(900, 1).name == "topic-900-qism-1.tex"
    # qism fayli yo'q bo'lsa — mavzu darajasidagi eski yo'lga tushadi
    assert qollanma.qoidalar_manbai(900, 2).name == "topic-900.tex"


def test_qoidalar_yoq_bolsa_andoza(fizika, tmp_path, monkeypatch):
    """VC-021: fayl yo'q bo'lsa faqat o'sha qism sarlavhali andoza."""
    monkeypatch.setattr(qollanma, "QOIDALAR", tmp_path)
    assert qollanma.qoidalar_manbai(900, 1) is None

    db = qollanma.ulan()
    andoza = qollanma.bosh_qoidalar(db, 900, qism_order=1)
    db.close()
    assert "Mexanik harakat va ko'chish" in andoza
    assert "To'g'ri chiziqli tekis harakat" not in andoza, \
        "andozaga boshqa qism mavzu ham tushib qolgan"


# ─────────────────── TEST-007 · VC-015 ───────────────────

def test_katak_nazariya_hamma_betida(fizika, tmp_path):
    """Nazariya bir necha betga cho'zilsa ham katak hammasida bo'ladi.

    Avvalgi kod `\\AddToShipoutPictureBG*` (bitta bet) ishlatardi — nazariya
    uch betga cho'zilganda 2- va 3-betlar katak olmay qolgan edi.
    """
    tex, _ = qollanma.qur(900, 2, False, tmp_path, "01-qism|test", qism_id=900)
    matn = tex.read_text(encoding="utf-8")

    assert "@@KATAKORALIQ@@" not in matn, "preambula o'rni to'ldirilmagan"
    assert "\\katakOraliq{qoidaBosh1}{qoidaOxir1}" in matn, \
        "katak bet oralig'i preambulaga qo'yilmagan"
    assert "\\katakOng{1}" in matn and "\\katakOngTugat{1}" in matn, \
        "nazariya boshi/oxiri belgilanmagan"
    assert "\\AddToShipoutPictureBG*" not in matn, \
        "bitta betga qo'yiladigan (yulduzchali) variant qaytib kelgan"


def test_katak_oraligi_har_qismga_alohida(fizika, tmp_path):
    """Ko'p qism mavzuli mavzuda har qism o'z bet oralig'ini oladi."""
    tex, _ = qollanma.qur(900, 2, False, tmp_path, "01-mavzu|test")
    matn = tex.read_text(encoding="utf-8")
    for order in (1, 2):
        assert "\\katakOraliq{qoidaBosh%d}{qoidaOxir%d}" % (order, order) in matn
        assert "\\katakOng{%d}" % order in matn


def test_qism_filtri(fizika, tmp_path):
    """Faqat berilgan qism mavzu usullari chiqadi."""
    tex, hisobot = qollanma.qur(900, 2, False, tmp_path, "01-qism|test", qism_id=900)
    matn = tex.read_text(encoding="utf-8")

    usullar = [h["usul"] for h in hisobot]
    assert usullar == ["Yo'l va ko'chish tengligi"]
    assert "Tezlikni topish" not in matn, "boshqa qism mavzu usuli chiqishga tushdi"


# ── Chizma bloklari matn tozalashdan himoyalanadi ────────────────
#  TikZ da `--` yo'l sintaksisi; `tire()` uni `-` ga aylantirsa chizma
#  buziladi va butun hujjat kompilyatsiyasi to'xtaydi (6-qism mavzuda
#  shu sabab 72 misoldan atigi 6 beti chiqqan edi).

def test_tana_tozala_tikz_yolini_saqlaydi():
    ich = r"\begin{tikzpicture}\draw (0,10) -- (6,20);\end{tikzpicture}"
    chiqdi = qollanma.tana_tozala("Rasmga qarang. " + ich)
    assert "(0,10) -- (6,20)" in chiqdi


def test_tana_tozala_chizmadan_tashqarida_tireni_qisqartiradi():
    chiqdi = qollanma.tana_tozala(
        r"Bir--ikki \begin{tikzpicture}\draw (0,0) -- (1,1);\end{tikzpicture}")
    assert "Bir-ikki" in chiqdi
    assert "(0,0) -- (1,1)" in chiqdi


def test_tana_tozala_chizma_ichiga_bogin_belgisi_qoymaydi():
    ich = r"\begin{tikzpicture}\node {tezlanish};\end{tikzpicture}"
    assert ich in qollanma.tana_tozala(ich)


# ── Chizmaga ishora qilib, chizmasi yo'q savol chiqmaydi ─────────
#  Bunday savol LaTeX da xatosiz teriladi, lekin yechib bo'lmaydi --
#  kompilyator tutmaydigan nuqson, shuning uchun alohida darvoza kerak.

def test_chizmasi_joyida_ishorasiz_savolni_otkazadi():
    assert qollanma.chizmasi_joyida("Tezlik 5 m/s. Yo'lni toping.")


def test_chizmasi_joyida_chizmasiz_ishorani_toxtatadi():
    assert not qollanma.chizmasi_joyida(
        "Rasmda jismning grafigi berilgan. Tezlikni toping.")
    assert not qollanma.chizmasi_joyida(
        "Ushbu tezlik grafigidan foydalanib tenglamani tuzing.")


def test_chizmasi_joyida_chizma_borini_otkazadi():
    for chizma in (r"\begin{tikzpicture}\end{tikzpicture}",
                   r"\shakl{\grafikXT{6}{6}{(0,0)}{s}{m}}",
                   r"\includegraphics{a.png}"):
        assert qollanma.chizmasi_joyida("Rasmda grafik berilgan. " + chizma)


# ── Usul sarlavhasidagi formula qoldig'i ─────────────────────────

def test_formulasiz_tenglikli_qoldiqni_kesadi():
    assert qollanma.formulasiz(
        "Tinch holatdan tezlikni topish, v = a*t") == "Tinch holatdan tezlikni topish"


def test_formulasiz_tengliksiz_formulani_ham_kesadi():
    assert qollanma.formulasiz(
        "Yo'l bilan ko'chish AYIRMASINI topish, S - |delta_x|") \
        == "Yo'l bilan ko'chish AYIRMASINI topish"


def test_formulasiz_haqiqiy_nomni_kesmaydi():
    #  Ikkinchi bo'lak formulaga o'xshaydi, lekin `topish` -- oddiy so'z:
    #  usulning mohiyati shu yerda, kesilsa nom ma'nosini yo'qotadi.
    nom = "a+1/a berilgan, a^2+1/a^2 ni topish"
    assert qollanma.formulasiz(nom) == nom


def test_formulasiz_qavsni_ochiq_qoldirmaydi():
    nom = "Maxsus hollar (|f|>0, |f|<=0)"
    assert qollanma.formulasiz(nom) == nom


def test_formulasiz_ketma_ket_formulalarni_kesadi():
    assert qollanma.formulasiz(
        "Oniy tezlikni topish, a = 2x/t^2, v = a*t") == "Oniy tezlikni topish"


# ── Matn rejimidagi matematik yozuv ──────────────────────────────
#  `_` va `^` matn rejimida LaTeX xatosi beradi va butun hujjat
#  kompilyatsiyasini to'xtatadi. Import qilingan yechimlarning yarmiga
#  yaqinida formulalar `$...$` siz keladi.

def test_math_himoya_pastki_indeksni_oraydi():
    assert qollanma.math_himoya("S = r - r_{0}.") == "S = r - $r_{0}$."


def test_math_himoya_darajani_oraydi():
    assert qollanma.math_himoya("v^2 = 2as") == "$v^{2}$ = 2as"


def test_math_himoya_mavjud_formulaga_tegmaydi():
    matn = r"Bu $v^{2}$ allaqachon math rejimida"
    assert qollanma.math_himoya(matn) == matn


def test_math_himoya_oddiy_matnni_ozgartirmaydi():
    matn = "Jism to'g'ri chiziq bo'ylab harakatlanmoqda."
    assert qollanma.math_himoya(matn) == matn


def test_tana_tozala_math_himoyani_qollaydi():
    assert "$r_{0}$" in qollanma.tana_tozala("Ko'chish S = r - r_{0} ga teng.")


def test_math_himoya_raqamli_darajani_ham_oraydi():
    #  `600^2` — harf emas, raqamdan keyin daraja. Bu ham LaTeX ni to'xtatadi.
    assert qollanma.math_himoya("sqrt(600^2)") == "sqrt($600^{2}$)"


# ── LaTeX maxsus belgilari ───────────────────────────────────────
#  `%` izoh belgisi: undan keyingi hamma narsa, yopuvchi qavslar ham,
#  yo'qoladi. Bazadagi ikkita savolda shunday `%` bor edi va ular butun
#  yechim hujjatini 33 betdan 8 betga kesib qo'ygan.

def test_belgi_himoya_foizni_ekranlaydi():
    assert qollanma.belgi_himoya("50/600 % teng") == r"50/600 \% teng"


def test_belgi_himoya_ekranlanganni_takrorlamaydi():
    assert qollanma.belgi_himoya(r"Allaqachon \% bor") == r"Allaqachon \% bor"


def test_belgi_himoya_panjarani_ekranlaydi():
    assert qollanma.belgi_himoya("N#3") == r"N\#3"


def test_qadamlarga_foizli_izohni_buzmaydi():
    chiqdi = qollanma.qadamlarga("Nisbiy xatolik 1/12 % ga teng.")
    assert chiqdi.count("{") == chiqdi.count("}"), "qavslar balansi buzildi"
    assert r"\%" in chiqdi


def test_math_himoya_asossiz_darajani_ham_oraydi():
    #  `(g*t)^{2}` — daraja qavsdan keyin keladi, asos harf emas.
    assert qollanma.math_himoya("(g*t)^{2} ni") == "(g*t)$^{2}$ ni"


# ── Sifat darvozalari ────────────────────────────────────────────
#  Ommaviy importda uchraydigan, LaTeX xatosi bermaydigan, lekin
#  savolni yechib bo'lmaydigan qiladigan nuqsonlar.

def test_variantlari_toliq_ochiq_javobni_rad_etadi():
    assert not qollanma.variantlari_toliq(None)
    assert not qollanma.variantlari_toliq("{}")


def test_variantlari_toliq_ad_ni_otkazadi():
    assert qollanma.variantlari_toliq('{"A":"1","B":"2","C":"3","D":"4"}')


def test_variantlari_toliq_kam_variantni_rad_etadi():
    assert not qollanma.variantlari_toliq('{"A":"1","B":"2"}')


def test_chizmasi_shart_emas_foydalanib_ni_tutadi():
    #  "grafikdan foydalanib" -- kerakli sonlar matnda yo'q, chizmasiz
    #  savolni yechib bo'lmaydi.
    assert not qollanma.chizmasi_shart_emas(
        "Jism tezligining grafigidan foydalanib tezlanishni toping.")
    assert not qollanma.chizmasi_shart_emas(
        "Qaysi grafik unga mos tezlik grafigi bo'ladi?")


def test_chizmasi_shart_emas_tavsiflangan_grafikni_otkazadi():
    #  Grafigi so'z bilan tavsiflangan savol chizmasiz ham yechiladi.
    assert qollanma.chizmasi_shart_emas(
        "Jism grafigi trapetsiya shaklida: 0 dan 4 s gacha tezlik ortadi.")


def test_daraja_tikla_koeffitsiyentli_darajani_tiklaydi():
    assert qollanma.daraja_tikla("x = 4t2 + 3t") == "x = 4t^{2} + 3t"


def test_daraja_tikla_indeksni_tiklaydi():
    assert qollanma.daraja_tikla("x0 = 3") == "x_{0} = 3"


def test_daraja_tikla_ketma_ket_indekslarni_daraja_qilmaydi():
    #  `a1 > a2 > a3` -- nuqtalar raqami, daraja EMAS. Avvalgi qoida
    #  ularni `a^2`, `a^3` qilib savol ma'nosini buzardi.
    assert qollanma.daraja_tikla("a1 > a2 > a3") == "a_{1} > a_{2} > a_{3}"


def test_daraja_tikla_birlik_darajasini_saqlaydi():
    assert qollanma.daraja_tikla("m/s2") == "m/s^{2}"


def test_daraja_tikla_oddiy_matnga_tegmaydi():
    for matn in ("Jism 5 s da 20 m", "1-jism va 2-jism"):
        assert qollanma.daraja_tikla(matn) == matn


def test_izoh_tozala_ascii_matematikani_almashtiradi():
    chiqdi = qollanma.izoh_tozala("v = 2 => dv = 20*8")
    assert "=>" not in chiqdi
    assert r"\Delta v" in chiqdi
    assert r"\cdot" in chiqdi


# ── Yunon harflari ───────────────────────────────────────────────
#  Matn rejimidagi yunon harfi XeLaTeX shriftida yo'q va XATO
#  BERMASDAN tushib qoladi: "tezlik (v = v(t))" -> "tezlik ( = (t))".

def test_yunon_himoya_matn_rejimidagi_harfni_oraydi():
    chiqdi = qollanma.yunon_himoya("tezlik (\u03c5 = \u03c5(t))")
    assert "\u03c5" not in chiqdi
    assert r"\upsilon" in chiqdi


def test_yunon_himoya_math_ichida_ham_almashtiradi():
    #  Latin Modern math shriftida ham bu belgi yo'q: $...$ ichidagi
    #  harf ham xatosiz tushib qoladi, shuning uchun buyruqqa aylanadi.
    chiqdi = qollanma.yunon_himoya("bu $\u03c5=2t$ math")
    assert "\u03c5" not in chiqdi
    assert chiqdi.count("$") == 2


def test_yunon_himoya_bosh_harfni_ham_oraydi():
    assert r"\Delta" in qollanma.yunon_himoya("\u0394v = 20")


def test_yunon_himoya_oddiy_matnga_tegmaydi():
    matn = "Jism tekis harakatlanmoqda."
    assert qollanma.yunon_himoya(matn) == matn


def test_tana_tozala_yunon_harfni_saqlaydi():
    assert r"\upsilon" in qollanma.tana_tozala("\u03c5=2-2t (m/s) qonun")


# ── Sarlavhadagi maxsus belgilar ─────────────────────────────────
#  `v₀ ≠ 0` yozuvi `v 0` bo'lib chiqar edi: `≠` ham, pastki indeks
#  `₀` ham matn shriftida yo'q va xatosiz tushib qoladi.

def test_matn_himoya_tenglik_emas_belgisini_saqlaydi():
    chiqdi = qollanma.matn_himoya("yo'l (v\u2080 \u2260 0)")
    assert "\u2260" not in chiqdi and "\u2080" not in chiqdi
    assert r"\neq" in chiqdi and "_{0}" in chiqdi


def test_matn_himoya_gradus_va_yunonni_saqlaydi():
    chiqdi = qollanma.matn_himoya("burchak 30\u00b0 va \u03b1")
    assert r"\circ" in chiqdi and r"\alpha" in chiqdi


def test_matn_himoya_oddiy_sarlavhani_ozgartirmaydi():
    nom = "Tekis harakatda yo'lni topish"
    assert qollanma.matn_himoya(nom) == nom


# ── Yechimda javob ikki marta chiqmasin ──────────────────────────

def test_qadamlar_matni_javob_takrorini_tushiradi():
    chiqdi = qollanma.qadamlar_matni(["$S=18$ m.", "Javob: $18$ m."])
    assert chiqdi.count("qadam{") == 1


def test_qadamlar_matni_mazmunli_javob_gapini_saqlaydi():
    #  "Javob:" emas -- oddiy gap, tushirilmaydi.
    chiqdi = qollanma.qadamlar_matni(
        ["$t=10$ s.", "Javob oqim tezligiga bog'liq emas."])
    assert chiqdi.count("qadam{") == 2


def test_qadamlar_matni_yagona_qadamni_ochirmaydi():
    chiqdi = qollanma.qadamlar_matni(["Javob: $5$ m."])
    assert chiqdi.count("qadam{") == 1


# ── Birlik yozilishi ─────────────────────────────────────────────
#  Importda son bilan birlik yopishib qoladi ("16m"), formuladan
#  keyin esa so'z darhol boshlanadi ("$3$qanday").

def test_birlik_oraliq_son_va_birlikni_ajratadi():
    assert qollanma.birlik_oraliq("A) 16m") == r"A) 16\,m"


def test_birlik_oraliq_formuladan_keyin_bosh_joy_qoyadi():
    assert qollanma.birlik_oraliq("$3$qanday") == "$3$ qanday"


def test_birlik_oraliq_togri_yozuvga_tegmaydi():
    for matn in ("Jism 5 m/s tezlik", "2 soat 30 minut", "$8$ s da"):
        assert qollanma.birlik_oraliq(matn) == matn


# ── Sarlavhadagi indeks va amallar ───────────────────────────────
#  "Tezlik tenglamasi v = v0 + a*t dan ..." sarlavhasida `v0` va `a*t`
#  oddiy matn bo'lib bosilar edi.

def test_sarlavha_matematika_indeksni_oraydi():
    chiqdi = qollanma.sarlavha_matematika("v = v0 + at")
    assert "$v_{0}$" in chiqdi


def test_sarlavha_matematika_kopaytirishni_almashtiradi():
    assert r"\cdot" in qollanma.sarlavha_matematika("a*t dan")


def test_sarlavha_matematika_oddiy_nomga_tegmaydi():
    nom = "Tekis harakatda yo'lni topish"
    assert qollanma.sarlavha_matematika(nom) == nom


# ── Formuladagi kirill harflari ──────────────────────────────────
#  `а1=а2=а3` da "а" -- kirill. Ko'rinishi lotincha bilan bir xil,
#  lekin matematik shriftda yo'q va xatosiz tushib qoladi.

def test_kirill_tuzat_formula_ichini_lotinlashtiradi():
    chiqdi = qollanma.kirill_tuzat("$\u04301=\u04302$")
    assert "\u0430" not in chiqdi and "a_1" not in chiqdi
    assert chiqdi == "$a1=a2$"


def test_kirill_tuzat_matnga_tegmaydi():
    matn = "oddiy lotin matni"
    assert qollanma.kirill_tuzat(matn) == matn


# ── Buzuq matn darvozasi ─────────────────────────────────────────
#  Importda apostrof o'rniga bo'shliq tushib qolgan savol o'qib
#  bo'lmaydigan darajada buzilgan bo'ladi.

def test_matni_butun_buzuq_apostrofni_tutadi():
    assert not qollanma.matni_butun("grafigi rasmoa ko rsatilgan")
    assert not qollanma.matni_butun("tezlik bo lsa qancha")


def test_matni_butun_sogtlom_matnni_otkazadi():
    assert qollanma.matni_butun("grafigi rasmda ko'rsatilgan")


# ── `\shakl{...}` argumenti matn tozalashdan himoyalanadi ────────
#  Chizma makro orqali berilganda uning argumenti oddiy matn deb
#  qayta ishlanib, `t_1` -> `$t_{1}$` bo'lardi va makro ichida math
#  rejimi ikki marta ochilib LaTeX to'xtardi.

def test_tana_tozala_shakl_argumentiga_tegmaydi():
    chizma = r"\shakl{\grafikEgri{8}{6}{1/t_1, 3/t_2}}"
    chiqdi = qollanma.tana_tozala("Savol matni. " + chizma)
    assert chizma in chiqdi


def test_tana_tozala_shakl_tashqarisini_qayta_ishlaydi():
    chiqdi = qollanma.tana_tozala(
        r"x0 bor \shakl{\grafikXT{6}{6}{(0,0)}{s}{m}} va m/s2")
    assert "$x_{0}$" in chiqdi
    assert "s^{2}" in chiqdi


# ── `t2` daraja yoki indeks: kontekstga qarab ────────────────────
#  `x = t2 - 4t + 3` -> ko'phad hadi (daraja);
#  `t1 = 2 s, t2 = 4 s` -> nuqta raqami (indeks).

def test_daraja_tikla_kophad_hadini_daraja_qiladi():
    assert qollanma.daraja_tikla("x = t2 - 4t + 3") == "x = t^{2} - 4t + 3"


def test_daraja_tikla_ketma_ket_raqamni_indeks_qiladi():
    assert (qollanma.daraja_tikla("t1 = 2 s, t2 = 4 s")
            == "t_{1} = 2 s, t_{2} = 4 s")


def test_daraja_tikla_math_ichidagi_indeksni_tiklaydi():
    #  Bazada `x$0$ = $3$` ko'rinishi ham uchraydi.
    assert qollanma.daraja_tikla("x$0$ = $3$") == "$x_{0}$ = $3$"


# ── Takrorlangan variantli savol ─────────────────────────────────
#  `A) 400`, `B) 400` -- yagona to'g'ri javob yo'q. Bunday savolda
#  odatda savol matnidagi sonlar ham tushib qolgan bo'ladi.

def test_variantlari_farqli_takrorni_rad_etadi():
    assert not qollanma.variantlari_farqli(
        '{"A":"400","B":"400","C":"300","D":"240"}')


def test_variantlari_farqli_togrisini_otkazadi():
    assert qollanma.variantlari_farqli('{"A":"1","B":"2","C":"3","D":"4"}')


def test_variantlari_farqli_variantsizga_tegmaydi():
    #  Variantlar yo'qligi boshqa darvozaning ishi.
    assert qollanma.variantlari_farqli(None)


def test_math_himoya_ishorali_darajani_ham_oraydi():
    #  `10^-6` -- import qilingan izohlarda uchraydi; ishorasiz namuna
    #  `^` ni matn rejimida qoldirib LaTeX ni to'xtatardi.
    chiqdi = qollanma.math_himoya("2*10^-6 m")
    assert "^{-6}" in chiqdi and chiqdi.count("$") == 2


# ── Daraja belgisi ustki nol bilan yozilgan ──────────────────────
#  Importda `120^0` uchraydi -- bosmada `120⁰` bo'lib chiqadi.

def test_gradus_tuzat_burchakni_tiklaydi():
    assert qollanma.gradus_tuzat("burchak 120^0") == r"burchak 120^{\circ}"
    #  Qavsli shakl ham tuzatiladi -- lekin FAQAT burchak konteksti bo'lsa
    #  (kontekstsiz `45^{0}` algebrada nolinchi daraja bo'lishi mumkin).
    assert qollanma.gradus_tuzat("burchak $45^{0}$") == r"burchak $45^{\circ}$"
    assert qollanma.gradus_tuzat("45^{0}") == "45^{0}"


def test_gradus_tuzat_onning_darajasiga_tegmaydi():
    #  `10^0 = 1` -- haqiqiy daraja, burchak emas.
    for matn in ("10^0 = 1", "100^0 daraja"):
        assert qollanma.gradus_tuzat(matn) == matn


def test_birlik_oraliq_nyutonni_ham_ajratadi():
    assert qollanma.birlik_oraliq("A) 34N") == r"A) 34\,N"


# ── Math rejimidagi birlik ───────────────────────────────────────
#  `$34 N$` da LaTeX oddiy bo'shliqni yutadi va `34N` bo'lib bosiladi.

def test_math_birlik_ingichka_boshliq_qoyadi():
    assert qollanma.math_birlik("$34 N$") == r"$34\,N$"


def test_math_birlik_matnga_tegmaydi():
    assert qollanma.math_birlik("matnda 5 kg bor") == "matnda 5 kg bor"


def test_math_birlik_formulaga_tegmaydi():
    assert qollanma.math_birlik("$v = 2 + 3t$") == "$v = 2 + 3t$"


def test_takrormi_bir_harf_farqni_tutadi():
    """Ommaviy importdagi deyarli bir xil nusxalar bir hujjatga
    ikki marta tushmasligi kerak."""
    a = qollanma._savol_izi({"latex_body": "Jismga boshqa jismlar ta'sir "
                                    "qilmasa, u o'zining tinch holatini "
                                    "saqlaydi. Bu ... qonuni."})
    b = qollanma._savol_izi({"latex_body": "Jismga boshqa jismlar ta'sir "
                                    "qilmasa, u o'zining tinchlik holatini "
                                    "saqlaydi. Bu ... qonuni."})
    assert a != b, "aynan taqqoslash bu juftlikni tutmaydi"
    assert qollanma._takrormi(b, {a})


def test_takrormi_boshqa_savolni_tutmaydi():
    a = qollanma._savol_izi({"latex_body": "Jism 20 m/s tezlik bilan harakatlanadi."})
    b = qollanma._savol_izi({"latex_body": "Ipdagi tarangliki kuchini toping."})
    assert not qollanma._takrormi(b, {a})


def test_qoidalar_fayllarida_kirill_yoq():
    """Qo'lda yozilgan nazariya matnida kirill harfi bo'lmasin.

    `qollanma.py` dagi `kirill_tuzat()` faqat bazadan olingan savol
    matnini tozalaydi -- `materials/qoidalar/*.tex` fayllari LaTeX ga
    to'g'ridan-to'g'ri tushadi. Klaviatura almashganda kirib qolgan
    "с", "у" kabi harflar hujjatda boshqa shriftda chiqadi yoki
    umuman tushib qoladi, LaTeX esa xato bermaydi.
    """
    import re
    kirill = re.compile(r"[\u0400-\u04FF]")
    ildiz = Path(__file__).resolve().parents[2] / "materials" / "qoidalar"
    topilgan = []
    for f in sorted(ildiz.glob("*.tex")):
        for n, qator in enumerate(f.read_text("utf-8").splitlines(), 1):
            if kirill.search(qator):
                topilgan.append("%s:%d %s" % (f.name, n, qator.strip()[:60]))
    assert not topilgan, "kirill harfi topildi:\n" + "\n".join(topilgan)


def test_math_himoya_uzun_korsatkich():
    """`10^-11` bir belgiga kesilmasin.

    Bitta belgi olinsa `$10^{-1}$1` chiqadi -- LaTeX xato bermaydi,
    lekin son 10 marta noto'g'ri bo'ladi.
    """
    assert qollanma.math_himoya("6,67*10^-11 N") == "6,67*$10^{-11}$ N"
    assert qollanma.math_himoya("10^-6 m") == "$10^{-6}$ m"


def test_math_himoya_qavsli_korsatkich():
    """`^(1/3)` matn rejimida qolsa butun hujjat to'xtaydi."""
    assert qollanma.math_himoya("(4*pi)^(1/3)") == "(4*pi)$^{(1/3)}$"


def test_boshqaruv_belgi_tozalanadi():
    """Ko'rinmas boshqaruv belgisi LaTeX ga yetib bormasin.

    Misol matnida `\vec` o'rniga `\vec` yozilib qolsa, Python uni
    vertikal tabga aylantiradi va LaTeX "Text line contains an invalid
    character" berib hujjatni yarim qoldiradi. Belgi ekranda
    ko'rinmaydi, shuning uchun manbadan qidirib topib bo'lmaydi.
    """
    buzuq = "$" + chr(11) + "ec R$ = $\Sigma" + chr(11) + "ec F$"
    assert chr(11) not in qollanma.boshqaruv_tozala(buzuq)
    assert qollanma.boshqaruv_tozala("toza matn") == "toza matn"
    assert chr(0) not in qollanma.boshqaruv_tozala("a" + chr(0) + "b")


def test_math_himoya_ikki_pastki_chiziq():
    """`v_y_o'rt` LaTeX ni to'xtatmasin.

    `\w` pastki chiziqni ham qamrab olgani uchun asos `v_y` deb
    olinib, `$v_y_{o}$` chiqardi -- LaTeX "Double subscript" berib
    hujjatni yarim qoldiradi.
    """
    natija = qollanma.math_himoya("v_y_o'rt=30")
    assert "_y_" not in natija
    assert natija.startswith("$v_{y}$")


def test_math_himoya_qavsli_asos_saqlanadi():
    """`(g*t)^{2}` da faqat daraja o'raladi."""
    assert qollanma.math_himoya("(g*t)^{2}") == "(g*t)$^{2}$"


def test_yunon_harfdan_keyingi_indeks_birlashadi():
    """`upsilon_p` LaTeX ni to'xtatmasin.

    Yunon harfi math blokiga o'ralgach, undan keyingi indeks
    alohida `$_{p}$` blokka tushib qolardi -- asossiz indeks LaTeX
    ni to'xtatadi.
    """
    xom = qollanma.yunon_himoya(chr(965) + "_p = 0,2" + chr(965))
    natija = qollanma.math_himoya(xom)
    assert "$$_" not in natija
    assert natija.startswith("$" + chr(92) + "upsilon_{p}$")


def test_indeks_orni_math_bloki_bolsa():
    """`m_$\\alpha$` LaTeX ni to'xtatmasin.

    Indeks o'rnida allaqachon math blokiga o'ralgan yunon harfi
    turadi. Umumiy qoida indeks sifatida faqat harf-raqamni oladi,
    shuning uchun `_` matn rejimida qolib ketardi.
    """
    xom = "m_$" + chr(92) + "alpha$ = 4"
    natija = qollanma.math_himoya(xom)
    assert natija == "$m_{" + chr(92) + "alpha}$ = 4"


def test_math_himoya_ekranlangan_pastki_chiziqqa_tegmaydi():
    r"""`rho\_temir` allaqachon to'g'ri yozilgan -- unga tegmaslik kerak.

    Aks holda `$_{temir}$` o'raladi, oldidagi teskari chiziq esa
    ochuvchi `$` ni ekranlab qo'yadi: matematika yopilmay qoladi va
    LaTeX "Missing $ inserted" berib hujjatni kesadi.
    """
    matn = "(rho" + chr(92) + "_temir = 7,8 g/sm)"
    assert qollanma.math_himoya(matn) == matn


def test_math_himoya_ekranlangan_darajaga_ham_tegmaydi():
    matn = "10" + chr(92) + "^{}3 marta"
    assert qollanma.math_himoya(matn) == matn


def test_daraja_tikla_yuzalar_nisbatini_daraja_qilmaydi():
    """`S2/S1` -- yuzalar NISBATI, `S^2/S^1` emas.

    Ajratkichdan keyin faqat kichik harf birlik bo'ladi (`m/s2`).
    Katta harf kattalikni bildiradi. Xato LaTeX xabari bermasdi,
    faqat ma'no buzilardi.
    """
    assert qollanma.daraja_tikla("S2/S1 = 105") == "S_{2}/S_{1} = 105"


def test_daraja_tikla_birlikni_hamon_daraja_qiladi():
    assert qollanma.daraja_tikla("20 m/s2") == "20 m/s^{2}"
    assert qollanma.daraja_tikla("1000 kg/m3") == "1000 kg/m^{3}"


def test_math_himoya_qavsli_indeksdan_keyingi_qisqartma():
    """`F2_ideal` -> `$F_{2}$ ideal`, "Double subscript" bo'lmaydi."""
    matn = "F2_ideal = F1*S2/S1"
    chiqdi = qollanma.math_himoya(qollanma.daraja_tikla(matn))
    assert "_{2}_" not in chiqdi
    assert chiqdi.startswith("$F_{2}$ ideal")


def test_math_himoya_ikki_qismli_indeksni_birlashtiradi():
    """`v_y0` -> `$v_{y0}$`, "Double subscript" bo'lmaydi.

    `daraja_tikla()` avval `y0` ni `y_{0}` qiladi; natijada `v_y_{0}`
    hosil bo'lardi va LaTeX hujjatni kesardi.
    """
    chiqdi = qollanma.math_himoya(qollanma.daraja_tikla("v_y0 = 10 m/s"))
    assert chiqdi.startswith("$v_{y0}$")
    assert "}_{" not in chiqdi


def test_imlo_nuqtali_kasrni_vergulga_almashtiradi():
    """`1.5` -> `1,5`: o'zbek matnida kasr vergul bilan yoziladi."""
    assert qollanma.imlo_tuzat("V=9-1.5t") == "v=9-1{,}5t"
    assert qollanma.imlo_tuzat("p = 3.14") == "p = 3{,}14"


def test_imlo_katta_v_ni_tezlikka_aylantiradi():
    """`V=9-1,5t` -- tezlik, kichik harf bilan yozilishi kerak."""
    assert qollanma.imlo_tuzat("V = 2t + 4").startswith("v")


def test_imlo_hajm_V_siga_tegmaydi():
    """O'ng tomonda `t` bo'lmasa `V` hajm -- katta harf qoladi."""
    assert qollanma.imlo_tuzat("idish hajmi V = 20 l") == "idish hajmi V = 20 l"


def test_imlo_nuqtadan_keyin_boshliq_qoyadi():
    chiqdi = qollanma.imlo_tuzat("harakatlanmoqda.U to'xtaguncha")
    assert chiqdi == "harakatlanmoqda. U to'xtaguncha"


def test_imlo_ortacha_tezlik_yozuvini_tuzatadi():
    chiqdi = qollanma.imlo_tuzat("vo'r=54 km/soat")
    assert chiqdi.startswith("v$_{o'rt}$")


def test_imlo_teta_ni_tezlikka_aylantiradi():
    """OCR `v` ni yunoncha teta qilib o'qiydi."""
    assert qollanma.imlo_tuzat("\u03b8 = 2t + 4") == "v = 2t + 4"


def test_imlo_math_ichidagi_katta_v_ni_ham_tuzatadi():
    """Manba matnida sonlar math ichida: `V=$9$-$1.5$t`."""
    chiqdi = qollanma.imlo_tuzat("V=$9$-$1.5$t")
    assert chiqdi.startswith("v=")
    assert "$1{,}5$" in chiqdi


def test_imlo_kasr_vergulini_qavsga_oladi():
    """`$1,5$` math'da "1, 5" bo'lib bosiladi -- `1{,}5` bo'lishi kerak."""
    assert qollanma.imlo_tuzat("tezligi $1,5$ m/s") == "tezligi $1{,}5$ m/s"
    assert qollanma.imlo_tuzat("$3{,}14$") == "$3{,}14$"


def test_imlo_latex_olchamiga_tegmaydi():
    r"""`p{0.45\linewidth}` va `[1.6ex]` -- LaTeX o'lchami, vergul emas.

    Vergul qo'yilsa LaTeX "Illegal unit of measure" berib, hujjatni
    yarim qoldiradi (2026-08-22 da shunday bo'lgan).
    """
    jadval = chr(92) + "begin{tabular}{@{}p{0.45" + chr(92) + "linewidth}@{}}"
    assert qollanma.imlo_tuzat(jadval) == jadval
    kesma = chr(92) * 2 + "[1.6ex]"
    assert qollanma.imlo_tuzat(kesma) == kesma


# ── misol_qc.py: bazadagi misollarni tekshiruvchi vosita ──────────

def _qc():
    import importlib
    return importlib.import_module("misol_qc")


def test_qc_son_formatlarini_tenglashtiradi():
    """`38 880`, `- 300`, minus belgisi va yuqori indeks bir xil o'qilsin.

    Bo'lmasa tekshiruv yolg'on ogohlantirish beradi: 2026-08-23 da shu
    sababdan 723 ta "mos emas" chiqqan edi.
    """
    qc = _qc()
    assert qc._qiymat_izohda_bormi("... a = 38 880 km/soat", "38880") is True
    assert qc._qiymat_izohda_bormi("x = -300 m", "- 300") is True
    assert qc._qiymat_izohda_bormi("t = \u2212173 \u00b0C", "-173 \u00b0C") is True
    assert qc._qiymat_izohda_bormi("p = 10\u2076 Pa", "106") is True


def test_qc_formulali_javobni_taqqoslamaydi():
    """`h=R(sqrt n - 1)` kabi javobda sonlarni solishtirish ma'nosiz."""
    qc = _qc()
    assert qc._qiymat_izohda_bormi("h = R*(sqrt(n)-1)", "h=R(\u221an-1)") is None
    assert qc._qiymat_izohda_bormi("javob", "1,4,5,6") is None


def test_qc_haqiqiy_moslikni_tutadi():
    qc = _qc()
    assert qc._qiymat_izohda_bormi("hisob: 12 m/s", "20") is False


def test_qc_chizma_nuqsonini_tutadi():
    """Yo'q makros va yo'q rasm fayli aniqlansin."""
    qc = _qc()
    mavjud = qc._mavjud_makroslar()
    assert "grafikPogona" in mavjud
    t = chr(92)
    xato = qc.chizma_nuqsonlari(t + "shakl{" + t + "grafikYoq{5}}", mavjud)
    assert any("noma'lum makros" in x for x in xato)
    assert qc.chizma_nuqsonlari("chizmasiz savol", mavjud) == []


def test_math_himoya_ikkilangan_ajratgichni_oraydi():
    """`m$$^{-3}$$` -> `m$^{-3}$`, matn rejimida `^` qolmasin.

    Qolsa LaTeX "Missing $ inserted" berib hujjatni kesadi
    (2026-08-23, 6-mavzu 4-qism shu sababdan buzilgan edi).
    """
    d = chr(36)
    chiqdi = qollanma.math_himoya("m" + d * 2 + "^{-3}" + d * 2)
    assert chiqdi == "m" + d + "^{-3}" + d


def test_math_himoya_chok_qoidasi_saqlanadi():
    r"""`$\upsilon$$_{p}$` bitta blokka birlashishi kerak."""
    d = chr(36)
    matn = d + chr(92) + "upsilon" + d + d + "_{p}" + d
    assert qollanma.math_himoya(matn) == d + chr(92) + "upsilon_{p}" + d
