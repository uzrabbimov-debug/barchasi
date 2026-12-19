# -*- coding: utf-8 -*-
"""Faza 1 / Sub-step 0.3 — `gates.py` ni birinchi marta toza o'tkazish.

Bugungi holat: 4 darvoza FAIL beradi. Sabab — `tools/materials/andoza/*.py`
skriptlari savollarni to'g'ridan-to'g'ri bazaga yozgan: render qilinmagan
(`image_path` yo'q), `classify_level` qo'yilmagan, ba'zilarida variantlar
ajratilmagan.

QAT'IY QOIDA: savol MAZMUNIGA tegilmaydi. `latex_body`, `options_json`,
`answer_key`, `stem_text` ustunlariga bironta `UPDATE` yo'q. Faqat
metama'lumot (`classify_level`, `classify_reason`, `image_path`) va holat
(`status`, `needs_human_reason`) o'zgaradi.

MATEMATIKA O'ZGARMAYDI: 182 ta matematika savoli botda faol
(`tests.source='bank:<id>'`). Ular `needs_human` ga O'TKAZILMAYDI — render
qilinadi, holati tegilmaydi. Shunda bot tanlovi o'zgarmaydi.

Guruhlar va ular bilan nima qilinadi:

  A  182  kitob/matematika, image_path yo'q, BOTDA FAOL  -> render
  B  148  fizika, figure_kind='none', image_path yo'q    -> render
  C   15  fizika, figure_kind='tikz', image_path yo'q    -> needs_human
          (`materials/tikz/fizika.tex` preambulada yo'q — Faza 5 da render bo'ladi)
  D   34  qollanma/matematika, options_json='{}'         -> needs_human
          (andoza skript variantlarni ajratmagan; javob kaliti butun matn)
  E   18  status='qc_passed' lekin QC pass emas          -> needs_human
  F  379  classify_level NULL                            -> hosila qiymat
  G  182  classify_reason bo'sh (qc_passed qoladiganlar) -> manba izohi
  H   53  diskda bor / bazada yo'q rasm fayllari         -> `_egasiz/` ga

Ishlatish:
    python migrations/poydevor_tozalash.py            # quruq yurish (standart)
    python migrations/poydevor_tozalash.py --apply    # bajarish
    python migrations/poydevor_tozalash.py --hisobot <fayl.md>
"""
from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

BAZA = ILDIZ / "data" / "ai_ustoz.db"
RASM_ILDIZ = ILDIZ / "data" / "qbank_v2_images"
EGASIZ = RASM_ILDIZ / "_egasiz"

SABAB_TIKZ = ("Render Faza 5 ni kutmoqda: latex_body materials/tikz/fizika.tex "
              "makroslaridan foydalanadi, ular hali render preambulasida yo'q")
SABAB_VARIANT = ("Andoza skript variantlarni ajratmagan: options_json bo'sh va "
                 "answer_key ga butun variant matni yozilgan")
SABAB_QC = "status='qc_passed' bo'lgan, lekin uchala QC 'pass' emas"
IZOH_MANBA = ("Poydevor tozalash 2026-08-13: mualliflik misoli, usul turi "
              "andoza skriptida belgilangan")


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=120000")
    return conn


# ─────────────────────────── guruhlarni topish ───────────────────────────

def _botda(conn: sqlite3.Connection) -> set[int]:
    return {int(r[0]) for r in conn.execute(
        "SELECT CAST(substr(source, 6) AS INTEGER) FROM tests WHERE source LIKE 'bank:%'")}


def guruhlar(conn: sqlite3.Connection) -> dict[str, list[sqlite3.Row]]:
    """Har guruhni alohida ro'yxat qilib qaytaradi. Guruhlar kesishmaydi."""
    botda = _botda(conn)
    g: dict[str, list] = {k: [] for k in "ABCDEFGH"}

    # E — QC ziddiyati. Birinchi ajratiladi: bu qatorlar boshqa guruhga tushmasin.
    e_idlar = set()
    for r in conn.execute(
        """SELECT id FROM question_bank_v2 WHERE status='qc_passed'
             AND NOT (qc_visual='pass' AND qc_answer='pass' AND qc_classify='pass')"""):
        e_idlar.add(r["id"])
        g["E"].append(r)

    # D — variantlari ajratilmagan
    d_idlar = set()
    for r in conn.execute(
        """SELECT id FROM question_bank_v2
            WHERE status='qc_passed' AND (options_json IS NULL OR options_json IN ('', '{}'))"""):
        if r["id"] in e_idlar:
            continue
        d_idlar.add(r["id"])
        g["D"].append(r)

    band = e_idlar | d_idlar

    # A / B / C — image_path yo'q.
    # FAQAT `qc_passed` qatorlar: `rows_complete` darvozasi rasmni aynan
    # shulardan talab qiladi. `needs_human` qatorga rasm shart emas — aks
    # holda migratsiya idempotent bo'lmaydi va har ishga tushganda
    # C/D guruhidagi savollarni qayta render qilishga urinadi.
    for r in conn.execute(
        """SELECT q.id, q.figure_kind, q.latex_body, t.subject_id
             FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
            WHERE (q.image_path IS NULL OR q.image_path = '')
              AND q.status = 'qc_passed'"""):
        if r["id"] in band:
            continue
        if r["figure_kind"] == "tikz" and r["subject_id"] == 4:
            g["C"].append(r)
        elif r["id"] in botda:
            g["A"].append(r)
        else:
            g["B"].append(r)

    # F — classify_level hosila qiymati
    for r in conn.execute(
        """SELECT id, method_type_id, subtopic_id, topic_id FROM question_bank_v2
            WHERE classify_level IS NULL OR classify_level = ''"""):
        g["F"].append(r)

    # G — classify_reason bo'sh, lekin qc_passed bo'lib qoladigan qatorlar
    for r in conn.execute(
        """SELECT id FROM question_bank_v2
            WHERE status='qc_passed' AND (classify_reason IS NULL OR classify_reason='')"""):
        if r["id"] in band:
            continue
        g["G"].append(r)

    # H — egasiz rasm fayllari
    bazadagi = set()
    for r in conn.execute(
            "SELECT image_path FROM question_bank_v2 WHERE image_path IS NOT NULL"):
        bazadagi.add(Path(str(r["image_path"]).replace("\\", "/")).name)
    if RASM_ILDIZ.exists():
        for p in sorted(RASM_ILDIZ.iterdir()):
            if p.is_file() and p.name not in bazadagi:
                g["H"].append(p)
    return g


# ─────────────────────────── bajarish ───────────────────────────

def _render(conn: sqlite3.Connection, rows: list, yoz: bool, nom: str) -> dict:
    """Savolni render qilib `image_path` ni to'ldiradi."""
    import render as R
    from store import IMAGE_DIR  # noqa: F401  (yo'l konvensiyasi bir joyda tursin)

    ok = xato = 0
    xatolar: list[str] = []
    if not yoz:
        # Quruq yurishda render QILINMAYDI (330 ta xelatex chaqiruvi ~15 daqiqa).
        # Shuning uchun bu yerda «ok» deb hisoblash yolg'on ishonch berardi —
        # birinchi ishga tushirishda 11 ta savol aynan render bosqichida
        # yiqildi, quruq yurish esa «0 xato» degan edi. Endi ular alohida
        # «rejalashtirilgan» sifatida sanaladi.
        return {"ok": 0, "xato": 0, "rejalashtirilgan": len(rows), "xatolar": []}
    for i, r in enumerate(rows, 1):
        nishon = RASM_ILDIZ / f"poydevor_{r['id']}.jpg"
        try:
            info = R.render_question(r["latex_body"], nishon)
            conn.execute(
                "UPDATE question_bank_v2 SET image_path=?, image_width=?, image_height=? "
                "WHERE id=?",
                (str(nishon.relative_to(ILDIZ)), info["width"], info["height"], r["id"]))
            ok += 1
        except Exception as e:                              # noqa: BLE001
            xato += 1
            xatolar.append(f"id={r['id']}: {type(e).__name__}: {str(e)[:120]}")
        if i % 25 == 0:
            print(f"    {nom}: {i}/{len(rows)} …", flush=True)
    return {"ok": ok, "xato": xato, "rejalashtirilgan": 0, "xatolar": xatolar}


def bajar(yoz: bool) -> dict:
    conn = db()
    natija: dict = {}
    try:
        g = guruhlar(conn)
        natija["topildi"] = {k: len(v) for k, v in g.items()}

        # F — classify_level (avval: keyingi qadamlar status o'zgartiradi)
        if yoz:
            for r in g["F"]:
                daraja = ("method" if r["method_type_id"]
                          else "subtopic" if r["subtopic_id"] else "topic")
                conn.execute("UPDATE question_bank_v2 SET classify_level=? WHERE id=?",
                             (daraja, r["id"]))

        # G — classify_reason
        if yoz:
            for r in g["G"]:
                conn.execute(
                    "UPDATE question_bank_v2 SET classify_reason=? WHERE id=?",
                    (IZOH_MANBA, r["id"]))

        # C, D, E — needs_human
        for kalit, sabab in (("C", SABAB_TIKZ), ("D", SABAB_VARIANT), ("E", SABAB_QC)):
            if yoz:
                for r in g[kalit]:
                    conn.execute(
                        "UPDATE question_bank_v2 SET status='needs_human', "
                        "needs_human_reason=? WHERE id=?", (sabab, r["id"]))

        # A, B — render
        natija["render_A"] = _render(conn, g["A"], yoz, "A (matematika, botda)")
        natija["render_B"] = _render(conn, g["B"], yoz, "B (fizika)")

        # H — egasiz fayllar
        kochirildi = 0
        if yoz and g["H"]:
            EGASIZ.mkdir(parents=True, exist_ok=True)
            for p in g["H"]:
                shutil.move(str(p), str(EGASIZ / p.name))
                kochirildi += 1
        natija["egasiz_kochirildi"] = kochirildi
        natija["egasiz_royxat"] = [p.name for p in g["H"]]

        if yoz:
            conn.commit()
        return natija
    finally:
        conn.close()


def hisobot_yoz(yol: Path, n: dict, yoz: bool) -> None:
    t = n["topildi"]
    satrlar = [
        "# Poydevor tozalash hisoboti",
        "",
        f"**Sana**: 2026-08-13 · **Rejim**: {'BAJARILDI' if yoz else 'quruq yurish'}",
        "",
        "Faza 1 / Sub-step 0.3. Maqsad — `gates.py` ni birinchi marta toza o'tkazish.",
        "Savol mazmuniga tegilmagan: `latex_body`, `options_json`, `answer_key`,",
        "`stem_text` ustunlariga bironta `UPDATE` yo'q.",
        "",
        "## Guruhlar",
        "",
        "| Guruh | Soni | Amal | Sabab |",
        "|---|---|---|---|",
        f"| A | {t['A']} | Render qilindi | Matematika, **botda faol** — holati o'zgartirilmadi |",
        f"| B | {t['B']} | Render qilindi | Fizika, `figure_kind='none'`, botda yo'q |",
        f"| C | {t['C']} | `needs_human` | Fizika TikZ — `fizika.tex` preambulada yo'q (Faza 5) |",
        f"| D | {t['D']} | `needs_human` | Variantlar ajratilmagan (`options_json` bo'sh) |",
        f"| E | {t['E']} | `needs_human` | `qc_passed`, lekin QC `pass` emas |",
        f"| F | {t['F']} | `classify_level` hosila qiymat | Andoza skript qo'ymagan |",
        f"| G | {t['G']} | `classify_reason` manba izohi | Andoza skript qo'ymagan |",
        f"| H | {t['H']} | `_egasiz/` ga ko'chirildi | Diskda bor, bazada yo'q |",
        "",
        "## Render natijasi",
        "",
        f"- A guruhi: {n['render_A']['ok']} muvaffaqiyatli, {n['render_A']['xato']} xato",
        f"- B guruhi: {n['render_B']['ok']} muvaffaqiyatli, {n['render_B']['xato']} xato",
    ]
    for guruh in ("render_A", "render_B"):
        for x in n[guruh]["xatolar"][:20]:
            satrlar.append(f"  - {x}")
    satrlar += [
        "",
        "## Meros istisnolari (keyingi fazalarga qoladi)",
        "",
        f"- **{t['C']} ta fizika TikZ savoli** — Faza 5 da `preamble('physics')` tayyor",
        "  bo'lgach render qilinadi va `qc_passed` ga qaytariladi.",
        f"- **{t['D']} ta savol** — variantlarini `latex_body` dagi `tabular` dan qayta",
        "  ajratish kerak. Alohida ish; bu savollar botda yo'q edi, shuning uchun",
        "  foydalanuvchi hech narsa yo'qotmaydi.",
        f"- **{t['E']} ta savol** — QC ziddiyati ekspert ko'rigini talab qiladi.",
        "",
        "## Egasiz rasm fayllari",
        "",
        f"{n['egasiz_kochirildi']} fayl `data/qbank_v2_images/_egasiz/` ga ko'chirildi",
        "(o'chirilmadi — qaytarib bo'ladi).",
        "",
    ]
    if n["egasiz_royxat"]:
        satrlar.append("<details><summary>Ro'yxat</summary>")
        satrlar.append("")
        satrlar += [f"- `{x}`" for x in n["egasiz_royxat"]]
        satrlar += ["", "</details>", ""]
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text("\n".join(satrlar), encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser(description="Poydevorni tozalash (Faza 1 / 0.3)")
    p.add_argument("--apply", action="store_true", help="haqiqatan bajaradi")
    p.add_argument("--hisobot", type=Path, default=None)
    a = p.parse_args()

    n = bajar(a.apply)
    t = n["topildi"]
    print("Rejim:", "BAJARILDI" if a.apply else "quruq yurish (--apply bilan bajariladi)")
    for k in "ABCDEFGH":
        print(f"  {k}: {t[k]:4}")
    for kalit, nom in (("render_A", "A"), ("render_B", "B")):
        r = n[kalit]
        if r["rejalashtirilgan"]:
            print(f"  render {nom}: {r['rejalashtirilgan']} ta rejalashtirildi "
                  f"(quruq yurishda render qilinmaydi)")
        else:
            print(f"  render {nom}: {r['ok']} ok / {r['xato']} xato")
    for guruh in ("render_A", "render_B"):
        for x in n[guruh]["xatolar"][:5]:
            print(f"    ! {x}")
    if a.hisobot:
        hisobot_yoz(a.hisobot, n, a.apply)
        print("Hisobot:", a.hisobot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
