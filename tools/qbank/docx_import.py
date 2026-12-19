# -*- coding: utf-8 -*-
"""Fizika mock DOCX importi: ledger, ijara va agent uchun qoralama.

Nega alohida modul: `store.py` ning `SOURCES` lug'ati PDF ga qurilgan va
`cmd_ledger_init` papkadagi HAR `*.pdf` ni ledgerga yozadi. Fizika mock
papkasida 18 ta PDF bor (1-22 seriya, keyingi to'lqin uchun) — ular
avtomatik ledgerga tushsa `gates.py --final` abadiy buzilardi.

Ledger birligi: `qbank_pages` qayta ishlatiladi, lekin DOCX da bet yo'q,
shuning uchun `page_no` = SAVOL RAQAMI (1-45), `source_kind='fizika_mock'`.
Shu tanlov tufayli `claim.py` ijarasi o'zgarishsiz ishlaydi.

Buyruqlar:
  ledger init              14 DOCX x 45 birlik + javob kalitlarini yuklaydi
  ledger status            qamrov holati
  savol <docx> <raqam>     bitta savolni agent uchun JSON qoralama qilib beradi
  kalitlar <docx>          hujjat ichidagi kalitni ko'rsatadi
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import docx_extract as D  # noqa: E402
import subject as S  # noqa: E402

DB_PATH = Path("data/ai_ustoz.db")
FIZIKA = 4
SOURCE_KIND = "fizika_mock"
# Word vaqtinchalik fayllari `~$` bilan boshlanadi — ular chetlab o'tiladi.
# Mock korpusida hamma fayl raqam bilan boshlanadi, «Fizika testlar» da esa
# yo'q (`Grafikli Masala.docx`), shuning uchun naqsh emas, filtr ishlatiladi.
NAQSH = "*.docx"

# Manba fayl nomi -> hisobotda ko'rinadigan qisqa nom.
# `store.SOURCE_BOOKS` ga qo'shiladi, shunda havola «Mock 07.04.2024, №36a»
# bo'lib chiqadi, «...docx, 36-bet, №36a» emas.
def kitob_nomi(yol: Path) -> str:
    nom = yol.stem
    # «4. Milliy sertifikat 07.04.2024 (j.b.)» -> «Mock 07.04.2024»
    nom = nom.split(". ", 1)[-1]
    nom = nom.replace("Milliy sertifikat", "Mock").replace(" (j.b.)", "")
    return " ".join(nom.split())


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=120000")
    return conn


def fayllar() -> list[Path]:
    natija: list[Path] = []
    for papka in S.docx_manbalari(FIZIKA):
        if not papka.exists():
            continue
        natija.extend(sorted(x for x in papka.rglob(NAQSH)
                             if not x.name.startswith("~$")))
    return natija


def nisbiy(yol: Path) -> str:
    """Loyihaga nisbiy yo'l — `source_pdf` shu shaklda saqlanadi.

    To'liq yo'l ishlatiladi, chunki `UNIQUE (source_pdf, source_page,
    source_number)` fanlararo to'qnashmasligi kerak.
    """
    return yol.relative_to(S.ILDIZ).as_posix()


# ─────────────────────────── ledger ───────────────────────────

def cmd_ledger_init() -> None:
    """Har DOCX uchun 45 birlik + javob kalitlarini yozadi."""
    conn = db()
    try:
        qoshildi = kalit_qatori = 0
        for yol in fayllar():
            manba = nisbiy(yol)
            savollar = D.savollar(yol)
            for q in savollar:
                conn.execute(
                    """INSERT OR IGNORE INTO qbank_pages
                           (source_pdf, page_no, source_kind, status)
                       VALUES (?,?,?, 'pending')""",
                    (manba, q["raqam"], SOURCE_KIND))
                qoshildi += conn.total_changes and 1 or 0

            # Javob kaliti — `claim.py keys audit` ishlashi uchun.
            # Bularsiz audit «Solishtirildi: 0» deb chiqadi va bu
            # MUVAFFAQIYAT kabi ko'rinadi (chiqishda `exit 1` yo'q).
            kalitlar = D.kalitlar_inline(yol)
            if kalitlar:
                oxirgi = max(q["raqam"] for q in savollar)
                conn.execute(
                    """INSERT OR REPLACE INTO qbank_key_scopes
                           (source_pdf, key_page, covers_from, covers_to, chapter)
                       VALUES (?, 0, 1, ?, ?)""",
                    (manba, oxirgi, kitob_nomi(yol)))
                for raqam, qiymat in kalitlar.items():
                    harf = qiymat if isinstance(raqam, int) else None
                    conn.execute(
                        """INSERT OR REPLACE INTO qbank_answer_keys
                               (source_pdf, key_page, covers_from, question_no,
                                key_value, key_letter)
                           VALUES (?, 0, 1, ?, ?, ?)""",
                        (manba, str(raqam), str(qiymat), harf))
                    kalit_qatori += 1
        conn.commit()
        print(f"Fayllar: {len(fayllar())}")
        print(f"Ledger birliklari yozildi (mavjudlari o'tkazildi)")
        print(f"Javob kaliti qatorlari: {kalit_qatori}")
    finally:
        conn.close()


def cmd_ledger_status() -> None:
    conn = db()
    try:
        print(f"{'MANBA':<46}{'JAMI':>6}{'DONE':>6}{'IJARA':>7}")
        for r in conn.execute(
            """SELECT source_pdf, count(*) jami,
                      sum(status='done') done,
                      sum(lease_owner IS NOT NULL AND status='in_progress') ijara
                 FROM qbank_pages WHERE source_kind=?
                GROUP BY 1 ORDER BY 1""", (SOURCE_KIND,)):
            nom = Path(r["source_pdf"]).stem[:44]
            print(f"{nom:<46}{r['jami']:>6}{r['done'] or 0:>6}{r['ijara'] or 0:>7}")
        r = conn.execute(
            """SELECT count(*) jami, sum(status='done') done FROM qbank_pages
                WHERE source_kind=?""", (SOURCE_KIND,)).fetchone()
        print(f"\nJAMI: {r['done'] or 0} / {r['jami']}")
    finally:
        conn.close()


# ─────────────────────────── savol qoralamasi ───────────────────────────

# O'zbekcha fayl nomlarida apostrof kamida to'rt xil kodda uchraydi
# (`Og’irlik` U+2019, `O'rtacha` U+0027, `o‘` U+2018, `oʻ` U+02BB).
# Qidirishda ular farqlanmasligi kerak — aks holda to'g'ri yozilgan nom
# «DOCX topilmadi» beradi va sabab ko'rinmaydi.
APOSTROFLAR = str.maketrans({"’": "'", "‘": "'", "ʻ": "'", "ʼ": "'", "`": "'",
                             "´": "'"})


def _tekis(s: str) -> str:
    """Qidiruv uchun bir xillashtirilgan yozuv."""
    return s.lower().replace("\\", "/").translate(APOSTROFLAR)


def _topish(nom_qismi: str) -> Path:
    # `/` yoki `\` bo'lsa YO'L bo'yicha qidiramiz. «Mavzular bo'yicha testlar»
    # da kichik papkalardagi fayl nomlari ota-papkadagilar bilan bir xil
    # («Tayyormas (molekulyar)» ichida 5 ta shunday fayl), faqat nom bo'yicha
    # qidiruv «Bir nechta fayl mos keldi» deb to'xtardi va ular umuman
    # import qilinmasdi.
    kalit = _tekis(nom_qismi)
    if "/" in kalit:
        mos = [y for y in fayllar() if kalit in _tekis(str(y))]
    else:
        mos = [y for y in fayllar() if kalit in _tekis(y.name)]
    if not mos:
        raise SystemExit(f"DOCX topilmadi: {nom_qismi}")
    if len(mos) > 1:
        raise SystemExit("Bir nechta fayl mos keldi:\n  " +
                         "\n  ".join(y.name for y in mos))
    return mos[0]


def cmd_savol(nom_qismi: str, raqam: int) -> None:
    """Agent uchun qoralama: matn, variantlar, rasm fayllari, manba kaliti.

    Kalit **taklif** sifatida beriladi. Agent baribir mustaqil yechishi va
    natijani solishtirishi shart — manba kalitida ham xato bo'ladi va
    ajratishdagi buzilish aynan shu solishtiruvda ushlanadi.
    """
    yol = _topish(nom_qismi)
    savollar = {q["raqam"]: q for q in D.savollar(yol)}
    if raqam not in savollar:
        raise SystemExit(f"{yol.name} da {raqam}-savol yo'q")
    q = savollar[raqam]
    kalitlar = D.kalitlar_inline(yol)

    ochiq = not q["variantlar"]
    qoralama = {
        "source_pdf": nisbiy(yol),
        "source_page": raqam,
        "source_number": str(raqam),
        "source_kind": SOURCE_KIND,
        "source_book": kitob_nomi(yol),
        "answer_kind": "ochiq" if ochiq else "mcq",
        "matn": q["matn"],
        "variantlar": q["variantlar"] or None,
        "rasm_fayllari": q["rasm_fayllari"],
        "manba_kaliti": (
            {"a": kalitlar.get(f"{raqam}a"), "b": kalitlar.get(f"{raqam}b")}
            if ochiq else kalitlar.get(raqam)),
        "eslatma": ("Manba kaliti TAKLIF. Savolni mustaqil yeching va "
                    "solishtiring; farq bo'lsa needs_human."),
    }
    print(json.dumps(qoralama, ensure_ascii=False, indent=2))


def cmd_kalitlar(nom_qismi: str) -> None:
    yol = _topish(nom_qismi)
    k = D.kalitlar_inline(yol)
    mcq = {n: v for n, v in k.items() if isinstance(n, int)}
    ochiq = {n: v for n, v in k.items() if isinstance(n, str)}
    print(f"{yol.name}")
    print(f"  MCQ ({len(mcq)}):", " ".join(f"{n}{v}" for n, v in sorted(mcq.items())))
    print(f"  Ochiq ({len(ochiq)}):")
    for n in sorted(ochiq, key=lambda x: (int(x[:-1]), x[-1])):
        print(f"    {n}: {ochiq[n]}")


def main(argv: list[str]) -> None:
    # Windows konsoli standart cp1251 da ishlaydi va fizika belgilarini
    # (√, ∙, °, ≈, yunon harflari) chiqara olmaydi — aynan shu savollarda
    # vosita ishlamay qolardi.
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass
    if not argv:
        raise SystemExit(__doc__)
    cmd, *rest = argv
    if cmd == "ledger":
        {"init": cmd_ledger_init, "status": cmd_ledger_status}[rest[0]]()
    elif cmd == "savol":
        cmd_savol(rest[0], int(rest[1]))
    elif cmd == "kalitlar":
        cmd_kalitlar(rest[0])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
