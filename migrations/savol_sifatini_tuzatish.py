# -*- coding: utf-8 -*-
"""Test savollarining to'rtta sifat nuqsonini tuzatadi.

    python -m migrations.savol_sifatini_tuzatish --korish   (faqat ko'rsatadi)
    python -m migrations.savol_sifatini_tuzatish --yoz      (yozadi)
    python -m migrations.savol_sifatini_tuzatish --qaytar   (orqaga qaytaradi)

NEGA (05.09.2026, egasining topshirig'i: «botga matematika kirib birinchi
mavzu bo'yicha test ishlab tekshir»). Botni yurgizib ko'rilganda to'rtta
nuqson chiqdi:

1. VARIANTLAR ARALASHTIRILMAGAN. Bankka chiqarishda to'g'ri javob doim
   birinchi o'ringa (A) yozilgan: `tests` da `id 18636..30731` — 100 ta
   savol ketma-ket, hammasida javob A; `id 822..850` — yana 29 ta.
   170-mavzuda A 37% ni tashkil qilardi. O'quvchi doim A ni bossa,
   bu bloklarda hech narsa yechmasdan 100% oladi — o'lchov yolg'on
   bo'ladi. Bu 05.09.2026 dagi `darslik_variantlarini_aralashtir`
   bilan bir xil nuqson, lekin u faqat 49 ta tarix savoliga tegkan edi;
   bu yerda butun korpus tuzatiladi.

2. SAVOL MATNIDA LaTeX QOLDIG'I. Eski importlarda variantlar jadvali
   savol matnida ham qolib ketgan (`\\par\\medskip`, `\\noindent`,
   `\\begin{tabular}...`). Kartochka rasmi shu matnni chizadi, so'ng
   variantlarni yana chizadi — o'quvchi variantlarni IKKI MARTA
   ko'radi, ustiga «parmedskip», «noindentbegintabular@p0.45linewidth»
   degan axlat yozuv chiqadi, tugmalar esa 4 ta. `bank_to_bot.py` ni
   keyinchalik tuzatilgan, ya'ni bu faqat eski qatorlarda qolgan.

3. TAKRORIY VARIANT. Bir nechta savolda ikkita variant matni bir xil
   (masalan ID 1485 da «163 taga ortadi» ikki marta). Bunday savolning
   to'g'ri javobi yo'q — nashrdan chiqariladi, keyin qo'lda tuzatiladi.

4. TO'LIQSIZ VARIANT TO'PLAMI. Matematikada 18 ta savol A--F
   (moslashtirish) formatida: sherik topshiriqlar ko'rsatilmagani uchun
   o'quvchi nimani moslashtirishini bilmaydi. Fizikada 2 ta savolda
   variant kam (ID 20390 da C varianti «$2{,}86 3{,}05$» — ikkita
   variant qo'shilib ketgan). Bular ham nashrdan chiqariladi.

IKKI JOY BIRGA YANGILANADI. Faqat `tests` ni tuzatish yetmaydi:
`bank_to_bot.py` savolni istalgan payt bankdan qayta ko'chirishi mumkin
va eski tartib qaytib keladi. Shuning uchun avval `question_bank_v2`
(options_json + answer_key + latex_body) aralashtiriladi, so'ng botdagi
nusxa AYNAN `bank_to_bot` ning o'z funksiyalari bilan qaytadan
hosil qilinadi — ya'ni bot bilan bank hech qachon zid bo'lmaydi.

LaTeX SIFATI SAQLANADI. `latex_body` dagi jadval `options_json` dan
qayta yozilmaydi (u yerda matn soddalashtirilgan: `a^-4 + b^-6`), balki
mavjud katakchalar o'rin almashtiriladi — chiroyli LaTeX
(`$a^{-4}+b^{-6}$`) joyida qoladi.

ARALASHTIRILMAYDIGANLAR. O'rni muhim variantlar («yuqoridagilarning
barchasi», «hech qaysi», «hammasi») joyidan qo'zg'atilsa savol buziladi.
A--F (moslashtirish) savollarida harflar bir necha topshiriq uchun
umumiy. Takroriy matnli va to'liqsiz to'plamlar ham tegilmaydi — ular
baribir nashrdan chiqadi.

BARQAROR. Urug' — savolning `id` si, shuning uchun migratsiya ikki marta
yurgizilsa ham natija bir xil bo'ladi, lokal bilan serverda ham.

ORQAGA QAYTARISH. O'zgargan har bir qatorning eski holati
`savol_sifatini_tuzatish_qaytarish.json` ga saqlanadi; `--qaytar` aynan
o'sha holatni tiklaydi. Eski urinishlar (`test_attempts`) tegilmaydi:
ularda `is_correct` alohida saqlangan, ya'ni tarix buzilmaydi.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))

from tools.qbank.bank_to_bot import (  # noqa: E402
    savol_matni, tabular_ichi, variantlar as bot_variantlari, TABULAR, KATAK,
)

BAZA = ILDIZ / "data" / "ai_ustoz.db"
QAYTARISH = Path(__file__).with_name("savol_sifatini_tuzatish_qaytarish.json")

MATEMATIKA = 1
HARFLAR = ["A", "B", "C", "D", "E", "F"]

# Sahifa tartibi buyruqlari — matnga hech narsa qo'shmaydi.
TARTIB = re.compile(r"\\(?:par|medskip|smallskip|bigskip|noindent)\b")
BOSH_QATOR = re.compile(r"\n{3,}")

# O'rni muhim variantlar: aralashtirilsa savol ma'nosini yo'qotadi.
ORNI_MUHIM = re.compile(
    r"hammasi|barchasi|yuqoridagi|to'g'ri javob yo|javob yo'q|"
    r"hech qaysi|to'g'ri javob berilmagan|barcha javob",
    re.IGNORECASE)


# ── umumiy yordamchilar ────────────────────────────────────────
def matnni_tozala(matn: str) -> str:
    """Savol matnidan variantlar jadvali va tartib buyruqlarini oladi."""
    yangi = TABULAR.sub("", matn or "")
    yangi = TARTIB.sub("", yangi)
    return BOSH_QATOR.sub("\n\n", yangi).strip()


def xavfsizmi(matnlar: list[str]) -> bool:
    """Aralashtirsa bo'ladigan to'plammi?"""
    if not 4 <= len(matnlar) <= 5:
        return False                      # A--F va to'liqsizlar
    if len(set(matnlar)) != len(matnlar):
        return False                      # takroriy
    return not any(ORNI_MUHIM.search(m) for m in matnlar)


def almashtirish(urugh: int, n: int) -> list[int]:
    """`n` uzunlikdagi barqaror o'rin almashtirish (aynan emas)."""
    p = list(range(n))
    r = random.Random(urugh)
    for _ in range(20):
        r.shuffle(p)
        if p != list(range(n)):
            break
    return p


def jadvalni_qayta_yoz(latex_body: str, yangi: dict[str, str]) -> str:
    """`latex_body` dagi variantlar jadvalini yangi tartibda yozadi."""
    harflar = [h for h in HARFLAR if h in yangi]
    qatorlar = []
    for i in range(0, len(harflar), 2):
        qatorlar.append(" & ".join("%s) %s" % (h, yangi[h])
                                   for h in harflar[i:i + 2]))
    ichi = " \\\\[1.6ex]\n".join(qatorlar)
    # `\noindent` YOZILMAYDI: u `\begin{tabular}` dan oldin, ya'ni
    # almashtirilmaydigan qismda allaqachon turibdi. Qo'shilsa
    # `\noindent\noindent` bo'lib ketadi.
    jadval = ("\\begin{tabular}"
              "{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
              + ichi + "\n\\end{tabular}")
    # `lambda` — almashtiruvchi matnda `\p` kabi ketma-ketliklar bor.
    return TABULAR.sub(lambda _m: jadval, latex_body, count=1)


def jadval_variantlari(latex_body: str | None) -> dict[str, str]:
    """`latex_body` jadvalidan {harf: LaTeX matn}."""
    if not latex_body:
        return {}
    m = TABULAR.search(latex_body)
    if not m:
        return {}
    ich = tabular_ichi(m.group(0))
    if ich is None:
        return {}
    natija = {}
    for qator in re.split(r"\\\\(?:\[[^\]]*\])?", ich):
        for katak in qator.split("&"):
            k = KATAK.match(katak)
            if k and k.group(2).strip():
                natija[k.group(1)] = k.group(2).strip()
    return natija


# ── 1-bosqich: bank ────────────────────────────────────────────
def bank_rejasi(con) -> list[dict]:
    con.row_factory = sqlite3.Row
    reja = []
    for r in con.execute(
            "select id, options_json, answer_key, latex_body "
            "from question_bank_v2 "
            "where answer_kind = 'mcq' and options_json is not null "
            "and answer_key is not null"):
        try:
            eski = json.loads(r["options_json"])
        except (ValueError, TypeError):
            continue
        if not isinstance(eski, dict):
            continue
        harflar = [h for h in HARFLAR if h in eski]
        if r["answer_key"] not in harflar:
            continue
        matnlar = [str(eski[h]) for h in harflar]
        if not xavfsizmi(matnlar):
            continue

        p = almashtirish(r["id"], len(harflar))
        yangi = {harflar[i]: matnlar[p[i]] for i in range(len(harflar))}
        yangi_kalit = harflar[p.index(harflar.index(r["answer_key"]))]

        yangi_qator = {
            "options_json": json.dumps(yangi, ensure_ascii=False),
            "answer_key": yangi_kalit,
        }
        # LaTeX jadvali — bor bo'lsa AYNAN shu tartibda qayta yoziladi.
        jadval = jadval_variantlari(r["latex_body"])
        if set(jadval) == set(harflar):
            jm = [jadval[h] for h in harflar]
            yangi_jadval = {harflar[i]: jm[p[i]] for i in range(len(harflar))}
            yangi_qator["latex_body"] = jadvalni_qayta_yoz(
                r["latex_body"], yangi_jadval)

        reja.append({"id": r["id"], "yangi": yangi_qator,
                     "eski": {k: r[k] for k in yangi_qator}})
    return reja


# ── 2-bosqich: bot nusxasi ─────────────────────────────────────
def tests_rejasi(con, bank_yangi: dict[int, dict]) -> list[dict]:
    con.row_factory = sqlite3.Row
    reja = []
    for r in con.execute(
            "select t.id, tp.subject_id, t.source, t.question_text, "
            "t.options, t.correct_option_id, t.is_published "
            "from tests t join topics tp on tp.id = t.topic_id"):
        try:
            o = json.loads(r["options"]) if isinstance(r["options"], str) \
                else (r["options"] or [])
        except (ValueError, TypeError):
            o = []
        matnlar = [(x.get("text") or "").strip() for x in o]
        yangi, sabab = {}, []

        # (3) (4) — nashrdan chiqariladiganlar
        takroriy = len(set(matnlar)) != len(matnlar)
        toliqsiz = len(o) < 4
        moslashtirish = len(o) == 6 and r["subject_id"] == MATEMATIKA
        if (takroriy or toliqsiz or moslashtirish) and r["is_published"]:
            yangi["is_published"] = 0
            sabab.append("takroriy" if takroriy
                         else ("to'liqsiz" if toliqsiz else "A--F"))

        if not yangi:
            bank_id = None
            if (r["source"] or "").startswith("bank:"):
                try:
                    bank_id = int(r["source"].split(":", 1)[1])
                except ValueError:
                    bank_id = None
            b = bank_yangi.get(bank_id) if bank_id else None

            if b and "latex_body" in b:
                # Bankdan qaytadan hosil qilamiz — bot bilan bank bir xil.
                v = bot_variantlari(b["latex_body"], b["options_json"])
                if v:
                    yangi["options"] = json.dumps(v, ensure_ascii=False)
                    yangi["correct_option_id"] = b["answer_key"]
                    yangi["question_text"] = savol_matni(b["latex_body"])
                    sabab.append("bankdan")
            elif b:
                v = bot_variantlari(None, b["options_json"])
                if v:
                    yangi["options"] = json.dumps(v, ensure_ascii=False)
                    yangi["correct_option_id"] = b["answer_key"]
                    sabab.append("bankdan")
            elif xavfsizmi(matnlar):
                # Bankka bog'lanmagan (seed va boshqalar) — o'zicha.
                p = almashtirish(r["id"], len(o))
                harflar = [x["id"] for x in o]
                yv = [{"id": harflar[i], "text": o[p[i]]["text"]}
                      for i in range(len(o))]
                kalit_i = harflar.index(r["correct_option_id"])
                yangi["options"] = json.dumps(yv, ensure_ascii=False)
                yangi["correct_option_id"] = harflar[p.index(kalit_i)]
                sabab.append("aralash")

            # (2) matn qoldig'i — bankdan kelmagan qatorlar uchun
            if "question_text" not in yangi:
                toza = matnni_tozala(r["question_text"])
                if toza != (r["question_text"] or "").strip():
                    yangi["question_text"] = toza
                    sabab.append("matn")

        if yangi:
            reja.append({"id": r["id"], "subject_id": r["subject_id"],
                         "yangi": yangi, "sabab": sabab,
                         "eski": {k: r[k] for k in yangi}})
    return reja


# ── yozish / qaytarish ─────────────────────────────────────────
def hisobot(bank: list, tests: list) -> None:
    c = Counter()
    for x in tests:
        for s in x["sabab"]:
            c[s] += 1
    print("BANK (question_bank_v2): %d ta savol aralashtiriladi" % len(bank))
    print("BOT  (tests):            %d ta qator o'zgaradi" % len(tests))
    print("  bankdan qayta olinadi:  %d" % c["bankdan"])
    print("  o'zicha aralashadi:     %d" % c["aralash"])
    print("  matn tozalanadi:        %d" % c["matn"])
    print("  takroriy → nashrdan:    %d" % c["takroriy"])
    print("  to'liqsiz → nashrdan:   %d" % c["to'liqsiz"])
    print("  A--F → nashrdan:        %d" % c["A--F"])
    print("  fan bo'yicha: %s" % dict(Counter(x["subject_id"] for x in tests)))


def yoz(con, bank: list, tests: list) -> None:
    QAYTARISH.write_text(json.dumps({
        "question_bank_v2": [{"id": x["id"], "eski": x["eski"]} for x in bank],
        "tests": [{"id": x["id"], "eski": x["eski"]} for x in tests],
    }, ensure_ascii=False), encoding="utf-8")

    for jadval, reja in (("question_bank_v2", bank), ("tests", tests)):
        for x in reja:
            maydon = ", ".join("%s = ?" % k for k in x["yangi"])
            con.execute("update %s set %s where id = ?" % (jadval, maydon),
                        list(x["yangi"].values()) + [x["id"]])
    con.commit()
    print("Yozildi. Orqaga qaytarish fayli: %s"
          % QAYTARISH.relative_to(ILDIZ))


def qaytar(con) -> None:
    if not QAYTARISH.exists():
        raise SystemExit("Qaytarish fayli yo'q: %s" % QAYTARISH)
    saqlangan = json.loads(QAYTARISH.read_text(encoding="utf-8"))
    n = 0
    for jadval in ("question_bank_v2", "tests"):
        for x in saqlangan.get(jadval, []):
            maydon = ", ".join("%s = ?" % k for k in x["eski"])
            con.execute("update %s set %s where id = ?" % (jadval, maydon),
                        list(x["eski"].values()) + [x["id"]])
            n += 1
    con.commit()
    print("Qaytarildi: %d ta qator" % n)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--korish", action="store_true")
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--qaytar", action="store_true")
    a = p.parse_args()
    if not (a.korish or a.yoz or a.qaytar):
        p.error("--korish, --yoz yoki --qaytar bering")

    con = sqlite3.connect(BAZA)
    if a.qaytar:
        qaytar(con)
        return 0

    bank = bank_rejasi(con)
    bank_yangi = {x["id"]: x["yangi"] for x in bank}
    tests = tests_rejasi(con, bank_yangi)
    hisobot(bank, tests)
    if a.yoz:
        yoz(con, bank, tests)
    else:
        print("\n(faqat ko'rish — hech narsa yozilmadi)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
