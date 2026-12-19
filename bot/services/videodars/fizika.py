# -*- coding: utf-8 -*-
"""Fizika shablonlari: linzalar, kinematika, otilgan jismlar."""
from __future__ import annotations

import math

from .engine import (AXIS, BLUE, Bosqich, DIM, GOLD, GREEN, GREY, RED, Shablon, TEAL, VIOLET, WHITE,
                     seg)

# =================================================================== LINZALAR
FF = 2.0      # fokus masofasi (dunyo birligida)
HB = 1.5      # buyum balandligi
LV = (-7.2, 7.2, -4.6, 4.6)
XR = 7.0      # nurlar shu x gacha davom etadi


def _lens_base(kind):
    def base(cv, t):
        cv.line((-XR, 0), (XR, 0), AXIS, 2)
        # linza shakli
        hh = 3.0
        pts_r, pts_l = [], []
        for i in range(41):
            y = -hh + 2 * hh * i / 40
            k = 1 - (y / hh) ** 2
            if kind == "yig":
                wdt = 0.08 + 0.32 * k
            else:
                wdt = 0.42 - 0.30 * k
            pts_r.append((wdt, y))
            pts_l.append((-wdt, y))
        poly = pts_r + pts_l[::-1]
        cv.poly(poly, VIOLET, 55)
        cv.polyline(poly + [poly[0]], VIOLET, 2)
        cv.text((0, hh + 0.45), "Yig‘uvchi linza" if kind == "yig" else "Sochuvchi linza", VIOLET, 17)
        for x, lab in ((-2 * FF, "2F"), (-FF, "F"), (FF, "F"), (2 * FF, "2F")):
            cv.line((x, -0.12), (x, 0.12), GREY, 2)
            cv.text((x, 0), lab, GREY, 15, dy=20)
        cv.text((0, 0), "O", GREY, 15, dx=12, dy=18)
    return base


def _obj(cv, t, d, label=True):
    k = seg(t, 0.2, 0.8)
    if k <= 0:
        return
    cv.arrow((-d, 0), (-d, HB * k), GOLD, 4, head=12)
    if label:
        cv.text((-d, HB), "Buyum", GOLD, 16, dy=-22, alpha=int(255 * k))


def _img(cv, t, x, h, virtual):
    k = seg(t, 5.2, 5.9)
    if k <= 0:
        return
    if not virtual:
        cv.arrow((x, 0), (x, h * k), TEAL, 4, head=12)
    if virtual:
        # mavhum tasvir — punktir
        cv.line((x, 0), (x, h * k), TEAL, 3, dash=True)
        cv.arrow((x, h * k * 0.9), (x, h * k), TEAL, 3, head=12)
    lab = "Mavhum tasvir" if virtual else "Tasvir"
    below = (h < 0) or (virtual and below_virtual[0])
    cv.text((x, 0 if (virtual and below_virtual[0]) else h), lab, TEAL, 16, dy=(22 if below else -22),
            alpha=int(255 * k))


below_virtual = [False]


def _yig(d):
    """Yig'uvchi linza, buyum masofasi d (None — cheksiz uzoqda)."""
    def draw(cv, t):
        if d is None:
            for y0 in (1.0, -1.0):
                k1 = seg(t, 0.4, 1.8)
                cv.line((-XR, y0), (0, y0), GOLD if y0 > 0 else TEAL, 3, prog=k1)
                k2 = seg(t, 1.8, 3.4)
                sl = -y0 / FF
                cv.line((0, y0), (XR - 2.2, y0 + sl * (XR - 2.2)), GOLD if y0 > 0 else TEAL, 3, prog=k2)
            k = seg(t, 3.6, 4.3)
            if k:
                cv.dot((FF, 0), TEAL, 7, alpha=int(255 * k))
                cv.text((FF, 0), "tasvir — nuqta", TEAL, 15, dy=-24, alpha=int(255 * k))
            return
        _obj(cv, t, d)
        top = (-d, HB)
        # 1-nur: o'qqa parallel → fokus orqali
        cv.line(top, (0, HB), GOLD, 3, prog=seg(t, 0.8, 1.8))
        sl1 = -HB / FF
        end1 = (XR, HB + sl1 * XR)
        cv.line((0, HB), end1, GOLD, 3, prog=seg(t, 1.8, 3.0))
        # 2-nur: optik markaz orqali
        sl2 = -HB / d
        cv.line(top, (XR, HB + sl2 * (XR + d)), TEAL, 3, prog=seg(t, 3.0, 4.4))
        if abs(d - FF) < 1e-6:
            return
        f = d * FF / (d - FF)
        hi = -HB * f / d
        if f < 0:  # mavhum: davomlar
            k = seg(t, 4.4, 5.2)
            cv.line((0, HB), (f, hi), GOLD, 2, prog=k, dash=True)
            cv.line(top, (f, hi), TEAL, 2, prog=k, dash=True)
            _img(cv, t, f, hi, True)
        else:
            _img(cv, t, f, hi, False)
    return draw


def _soch(d):
    def draw(cv, t):
        if d is None:
            for y0 in (1.0, -1.0):
                c = GOLD if y0 > 0 else TEAL
                cv.line((-XR, y0), (0, y0), c, 3, prog=seg(t, 0.4, 1.8))
                sl = y0 / FF
                cv.line((0, y0), (XR - 1.5, y0 + sl * (XR - 1.5)), c, 3, prog=seg(t, 1.8, 3.4))
                cv.line((0, y0), (-FF, 0), c, 2, prog=seg(t, 3.6, 4.6), dash=True)
            k = seg(t, 4.6, 5.3)
            if k:
                cv.dot((-FF, 0), TEAL, 7, alpha=int(255 * k))
                cv.text((-FF, 0), "davomlar F da", TEAL, 15, dy=-24, alpha=int(255 * k))
            return
        _obj(cv, t, d)
        top = (-d, HB)
        cv.line(top, (0, HB), GOLD, 3, prog=seg(t, 0.8, 1.8))
        sl1 = HB / FF
        cv.line((0, HB), (XR - 1.0, HB + sl1 * (XR - 1.0)), GOLD, 3, prog=seg(t, 1.8, 3.0))
        sl2 = -HB / d
        cv.line(top, (XR, HB + sl2 * (XR + d)), TEAL, 3, prog=seg(t, 3.0, 4.4))
        f = d * (-FF) / (d + FF)
        hi = -HB * f / d
        cv.line((0, HB), (-FF, 0), GOLD, 2, prog=seg(t, 4.4, 5.2), dash=True)
        below_virtual[0] = True
        _img(cv, t, f, hi, True)
        below_virtual[0] = False
    return draw


YIG = Shablon(
    "linza_yig", "FIZIKA", "OPTIKA  /  NURLAR YO‘LI", "YIG‘UVCHI LINZA",
    "Buyumning joylashuvi va tasvir hosil bo‘lishi", "1/d + 1/f = 1/F  •  yupqa linza modeli", LV,
    base=_lens_base("yig"),
    bosqichlar=[
        Bosqich("Buyum cheksiz uzoqda", "Parallel nurlar fokusda yig‘iladi", "Haqiqiy • teskari • juda kichik",
                ("O‘qqa parallel nur linzadan so‘ng fokus orqali o‘tadi.",
                 "Optik markazdan o‘tgan nur yo‘nalishini saqlaydi."), _yig(None)),
        Bosqich("Buyum 2F dan uzoqda", "Tasvir F va 2F orasida", "Haqiqiy • teskari • kichraygan",
                ("d > 2F bo‘lsa, F < f < 2F bo‘ladi.", "Fotoapparat va ko‘z shu tamoyilda ishlaydi."), _yig(5.0)),
        Bosqich("Buyum 2F da", "Tasvir ham 2F da hosil bo‘ladi", "Haqiqiy • teskari • teng o‘lchamli",
                ("d = 2F bo‘lsa, f = 2F va kattalashtirish Γ = 1.", "Buyum va tasvir balandligi teng."), _yig(4.0)),
        Bosqich("Buyum F va 2F orasida", "Tasvir 2F dan uzoqda", "Haqiqiy • teskari • kattalashgan",
                ("F < d < 2F bo‘lsa, f > 2F bo‘ladi.", "Proyektor shu holatda ishlaydi."), _yig(3.0)),
        Bosqich("Buyum F fokusda", "Chiqqan nurlar o‘zaro parallel", "Tasvir hosil bo‘lmaydi",
                ("d = F bo‘lsa, nurlar kesishmaydi.", "Projektor va mayoq parallel nur dastasi beradi."), _yig(2.0)),
        Bosqich("Buyum linza va F orasida", "Nurlarning davomlari kesishadi", "Mavhum • to‘g‘ri • kattalashgan",
                ("d < F bo‘lsa, tasvir buyum tomonida hosil bo‘ladi.", "Lupa aynan shu holatda ishlatiladi."),
                _yig(1.2)),
    ])

SOCH = Shablon(
    "linza_soch", "FIZIKA", "OPTIKA  /  NURLAR YO‘LI", "SOCHUVCHI LINZA",
    "Buyumning joylashuvi va tasvir hosil bo‘lishi", "1/d − 1/f = −1/F  •  yupqa linza modeli", LV,
    base=_lens_base("soch"),
    bosqichlar=[
        Bosqich("Buyum cheksiz uzoqda", "Nurlar sochiladi, davomlari F da kesishadi", "Mavhum • to‘g‘ri • juda kichik",
                ("O‘qqa parallel nur linzadan so‘ng sochiladi.",
                 "Uning davomi buyum tomondagi fokusdan o‘tadi."), _soch(None)),
        Bosqich("Buyum 2F dan uzoqda", "Tasvir linza bilan F orasida", "Mavhum • to‘g‘ri • kichraygan",
                ("Sochuvchi linza haqiqiy tasvir bermaydi.", "Tasvirni ekranga tushirib bo‘lmaydi."), _soch(5.0)),
        Bosqich("Buyum 2F da", "Tasvir buyum tomonida", "Mavhum • to‘g‘ri • kichraygan",
                ("Tasvir masofasi f = 2F/3, kattalashtirish Γ = 1/3.",
                 "Bu yerda F — fokus masofasining moduli."), _soch(4.0)),
        Bosqich("Buyum F va 2F orasida", "Tasvir linza bilan F orasida", "Mavhum • to‘g‘ri • kichraygan",
                ("Buyum yaqinlashgani sari tasvir ham kattalashadi,", "lekin baribir buyumdan kichik bo‘ladi."),
                _soch(3.0)),
        Bosqich("Buyum F da", "Tasvir F/2 masofada", "Mavhum • to‘g‘ri • kichraygan",
                ("Tasvir masofasi f = F/2, kattalashtirish Γ = 1/2.",
                 "Optik markazdan o‘tgan nur sinmaydi."), _soch(2.0)),
        Bosqich("Buyum linza va F orasida", "Tasvir linzaga yanada yaqin", "Mavhum • to‘g‘ri • kichraygan",
                ("Sochuvchi linza har doim mavhum, to‘g‘ri,", "kichraygan tasvir beradi. Optik kuchi D < 0."),
                _soch(1.2)),
    ])

# =================================================================== KINEMATIKA: GRAFIKLAR
GV = (-1.4, 11.2, -2.6, 13.2)


def _axes_t(cv, ylab, yr=(0, 12), xr=(0, 10.6), step=(2, 2)):
    cv.axes(xr, yr, "t, s", ylab, step=step)


def _ride(cv, f, t, a, b, tmax, color, label=None):
    """Grafik bo'ylab harakatlanuvchi nuqta + chiziq."""
    k = seg(t, a, b)
    cv.curve(f, 0, tmax, color, 4, prog=k)
    if 0 < k < 1:
        x = tmax * k
        cv.dot((x, f(x)), WHITE, 6)
    if label and k >= 1:
        cv.text((tmax, f(tmax)), label, color, 16, dx=6, dy=-18, anchor="rm")


def _tekis1(cv, t):
    _axes_t(cv, "x, m")
    _ride(cv, lambda x: 2 + 0.9 * x, t, 0.6, 4.5, 10, GOLD, "x = 2 + 0,9t")
    k = seg(t, 4.6, 5.4)
    if k:
        cv.line((0, 2), (0, 2), GOLD, 1)
        cv.dot((0, 2), GOLD, 6, alpha=int(255 * k))
        cv.text((0, 2), "x_0", GOLD, 17, dx=26, dy=12, alpha=int(255 * k))


def _tekis2(cv, t):
    _axes_t(cv, "x, m")
    _ride(cv, lambda x: 0.5 * x, t, 0.5, 2.8, 10, TEAL, "v = 0,5 m/s")
    _ride(cv, lambda x: 1.1 * x, t, 2.8, 5.0, 10, GOLD, "v = 1,1 m/s")


def _tekis3(cv, t):
    _axes_t(cv, "x, m")
    _ride(cv, lambda x: 11 - 1.0 * x, t, 0.6, 4.5, 10, RED, "x = 11 − t")
    k = seg(t, 4.8, 5.6)
    if k:
        cv.text((6, 9), "v < 0", RED, 22, True, alpha=int(255 * k))


def _tekis4(cv, t):
    _axes_t(cv, "x, m")
    _ride(cv, lambda x: 1.5 * x, t, 0.5, 3.4, 8, GOLD, "x₁ = 1,5t")
    _ride(cv, lambda x: 12 - 1.5 * x, t, 0.5, 3.4, 8, TEAL, "x₂ = 12 − 1,5t")
    k = seg(t, 3.8, 4.6)
    if k:
        a = int(255 * k)
        cv.line((4, 0), (4, 6), GREY, 2, dash=True, alpha=a)
        cv.line((0, 6), (4, 6), GREY, 2, dash=True, alpha=a)
        cv.dot((4, 6), WHITE, 8, alpha=a)
        cv.text((4, 6), "uchrashuv: t = 4 s, x = 6 m", WHITE, 16, dy=-24, alpha=a)


def _tekis5(cv, t):
    _axes_t(cv, "v, m/s", step=(2, 2))
    k = seg(t, 0.5, 2.2)
    cv.line((0, 6), (10, 6), GOLD, 4, prog=k)
    k2 = seg(t, 2.6, 4.2)
    if k2:
        cv.rect((0, 0), (8 * k2, 6), fill=GOLD, alpha=55)
        cv.line((8 * k2, 0), (8 * k2, 6), GOLD, 2, dash=True)
    k3 = seg(t, 4.4, 5.2)
    if k3:
        cv.text((4, 3), "s = v·t = 6·8 = 48 m", WHITE, 19, True, alpha=int(255 * k3))


def _tekis6(cv, t):
    k = seg(t, 0.4, 1.2)
    cv.text((5, 9.5), "km/soat  →  m/s", GOLD, 28, True, alpha=int(255 * k))
    k = seg(t, 1.2, 2.0)
    cv.text((5, 7.3), "÷ 3,6", TEAL, 30, True, alpha=int(255 * k))
    k = seg(t, 2.4, 3.2)
    cv.text((5, 4.6), "m/s  →  km/soat", GOLD, 28, True, alpha=int(255 * k))
    k = seg(t, 3.2, 4.0)
    cv.text((5, 2.4), "× 3,6", TEAL, 30, True, alpha=int(255 * k))
    k = seg(t, 4.4, 5.2)
    cv.text((5, 0.0), "72 km/soat = 20 m/s", WHITE, 22, alpha=int(255 * k))


TEKIS = Shablon(
    "tekis_harakat", "FIZIKA", "KINEMATIKA  /  GRAFIKLAR", "TEKIS HARAKAT",
    "Koordinata, tezlik va harakat grafiklari", "x = x₀ + vt  •  v = const", GV, keep_aspect=False,
    bosqichlar=[
        Bosqich("Harakat tenglamasi", "x = x_0 + vt", "Tezlik o‘zgarmas: v = const",
                ("Teng vaqt oraliqlarida teng ko‘chish bo‘ladi.", "x–t grafigi — og‘ma to‘g‘ri chiziq."), _tekis1),
        Bosqich("v > 0 — o‘q yo‘nalishida", "Koordinata ortib boradi", "Grafik qancha tik bo‘lsa, tezlik shuncha katta",
                ("Og‘ma burchak tangensi tezlikka teng.", "Ikki jism: 0,5 m/s va 1,1 m/s."), _tekis2),
        Bosqich("v < 0 — o‘qqa qarshi", "Koordinata kamayib boradi", "Grafik pastga og‘adi",
                ("Tezlik proyeksiyasi manfiy: jism", "koordinata boshi tomon harakatlanyapti."), _tekis3),
        Bosqich("Ikki jism uchrashuvi", "x_1 = x_2 bo‘lgan payt", "Kesishish nuqtasi — uchrashuv vaqti va joyi",
                ("1,5t = 12 − 1,5t  →  t = 4 s.", "Uchrashuv joyi: x = 1,5 · 4 = 6 m."), _tekis4),
        Bosqich("v–t grafigi", "Gorizontal to‘g‘ri chiziq", "Grafik ostidagi yuza = bosib o‘tilgan yo‘l",
                ("To‘g‘ri to‘rtburchak yuzi: s = v · t.", "6 m/s tezlikda 8 s da 48 m yo‘l bosiladi."), _tekis5),
        Bosqich("Tezlik birliklari", "1 m/s = 3,6 km/soat", "Masalalarda birliklarni SI ga o‘tkazing",
                ("km/soat → m/s: 3,6 ga bo‘ling.", "m/s → km/soat: 3,6 ga ko‘paytiring."), _tekis6),
    ])


# -------------------------------------------- tekis o'zgaruvchan
def _tez1(cv, t):
    _axes_t(cv, "v, m/s")
    f = lambda x: 2 + 1.0 * x
    _ride(cv, f, t, 0.5, 3.6, 9, GOLD, "v = 2 + t")
    k = seg(t, 3.8, 5.0)
    if k:
        a = int(255 * k)
        for x in (2, 4, 6):
            cv.line((x, f(x)), (x + 2, f(x)), TEAL, 2, alpha=a)
            cv.line((x + 2, f(x)), (x + 2, f(x + 2)), TEAL, 2, alpha=a)
        cv.text((7.6, 4.3), "Δt = 2 s → Δv = 2 m/s", TEAL, 16, alpha=a)


def _tez2(cv, t):
    _axes_t(cv, "v, m/s")
    _ride(cv, lambda x: 2 + 1.0 * x, t, 0.5, 2.3, 9.5, GOLD, "a > 0")
    _ride(cv, lambda x: 6 + 0 * x, t, 2.3, 3.9, 10, TEAL, "a = 0")
    _ride(cv, lambda x: 11 - 1.0 * x, t, 3.9, 5.5, 10, RED, "a < 0")


def _tez3(cv, t):
    _axes_t(cv, "v, m/s")
    f = lambda x: 2 + 1.0 * x
    cv.curve(f, 0, 8, GOLD, 4, prog=seg(t, 0.4, 1.8))
    k = seg(t, 2.0, 3.8)
    if k:
        x = 8 * k
        cv.poly([(0, 0), (0, 2), (x, f(x)), (x, 0)], GOLD, 60)
    k3 = seg(t, 4.0, 4.8)
    if k3:
        a = int(255 * k3)
        cv.text((4, 2.6), "s = 2·8 + 1·8²/2 = 48 m", WHITE, 18, True, alpha=a)


def _tez4(cv, t):
    _axes_t(cv, "x, m")
    _ride(cv, lambda x: 1 + 0.12 * x * x, t, 0.5, 4.5, 9.6, GOLD, "x = 1 + 0,12t²")
    k = seg(t, 4.8, 5.6)
    if k:
        cv.text((3.4, 9), "parabola tarmog‘i", TEAL, 17, alpha=int(255 * k))


def _tez5(cv, t):
    k = seg(t, 0.4, 1.2)
    cv.text((5, 9.6), "v² − v₀² = 2as", GOLD, 34, True, alpha=int(255 * k))
    k = seg(t, 1.6, 2.4)
    cv.text((5, 6.6), "v₀ = 0,  a = 2 m/s²,  s = 25 m", WHITE, 20, alpha=int(255 * k))
    k = seg(t, 2.8, 3.6)
    cv.text((5, 4.2), "v² = 2 · 2 · 25 = 100", TEAL, 22, alpha=int(255 * k))
    k = seg(t, 4.0, 4.8)
    cv.text((5, 1.8), "v = 10 m/s", GOLD, 30, True, alpha=int(255 * k))


def _tez6(cv, t):
    cv.axes((0, 10.6), (0, 12), "t, s", "s, m", step=(2, 2), tick_labels=False)
    vals = [1, 3, 5, 7]
    for i, v in enumerate(vals):
        k = seg(t, 0.5 + i * 0.9, 1.3 + i * 0.9)
        if k:
            x = 1.2 + i * 2.4
            cv.rect((x, 0), (x + 1.4, v * 1.4 * k), fill=[GOLD, TEAL, BLUE, GREEN][i], alpha=170)
            cv.text((x + 0.7, v * 1.4), str(v), WHITE, 20, True, dy=-16, alpha=int(255 * k))
            cv.text((x + 0.7, 0), f"{i + 1}-s", GREY, 15, dy=16)


TEZLANUVCHAN = Shablon(
    "tekis_ozgaruvchan", "FIZIKA", "KINEMATIKA  /  GRAFIKLAR", "TEKIS O‘ZGARUVCHAN HARAKAT",
    "Tezlanish, tezlik va ko‘chish", "v = v₀ + at  •  s = v₀t + at²/2", GV, keep_aspect=False,
    bosqichlar=[
        Bosqich("Tezlanish", "a = (v − v_0) / t", "Tezlik teng vaqtlarda teng o‘zgaradi",
                ("Tezlanish — tezlikning o‘zgarish jadalligi.", "Birligi: m/s². Bu yerda a = 1 m/s²."), _tez1),
        Bosqich("v–t grafigi", "v = v_0 + at", "Grafik og‘ishi — tezlanish",
                ("a > 0 — tezlanuvchan, a < 0 — sekinlanuvchan.", "a = 0 bo‘lsa — tekis harakat."), _tez2),
        Bosqich("Ko‘chish — yuza", "s = v_0t + at^2/2", "v–t grafigi ostidagi trapetsiya yuzi",
                ("v₀ = 2 m/s, a = 1 m/s², t = 8 s bo‘lsa,", "ko‘chish 48 m ga teng."), _tez3),
        Bosqich("x–t grafigi", "x = x_0 + v_0t + at^2/2", "Grafik — parabola tarmog‘i",
                ("a > 0 bo‘lsa, tarmoq yuqoriga egiladi.", "Urinma og‘ishi — oniy tezlik."), _tez4),
        Bosqich("Vaqtsiz formula", "v^2 − v_0^2 = 2as", "Vaqt berilmaganda eng qulay formula",
                ("Masala: tinch holatdan 2 m/s² tezlanish bilan", "25 m yo‘l bosgan jism tezligi — 10 m/s."), _tez5),
        Bosqich("Tinch holatdan harakat", "s = at^2/2", "Ketma-ket sekundlardagi yo‘llar 1 : 3 : 5 : 7",
                ("Teng vaqt oraliqlaridagi yo‘llar toq sonlar", "kabi nisbatda bo‘ladi (Galiley qonuni)."), _tez6),
    ])

# =================================================================== ERKIN TUSHISH
EV = (-6, 6, -1.5, 13.5)


def _tower(cv, hmax=11.0):
    cv.line((-4.5, 0), (4.5, 0), AXIS, 3)
    cv.line((-2.2, 0), (-2.2, hmax), DIM, 2)
    for i in range(0, int(hmax) + 1, 2):
        cv.line((-2.4, i), (-2.0, i), DIM, 2)


def _fall1(cv, t):
    _tower(cv)
    g = 10.0
    sc = 11.0 / 45  # 45 m → 11 birlik
    tt = min(3.0, max(0.0, (t - 0.6) / 1.4))
    for i in range(0, int(tt) + 1):
        y = 11 - sc * 0.5 * g * i * i
        cv.ring((0, y), GREY, 9, alpha=140)
    y = 11 - sc * 0.5 * g * tt * tt
    cv.dot((0, y), GOLD, 11)
    k = seg(t, 5.0, 5.8)
    if k:
        cv.text((2.6, 6), "g ≈ 9,8 m/s²", TEAL, 22, True, alpha=int(255 * k))


def _fall2(cv, t):
    _tower(cv)
    sc = 11.0 / 45
    for i in range(4):
        k = seg(t, 0.6 + i * 1.0, 1.3 + i * 1.0)
        if not k:
            continue
        y = 11 - sc * 5 * i * i
        cv.dot((0, y), GOLD, 9, alpha=int(255 * k))
        if i:
            cv.arrow((0, y), (0, y - 0.55 * i * k), RED, 4, head=12)
        cv.text((0.9, y), f"t = {i} s:  v = {10 * i} m/s", WHITE, 16, anchor="lm", alpha=int(255 * k))


def _fall3(cv, t):
    _tower(cv)
    sc = 11.0 / 45
    for i in range(4):
        k = seg(t, 0.6 + i * 1.0, 1.3 + i * 1.0)
        if not k:
            continue
        h = 5 * i * i
        y = 11 - sc * h
        cv.dot((0, y), GOLD, 9, alpha=int(255 * k))
        cv.line((-2.2, y), (-0.3, y), GREY, 1, dash=True, alpha=int(255 * k))
        cv.text((0.9, y), f"{i} s → {h} m", WHITE, 17, anchor="lm", alpha=int(255 * k))


def _fall4(cv, t):
    k = seg(t, 0.4, 1.2)
    cv.text((0, 11.5), "h = 45 m", GOLD, 28, True, alpha=int(255 * k))
    k = seg(t, 1.4, 2.2)
    cv.text((0, 8.6), "t = √(2h/g) = √(90/10) = 3 s", WHITE, 21, alpha=int(255 * k))
    k = seg(t, 2.8, 3.6)
    cv.text((0, 5.6), "v = √(2gh) = √900 = 30 m/s", WHITE, 21, alpha=int(255 * k))
    k = seg(t, 4.2, 5.0)
    cv.text((0, 2.4), "v = gt = 10 · 3 = 30 m/s  ✓", TEAL, 21, True, alpha=int(255 * k))


def _fall5(cv, t):
    cv.line((-4.5, 0), (4.5, 0), AXIS, 3)
    sc = 0.5
    # v0 = 20 m/s, H = 20 m → 10 birlik
    T = 4.0
    tt = max(0.0, min(T, (t - 0.5) * 0.9))
    for i in range(int(tt) + 1):
        y = sc * (20 * i - 5 * i * i)
        cv.ring((-1.2 if i <= 2 else 1.2, y), GREY, 9, alpha=140)
    y = sc * (20 * tt - 5 * tt * tt)
    x = -1.2 if tt <= 2 else 1.2
    cv.dot((x, y), GOLD, 11)
    v = 20 - 10 * tt
    if abs(v) > 0.5:
        cv.arrow((x, y), (x, y + 0.12 * v), RED, 4, head=12)
    else:
        cv.text((x, y), "v = 0", TEAL, 18, True, dx=0, dy=-26)


def _fall6(cv, t):
    k = seg(t, 0.4, 1.2)
    cv.text((0, 11.5), "v₀ = 20 m/s", GOLD, 28, True, alpha=int(255 * k))
    k = seg(t, 1.4, 2.2)
    cv.text((0, 8.6), "H = v₀²/2g = 400/20 = 20 m", WHITE, 21, alpha=int(255 * k))
    k = seg(t, 2.8, 3.6)
    cv.text((0, 5.6), "t_{ko‘t} = v₀/g = 20/10 = 2 s", WHITE, 21, alpha=int(255 * k))
    k = seg(t, 4.2, 5.0)
    cv.text((0, 2.4), "Uchish vaqti: 2 · 2 = 4 s", TEAL, 21, True, alpha=int(255 * k))


ERKIN = Shablon(
    "erkin_tushish", "FIZIKA", "KINEMATIKA  /  ERKIN TUSHISH", "ERKIN TUSHISH",
    "Vertikal harakat va g tezlanish", "Havo qarshiligi hisobga olinmaydi  •  g = 10 m/s²", EV,
    bosqichlar=[
        Bosqich("Erkin tushish", "Faqat og‘irlik kuchi ta’sirida", "Tezlanish o‘zgarmas: g ≈ 9,8 m/s²",
                ("Havosiz muhitda barcha jismlar massasidan", "qat’i nazar bir xil tezlanish bilan tushadi."), _fall1),
        Bosqich("Tezlik", "v = gt", "Har sekundda tezlik 10 m/s ga ortadi",
                ("Tinch holatdan tushgan jism tezligi", "vaqtga to‘g‘ri proporsional."), _fall2),
        Bosqich("Tushish balandligi", "h = gt^2/2", "1 s → 5 m, 2 s → 20 m, 3 s → 45 m",
                ("Balandlik vaqtning kvadratiga proporsional:", "vaqt 2 marta ortsa, balandlik 4 marta ortadi."),
                _fall3),
        Bosqich("Vaqt va tezlik", "t = √(2h/g),  v = √(2gh)", "Balandlik berilgan masalalar uchun",
                ("45 m balandlikdan tushgan jism", "3 s da yerga 30 m/s tezlik bilan uriladi."), _fall4),
        Bosqich("Yuqoriga otilgan jism", "v = v_0 − gt", "Eng yuqori nuqtada tezlik nolga teng",
                ("Ko‘tarilish va tushish vaqtlari teng.", "Jism otilgan tezlik bilan qaytib tushadi."), _fall5),
        Bosqich("Ko‘tarilish balandligi", "H = v_0^2/2g,  t = v_0/g", "Yuqoriga otish masalalarining kaliti",
                ("20 m/s tezlik bilan otilgan jism 20 m ga", "ko‘tariladi va 4 s dan keyin qaytib tushadi."), _fall6),
    ])

# =================================================================== GORIZONTAL OTILGAN
OV = (-1.5, 13.5, -1.2, 11.5)


def _cliff(cv, h=9.0):
    cv.poly([(-1.5, 0), (0, 0), (0, h), (-1.5, h)], (60, 70, 92), 200)
    cv.line((0, 0), (13.5, 0), AXIS, 3)


def _traj_h(v0, h=9.0, g=1.0):
    # dunyo birligida: x = v0 t, y = h − g t²/2
    T = math.sqrt(2 * h / g)
    return T, (lambda s: v0 * s), (lambda s: h - g * s * s / 2)


def _hor1(cv, t):
    _cliff(cv)
    T, fx, fy = _traj_h(2.6)
    k = seg(t, 0.6, 4.6)
    cv.param(fx, fy, 0, T, GOLD, 4, prog=k)
    s = T * k
    cv.dot((fx(s), fy(s)), WHITE, 9)
    if k > 0.05:
        cv.line((fx(s), 0), (fx(s), fy(s)), TEAL, 2, dash=True)
        cv.line((0, fy(s)), (fx(s), fy(s)), BLUE, 2, dash=True)
    k2 = seg(t, 4.8, 5.6)
    if k2:
        cv.text((8, 9.6), "x = v₀t,   y = gt²/2", WHITE, 20, True, alpha=int(255 * k2))


def _hor2(cv, t):
    _cliff(cv)
    for v0, c in ((1.4, TEAL), (2.2, GOLD), (3.0, BLUE)):
        T, fx, fy = _traj_h(v0)
        cv.param(fx, fy, 0, T, c, 3, prog=seg(t, 0.6, 4.0))
    k = seg(t, 4.2, 5.0)
    if k:
        cv.text((8, 9.6), "Uchish vaqti bir xil!", TEAL, 22, True, alpha=int(255 * k))
        cv.text((8, 8.4), "h = 20 m  →  t = 2 s", WHITE, 19, alpha=int(255 * k))


def _hor3(cv, t):
    _cliff(cv)
    T, fx, fy = _traj_h(3.0)
    cv.param(fx, fy, 0, T, GOLD, 4, prog=seg(t, 0.5, 3.0))
    k = seg(t, 3.2, 4.0)
    if k:
        a = int(255 * k)
        L = fx(T)
        cv.arrow((0, -0.5), (L, -0.5), TEAL, 3, head=12, alpha=a)
        cv.text((L / 2, -0.5), "L", TEAL, 18, True, dy=-16, alpha=a)
    k = seg(t, 4.2, 5.0)
    if k:
        cv.text((8.2, 9.6), "v₀ = 15 m/s, h = 20 m", WHITE, 19, alpha=int(255 * k))
        cv.text((8.2, 8.3), "L = 15 · 2 = 30 m", GOLD, 22, True, alpha=int(255 * k))


def _hor4(cv, t):
    _cliff(cv)
    T, fx, fy = _traj_h(2.6)
    cv.param(fx, fy, 0, T, (120, 110, 80), 2)
    for i, s in enumerate((0.0, T * 0.45, T * 0.85)):
        k = seg(t, 0.6 + i * 1.3, 1.6 + i * 1.3)
        if not k:
            continue
        p = (fx(s), fy(s))
        cv.dot(p, WHITE, 7)
        cv.arrow(p, (p[0] + 2.2 * k, p[1]), BLUE, 3, head=11)
        if s > 0:
            cv.arrow(p, (p[0], p[1] - 0.6 * s * k), RED, 3, head=11)
    k = seg(t, 4.8, 5.6)
    if k:
        cv.text((9.4, 9.8), "v_x = v_0 — o‘zgarmas", BLUE, 18, True, alpha=int(255 * k))
        cv.text((9.4, 8.6), "v_y = gt — ortib boradi", RED, 18, True, alpha=int(255 * k))


def _hor5(cv, t):
    _cliff(cv)
    T, fx, fy = _traj_h(2.6)
    cv.param(fx, fy, 0, T, (120, 110, 80), 2)
    s = T * 0.7
    p = (fx(s), fy(s))
    vx, vy = 2.6, -s
    sc = 1.0
    k1 = seg(t, 0.6, 1.6)
    cv.dot(p, WHITE, 7)
    cv.arrow(p, (p[0] + vx * sc * k1, p[1]), BLUE, 3, head=11)
    k2 = seg(t, 1.6, 2.6)
    cv.arrow((p[0] + vx * sc, p[1]), (p[0] + vx * sc, p[1] + vy * sc * k2), RED, 3, head=11)
    k3 = seg(t, 2.8, 3.8)
    cv.arrow(p, (p[0] + vx * sc * k3, p[1] + vy * sc * k3), GOLD, 4, head=13)
    k4 = seg(t, 4.0, 4.8)
    if k4:
        cv.text((9.0, 9.6), "v = √(v₀² + g²t²)", GOLD, 22, True, alpha=int(255 * k4))


def _hor6(cv, t):
    _cliff(cv)
    for v0, c, lab in ((1.5, TEAL, "v₀"), (3.0, GOLD, "2v₀")):
        T, fx, fy = _traj_h(v0)
        k = seg(t, 0.6, 3.6)
        cv.param(fx, fy, 0, T, c, 4, prog=k)
        if k >= 1:
            cv.text((fx(T), 0), lab, c, 17, True, dy=-18)
    k = seg(t, 4.0, 4.8)
    if k:
        cv.text((8, 9.6), "y = gx² / 2v₀²", WHITE, 22, True, alpha=int(255 * k))


GORIZONTAL = Shablon(
    "gorizontal_otilgan", "FIZIKA", "KINEMATIKA  /  OTILGAN JISM", "GORIZONTAL OTILGAN JISM",
    "Ikki mustaqil harakatning yig‘indisi", "Havo qarshiligi hisobga olinmaydi  •  g = 10 m/s²", OV,
    bosqichlar=[
        Bosqich("Ikki harakat", "Gorizontal — tekis, vertikal — erkin tushish", "x = v_0t,   y = gt^2/2",
                ("Gorizontal tezlik o‘zgarmaydi,", "vertikal bo‘yicha jism erkin tushadi."), _hor1),
        Bosqich("Uchish vaqti", "t = √(2h/g)", "Faqat balandlikka bog‘liq!",
                ("Boshlang‘ich tezlik qanday bo‘lmasin,", "bir balandlikdan otilgan jismlar bir vaqtda tushadi."),
                _hor2),
        Bosqich("Uchish uzoqligi", "L = v_0t = v_0√(2h/g)", "Uzoqlik tezlikka to‘g‘ri proporsional",
                ("20 m balandlikdan 15 m/s tezlik bilan", "otilgan jism 30 m uzoqqa tushadi."), _hor3),
        Bosqich("Tezlik tashkil etuvchilari", "v_x = v_0,   v_y = gt", "Gorizontal tashkil etuvchi o‘zgarmaydi",
                ("Vertikal tashkil etuvchi har sekundda", "10 m/s ga ortadi."), _hor4),
        Bosqich("Tezlik moduli", "v = √(v_0^2 + g^2t^2)", "Tezlik vektori traektoriyaga urinma",
                ("Pifagor teoremasi: v² = vₓ² + v_y².", "Tushish paytida tezlik eng katta bo‘ladi."), _hor5),
        Bosqich("Traektoriya", "y = gx^2 / 2v_0^2 — parabola", "v_0 ortsa, parabola yoyiladi",
                ("Tezlik 2 marta ortsa, uchish uzoqligi", "ham 2 marta ortadi."), _hor6),
    ])

# =================================================================== QIYA OTILGAN
QV = (-1.2, 13.0, -1.6, 9.0)


def _proj(v0, a_deg, g=1.0):
    a = math.radians(a_deg)
    T = 2 * v0 * math.sin(a) / g
    return T, (lambda s: v0 * math.cos(a) * s), (lambda s: v0 * math.sin(a) * s - g * s * s / 2)


V0Q = 3.4


def _ground(cv):
    cv.line((-1.2, 0), (13, 0), AXIS, 3)


def _q1(cv, t):
    _ground(cv)
    a = math.radians(40)
    L = 5.2
    k = seg(t, 0.5, 1.6)
    cv.arrow((0, 0), (L * math.cos(a) * k, L * math.sin(a) * k), GOLD, 4, head=14)
    k2 = seg(t, 1.8, 2.8)
    cv.arrow((0, 0), (L * math.cos(a) * k2, 0), BLUE, 3, head=12)
    k3 = seg(t, 2.8, 3.8)
    cv.arrow((0, 0), (0, L * math.sin(a) * k3), RED, 3, head=12)
    k4 = seg(t, 3.8, 4.6)
    if k4:
        A = int(255 * k4)
        cv.line((L * math.cos(a), 0), (L * math.cos(a), L * math.sin(a)), GREY, 2, dash=True, alpha=A)
        cv.line((0, L * math.sin(a)), (L * math.cos(a), L * math.sin(a)), GREY, 2, dash=True, alpha=A)
        cv.text((1.2, 0.45), "α", WHITE, 20, True, alpha=A)
        cv.text((L * math.cos(a), 0), "v₀cosα", BLUE, 17, True, dy=18, alpha=A)
        cv.text((0, L * math.sin(a)), "v₀sinα", RED, 17, True, dx=50, dy=-14, alpha=A)
        cv.text((L * math.cos(a), L * math.sin(a)), "v₀", GOLD, 19, True, dx=14, dy=-16, alpha=A)


def _q2(cv, t):
    _ground(cv)
    T, fx, fy = _proj(V0Q, 55)
    k = seg(t, 0.5, 3.5)
    cv.param(fx, fy, 0, T / 2, GOLD, 4, prog=k)
    s = T / 2 * k
    cv.dot((fx(s), fy(s)), WHITE, 8)
    k2 = seg(t, 3.7, 4.5)
    if k2:
        p = (fx(T / 2), fy(T / 2))
        cv.arrow(p, (p[0] + 1.8, p[1]), BLUE, 3, head=11)
        cv.text(p, "v_y = 0", TEAL, 18, True, dy=-26, alpha=int(255 * k2))


def _q3(cv, t):
    _ground(cv)
    T, fx, fy = _proj(V0Q, 55)
    cv.param(fx, fy, 0, T, GOLD, 4, prog=seg(t, 0.5, 3.4))
    k = seg(t, 3.6, 4.4)
    if k:
        A = int(255 * k)
        p = (fx(T / 2), fy(T / 2))
        cv.line((p[0], 0), p, TEAL, 3, dash=True, alpha=A)
        cv.text((p[0], p[1] / 2), "H", TEAL, 22, True, dx=18, alpha=A)
        cv.text((9.6, 7.6), "v₀ = 20 m/s, α = 30°", WHITE, 18, alpha=A)
        cv.text((9.6, 6.6), "H = 400 · 0,25 / 20 = 5 m", GOLD, 18, True, alpha=A)


def _q4(cv, t):
    _ground(cv)
    T, fx, fy = _proj(V0Q, 45)
    cv.param(fx, fy, 0, T, GOLD, 4, prog=seg(t, 0.5, 3.4))
    k = seg(t, 3.6, 4.4)
    if k:
        A = int(255 * k)
        L = fx(T)
        cv.arrow((0, -0.6), (L, -0.6), TEAL, 3, head=12, alpha=A)
        cv.text((L / 2, -0.6), "L", TEAL, 18, True, dy=-16, alpha=A)
        cv.text((9.4, 7.6), "v₀ = 20 m/s, α = 45°", WHITE, 18, alpha=A)
        cv.text((9.4, 6.6), "L = 400 · 1 / 10 = 40 m", GOLD, 18, True, alpha=A)


def _q5(cv, t):
    _ground(cv)
    for i, (ang, c) in enumerate(((30, TEAL), (45, GOLD), (60, BLUE))):
        T, fx, fy = _proj(V0Q, ang)
        k = seg(t, 0.5 + i * 1.2, 1.8 + i * 1.2)
        cv.param(fx, fy, 0, T, c, 4 if ang == 45 else 3, prog=k)
        if k >= 1:
            cv.text((fx(T / 2), fy(T / 2)), f"{ang}°", c, 17, True, dy=-18)


def _q6(cv, t):
    _ground(cv)
    T, fx, fy = _proj(V0Q, 55)
    cv.param(fx, fy, 0, T, (120, 110, 80), 2)
    k = seg(t, 0.5, 4.0)
    s = T * k
    p = (fx(s), fy(s))
    cv.dot(p, WHITE, 8)
    a = math.radians(55)
    vx, vy = V0Q * math.cos(a), V0Q * math.sin(a) - s
    cv.arrow(p, (p[0] + vx * 0.8, p[1]), BLUE, 3, head=11)
    if abs(vy) > 0.05:
        cv.arrow(p, (p[0], p[1] + vy * 0.8), RED, 3, head=11)
    k2 = seg(t, 4.3, 5.1)
    if k2:
        cv.text((9.4, 8.0), "T = 2v₀sinα / g", GOLD, 21, True, alpha=int(255 * k2))


QIYA = Shablon(
    "qiya_otilgan", "FIZIKA", "KINEMATIKA  /  OTILGAN JISM", "QIYA OTILGAN JISM",
    "Gorizontga burchak ostida otilgan jism", "Havo qarshiligi hisobga olinmaydi  •  g = 10 m/s²", QV,
    bosqichlar=[
        Bosqich("Tezlikni ajratamiz", "v_{0x} = v_0cosα,   v_{0y} = v_0sinα", "Ikki mustaqil harakat",
                ("Gorizontal bo‘yicha — tekis harakat,", "vertikal bo‘yicha — yuqoriga otilgan jism."), _q1),
        Bosqich("Ko‘tarilish vaqti", "t = v_0sinα / g", "Eng yuqori nuqtada v_y = 0",
                ("Yuqori nuqtada tezlik gorizontal", "va eng kichik bo‘ladi: v = v₀cosα."), _q2),
        Bosqich("Maksimal balandlik", "H = v_0^2sin^2α / 2g", "Burchak ortsa, balandlik ortadi",
                ("20 m/s tezlik bilan 30° ostida otilgan", "jism 5 m balandlikka ko‘tariladi."), _q3),
        Bosqich("Uchish uzoqligi", "L = v_0^2 sin2α / g", "sin2α eng katta qiymati — 1",
                ("20 m/s tezlik bilan 45° ostida otilgan", "jism 40 m uzoqqa tushadi."), _q4),
        Bosqich("Eng uzoq — 45° da", "L_{max} = v_0^2 / g", "30° va 60° da uzoqlik bir xil",
                ("α va 90° − α burchaklarda uzoqlik teng,", "chunki sin2α qiymatlari teng."), _q5),
        Bosqich("Umumiy uchish vaqti", "T = 2v_0sinα / g", "Ko‘tarilish va tushish vaqtlari teng",
                ("Gorizontal tezlik butun uchish davomida", "o‘zgarmaydi: vₓ = v₀cosα."), _q6),
    ])

SHABLONLAR = [YIG, SOCH, TEKIS, TEZLANUVCHAN, ERKIN, GORIZONTAL, QIYA]
