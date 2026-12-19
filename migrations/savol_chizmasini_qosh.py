# -*- coding: utf-8 -*-
"""Matnda so'z bilan tasvirlangan joylashuvga CHIZMA qo'shadi.

NEGA. Bankda chizmaga HAVOLA qilib turib chizmasi yo'q savol yo'q --
manbadan hech narsa tushib qolmagan (tekshirildi, 2026-09-05). Lekin
bir qator savol geometrik joylashuvni faqat so'z bilan aytadi:
«A, C va D nuqtalar bitta gorizontal to'g'ri chiziqda yotadi, B nuqta
esa C ning ustida». O'quvchi buni o'qib tasavvur qila olmaydi.

TO'QIMA EMAS. Har chizma AYNAN savol matnida aytilgan narsani
chizadi: berilgan uzunliklar, yo'nalishlar va nuqta nomlari. Bitta
ham yangi son yoki shart qo'shilmagan -- matn nima desa, o'sha.

Chizma `\\shakl{...}` ichida, savol matnidan keyin, variantlar
jadvalidan OLDIN qo'yiladi -- bankdagi mavjud chizmali savollar
(masalan 23869) bilan bir xil joyda.

    venv/Scripts/python.exe migrations/savol_chizmasini_qosh.py --quruq
    venv/Scripts/python.exe migrations/savol_chizmasini_qosh.py
"""
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Umumiy boshlanish: `x`/`y` mm da, o'q uslubi bankdagi 23869 bilan
# bir xil.
BOSH = r"\begin{tikzpicture}[>=latex, x=1mm, y=1mm, font=\scriptsize]"
OXIR = r"\end{tikzpicture}"


def _siniq(nuqtalar, yorliqlar, olcham, kochish=None):
    """Siniq chiziqli traektoriya: nuqtalar, nomlar, tomon uzunliklari.

    `nuqtalar` -- [(x, y), ...] mm da;
    `yorliqlar` -- [(nom, joylashuv), ...] har nuqta uchun;
    `olcham`  -- [(x, y, matn, joylashuv), ...] tomon yozuvlari;
    `kochish` -- (i, j) ko'chish vektori chiziladigan nuqta indekslari.
    """
    s = [BOSH]
    yol = " -- ".join("(%g,%g)" % p for p in nuqtalar)
    if kochish:
        i, j = kochish
        s.append(r"\draw[gray!70, dashed, ->, line width=0.6pt] "
                 "(%g,%g) -- (%g,%g);" % (nuqtalar[i] + nuqtalar[j]))
    s.append(r"\draw[very thick, ->] " + yol + ";")
    for (x, y), (nom, joy) in zip(nuqtalar, yorliqlar):
        s.append(r"\fill (%g,%g) circle (0.7mm) node[%s] {%s};"
                 % (x, y, joy, nom))
    for x, y, matn, joy in olcham:
        s.append(r"\node[%s, gray!60!black] at (%g,%g) {%s};"
                 % (joy, x, y, matn))
    s.append(OXIR)
    return "\n".join(s)


# ── Chizmalar ────────────────────────────────────────────────────
# Har biri savol matnidan bevosita o'qiladi.

CHIZMA = {}

# 40124 va 36791 -- bir xil joylashuv. AB=5, BC=4, CD=3; A, C, D bitta
# gorizontalda, B esa C ning ustida. BC vertikal 4 bo'lgani uchun
# AC gorizontal = 3 (Pifagor: 5-4-3).
_ABCD_TIK = _siniq(
    nuqtalar=[(0, 0), (24, 32), (24, 0), (48, 0)],
    yorliqlar=[("A", "below left"), ("B", "above"),
               ("C", "below"), ("D", "below right")],
    olcham=[(9, 18, "$5$ m", "above left"),
            (26, 16, "$4$ m", "right"),
            (36, -1, "$3$ m", "below")])
CHIZMA[40124] = _ABCD_TIK
CHIZMA[36791] = _ABCD_TIK

# 40111 -- A dan B ga vertikal yuqoriga 5 m, B dan C ga gorizontal
# o'ngga 6 m, C dan D ga vertikal yuqoriga 3 m.
CHIZMA[40111] = _siniq(
    nuqtalar=[(0, 0), (0, 25), (30, 25), (30, 40)],
    yorliqlar=[("A", "below"), ("B", "left"),
               ("C", "below right"), ("D", "above")],
    olcham=[(-1, 12, "$5$ m", "left"),
            (15, 26, "$6$ m", "above"),
            (31, 33, "$3$ m", "right")])

# 40123 -- ABCDKM: AB=10 o'ngga, BC=4 pastga, CD=6 chapga,
# DK=3 pastga, KM=4 chapga.
CHIZMA[40123] = _siniq(
    nuqtalar=[(0, 0), (40, 0), (40, -16), (16, -16), (16, -28), (0, -28)],
    yorliqlar=[("A", "above left"), ("B", "above right"),
               ("C", "right"), ("D", "above left"),
               ("K", "right"), ("M", "below left")],
    olcham=[(20, 1, "$10$ m", "above"),
            (41, -8, "$4$ m", "right"),
            (28, -15, "$6$ m", "above"),
            (17, -22, "$3$ m", "right"),
            (8, -29, "$4$ m", "below")])

# 40112 -- tomoni a bo'lgan ABCD kvadrat, A dan B va C orqali D ga.
CHIZMA[40112] = _siniq(
    nuqtalar=[(0, 0), (0, 30), (30, 30), (30, 0)],
    yorliqlar=[("A", "below left"), ("B", "above left"),
               ("C", "above right"), ("D", "below right")],
    olcham=[(-1, 15, "$a$", "left"), (15, 31, "$a$", "above"),
            (31, 15, "$a$", "right")],
    kochish=(0, 3))

# 40121 -- xuddi shu, tomoni 5 m.
CHIZMA[40121] = _siniq(
    nuqtalar=[(0, 0), (0, 30), (30, 30), (30, 0)],
    yorliqlar=[("A", "below left"), ("B", "above left"),
               ("C", "above right"), ("D", "below right")],
    olcham=[(-1, 15, "$5$ m", "left"), (15, 31, "$5$ m", "above"),
            (31, 15, "$5$ m", "right")],
    kochish=(0, 3))

# 40061 -- Ox o'qi: A(-10) dan AC diametrli yarim aylana bo'ylab
# C(10) ga, so'ng o'q bo'ylab B(40) ga.
CHIZMA[40061] = "\n".join([
    BOSH,
    r"\draw[->] (-30,0) -- (72,0) node[below right] {$x$, m};",
    r"\foreach \x/\lb in {-20/{$-10$}, 20/{$10$}, 60/{$40$}}"
    r" {\draw (\x,1) -- (\x,-1) node[below] {\lb};}",
    r"\node[below left] at (0,0) {$0$};",
    r"\draw[very thick, ->] (-20,0) arc (180:0:20mm);",
    r"\draw[very thick, ->] (20,0) -- (60,0);",
    r"\fill (-20,0) circle (0.7mm) node[above left] {A};",
    r"\fill (20,0) circle (0.7mm) node[above right] {C};",
    r"\fill (60,0) circle (0.7mm) node[above] {B};",
    r"\node[gray!60!black] at (0,24) {yarim aylana};",
    OXIR])

# 36932 -- K(x=-10) va L(x=40) nuqtalari x o'qida.
CHIZMA[36932] = "\n".join([
    BOSH,
    r"\draw[->] (-30,0) -- (66,0) node[below right] {$x$, m};",
    r"\foreach \x/\lb in {-20/{$-10$}, 0/{$0$}, 40/{$40$}}"
    r" {\draw (\x,1) -- (\x,-1) node[below] {\lb};}",
    r"\draw[very thick, ->] (-20,6) -- (40,6);",
    r"\fill (-20,0) circle (0.7mm) node[above] {K};",
    r"\fill (40,0) circle (0.7mm) node[above] {L};",
    r"\node[gray!60!black, above] at (10,6) {$5$ s};",
    OXIR])

# 36923 -- A(x=-8), O(x=0), B(x=4). Ikkalasi ham O ga bir xil
# vaqtda yetib keladi.
CHIZMA[36923] = "\n".join([
    BOSH,
    r"\draw[->] (-40,0) -- (36,0) node[below right] {$x$, m};",
    r"\foreach \x/\lb in {-32/{$-8$}, 0/{$0$}, 16/{$4$}}"
    r" {\draw (\x,1) -- (\x,-1) node[below] {\lb};}",
    r"\fill (-32,0) circle (0.7mm) node[above] {A};",
    r"\fill (0,0) circle (0.7mm) node[above left] {O};",
    r"\fill (16,0) circle (0.7mm) node[above] {B};",
    r"\draw[very thick, ->] (-30,7) -- (-2,7);",
    r"\draw[very thick, ->] (14,7) -- (2,7);",
    OXIR])

# 40107 -- gorizontga 60 gradus burchak ostida harakatlanib
# 3000 m balandlikka ko'tarildi.
CHIZMA[40107] = "\n".join([
    BOSH,
    r"\draw[->] (0,0) -- (60,0) node[below right] {gorizont};",
    r"\draw[very thick, ->] (0,0) -- (23,40);",
    r"\draw[dashed, gray!70] (23,40) -- (23,0);",
    r"\draw[gray!60!black] (10,0) arc (0:60:10mm);",
    r"\node[gray!60!black] at (14,5) {$60^{\circ}$};",
    r"\node[right, gray!60!black] at (24,20) {$3000$ m};",
    r"\node[below, gray!60!black] at (12,-4) {ko'chishning "
    r"gorizontal qismi};",
    OXIR])


# ── Shkiv va g'ildirak uzatmalari ────────────────────────────────

def _tasma(r1, r2, nom1, nom2, izoh):
    """Tasma bilan bog'langan ikki shkiv. Radiuslar mm da."""
    d = r1 + r2 + 24          # markazlar orasi
    return "\n".join([
        BOSH,
        r"\draw[thick] (0,0) circle (%gmm);" % r1,
        r"\draw[thick] (%g,0) circle (%gmm);" % (d, r2),
        r"\draw[gray!70, line width=0.8pt] (0,%g) -- (%g,%g);"
        % (r1, d, r2),
        r"\draw[gray!70, line width=0.8pt] (0,%g) -- (%g,%g);"
        % (-r1, d, -r2),
        r"\fill (0,0) circle (0.6mm);",
        r"\fill (%g,0) circle (0.6mm);" % d,
        r"\draw[->, gray!60!black] (0,0) -- (0,%g)"
        r" node[midway, left] {%s};" % (r1, nom1),
        r"\draw[->, gray!60!black] (%g,0) -- (%g,%g)"
        r" node[midway, right] {%s};" % (d, d, r2, nom2),
        r"\node[below, gray!60!black] at (%g,%g) {%s};"
        % (d / 2, -r1 - 6, izoh),
        OXIR])


# 34207 -- tasma orqali biriktirilgan ikki shkiv, R = 10 va 15 cm.
CHIZMA[34207] = _tasma(12, 18, "$R_{1}$", "$R_{2}$",
                       "tasma: chetki nuqtalar tezligi bir xil")
# 34212 -- xuddi shu joylashuv (R = 10 va 15 cm).
CHIZMA[34212] = CHIZMA[34207]
# 34230 -- tasmali uzatma, R = 6 va 7,5 cm.
CHIZMA[34230] = _tasma(12, 15, "$R_{1}$", "$R_{2}$",
                       "tasma: chetki nuqtalar tezligi bir xil")
# 34223 -- tasmali uzatma, radiuslar 20 va 10 cm (I va II g'ildirak).
CHIZMA[34223] = _tasma(20, 10, "$R_{\\mathrm{I}}$",
                       "$R_{\\mathrm{II}}$",
                       "tasmali uzatma")
# 34227 -- uchta g'ildirak bir tasma bilan: 20, 15, 25 cm.
CHIZMA[34227] = "\n".join([
    BOSH,
    r"\draw[thick] (0,0) circle (16mm);",
    r"\draw[thick] (46,0) circle (12mm);",
    r"\draw[thick] (92,0) circle (20mm);",
    r"\draw[gray!70, line width=0.8pt] (0,16) -- (46,12);",
    r"\draw[gray!70, line width=0.8pt] (46,12) -- (92,20);",
    r"\draw[gray!70, line width=0.8pt] (0,-16) -- (46,-12);",
    r"\draw[gray!70, line width=0.8pt] (46,-12) -- (92,-20);",
    r"\foreach \x in {0,46,92} {\fill (\x,0) circle (0.6mm);}",
    r"\node[below] at (0,-18) {$20$ cm};",
    r"\node[below] at (46,-14) {$15$ cm};",
    r"\node[below] at (92,-22) {$25$ cm};",
    r"\node[above, gray!60!black] at (46,22)"
    r" {bitta tasma: chetki nuqtalar tezligi bir xil};",
    OXIR])
# 34233 -- umumiy o'qqa mahkamlangan ikki shkiv.
CHIZMA[34233] = "\n".join([
    BOSH,
    r"\draw[thick] (0,0) circle (24mm);",
    r"\draw[thick] (0,0) circle (6mm);",
    r"\fill (0,0) circle (0.6mm);",
    r"\draw[->, gray!60!black] (0,0) -- (17,17)"
    r" node[midway, above left] {$R_{2}$};",
    r"\draw[->, gray!60!black] (0,0) -- (-6,0)"
    r" node[midway, below] {$R_{1}$};",
    r"\node[below, gray!60!black] at (0,-27)"
    r" {umumiy o'q: burchak tezlik bir xil};",
    OXIR])

# 36881 -- traktor burilishi: massa markazi R = 10 m yoyda,
# g'ildiraklar orasi d = 2 m.
CHIZMA[36881] = "\n".join([
    BOSH,
    r"\draw[gray!55, dashed] (0,0) arc (-90:-40:40mm);",
    r"\draw[gray!55, dashed] (0,4) arc (-90:-40:44mm);",
    r"\draw[gray!55, dashed] (0,-4) arc (-90:-40:36mm);",
    r"\fill (0,0) circle (0.7mm) node[below] {massa markazi};",
    r"\draw[thick] (0,4) -- (0,-4);",
    r"\fill (0,4) circle (0.6mm);",
    r"\fill (0,-4) circle (0.6mm);",
    r"\node[left] at (-1,4) {tashqi};",
    r"\node[left] at (-1,-4) {ichki};",
    r"\node[right, gray!60!black] at (1,0) {$d=2$ m};",
    r"\node[above right, gray!60!black] at (26,14) {$R=10$ m};",
    OXIR])

# 35747 -- tekis tezlanuvchan poezd polidagi yuk.
CHIZMA[35747] = "\n".join([
    BOSH,
    r"\draw[gray!70, line width=0.8pt] (-6,0) -- (60,0);",
    r"\draw[fill=gray!12] (16,0) rectangle (34,12);",
    r"\node at (25,6) {yuk};",
    r"\draw[->, thick] (25,6) -- (52,6) node[right] {harakat};",
    r"\draw[->, gray!60!black] (34,12) -- (48,20)"
    r" node[right] {yuqoriga qiya};",
    r"\draw[->, gray!60!black] (34,3) -- (48,3) node[right] {gorizontal};",
    r"\draw[->, gray!60!black] (0,18) -- (12,18)"
    r" node[right] {$\vec a$ (poezd)};",
    OXIR])

# 30629 -- ketma-ket ulangan uchta bir xil prujina.
CHIZMA[30629] = "\n".join([
    BOSH,
    r"\draw[thick] (-14,0) -- (14,0);",
    r"\foreach \x in {-12,-8,-4,0,4,8}"
    r" {\draw[gray!70] (\x,0) -- (\x-3,4);}",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (0,0) -- (0,-14);",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (0,-14) -- (0,-28);",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (0,-28) -- (0,-42);",
    r"\foreach \y in {-14,-28} {\fill (0,\y) circle (0.6mm);}",
    r"\draw[->, thick] (0,-42) -- (0,-54) node[below] {$F$};",
    r"\node[right, gray!60!black] at (4,-21)"
    r" {ketma-ket: kuch bir xil, cho'zilishlar qo'shiladi};",
    OXIR])

# 30642 -- ketma-ket va parallel ulanish yonma-yon.
CHIZMA[30642] = "\n".join([
    BOSH,
    r"\draw[thick] (-12,0) -- (12,0);",
    r"\foreach \x in {-10,-6,-2,2,6}"
    r" {\draw[gray!70] (\x,0) -- (\x-3,4);}",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (0,0) -- (0,-16);",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (0,-16) -- (0,-32);",
    r"\fill (0,-16) circle (0.6mm);",
    r"\draw[->, thick] (0,-32) -- (0,-42);",
    r"\node[below] at (0,-44) {ketma-ket $k_{\mathrm{k}}$};",
    r"\draw[thick] (48,0) -- (76,0);",
    r"\foreach \x in {50,54,58,62,66,70}"
    r" {\draw[gray!70] (\x,0) -- (\x-3,4);}",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (56,0) -- (56,-20);",
    r"\draw[decorate, decoration={coil, aspect=0.6,"
    r" segment length=1.6mm, amplitude=1.4mm}, thick]"
    r" (68,0) -- (68,-20);",
    r"\draw[thick] (52,-20) -- (72,-20);",
    r"\draw[->, thick] (62,-20) -- (62,-32);",
    r"\node[below] at (62,-44) {parallel $k_{\mathrm{p}}$};",
    OXIR])

# 33744 -- dron 135 m balandlikda, vertikalga nisbatan 45 va 53
# gradus ostida ko'rindi.
CHIZMA[33744] = "\n".join([
    BOSH,
    r"\draw[gray!70, line width=0.8pt] (-4,0) -- (74,0);",
    r"\draw[dashed, gray!70] (0,0) -- (0,40);",
    r"\draw[very thick, ->] (26,40) -- (52,40);",
    r"\draw (0,0) -- (26,40);",
    r"\draw (0,0) -- (52,40);",
    r"\fill (0,0) circle (0.7mm) node[below left] {kuzatuvchi};",
    r"\fill (26,40) circle (0.7mm);",
    r"\fill (52,40) circle (0.7mm);",
    r"\node[above] at (26,41) {dron};",
    r"\node[left, gray!60!black] at (-1,20) {$135$ m};",
    r"\node[gray!60!black] at (6,16) {$45^{\circ}$};",
    r"\node[gray!60!black] at (15,11) {$53^{\circ}$};",
    r"\node[above, gray!60!black] at (39,41) {$6$ s};",
    OXIR])

# 35576 -- bir nuqtadan bir xil tezlik bilan biri vertikal,
# ikkinchisi gorizontga 30 gradus ostida otildi.
CHIZMA[35576] = "\n".join([
    BOSH,
    r"\draw[gray!70, line width=0.8pt] (-6,0) -- (54,0);",
    r"\draw[very thick, ->] (0,0) -- (0,40) node[above] {vertikal};",
    r"\draw[very thick, ->] (0,0) -- (35,20)"
    r" node[right] {$30^{\circ}$ ostida};",
    r"\draw[gray!60!black] (12,0) arc (0:30:12mm);",
    r"\node[gray!60!black] at (16,4) {$30^{\circ}$};",
    r"\fill (0,0) circle (0.7mm);",
    r"\node[below left, gray!60!black] at (0,0)"
    r" {ikkalasi $v_{0}=10$ m/s};",
    OXIR])


#  ── GRAFIKLI SAVOLLAR (21-50 bo'lim, 06.09.2026) ──────────────
#  Matn grafikni SO'Z bilan tasvirlaydi («kuch 0 dan chiziqli ortib,
#  3 s da 12 N ga yetadi»). Grafik chizilmasa savol o'qiladi, lekin
#  ko'rinmaydi. Quyidagi to'rt chizma matndagi sonlarni AYNAN
#  takrorlaydi -- bitta ham yangi son qo'shilmagan.

# 36328 -- F(t): (0;0) dan (3 s; 12 N) gacha chiziqli.
CHIZMA[36328] = "\n".join([
    BOSH,
    r"\draw[->, gray!70] (0,0) -- (68,0) node[below right] {$t$, s};",
    r"\draw[->, gray!70] (0,0) -- (0,44) node[above left] {$F$, N};",
    r"\draw[very thick] (0,0) -- (60,36);",
    r"\draw[dashed, gray!60] (60,0) -- (60,36) -- (0,36);",
    r"\foreach \x/\n in {20/1, 40/2, 60/3}"
    r" {\draw[gray!70] (\x,0) -- (\x,-1.5) node[below] {\n};}",
    r"\node[left] at (-1,36) {$12$};",
    r"\fill (60,36) circle (0.7mm);",
    OXIR])

# 38648 -- F(t): 0-2 s da o'zgarmas 5 N, 2-4 s da 5 N dan 0 gacha.
CHIZMA[38648] = "\n".join([
    BOSH,
    r"\draw[->, gray!70] (0,0) -- (68,0) node[below right] {$t$, s};",
    r"\draw[->, gray!70] (0,0) -- (0,42) node[above left] {$F$, N};",
    r"\draw[very thick] (0,30) -- (30,30) -- (60,0);",
    r"\draw[dashed, gray!60] (0,30) -- (30,30) -- (30,0);",
    r"\foreach \x/\n in {15/1, 30/2, 45/3, 60/4}"
    r" {\draw[gray!70] (\x,0) -- (\x,-1.5) node[below] {\n};}",
    r"\node[left] at (-1,30) {$5$};",
    OXIR])

# 38705 -- F(x): 0-4 m da 0 dan 4 N, 4-6 m da 4 N dan 0,
# 6-7 m da 0 dan -4 N, 7-8 m da -4 N o'zgarmas.
CHIZMA[38705] = "\n".join([
    BOSH,
    r"\draw[->, gray!70] (0,0) -- (72,0) node[below right] {$x$, m};",
    r"\draw[->, gray!70] (0,-26) -- (0,30) node[above left] {$F$, N};",
    r"\draw[very thick] (0,0) -- (32,20) -- (48,0)"
    r" -- (56,-20) -- (64,-20);",
    r"\draw[dashed, gray!60] (0,20) -- (32,20);",
    r"\draw[dashed, gray!60] (0,-20) -- (56,-20);",
    r"\foreach \x/\n in {8/1, 16/2, 24/3, 32/4, 40/5, 48/6, 56/7, 64/8}"
    r" {\draw[gray!70] (\x,0) -- (\x,-1.5);}",
    r"\foreach \x/\n in {32/4, 48/6, 64/8}"
    r" {\node[below, font=\tiny] at (\x,-2) {\n};}",
    r"\node[left] at (-1,20) {$4$};",
    r"\node[left] at (-1,-20) {$-4$};",
    r"\fill (48,0) circle (0.7mm);",
    OXIR])

# 35914 -- Ek(v) parabolasi, v=3 m/s da Ek=27 J.
CHIZMA[35914] = "\n".join([
    BOSH,
    r"\draw[->, gray!70] (0,0) -- (62,0) node[below right] {$v$, m/s};",
    r"\draw[->, gray!70] (0,0) -- (0,44) node[above left]"
    r" {$E_{k}$, J};",
    r"\draw[very thick, domain=0:52, samples=40, smooth]"
    r" plot (\x, {0.0133*\x*\x});",
    r"\draw[dashed, gray!60] (45,0) -- (45,27) -- (0,27);",
    r"\fill (45,27) circle (0.7mm);",
    r"\foreach \x/\n in {15/1, 30/2, 45/3}"
    r" {\draw[gray!70] (\x,0) -- (\x,-1.5) node[below] {\n};}",
    r"\node[left] at (-1,27) {$27$};",
    OXIR])


def qosh(matn: str, chizma: str) -> str:
    """Chizmani savol matniga -- variantlar jadvalidan OLDIN qo'yadi."""
    belgi = "\\par\\medskip"
    joy = matn.find(belgi)
    parcha = "\\shakl{%s}\n" % chizma
    if joy < 0:
        # Variantlar jadvali topilmasa oxiriga qo'shiladi.
        return matn.rstrip() + "\n" + parcha
    return matn[:joy] + parcha + matn[joy:]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    yozildi = otkazildi = 0
    for savol_id, chizma in sorted(CHIZMA.items()):
        r = db.execute("SELECT latex_body FROM question_bank_v2 WHERE id=?",
                       (savol_id,)).fetchone()
        if r is None:
            print("!! bazada yo'q:", savol_id)
            continue
        matn = r["latex_body"] or ""
        if "tikzpicture" in matn:
            otkazildi += 1
            print("   %6d chizmasi bor, tegilmadi" % savol_id)
            continue
        yangi = qosh(matn, chizma)
        if not quruq:
            db.execute("UPDATE question_bank_v2 SET latex_body=? WHERE id=?",
                       (yangi, savol_id))
        yozildi += 1
        print("   %6d chizma qo'shildi" % savol_id)
    if not quruq:
        db.commit()
    print("\n%d chizma qo'shildi, %d o'tkazib yuborildi%s"
          % (yozildi, otkazildi, " (quruq)" if quruq else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
