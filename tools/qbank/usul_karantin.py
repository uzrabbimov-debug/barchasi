# -*- coding: utf-8 -*-
"""Usul karantini: agent yangi usul YARATMAYDI, taklif qiladi.

Nega: 630 savol, 1692 usul, 5 parallel agent. Har agent boshqasining ishini
ko'rmaydi, shuning uchun «Nisbiy tezlik» / «Tezliklarni qo'shish» /
«Tezliklar klassik qo'shilishi» kabi ma'nodosh dublikatlar muqarrar.
Karantin — yagona nuqtada ko'rish imkonini beradi va 1692 lik ro'yxatni
toza saqlaydi.

Oqim:
    agent usul topolmadi
      -> question_bank_v2: method_type_id NULL, classify_level='subtopic',
         needs_human_reason='usul_yoq', method_proposal_id=<taklif>
      -> method_type_proposals: yangi qator
    [partiya oxirida, BITTA jarayon]
      -> takliflar ko'riladi, o'xshashlari birlashtiriladi
      -> method_types ga yoziladi + savollar bog'lanadi  (bitta tranzaksiya)
      -> xlsx ga qator qo'shiladi (atomik)
      -> seed() bilan xlsx <-> baza mosligi tasdiqlanadi

YOZISH TARTIBI VA NEGA SHUNDAY:
`seed_physics_method_types.py` xlsx'ni yagona haqiqat deb biladi va xlsx'da
yo'q usulni bazadan O'CHIRADI. Shuning uchun usul FAQAT xlsx orqali yashaydi.
Avval DB tranzaksiyasi bajariladi (u qaytariladigan), keyin xlsx atomik
yoziladi. Ikkisi orasida uzilish bo'lsa `tekshir` buyrug'i topadi.

Buyruqlar:
  royxat                             kutayotgan takliflar (o'xshashligi bo'yicha)
  birlashtir <id...> --nom "<nom>"   guruhni bitta usulga qo'yadi
  mavjudga <id...> --usul <id>       MAVJUD usulga biriktiradi (yangi yaratmaydi)
  rad <id...> --sabab "<matn>"       taklifni rad etadi
  tekshir                            xlsx <-> baza nomuvofiqligini topadi
"""
from __future__ import annotations

import argparse
import contextlib
import os
import re
import shutil
import sqlite3
import sys
import time
import zipfile
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

DB_PATH = ILDIZ / "data" / "ai_ustoz.db"
FIZIKA = 4
OFFSET = 10000          # `source_id = OFFSET + xlsx T/r`


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=120000")
    return conn


def _kalit(nom: str) -> str:
    """Taqqoslash uchun soddalashtirilgan nom — o'xshashlarni yonma-yon qo'yadi."""
    s = nom.lower()
    s = re.sub(r"['`‘’ʻʼ]", "", s)
    s = re.sub(r"[^a-zЀ-ӿ0-9 ]", " ", s)
    # Ko'p uchraydigan qo'shimchalarni tashlaymiz: «tezlikni» ~ «tezlik»
    sozlar = sorted(w[:6] for w in s.split() if len(w) > 3)
    return " ".join(sozlar)


# ─────────────────────────── ro'yxat ───────────────────────────

def cmd_royxat() -> None:
    conn = db()
    try:
        rows = conn.execute(
            """SELECT p.id, p.subtopic_id, p.proposed_name, p.canonical_template,
                      p.rationale, p.proposer, s.name AS qism_nomi,
                      (SELECT count(*) FROM question_bank_v2 q
                        WHERE q.method_proposal_id = p.id) savollar
                 FROM method_type_proposals p
                 LEFT JOIN subtopics s ON s.id = p.subtopic_id
                WHERE p.status = 'pending'
                ORDER BY p.subtopic_id, p.id""").fetchall()
        if not rows:
            print("Kutayotgan taklif yo'q.")
            return

        guruh: dict[tuple, list] = {}
        for r in rows:
            guruh.setdefault((r["subtopic_id"], _kalit(r["proposed_name"])), []).append(r)

        print(f"Kutayotgan takliflar: {len(rows)} ta, {len(guruh)} guruh\n")
        for (qism_id, _), a in sorted(guruh.items()):
            qism = a[0]["qism_nomi"] or f"qism {qism_id}"
            print(f"── qism mavzu {qism_id}: {qism}")
            for r in a:
                print(f"   [{r['id']:4}] {r['proposed_name']}")
                if r["canonical_template"]:
                    print(f"          shablon : {r['canonical_template']}")
                print(f"          savollar: {r['savollar']}   taklif qildi: {r['proposer'] or '?'}")
                if r["rationale"]:
                    print(f"          sabab   : {r['rationale'][:88]}")
            if len(a) > 1:
                idlar = " ".join(str(r["id"]) for r in a)
                print(f"   >> o'xshash guruh — birlashtirish: "
                      f"usul_karantin.py birlashtir {idlar} --nom \"...\"")
            print()
    finally:
        conn.close()


# ─────────────────────────── xlsx ───────────────────────────

def _xlsx_yoli() -> Path:
    from migrations.seed_physics_full import XLSX
    return Path(XLSX)


def _xlsx_qator_qosh(yozuvlar: list[dict]) -> list[int]:
    """«Misol turlari» varag'iga qator qo'shadi. Atomik: tmp + os.replace.

    Birinchi yozuvdan oldin «oltin nusxa» (`.golden.xlsx`) saqlanadi —
    `openpyxl` har qayta yozishda diagramma/stilni asta yo'qotadi, 20-30
    birlashtirishdan keyin fayl sezilmay degradatsiya qilardi.
    """
    import openpyxl

    yol = _xlsx_yoli()
    with _xlsx_qulfi(yol):
        return _xlsx_qator_qosh_qulflangan(yol, yozuvlar, openpyxl)


def _xlsx_qator_ochir(tr_lar: list[int]) -> int:
    """Berilgan T/r qatorlarini «Misol turlari» dan o'chiradi.

    NEGA: `birlashtir` xlsx ga DB dan OLDIN yozadi (chunki `source_id`
    xlsx T/r dan keladi). DB tranzaksiyasi yiqilsa u qaytariladi, xlsx
    esa qaytarilmaydi — natijada «nom bor, savol yo'q» YETIM qator
    qoladi. Taklif `pending` bo'lib qolgani uchun agent uni qayta
    bajaradi va xlsx da AYNI NOMLI ikkinchi qator paydo bo'ladi.
    2026-08-15 da shunday 12 ta yetim qator to'plandi (`usul-4`).
    """
    import openpyxl

    yol = _xlsx_yoli()
    nishon = set(tr_lar)
    with _xlsx_qulfi(yol):
        wb = openpyxl.load_workbook(yol)
        ws = wb["Misol turlari"]
        ochir = [i for i, row in enumerate(ws.iter_rows(min_row=2, max_col=1),
                                           start=2)
                 if row[0].value is not None and int(row[0].value) in nishon]
        for i in reversed(ochir):
            ws.delete_rows(i)
        tmp = yol.with_suffix(".tmp.xlsx")
        wb.save(tmp)
        wb.close()
        for urinish in range(10):
            try:
                os.replace(tmp, yol)
                break
            except PermissionError:
                if urinish == 9:
                    raise
                time.sleep(0.4)
    return len(ochir)


@contextlib.contextmanager
def _xlsx_qulfi(yol: Path, kutish: float = 120.0):
    """xlsx ni o'qish-o'zgartirish-yozish davriga JARAYONLARARO qulf.

    NEGA: `_xlsx_qator_qosh` atomik `os.replace` ishlatadi, lekin butun
    davr atomik EMAS. Ikki agent parallel ishlaganda biri
    `load_workbook` qilayotganda ikkinchisi `os.replace` qildi va zip
    BUZILDI (`usul-2` va `usul-3`, 2026-08-15). `.bak.xlsx` ham qutqara
    olmadi — u buzuq faylning nusxasi edi.

    `O_CREAT | O_EXCL` — POSIX da ham, Windows da ham atomik.
    """
    qulf = yol.with_suffix(".lock")
    boshlandi = time.monotonic()
    while True:
        try:
            fd = os.open(str(qulf), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except FileExistsError:
            # Egasi halok bo'lgan bo'lsa qulf abadiy qolib ketmasin.
            try:
                yosh = time.time() - qulf.stat().st_mtime
                if yosh > kutish:
                    qulf.unlink()
                    continue
            except OSError:
                continue
            if time.monotonic() - boshlandi > kutish:
                raise TimeoutError(
                    f"xlsx qulfi {kutish:.0f}s bo'shamadi: {qulf}. Boshqa "
                    f"agent yozayotgan bo'lishi mumkin; tugashini kut.")
            time.sleep(0.3)
    try:
        yield
    finally:
        try:
            qulf.unlink()
        except OSError:
            pass


def _xlsx_qator_qosh_qulflangan(yol: Path, yozuvlar: list[dict],
                                openpyxl) -> list[int]:
    oltin = yol.with_suffix(".golden.xlsx")
    if not oltin.exists():
        shutil.copy2(yol, oltin)
    # Zaxira FAQAT fayl sog' bo'lsa olinadi. Ilgari shart yo'q edi va
    # buzuq fayl zaxiraning ustiga yozilib, tiklash yo'lini yo'q qilardi.
    if zipfile.is_zipfile(yol):
        shutil.copy2(yol, yol.with_suffix(".bak.xlsx"))
    else:
        raise RuntimeError(
            f"{yol.name} buzuq (zip emas). `.golden.xlsx` dan tiklang, "
            f"zaxira ustiga yozilmadi.")

    wb = openpyxl.load_workbook(yol)
    ws = wb["Misol turlari"]
    keyingi = max((int(r[0].value) for r in ws.iter_rows(min_row=2, max_col=1)
                   if r[0].value is not None), default=0)

    tr_lar = []
    for y in yozuvlar:
        keyingi += 1
        tr_lar.append(keyingi)
        ws.append([keyingi, y["xlsx_id"], y["bolim"], y["mavzu"], y["qism"],
                   y["nom"], y.get("shablon"), y.get("namuna"),
                   y.get("qiyinlik"), y.get("chastota")])

    tmp = yol.with_suffix(".tmp.xlsx")
    wb.save(tmp)
    wb.close()
    # Windows da `os.replace` nishon fayl vaqtincha ushlab turilgan bo'lsa
    # `WinError 5/32` beradi — antivirus, Explorer eskizi yoki qidiruv
    # indeksatori. Qulf boshqa AGENTni to'sadi, bunday tashqi ushlagichni
    # emas. Qisqa qayta urinish buni yopadi (`usul-2` ogohlantirdi).
    for urinish in range(10):
        try:
            os.replace(tmp, yol)
            break
        except PermissionError:
            if urinish == 9:
                raise
            time.sleep(0.4)
    return tr_lar


# ─────────────────────────── birlashtirish ───────────────────────────

def cmd_birlashtir(taklif_idlar: list[int], nom: str, shablon: str | None) -> int:
    conn = db()
    try:
        qmark = ",".join("?" * len(taklif_idlar))
        rows = conn.execute(
            f"""SELECT p.*, s.name AS qism_nomi, s.source_id AS qism_src,
                       s.topic_id, t.name_uz_lat AS mavzu, t.section AS bolim
                  FROM method_type_proposals p
                  JOIN subtopics s ON s.id = p.subtopic_id
                  JOIN topics t ON t.id = s.topic_id
                 WHERE p.id IN ({qmark})""", taklif_idlar).fetchall()
        if len(rows) != len(taklif_idlar):
            print("XATO: ba'zi takliflar topilmadi")
            return 1
        qismlar = {r["subtopic_id"] for r in rows}
        if len(qismlar) > 1:
            print(f"XATO: takliflar turli qism mavzularga tegishli: {qismlar}. "
                  f"Ular bitta usulga birlashmaydi.")
            return 1
        if any(r["status"] != "pending" for r in rows):
            print("XATO: ba'zi takliflar allaqachon hal qilingan")
            return 1

        birinchi = rows[0]
        # xlsx ID ustuni — qism mavzuning Excel ID si (source_id - OFFSET)
        xlsx_id = (birinchi["qism_src"] or 0) - OFFSET

        # ── 1. xlsx (avval, chunki `source_id` shu yerdan keladi) ──
        tr_lar = _xlsx_qator_qosh([{
            "xlsx_id": xlsx_id,
            "bolim": birinchi["bolim"],
            "mavzu": birinchi["mavzu"],
            "qism": birinchi["qism_nomi"],
            "nom": nom,
            "shablon": shablon or birinchi["canonical_template"],
        }])
        source_id = OFFSET + tr_lar[0]

        # ── 2. Baza: usul + savollar + takliflar, BITTA tranzaksiya ──
        conn.execute("BEGIN")
        try:
            tartib = conn.execute(
                'SELECT COALESCE(MAX("order"), 0) + 1 FROM method_types '
                "WHERE subtopic_id=?", (birinchi["subtopic_id"],)).fetchone()[0]
            cur = conn.execute(
                """INSERT INTO method_types
                       (subtopic_id, topic_id, section_no, name, canonical_template,
                        "order", source_id, created_at, name_locked)
                   SELECT ?, s.topic_id, t.section_no, ?, ?, ?, ?, datetime('now'), 0
                     FROM subtopics s JOIN topics t ON t.id = s.topic_id
                    WHERE s.id = ?""",
                (birinchi["subtopic_id"], nom[:300],
                 shablon or birinchi["canonical_template"], tartib, source_id,
                 birinchi["subtopic_id"]))
            usul_id = cur.lastrowid

            # Usul topilgani FAQAT `usul_yoq` to'sig'ini olib tashlaydi.
            # Ilgari butun `needs_human_reason` NULL qilinardi va savolning
            # BOSHQA nuqsonlari (bo'sh variant, kesilgan matn) jimgina
            # o'chib, savol `qc_passed` ga o'tib ketardi — darvoza esa uni
            # keyin ushlab, ishlayotgan agentni to'xtatardi (`usul-4`
            # ikki marta duch keldi, 2026-08-15).
            _usulni_yechish(conn, taklif_idlar, usul_id, qmark)

            conn.execute(
                f"""UPDATE method_type_proposals
                       SET status='merged', merged_into=? WHERE id IN ({qmark})""",
                (usul_id, *taklif_idlar))
            conn.commit()
        except Exception:
            conn.rollback()
            # xlsx qatori DB dan oldin yozilgan — uni ham qaytaramiz,
            # aks holda yetim qator qoladi va taklif qayta bajarilganda
            # AYNI NOMLI ikkinchi qator paydo bo'ladi.
            try:
                nechta = _xlsx_qator_ochir(tr_lar)
                print(f"XATO: baza yozuvi bekor qilindi; xlsx dan {nechta} "
                      f"qator ham olib tashlandi. Taklif `pending` bo'lib "
                      f"qoldi — buyruqni qayta bering.")
            except Exception as xato:
                print(f"XATO: baza yozuvi bekor qilindi, LEKIN xlsx qatorini "
                      f"({tr_lar}) olib tashlab bo'lmadi: {xato}. "
                      f"`usul_karantin.py tekshir` bilan holatni ko'ring.")
            raise

        print(f"Usul qo'shildi: id={usul_id}, source_id={source_id} (xlsx T/r {tr_lar[0]})")
        print(f"  nom      : {nom}")
        print(f"  takliflar: {len(taklif_idlar)} ta birlashtirildi")
        print(f"  savollar : bog'landi")
        return 0
    finally:
        conn.close()


def _usulni_yechish(conn, taklif_idlar: list[int], usul_id: int,
                    qmark: str) -> None:
    """Savolni usulga bog'laydi va FAQAT `usul_yoq` to'sig'ini ochadi.

    Savolda boshqa nuqson ham bo'lishi mumkin (`chizma_kutilmoqda`,
    `variant bo'sh`, `matn kesilgan`). Ular saqlanadi va savol
    `needs_human` bo'lib qoladi — usul topilgani ularni hal qilmaydi.
    `birlashtir` va `mavjudga` ikkalasi shu funksiyani chaqiradi.
    """
    conn.execute(
        f"""UPDATE question_bank_v2
               SET method_type_id = ?, classify_level = 'method',
                   needs_human_reason = NULLIF(TRIM(REPLACE(
                       REPLACE(COALESCE(needs_human_reason,''),
                               'usul_yoq', ''), '; ;', ';')), ''),
                   qc_classify = 'pass'
             WHERE method_proposal_id IN ({qmark})""",
        (usul_id, *taklif_idlar))
    conn.execute(
        f"""UPDATE question_bank_v2
               SET status = 'qc_passed'
             WHERE method_proposal_id IN ({qmark})
               AND status = 'needs_human'
               AND (needs_human_reason IS NULL
                    OR TRIM(needs_human_reason) IN ('', ';'))
               AND qc_visual='pass' AND qc_answer='pass'""",
        taklif_idlar)


def cmd_mavjudga(taklif_idlar: list[int], usul_id: int) -> int:
    """Taklifni MAVJUD usulga biriktiradi — yangi usul YARATMAYDI.

    Nega alohida buyruq: `birlashtir` har doim yangi usul qo'shadi, `rad`
    esa savolni usulsiz qoldiradi. Taklif mavjud usulning boshqacha
    nomlanishi bo'lsa (masalan «Tezliklarni qo'shish» ~ «Nisbiy tezlik»)
    ikkalasi ham noto'g'ri: birinchisi taksonomiyada dublikat yaratadi,
    ikkinchisi savolni usulsiz qoldiradi.

    xlsx ga TEGILMAYDI — usul u yerda allaqachon bor.
    """
    conn = db()
    try:
        qmark = ",".join("?" * len(taklif_idlar))
        usul = conn.execute(
            "SELECT id, subtopic_id, name FROM method_types WHERE id = ?",
            (usul_id,)).fetchone()
        if usul is None:
            print(f"XATO: usul topilmadi: {usul_id}")
            return 1
        rows = conn.execute(
            f"""SELECT id, subtopic_id, status, proposed_name
                  FROM method_type_proposals WHERE id IN ({qmark})""",
            taklif_idlar).fetchall()
        if len(rows) != len(taklif_idlar):
            print("XATO: ba'zi takliflar topilmadi")
            return 1
        if any(r["status"] not in (None, "pending") for r in rows):
            print("XATO: ba'zi takliflar allaqachon hal qilingan")
            return 1
        # Qism mavzu mos kelishi SHART: boshqa qism mavzuning usuliga
        # biriktirish tasnifni ichdan ziddiyatli qiladi va uni
        # `_gate_taxonomy_present` ushlaydi.
        yot = {r["subtopic_id"] for r in rows} - {usul["subtopic_id"]}
        if yot:
            print(f"XATO: takliflar {yot} qism mavzularidan, usul esa "
                  f"{usul['subtopic_id']} dan. Biriktirib bo'lmaydi.")
            return 1

        conn.execute("BEGIN")
        try:
            # `usul_yoq` sababini olib tashlaymiz, QOLGANINI saqlaymiz —
            # savolda `chizma_kutilmoqda` ham bo'lishi mumkin.
            conn.execute(
                f"""UPDATE question_bank_v2
                       SET method_type_id = ?, classify_level = 'method',
                           needs_human_reason = NULLIF(TRIM(REPLACE(
                               REPLACE(COALESCE(needs_human_reason,''),
                                       'usul_yoq', ''), '; ;', ';')), ''),
                           qc_classify = 'pass'
                     WHERE method_proposal_id IN ({qmark})""",
                (usul_id, *taklif_idlar))
            conn.execute(
                f"""UPDATE question_bank_v2
                       SET status = 'qc_passed'
                     WHERE method_proposal_id IN ({qmark})
                       AND status = 'needs_human'
                       AND (needs_human_reason IS NULL
                            OR needs_human_reason IN ('', ';'))
                       AND qc_visual='pass' AND qc_answer='pass'""",
                taklif_idlar)
            conn.execute(
                f"""UPDATE method_type_proposals
                       SET status='merged', merged_into=? WHERE id IN ({qmark})""",
                (usul_id, *taklif_idlar))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        print(f"Mavjud usulga biriktirildi: id={usul_id} — {usul['name'][:60]}")
        print(f"  takliflar: {len(taklif_idlar)} ta")
        for r in rows:
            print(f"    [{r['id']}] {r['proposed_name'][:70]}")
        return 0
    finally:
        conn.close()


def cmd_rad(taklif_idlar: list[int], sabab: str) -> int:
    conn = db()
    try:
        qmark = ",".join("?" * len(taklif_idlar))
        conn.execute(
            f"""UPDATE method_type_proposals SET status='rejected',
                       rationale = COALESCE(rationale,'') || ' | RAD: ' || ?
                 WHERE id IN ({qmark}) AND status='pending'""",
            (sabab, *taklif_idlar))
        conn.execute(
            f"""UPDATE question_bank_v2
                   SET needs_human_reason = 'usul_yoq (taklif rad etildi): ' || ?
                 WHERE method_proposal_id IN ({qmark})""", (sabab, *taklif_idlar))
        conn.commit()
        print(f"{len(taklif_idlar)} taklif rad etildi")
        return 0
    finally:
        conn.close()


# ─────────────────────────── tekshiruv ───────────────────────────

def cmd_tekshir() -> int:
    """xlsx <-> baza mosligi. Uzilishdan keyin holatni tiklash yo'li."""
    import openpyxl

    conn = db()
    try:
        yol = _xlsx_yoli()
        wb = openpyxl.load_workbook(yol, read_only=True)
        try:
            xlsx_src = {OFFSET + int(r[0]) for r in
                        list(wb["Misol turlari"].iter_rows(values_only=True))[1:]
                        if r[0] is not None and r[5]}
        finally:
            wb.close()

        baza_src = {r[0] for r in conn.execute(
            """SELECT m.source_id FROM method_types m JOIN topics t ON t.id=m.topic_id
                WHERE t.subject_id=? AND m.source_id IS NOT NULL""", (FIZIKA,))}

        faqat_xlsx = xlsx_src - baza_src
        faqat_baza = baza_src - xlsx_src
        kutayotgan = conn.execute(
            "SELECT count(*) FROM method_type_proposals WHERE status='pending'"
        ).fetchone()[0]
        osilgan = conn.execute(
            """SELECT count(*) FROM question_bank_v2 q
                WHERE q.method_proposal_id IS NOT NULL
                  AND q.method_type_id IS NULL
                  AND EXISTS (SELECT 1 FROM method_type_proposals p
                               WHERE p.id = q.method_proposal_id AND p.status='merged')"""
        ).fetchone()[0]

        print(f"xlsx da fizika usullari : {len(xlsx_src)}")
        print(f"bazada fizika usullari  : {len(baza_src)}")
        print(f"kutayotgan takliflar    : {kutayotgan}")
        if faqat_xlsx:
            print(f"\n!! xlsx da bor, bazada YO'Q ({len(faqat_xlsx)}): "
                  f"{sorted(faqat_xlsx)[:10]}")
            print("   Sabab odatda: birlashtirish xlsx dan keyin uzilgan.")
            print("   Tuzatish: venv/Scripts/python.exe -m migrations.seed_physics_method_types")
        if faqat_baza:
            print(f"\n!! bazada bor, xlsx da YO'Q ({len(faqat_baza)}): "
                  f"{sorted(faqat_baza)[:10]}")
            print("   DIQQAT: keyingi seed() ularni O'CHIRADI (videosi yo'q bo'lsa).")
        if osilgan:
            print(f"\n!! {osilgan} savol birlashtirilgan taklifga bog'langan, "
                  f"lekin usuli yo'q")
        if not (faqat_xlsx or faqat_baza or osilgan):
            print("\nxlsx va baza mos — nomuvofiqlik yo'q.")
            return 0
        return 1
    finally:
        conn.close()


def main() -> int:
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    p = argparse.ArgumentParser(description="Usul karantini")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("royxat")
    b = sub.add_parser("birlashtir")
    b.add_argument("idlar", nargs="+", type=int)
    b.add_argument("--nom", required=True)
    b.add_argument("--shablon", default=None)
    mv = sub.add_parser("mavjudga")
    mv.add_argument("idlar", nargs="+", type=int)
    mv.add_argument("--usul", type=int, required=True,
                    help="mavjud method_types.id")
    r = sub.add_parser("rad")
    r.add_argument("idlar", nargs="+", type=int)
    r.add_argument("--sabab", required=True)
    sub.add_parser("tekshir")
    a = p.parse_args()

    if a.cmd == "royxat":
        cmd_royxat()
        return 0
    if a.cmd == "birlashtir":
        return cmd_birlashtir(a.idlar, a.nom, a.shablon)
    if a.cmd == "mavjudga":
        return cmd_mavjudga(a.idlar, a.usul)
    if a.cmd == "rad":
        return cmd_rad(a.idlar, a.sabab)
    return cmd_tekshir()


if __name__ == "__main__":
    raise SystemExit(main())
