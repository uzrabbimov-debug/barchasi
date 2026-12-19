# -*- coding: utf-8 -*-
"""Formulalar ekranda to'g'ri ko'rinishi — 01.09.2026 sinov hisoboti.

O'quvchi ekranda quyidagilarni ko'rgan edi:

    a = \\fracv - v□t        (kasr chizilmagan, xom \\frac)
    60^(□)                    (gradus belgisi emas)
    \\[ s = v□ · t ... \\]      (matematika chegaralari xabarda qolgan)
    \\overlineaa+\\overlinebb   (tepa chiziq buzilgan)
    **Ta'rif:**               (rasmda yulduzchalar)

Har biri uchun bitta test — qaytmasin.
"""
from bot.services import latex_render
from bot.services.formula import qalin_bilan, tozala


def test_kasr_chiziladi():
    assert tozala(r"a = \frac{v - v_0}{t}") == "a = (v - v₀)/t"
    assert tozala(r"\frac{x+1}{y-2}") == "(x+1)/(y-2)"
    assert tozala(r"\frac{1}{2}") == "1/2"


def test_ichma_ich_kasr():
    assert tozala(r"\frac{\frac{a}{b}}{c}") == "(a/b)/c"


def test_gradus():
    assert tozala(r"60^{\circ}") == "60°"
    assert tozala(r"\sin 60^\circ") == "sin 60°"


def test_matematika_chegaralari_qolmaydi():
    natija = tozala(r"\[ s = v_0 t + \frac{1}{2} a t^2 \]")
    assert "\\[" not in natija and "\\]" not in natija
    assert natija == "s = v₀ t + 1/2 a t²"


def test_dollar_belgilari_qolmaydi():
    assert tozala(r"$\pi R/3$; $R$ - radius") == "π R/3; R - radius"


def test_tepa_chiziq():
    natija = tozala(r"\overline{ab}+\overline{ba}")
    assert "overline" not in natija
    assert "̅" in natija


def test_ildiz_va_vektor():
    assert tozala(r"\sqrt{x^2+y^2}") == "√(x²+y²)"
    assert tozala(r"\sqrt[3]{8}") == "∛8"
    assert "⃗" in tozala(r"\vec{v}")


def test_indekslar():
    assert tozala("v_0 = 5") == "v₀ = 5"
    assert tozala("t^2") == "t²"
    assert tozala("x^{-1}") == "x⁻¹"


def test_rasmda_yulduzcha_qolmaydi():
    assert tozala("**Ta'rif:** tezlanish") == "Ta'rif: tezlanish"


def test_xabarda_qalinlik_saqlanadi():
    natija = qalin_bilan("**Ta'rif:** tezlanish")
    assert natija.startswith("<b>Ta") and "</b>" in natija
    assert "**" not in natija


def test_oddiy_matn_ozgarmaydi():
    matn = "60000+9000+100+50+7=69157."
    assert tozala(matn) == matn


def test_belgilar_atrofida_boshliq():
    assert tozala(r"s \approx 8,66") == "s ≈ 8,66"


def test_karta_matni_toza():
    """Rasm chizuvchi ham shu tozalagichdan o'tadi."""
    natija = latex_render._card_unicode(r"a = \frac{v - v_0}{t}, 60^{\circ}")
    assert "frac" not in natija and "rac" not in natija
    assert "°" in natija


def test_xabar_matni_toza():
    natija = latex_render.to_unicode_inline(r"\[ a = \frac{v-v_0}{t} \]")
    assert "\\[" not in natija and "frac" not in natija


# ── Chizma kodi o'quvchiga ko'rinmasin ──────────────────────────
#
# Grafikli savolda `\begin{tikzpicture}...` bo'lishi mumkin. Odatda
# bunday savol PNG bo'lib yuboriladi, lekin render ishlamay qolsa oqim
# matn yo'liga tushadi. Ilgari u yerda kod shunchaki HTML-ekranlanardi
# va o'quvchi savol o'rniga o'nlab qator `\draw[->] (-7.5,0) ...`
# ko'rardi (jonli bazada id=14245 shunday topildi, 02.09.2026).

CHIZMALI_SAVOL = (
    "\\begin{center}\n"
    "\\begin{tikzpicture}[xscale=0.36]\n"
    "\\draw[->] (-7.5,0) -- (12.5,0) node[right] {$x$};\n"
    "\\draw[thick] plot[smooth] coordinates {(-7,-9.8) (3,5)};\n"
    "\\end{tikzpicture}\n"
    "\\end{center}\n\n"
    "Chizmada $y=f(x)$ funksiya grafigi berilgan. $f(3)$ ni toping."
)


def test_chizma_kodi_matnga_chiqmaydi():
    matn, _ = latex_render.prepare_text_for_telegram(CHIZMALI_SAVOL)
    assert "tikzpicture" not in matn
    assert "draw" not in matn
    assert "plot[smooth]" not in matn
    assert "[📈 chizma]" in matn


def test_chizmadan_keyingi_savol_saqlanadi():
    """Blok olib tashlansa ham savolning O'ZI qolishi shart."""
    matn, _ = latex_render.prepare_text_for_telegram(CHIZMALI_SAVOL)
    assert "funksiya grafigi berilgan" in matn
    assert "toping" in matn


def test_chizmasiz_matn_ozgarmaydi():
    """Naqsh oddiy savolga tegmasin."""
    oddiy = "Ikki sonning yig'indisi $12$. Ularni toping."
    matn, _ = latex_render.prepare_text_for_telegram(oddiy)
    assert "chizma" not in matn
    assert "toping" in matn


def test_circuitikz_ham_olinadi():
    """Fizika sxemalari `circuitikz` bilan yoziladi."""
    fizika = ("\\begin{circuitikz}\n\\draw (0,0) to[R=$R_1$] (2,0);\n"
              "\\end{circuitikz}\n\nZanjirdagi tokni toping.")
    matn, _ = latex_render.prepare_text_for_telegram(fizika)
    assert "circuitikz" not in matn and "to[R=" not in matn
    assert "Zanjirdagi tokni toping" in matn
