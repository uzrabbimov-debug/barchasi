# -*- coding: utf-8 -*-
"""Mock dvigateli testlari — ball, javob solishtirish, javobsiz holat."""
import pytest

from bot.services import mock_engine as me


# ---------- Ball ----------

def test_ball_qismlari_yopiq():
    assert me.ball_qismlari("1,3") == [("", 1.3)]
    assert me.ball_qismlari("2,2") == [("", 2.2)]


def test_ball_qismlari_ochiq():
    assert me.ball_qismlari("1,5+1,7") == [("a", 1.5), ("b", 1.7)]


def test_rasmiy_mock_jami_100_ball():
    """MS spetsifikatsiyasi: 10x1,3 + 22x2,2 + 3x2,2 + 10x(1,5+1,7) = 100,0."""
    jami = 10 * 1.3 + 22 * 2.2 + 3 * 2.2 + 10 * (1.5 + 1.7)
    assert round(jami, 1) == 100.0


# ---------- Kalit ----------

def test_kalit_yopiq():
    assert me.kalit_qismlari("A", "Y-1") == {"": "A"}
    assert me.kalit_qismlari("e", "Y-2") == {"": "E"}


def test_kalit_ochiq_ikki_bolak():
    k = me.kalit_qismlari(r"a) $3$; b) $x=\pi n,\ n\in\mathbb{Z}$", "O")
    assert set(k) == {"a", "b"}
    assert k["a"] == "$3$"
    assert "pi" in me.normallash(k["b"])


def test_kalit_ochiq_bolinmasa_butun_qoladi():
    assert me.kalit_qismlari("42", "O") == {"a": "42"}


# ---------- Javob solishtirish ----------

@pytest.mark.parametrize("javob,kalit", [
    ("3", "$3$"),
    ("1.5", "$1,5$"),
    ("1,5", "$1,5$"),
    ("4/pi", r"$\dfrac{4}{\pi}$"),
    ("4/π", r"$\dfrac{4}{\pi}$"),
    ("x=20", "$20$"),
    ("400pi", r"$400\pi$"),
    ("sqrt(3)/2", r"$\dfrac{\sqrt3}{2}$"),
])
def test_ekvivalent_yozuvlar_qabul_qilinadi(javob, kalit):
    assert me.javob_togrimi(javob, kalit)


def test_notogri_javob_rad_etiladi():
    assert not me.javob_togrimi("5", "$3$")
    assert not me.javob_togrimi("B", "A")


def test_bosh_javob_togri_emas():
    assert not me.javob_togrimi(None, "A")
    assert not me.javob_togrimi("   ", "A")


def test_tartibdan_qatiy_nazar_royxat():
    assert me.javob_togrimi("[2;3] va [-3;-2]", "$[-3;\\,-2]$ va $[2;\\,3]$")


# ---------- Natija ----------

def _poz(slot, ball, kalit, javob, kind="Y-1", section="Algebra", seconds=0):
    return me.Pozitsiya(slot_no=slot, part="", test_kind=kind, section=section,
                        ball=ball, kalit=kalit, javob=javob, seconds=seconds)


def test_javobsiz_notogridan_ajratiladi():
    n = me.hisobla([
        _poz(1, 1.3, "A", "A"),
        _poz(2, 2.2, "B", "C"),
        _poz(3, 2.2, "D", None),
    ])
    assert (n.togri, n.xato, n.bosh) == (1, 1, 1)


def test_ball_pozitsiya_ogirligidan_olinadi():
    """Bitta 2,2 ballik to'g'ri javob ikkita 1,3 ballikdan qimmatroq emas —
    lekin foiz to'g'ri javob sonidan emas, balldan hisoblanadi."""
    n = me.hisobla([
        _poz(1, 1.3, "A", "B"),
        _poz(2, 1.3, "A", "B"),
        _poz(3, 2.2, "A", "A"),
    ])
    assert n.ball == 2.2
    assert n.maksimal_ball == 4.8
    assert n.percent == round(100 * 2.2 / 4.8, 1)


def test_daraja_chegaralari():
    """Daraja T-balldan olinadi (xom foizdan emas) — rasmiy jadval."""
    assert me.daraja(70.0) == "A+"
    assert me.daraja(69.9) == "A"
    assert me.daraja(65.0) == "A"
    assert me.daraja(64.9) == "B+"
    assert me.daraja(60.0) == "B+"
    assert me.daraja(59.9) == "B"
    assert me.daraja(55.0) == "B"
    assert me.daraja(54.9) == "C+"
    assert me.daraja(50.0) == "C+"
    assert me.daraja(49.9) == "C"
    assert me.daraja(46.0) == "C"
    assert me.daraja(45.9) == me.DARAJA_YOQ


def test_keyingi_daraja_yetishmagan_t_ballni_beradi():
    nom, farq = me.keyingi_daraja(57.0)
    assert nom == "B+"
    assert farq == 3.0
    assert me.keyingi_daraja(72.0) is None


def test_t_ball_formulasi():
    """T = 50 + 10·(θ−μ)/σ."""
    assert me.t_ball(0.4, 0.4, 0.8) == 50.0      # o'rtacha talabgor
    assert me.t_ball(1.2, 0.4, 0.8) == 60.0      # bir standart og'ish yuqori
    assert me.t_ball(-0.4, 0.4, 0.8) == 40.0
    # σ = 0 (hamma bir xil natija) — bo'lish mumkin emas, o'rtacha qaytadi
    assert me.t_ball(1.0, 0.4, 0.0) == 50.0


def test_otm_balli_rasmiy_jadvalga_mos():
    """1-fan (93) va 2-fan (63) uchun hujjatdagi qiymatlar."""
    assert me.otm_ball(75.0, 93) == 93.0         # A+ — maksimal
    assert me.otm_ball(65.0, 93) == 93.0         # A — maksimal
    assert me.otm_ball(64.9, 93) == 92.86
    assert me.otm_ball(60.0, 93) == 85.85
    assert me.otm_ball(55.0, 93) == 78.69
    assert me.otm_ball(46.0, 93) == 65.82
    assert me.otm_ball(64.9, 63) == 62.90
    assert me.otm_ball(50.0, 63) == 48.46
    assert me.otm_ball(45.9, 93) == 0.0          # sertifikat yo'q


def test_yozma_ish_75_ballik_shkala():
    """24 → 75; har 0,5 ball 1 ballga teng; 0 — 0."""
    assert me.yozma_75(24) == 75.0
    assert me.yozma_75(23.5) == 74.0
    assert me.yozma_75(12) == 51.0
    assert me.yozma_75(0.5) == 28.0
    assert me.yozma_75(0) == 0.0


def test_til_fani_yakuniy_ortacha_arifmetik():
    assert me.til_yakuniy(60.0, 24) == 67.5      # (60 + 75) / 2
    assert me.til_yakuniy(50.0, 0) == 25.0       # yozma ish 0


def test_hisobla_taxminiy_t_ball_qoyadi():
    """Guruh yig'ilmaguncha natija taxminiy deb belgilanadi."""
    n = me.hisobla([_poz(1, 1.3, "A", "A")])
    assert n.t_taxminiy is True
    assert n.daraja == me.daraja(n.t_ball)


def test_bolim_kesimi_yoqotilgan_ball_boyicha_saralanadi():
    n = me.hisobla([
        _poz(1, 2.2, "A", "A", section="Geometriya"),
        _poz(2, 2.2, "A", "B", section="Algebra"),
        _poz(3, 2.2, "A", "B", section="Algebra"),
    ])
    assert n.bolimlar[0].nom == "Algebra"
    assert n.bolimlar[0].yoqotilgan == 4.4
    assert n.bolimlar[0].foiz == 0


# ---------- Vaqt va xato sababi ----------

def test_vaqt_olchanmagan_bolsa_tahlil_ochiriladi():
    """Javob topshirish rejimida har savol vaqti yo'q — yolg'on xulosa chiqmasin."""
    n = me.hisobla([_poz(1, 1.3, "A", "B")], jami_sekund=600)
    assert n.vaqt.olchandimi is False
    assert n.sabablar[me.SABAB_MAVZU] == ["1"]


def test_tez_javob_berilgan_xato_shoshilish_deb_belgilanadi():
    poz = [
        _poz(1, 2.2, "A", "B", seconds=10),
        _poz(2, 2.2, "A", "A", seconds=100),
        _poz(3, 2.2, "A", "A", seconds=100),
    ]
    n = me.hisobla(poz, jami_sekund=210)
    assert n.sabablar[me.SABAB_SHOSHILISH] == ["1"]


def test_vaqt_tugaganda_oxirgi_bosh_savollar_vaqtga_yoziladi():
    poz = [
        _poz(1, 2.2, "A", "A", seconds=60),
        _poz(2, 2.2, "A", None),
        _poz(3, 2.2, "A", None),
    ]
    n = me.hisobla(poz, jami_sekund=9000, vaqt_tugadi=True)
    assert n.sabablar[me.SABAB_VAQT] == ["2", "3"]


def test_vaqt_tugamasa_bosh_savol_usul_notanish():
    poz = [
        _poz(1, 2.2, "A", "A", seconds=60),
        _poz(2, 2.2, "A", None),
    ]
    n = me.hisobla(poz, jami_sekund=300, vaqt_tugadi=False)
    assert n.sabablar[me.SABAB_USUL] == ["2"]


def test_usul_bosliqlari_xato_soni_boyicha():
    poz = [
        me.Pozitsiya(1, "", "Y-1", "A", 2.2, "A", method_type_id=7, javob="B"),
        me.Pozitsiya(2, "", "Y-1", "A", 2.2, "A", method_type_id=7, javob="C"),
        me.Pozitsiya(3, "", "Y-1", "A", 2.2, "A", method_type_id=9, javob="B"),
    ]
    n = me.hisobla(poz)
    assert n.usul_bosliqlari[0] == (7, 2)


# ---------- Xarita ----------

def test_javob_xaritasi_uch_holatni_korsatadi():
    x = me.javob_xaritasi([
        _poz(1, 1.3, "A", "A"),
        _poz(2, 1.3, "A", "B"),
        _poz(3, 1.3, "A", None),
    ])
    # Raqam va belgi orasida bo'shliq bor: ustunlar tekis tursin uchun
    # xarita `<pre>` ichida, raqamlar bir xil kenglikka to'ldirilgan.
    assert "1 ✅" in x and "2 ❌" in x and "3 ⬜️" in x
    assert x.startswith("<pre>") and x.endswith("</pre>")


def test_ochiq_savol_bolagi_belgisi():
    p = me.Pozitsiya(36, "a", "O", "Tenglama", 1.5, "$3$", javob="3")
    assert p.belgi == "36a"
    assert p.togri
