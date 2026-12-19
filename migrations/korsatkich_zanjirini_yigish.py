# -*- coding: utf-8 -*-
"""Bo'linib ketgan ilmiy yozuv ko'rsatkichini bitta guruhga yig'adi.

NUQSON. Bank ko'chirilganda `10⁻¹²` kabi yozuvlarning ko'rsatkichi
bo'laklarga ajralib qolgan. Bir necha ko'rinishi bor:

    5,56·10⁻$^{1}^{2}$      ->  5,56·10$^{-12}$
    5·10$^{1}^{3}$          ->  5·10$^{13}$
    1,6·10⁻$^{1}$⁹          ->  1,6·10$^{-19}$
    9·10⁻$^{1}$$^{4}$       ->  9·10$^{-14}$
    9,1·10⁻³$^{1}$          ->  9,1·10$^{-31}$
    2·10⁻²$^{0}$            ->  2·10$^{-20}$
    $\\sqrt{1,78·10⁻^{1}^{2}}$ -> $\\sqrt{1,78·10^{-12}}$

`^{1}^{2}` LaTeX uchun «Double superscript» xatosi -- ya'ni bu satrlar
umuman terilmaydi.

YECHIM. Matn bo'ylab KO'RSATKICH ZANJIRI qidiriladi: uzluksiz turgan
yuqori indeks «atom»lari ketma-ketligi. Atom deb quyidagilar olinadi:

  * yuqori registr raqami (⁰..⁹) va ishorasi (⁻, ⁺);
  * `^{123}` yoki `^{-12}` shaklidagi guruh (FAQAT raqam va ishora);
  * `$` -- shovqin, o'tkazib yuboriladi (juftligi saqlanadi).

Zanjir kamida IKKI raqamli atomdan iborat bo'lsa VA ichida hech
bo'lmasa bitta `^{...}` shakli bo'lsa qayta yoziladi. Shu ikki shart
`10⁻⁶` (allaqachon to'g'ri) va yolg'iz `$^{2}$` (o'zgartirish shart
emas) larni chetlab o'tadi.

MATN/MATH. Zanjirdagi `$` lar juft bo'lgani uchun undan keyin math
holati o'zgarmaydi -- shuning uchun zanjirdan OLDINGI ekranlanmagan
`$` lar sanaladi: toq bo'lsa math ichidamiz va `^{-12}` yoziladi,
juft bo'lsa `$^{-12}$` yoziladi.

`tikzpicture` bloklari umuman tegilmaydi.
"""
import argparse
import re
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = "data/ai_ustoz.db"
MAYDON = ("latex_body", "stem_text", "options_json", "answer_explanation")

YUQORI = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
          "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
ISHORA = {"⁻": "-", "⁺": "+"}
GURUH = re.compile(r"\^\{([-+]?\d{1,4})\}")
CHIZMA = re.compile(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", re.S)
BOSHLANISH = re.compile(r"[$⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺^]")


def _zanjir(s, i):
    """`i` dan boshlangan zanjirni o'qiydi.

    Qaytaradi: (tugash indeksi, ko'rsatkich matni) yoki None.
    """
    j = i
    dollar = 0
    raqam = 0          # raqamli atomlar soni
    qavs = False       # `^{...}` shakli uchradimi
    bolaklar = []
    eng_yaxshi = None
    while j < len(s):
        ch = s[j]
        if ch == "$" and (j == 0 or s[j - 1] != "\\"):
            dollar += 1
            j += 1
        elif ch in ISHORA:
            # ishora faqat ko'rsatkich boshida ma'noli
            if bolaklar:
                break
            bolaklar.append(ISHORA[ch])
            j += 1
        elif ch in YUQORI:
            bolaklar.append(YUQORI[ch])
            raqam += 1
            j += 1
        else:
            m = GURUH.match(s, j)
            if not m:
                break
            bolaklar.append(m.group(1))
            raqam += 1
            qavs = True
            j = m.end()
        # tekshiruv HAR QADAMDAN keyin: `$` lar juftlashgan paytda
        # ham zanjir yakunlanishi mumkin (`$^{1}$$^{3}$`).
        if raqam >= 2 and qavs and dollar % 2 == 0:
            eng_yaxshi = (j, "".join(bolaklar))
    return eng_yaxshi


def _math_ichida(s, i):
    """`i` dan oldin nechta ekranlanmagan `$` borligini juftligi."""
    n = 0
    for k in range(i):
        if s[k] == "$" and (k == 0 or s[k - 1] != "\\"):
            n += 1
    return n % 2 == 1


def _tuzat(s):
    natija = []
    i = 0
    while i < len(s):
        if not BOSHLANISH.match(s, i):
            natija.append(s[i])
            i += 1
            continue
        top = _zanjir(s, i)
        if not top:
            natija.append(s[i])
            i += 1
            continue
        oxir, kors = top
        # ishorasiz `+` ni tashlab yuboramiz -- `10^{+12}` odatiy emas
        kors = kors[1:] if kors.startswith("+") else kors
        matn = "^{%s}" % kors
        natija.append(matn if _math_ichida(s, i) else "$%s$" % matn)
        i = oxir
    return "".join(natija)


# 34092 dagi oxirgi satr -- nuqsonni TAVSIFLOVCHI xizmat izohi. U
# buzuq matnni tirnoq ichida keltiradi; zanjir yig'uvchi uni
# `10^{20252324}` ga aylantirib qo'yadi. Tirnoq hech qanday ma'lumot
# bermaydi, shuning uchun jumla qisqartiriladi.
ISTISNO = [
    ("darajalar bitta qatorga yig'ilib ketgan "
     "(«10^{20}^{25}^{23}^{24}»), qo'lda tiklandi.",
     "darajalar bitta qatorga yig'ilib ketgan, qo'lda tiklandi."),
    # 32830: `Th₉$_{0}^{2}$²²` -- toriy-222 belgisi bo'lakka bo'linib
    # ketgan. Zanjir skaneri uni olmaydi: o'rtada INDEKS guruhi
    # (`_{0}`) turibdi, u esa ko'rsatkich atomi emas. Son shu
    # jumlaning o'zida yozilgan (Z=90, A=222), shuning uchun
    # standart yozuvga qaytariladi.
    ("Th₉$_{0}^{2}$²²", "$^{222}_{90}$Th"),
]


def tuzat(s):
    if not s:
        return s
    for eski, yangi in ISTISNO:
        s = s.replace(eski, yangi)
    bolak, oxir = [], 0
    for m in CHIZMA.finditer(s):
        bolak.append(_tuzat(s[oxir:m.start()]))
        bolak.append(m.group(0))
        oxir = m.end()
    bolak.append(_tuzat(s[oxir:]))
    return "".join(bolak)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="bazaga yozadi")
    p.add_argument("--baza", default=BAZA)
    a = p.parse_args()

    db = sqlite3.connect(a.baza)
    db.row_factory = sqlite3.Row
    qatorlar = db.execute(
        "SELECT q.id, %s FROM question_bank_v2 q "
        "JOIN method_types m ON m.id = q.method_type_id "
        "JOIN topics t ON t.id = m.topic_id "
        "WHERE t.subject_id = 4" % ", ".join("q." + x for x in MAYDON)
    ).fetchall()

    savol, maydon = 0, 0
    for r in qatorlar:
        yangi = {}
        for nom in MAYDON:
            eski = r[nom]
            chiq = tuzat(eski)
            if chiq != eski:
                yangi[nom] = chiq
        if not yangi:
            continue
        savol += 1
        maydon += len(yangi)
        if savol <= 8:
            nom = list(yangi)[0]
            print("  %6d %-18s %s" % (r["id"], nom, yangi[nom][:110]))
        if a.yoz:
            db.execute(
                "UPDATE question_bank_v2 SET %s WHERE id = ?"
                % ", ".join("%s = ?" % k for k in yangi),
                list(yangi.values()) + [r["id"]])
    if a.yoz:
        db.commit()
    print("%s: %d savol, %d maydon"
          % ("YOZILDI" if a.yoz else "SINOV", savol, maydon))


if __name__ == "__main__":
    main()
