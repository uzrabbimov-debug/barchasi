"""Savol bankasi v2 uchun mahalliy yordamchi vositalar (API'siz).

Buyruqlar:
  pages    <pdf> <from> <to>      PDF betlarini PNG qilib chiqaradi (o'qish uchun)
  ledger   init                   qbank_pages ledger'ini barcha PDF betlari bilan to'ldiradi
  ledger   status                 qamrov holati
  taxonomy topics [qidiruv]       bo'lim/mavzular ro'yxati
  taxonomy methods <topic_id>     mavzuning qism-mavzu va usullari
  save     <savol.json>           savolni render qilib bazaga yozadi
  report                          usul qamrovi hisoboti
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import render_question  # noqa: E402
from dedup import answer_value, norm  # noqa: E402
import subject  # noqa: E402

DB_PATH = Path("data/ai_ustoz.db")
IMAGE_DIR = Path("data/qbank_v2_images")
SOURCES = {
    "mock": Path("mavzularboyicha/mock_test"),
    "idc": Path("mavzularboyicha/idc"),
    # mavzu bo'yicha tuzilgan darslik — papka ildizida yotadi
    "abit": Path("mavzularboyicha"),
}


def db() -> sqlite3.Connection:
    """Bir nechta jarayon bir vaqtda yozishi mumkin (parallel partiyalar),
    shuning uchun WAL rejimi va uzoq kutish vaqti kerak."""
    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=120000")
    return conn


# ---------------------------------------------------------------- betlar

def cmd_pages(pdf_name: str, first: int, last: int) -> None:
    """Betlarni 200 DPI PNG qilib scratchpad'ga chiqaradi."""
    # Qidiruv papkalari: `SOURCES` (matematika ledger'i) + har fanning
    # `subject.py` da ta'riflangan PDF manbalari.
    #
    # `SOURCES` ga yangi papka QO'SHILMAYDI: `cmd_ledger_init` undagi har
    # `*.pdf` ni ledgerga yozadi va tarixning 50 fayli `--final`
    # darvozasini abadiy buzardi (fizikada aynan shu sabab bo'lgan —
    # `subject.docx_manbalari` izohiga qarang). Bet rasmini chiqarish
    # ledgerga bog'liq emas, shuning uchun qidiruv shu yerda kengaytiriladi.
    papkalar = list(SOURCES.values())
    for fan_id in subject.FANLAR:
        papkalar.extend(subject.pdf_manbalari(fan_id))

    path = None
    for folder in papkalar:
        candidate = folder / pdf_name
        if candidate.exists():
            path = candidate
            break
    if path is None:
        matches = [p for f in papkalar if f.is_dir()
                   for p in f.rglob("*.pdf")
                   if pdf_name.lower() in p.name.lower()]
        if not matches:
            raise SystemExit(f"PDF topilmadi: {pdf_name}")
        path = matches[0]

    out_dir = Path(os.environ.get("QBANK_PAGE_DIR", "data/qbank_pages"))
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(path)
    zoom = 200 / 72
    for page_no in range(first, min(last, len(doc)) + 1):
        pix = doc[page_no - 1].get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        out = out_dir / f"{path.stem}_p{page_no:04d}.png"
        pix.save(out)
        print(out)
    doc.close()


# ---------------------------------------------------------------- ledger

def cmd_ledger_init() -> None:
    conn = db()
    total = 0
    for kind, folder in SOURCES.items():
        for pdf in sorted(folder.glob("*.pdf")):
            doc = fitz.open(pdf)
            rows = [(pdf.name, n + 1, kind) for n in range(len(doc))]
            doc.close()
            conn.executemany(
                "INSERT OR IGNORE INTO qbank_pages (source_pdf, page_no, source_kind) "
                "VALUES (?, ?, ?)",
                rows,
            )
            total += len(rows)
    conn.commit()
    print(f"ledger: {total} bet ro'yxatga olindi")
    cmd_ledger_status()


def cmd_ledger_status() -> None:
    conn = db()
    print("\nBetlar holati:")
    for row in conn.execute(
        "SELECT source_kind, status, count(*) n FROM qbank_pages "
        "GROUP BY source_kind, status ORDER BY 1, 2"
    ):
        print(f"  {row['source_kind']:5} {row['status']:12} {row['n']:5}")

    print("\nPDF bo'yicha (tugallanmagan):")
    for row in conn.execute(
        "SELECT source_pdf, count(*) total, "
        "sum(status='done') done, sum(status='skipped') skipped "
        "FROM qbank_pages GROUP BY source_pdf HAVING done + skipped < total "
        "ORDER BY source_pdf"
    ):
        print(f"  {row['source_pdf'][:48]:50} {row['done']:4}/{row['total']:4} done")


def mark_page(source_pdf: str, page_no: int, status: str,
              found: int = 0, saved: int = 0, notes: str | None = None) -> None:
    conn = db()
    conn.execute(
        "UPDATE qbank_pages SET status=?, questions_found=?, questions_saved=?, "
        "notes=?, updated_at=datetime('now') WHERE source_pdf=? AND page_no=?",
        (status, found, saved, notes, source_pdf, page_no),
    )
    conn.commit()


# ---------------------------------------------------------------- taksonomiya

def cmd_taxonomy_topics(search: str | None = None) -> None:
    conn = db()
    sql = ("SELECT id, section_no, name_uz_lat FROM topics "
           "WHERE section_no > 0 AND subject_id = 1")
    args: tuple = ()
    if search:
        sql += " AND name_uz_lat LIKE ?"
        args = (f"%{search}%",)
    sql += " ORDER BY section_no, id"
    for row in conn.execute(sql, args):
        print(f"  [{row['section_no']:2}] topic {row['id']:4}  {row['name_uz_lat']}")


def cmd_taxonomy_methods(topic_id: int) -> None:
    conn = db()
    topic = conn.execute(
        "SELECT id, section_no, name_uz_lat FROM topics WHERE id=?", (topic_id,)
    ).fetchone()
    if topic is None:
        raise SystemExit(f"topic {topic_id} topilmadi")
    print(f"[bo'lim {topic['section_no']}] {topic['name_uz_lat']}  (topic_id={topic['id']})")

    for sub in conn.execute(
        "SELECT id, name FROM subtopics WHERE topic_id=? ORDER BY \"order\", id", (topic_id,)
    ):
        print(f"\n  subtopic {sub['id']}: {sub['name']}")
        for m in conn.execute(
            "SELECT m.id, m.name, m.difficulty, "
            "(SELECT count(*) FROM question_bank_v2 q WHERE q.method_type_id=m.id "
            " AND q.status='qc_passed') AS have "
            "FROM method_types m WHERE m.subtopic_id=? ORDER BY m.\"order\", m.id",
            (sub["id"],),
        ):
            flag = f"[{m['have']}]" if m["have"] else "[ ]"
            print(f"      {flag} method {m['id']:5}  {m['name']}  ({m['difficulty']})")


# ---------------------------------------------------------------- saqlash

REQUIRED = ("source_pdf", "source_page", "source_kind", "latex_body",
            "stem_text", "answer_key")

# Savol banki ustuvorligi: 1 = mock/imtihon savoli (eng qimmatli),
# 2 = kitob/mashq. Ilgari bu `source_kind == "mock"` deb yozilgandi va
# `fizika_mock` jimgina 2 bo'lib qolardi.
PRIORITY = {
    "mock": 1,
    "fizika_mock": 1,
    "fizika_mock_pdf": 1,
    "milliy_sertifikat": 1,
    "idc": 2,
    "abit": 2,
    "abituriyent": 2,
    "kitob": 2,
    "qollanma": 2,
    "muallif": 2,
}

# PDF fayl nomi → hisobotda ko'rinadigan qisqa kitob nomi. Ro'yxatda bo'lmagan
# PDF uchun fayl nomining o'zi ishlatiladi.
SOURCE_BOOKS = {
    "1-9 Abituriyent.pdf": "Abituriyent 1-9",
    "IDC - 1.pdf": "IDC-1",
    "IDC 2.pdf": "IDC-2",
    "IDC 3-qism (0-101-betgacha).pdf": "IDC-3 (1)",
    "IDC 3-qism (102-205-betgacha).pdf": "IDC-3 (2)",
    "IDC 3-qism (206-308-betgacha).pdf": "IDC-3 (3)",
    "IDC 3-qism (309-383-betgacha).pdf": "IDC-3 (4)",
    "IDC Geometriya.pdf": "IDC Geometriya",
    "IDC STEREOMETRIYA.pdf": "IDC Stereometriya",
    "Mock_1_dan_40_gacha_hammasi_matematika_milliy_sertifikatga_kaliti.pdf": "Mock 1-40",
    "Milliy sertifikatda tushgan barcha original savollar.pdf": "Milliy sertifikat (original)",
    "Milliy sertifikatlar orginal hammasi.pdf": "Milliy sertifikat (hammasi)",
    "24-may 1-smena(rustambek oqiw orayi).pdf": "Mock 24-may 1-smena",
    "24-May 2-smena (Rustambek oqiw orayi)..pdf": "Mock 24-may 2-smena",
    "25-May 1-smena (Rustambek oqiw orayi)..pdf": "Mock 25-may 1-smena",
    "25-May 2-smena (Rustambek oqiw orayi).pdf": "Mock 25-may 2-smena",
    "25-mock O'zbekcha.pdf": "Mock 25 (o'zbekcha)",
    "25-MOCK yechimlar @GeoMath2024.pdf": "Mock 25 (yechimlar)",
}


class QuestionValidationError(ValueError):
    """Savol payloadi saqlash uchun yaroqsiz — hech narsa yozilmaydi."""


def resolve_taxonomy(conn: sqlite3.Connection, data: dict) -> dict:
    """Savolni taksonomiyaning eng chuqur mavjud darajasiga biriktiradi.

    Tartib: usul -> qism-mavzu -> mavzu. Usul topilmasa savol tashlanmaydi,
    balki qism-mavzu darajasida saqlanadi; qism-mavzu ham mos kelmasa — mavzu
    darajasida. `classify_level` qaysi darajada to'xtaganini yozib qo'yadi.
    """
    if data.get("method_type_id"):
        row = conn.execute(
            "SELECT id, subtopic_id, topic_id, section_no, name FROM method_types WHERE id=?",
            (data["method_type_id"],),
        ).fetchone()
        if row is None:
            raise QuestionValidationError(f"method_type {data['method_type_id']} topilmadi")

        # Qism mavzu odatda USULDAN olinadi. Tarixda esa ba'zi usullar
        # (moslashtirish Y-2, jadvalli test, Eyler-Venn, xaritali
        # topshiriq) rasmiy hujjatda har qism mavzuga emas, har MAVZUGA
        # bittadan biriktirilgan va mavzuning BIRINCHI qism mavzusida
        # turadi. Natijada Misr shaxslari haqidagi moslashtirish savoli
        # «Nil vodiysi va uning aholisi» qism mavzusiga tushib qolardi —
        # foydalanuvchi o'sha qism mavzuni mashq qilganda begona savol
        # chiqardi.
        #
        # `subtopic_id` ochiq berilgan bo'lsa (va u AYNI mavzuga tegishli
        # bo'lsa) — o'sha ishlatiladi. Ochiq berilmasa xatti-harakat
        # o'zgarmaydi, ya'ni matematika va fizika partiyalari
        # tegilmaydi.
        subtopic_id = row["subtopic_id"]
        berilgan = data.get("subtopic_id")
        if berilgan and berilgan != subtopic_id:
            tekshir = conn.execute(
                "SELECT topic_id FROM subtopics WHERE id=?", (berilgan,)).fetchone()
            if tekshir is None:
                raise QuestionValidationError(
                    f"subtopic {berilgan} topilmadi")
            if tekshir["topic_id"] != row["topic_id"]:
                raise QuestionValidationError(
                    f"subtopic {berilgan} usul mavzusiga ({row['topic_id']}) "
                    f"tegishli emas — biriktirish ichdan ziddiyatli")
            subtopic_id = berilgan

        return {"level": "method", "method_type_id": row["id"],
                "subtopic_id": subtopic_id, "topic_id": row["topic_id"],
                "section_no": row["section_no"], "label": row["name"]}

    if data.get("subtopic_id"):
        row = conn.execute(
            "SELECT s.id, s.name, s.topic_id, t.section_no FROM subtopics s "
            "JOIN topics t ON t.id = s.topic_id WHERE s.id=?",
            (data["subtopic_id"],),
        ).fetchone()
        if row is None:
            raise QuestionValidationError(f"subtopic {data['subtopic_id']} topilmadi")
        return {"level": "subtopic", "method_type_id": None,
                "subtopic_id": row["id"], "topic_id": row["topic_id"],
                "section_no": row["section_no"], "label": row["name"]}

    if data.get("topic_id"):
        row = conn.execute(
            "SELECT id, name_uz_lat, section_no FROM topics WHERE id=?",
            (data["topic_id"],),
        ).fetchone()
        if row is None:
            raise QuestionValidationError(f"topic {data['topic_id']} topilmadi")
        return {"level": "topic", "method_type_id": None, "subtopic_id": None,
                "topic_id": row["id"], "section_no": row["section_no"],
                "label": row["name_uz_lat"]}

    raise QuestionValidationError(
        "Taksonomiya biriktirilmagan: method_type_id, subtopic_id yoki topic_id kerak")


def _fan_id(conn: sqlite3.Connection, topic_id: int | None) -> int | None:
    """`subject_id` ni AYNAN `topic_id` dan oladi, payload'dan emas.

    Nega: agent payload'da noto'g'ri `subject_id` yozsa (masalan fizika
    `topic_id` bilan `subject_id=1`), hech qaysi tekshiruv buni ushlamasdi
    va rasm `matematika/` papkasiga tushib ketardi. `topic_id` esa
    allaqachon `resolve_taxonomy()` da tekshirilgan.
    """
    if not topic_id:
        return None
    row = conn.execute("SELECT subject_id FROM topics WHERE id=?",
                       (topic_id,)).fetchone()
    return row["subject_id"] if row else None


def find_duplicate(conn, data: dict, dedup_key: str, subject_id: int | None = None):
    """Ayni savol bazada bor-yo'qligini qaraydi.

    Foydalanuvchi qoidasi: raqami, sonlari va matni bir xil savol ikkinchi
    marta kiritilmaydi; sonlari yoki matni farq qilsa — kiritiladi.
    `norm()` sonlarni saqlaydi, shuning uchun kalit shu farqni ushlaydi.

    Tekshiruv kitoblararo: ayni masala ikki kitobda uchrasa ham bankka bir
    marta kiradi, ikkinchisi «tekshirilgan» ro'yxatiga yoziladi.

    O'ZINI takror sanamaydi — aks holda partiyani qayta ishga tushirish
    (`save` idempotent bo'lishi kerak) savolni o'chirib yuborardi.
    """
    # Fan doirasida: qisqa savol («Jism 5 s da qancha yo'l bosadi?») boshqa
    # fanda ham xuddi shunday normallashishi mumkin. Bugungi bazada bunday
    # to'qnashuv 0 ta, lekin fizika 766 qator qo'shgach ehtimol ortadi.
    shart = ("""SELECT id, source_ref FROM question_bank_v2
                 WHERE dedup_key = ?
                   AND NOT (source_pdf = ? AND source_page = ? AND source_number = ?)""")
    parametrlar = [dedup_key, data["source_pdf"], data["source_page"],
                   str(data.get("source_number", ""))]
    if subject_id is not None:
        shart += " AND subject_id = ?"
        parametrlar.append(subject_id)
    return conn.execute(shart + " ORDER BY id LIMIT 1", parametrlar).fetchone()


def save_question(data: dict) -> dict:
    """Savolni render qilib bazaga yozadi. QC natijalari data ichida keladi."""
    missing = [k for k in REQUIRED if not data.get(k)]
    if missing:
        raise QuestionValidationError(
            f"Yetishmayotgan maydonlar: {', '.join(missing)}")

    conn = db()
    taxonomy = resolve_taxonomy(conn, data)

    # Misol qaysi kitobning qaysi betidan olinganini o'qishga qulay ko'rinishda
    # ham saqlaymiz — hisobot va bot javoblarida havola sifatida ishlatiladi.
    # Chaqiruvchi qisqa nom bergan bo'lsa — o'sha ishlatiladi. DOCX manbalari
    # `SOURCE_BOOKS` da yo'q (ular loyihaga nisbiy TO'LIQ YO'L bilan
    # saqlanadi, chunki `UNIQUE` cheklovi fanlararo to'qnashmasligi kerak),
    # shuning uchun zaxira qiymat butun yo'l bo'lib chiqardi va o'quvchi
    # havolada 110 belgili yo'lni ko'rardi.
    book = (data.get("source_book")
            or SOURCE_BOOKS.get(data["source_pdf"], data["source_pdf"]))
    src_num = str(data.get("source_number", ""))
    # Ba'zi kitoblar bir necha PDF ga bo'lingan (IDC 3 — 4 fayl), shuning uchun
    # PDF beti kitob beti bilan mos kelmaydi. Agent skanda chop etilgan bet
    # raqamini o'qisa, havolada o'sha ko'rsatiladi — o'quvchi kitobdan topsin.
    # `source_page` esa har doim PDF beti bo'lib qoladi: ledger unga bog'langan.
    page_book = data.get("source_page_book")
    shown_page = page_book if page_book else data["source_page"]
    if data["source_kind"].startswith("fizika_mock"):
        # DOCX da bet yo'q: `source_page` = savol raqami (ledger shunga
        # bog'langan). «36-bet» deb yozish o'quvchini chalg'itardi.
        source_ref = f"{book}, №{src_num}"
    else:
        source_ref = f"{book}, {shown_page}-bet, №{src_num}"

    answer_kind = data.get("answer_kind", "mcq")
    if answer_kind not in ("mcq", "ochiq"):
        raise QuestionValidationError(
            f"answer_kind '{answer_kind}' noto'g'ri: 'mcq' yoki 'ochiq'")
    if answer_kind == "mcq" and not data.get("options"):
        raise QuestionValidationError("MCQ savolda variantlar bo'lishi shart")

    options_json = (json.dumps(data.get("options"), ensure_ascii=False)
                    if data.get("options") else None)
    dedup_key = (norm(data["latex_body"]) + "|"
                 + answer_value(options_json, data["answer_key"]))

    # Fan `topic_id` dan hal qilinadi (payload'dan emas) — takror qidiruvi
    # ham, rasm papkasi ham, render preambulasi ham shunga tayanadi.
    subject_id = _fan_id(conn, taxonomy["topic_id"])

    # CHIZMA KUTAYOTGAN savol takror tekshiruvidan OZOD. Sababi: bunday
    # savolni ajratib turadigan narsa aynan CHIZMA, u esa hali yo'q —
    # matn va javob bir xil bo'lgani uchun ikki BOSHQA savol bitta
    # `dedup_key` oladi va ikkinchisi jimgina tashlanadi. `optika` faylida
    # #67 va #69 aynan shunday yo'qolgan: matni bir xil («G nuqtadan
    # ko'zguga qaralganda qaysi nuqtalarni ko'rish mumkin?»), chizmasi
    # boshqa. Chizma qo'shilgach ular baribir farqlanadi; shu paytgacha
    # ortiqcha nusxa saqlash ma'lumot yo'qotishdan afzal — nusxani odam
    # birlashtira oladi, yo'qolgan savolni esa hech kim tiklamaydi.
    chizma_kutmoqda = "chizma_kutilmoqda" in (
        data.get("needs_human_reason") or "")
    twin = (None if chizma_kutmoqda
            else find_duplicate(conn, data, dedup_key, subject_id))
    if twin is not None:
        conn.execute(
            """INSERT OR REPLACE INTO qbank_skipped_duplicates (
                   source_pdf, source_book, source_page, source_page_book,
                   source_number, source_ref, duplicate_of_id,
                   duplicate_of_ref, dedup_key, stem_text)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (data["source_pdf"], book, data["source_page"], page_book,
             src_num, source_ref, twin["id"], twin["source_ref"],
             dedup_key, data.get("stem_text")),
        )
        conn.commit()
        conn.close()
        return {"status": "duplicate", "image": None, "width": 0, "height": 0,
                "method": taxonomy["label"], "level": taxonomy["level"],
                "reason": f"takror: {twin['source_ref']} (id={twin['id']})"}

    slug =f"{Path(data['source_pdf']).stem}_p{data['source_page']}_{data.get('source_number', 'x')}"
    slug = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in slug)
    image_path = subject.image_dir(subject_id) / f"{slug}.jpg"
    fan_kodi = subject.fan(subject_id).code

    info = render_question(data["latex_body"], image_path, subject_code=fan_kodi)

    # Bazada NISBIY yo'l saqlanadi. `subject.image_dir()` absolyut Path
    # qaytaradi, mavjud 20 900 qator esa `data/qbank_v2_images/...` shaklida —
    # absolyut yo'l serverda ishlamaydi va mashinaga bog'lanib qoladi.
    try:
        saqlanadigan_yol = image_path.relative_to(subject.ILDIZ).as_posix()
    except ValueError:
        saqlanadigan_yol = image_path.as_posix()

    qc = {k: data.get(k) for k in ("qc_visual", "qc_answer", "qc_classify")}
    failed = [k for k, v in qc.items() if v != "pass"]
    # Chaqiruvchi bergan sabab HAR DOIM saqlanadi. Ilgari uchala QC 'pass'
    # bo'lsa u jimgina tashlanardi — natijada usul topilmagan savol
    # (`needs_human_reason='usul_yoq'`) sababsiz `qc_passed` bo'lib ketardi
    # va karantin uni topa olmasdi.
    berilgan_sabab = data.get("needs_human_reason")
    if failed:
        status = "needs_human"
        reason = berilgan_sabab or f"QC o'tmadi: {', '.join(failed)}"
    elif info.get("overflow"):
        status = "needs_human"
        reason = "mazmun chekkadan chiqib kesilgan (overfull hbox)"
    elif info["too_tall"]:
        status = "needs_human"
        reason = f"rasm juda baland ({info['height']}px)"
    elif berilgan_sabab:
        status = "needs_human"
        reason = berilgan_sabab
    else:
        status = "qc_passed"
        reason = None

    # `INSERT OR REPLACE` — bu YO'L bilan qayta import IDEMPOTENT bo'ladi
    # (bir savol qayta kiritilsa yangilanadi, ikkinchi nusxa hosil
    # bo'lmaydi). LEKIN u xavfli chekkaga ega: (`source_pdf`,
    # `source_page`, `source_number`) uchligi TASODIFAN mos kelsa,
    # butunlay BOSHQA savolning qatori jimgina o'chib ketadi.
    #
    # `tg-52` shunday holatga duch keldi: `Innova AzerUz` da bir bo'limning
    # savollarini `t2-1..t2-15` slotlariga kiritish o'sha slotlarda turgan
    # BOSHQA bo'limning 15 qatorini o'chirib yuborardi. U buni o'zi payqab
    # to'xtadi — darvozalar bunday yo'qotishni KO'RMAYDI, chunki qator
    # soni to'g'ri qolib, faqat mazmun almashadi.
    eski = conn.execute(
        "SELECT stem_text FROM question_bank_v2"
        " WHERE source_pdf=? AND source_page=? AND source_number=?",
        (data["source_pdf"], data["source_page"], src_num)).fetchone()
    if eski is not None:
        a = norm(eski["stem_text"] or "")
        b = norm(data.get("stem_text") or "")
        # Matn butunlay boshqa bo'lsa — bu yangilash emas, TO'QNASHUV.
        # Ataylab almashtirilayotgan bo'lsa chaqiruvchi buni aytadi.
        if a and b and a != b and not data.get("matn_almashtirildi"):
            umumiy = len(set(a.split()) & set(b.split()))
            agar = umumiy / max(1, len(set(a.split()) | set(b.split())))
            if agar < 0.4:
                raise QuestionValidationError(
                    f"TO'QNASHUV: {data['source_pdf']} b{data['source_page']} "
                    f"#{src_num} slotida BOSHQA savol turibdi "
                    f"(o'xshashlik {agar:.2f}). Kiritilsa u jimgina "
                    f"o'chirilardi. Boshqa `source_number` tanlang yoki "
                    f"ataylab almashtirayotgan bo'lsangiz "
                    f"`matn_almashtirildi: true` bering.")

    conn.execute(
        """INSERT OR REPLACE INTO question_bank_v2 (
            source_pdf, source_page, source_number, source_kind,
            source_book, source_ref, source_page_book, dedup_key,
            latex_body, stem_text, options_json, answer_key, answer_explanation,
            image_path, image_width, image_height, figure_kind,
            section_no, topic_id, subtopic_id, method_type_id, classify_level,
            classify_reason, difficulty_ball, difficulty_level,
            qc_visual, qc_answer, qc_classify, qc_notes,
            status, needs_human_reason, priority,
            subject_id, answer_kind, method_proposal_id
        ) VALUES (?,?,?,?, ?,?,?,?, ?,?,?,?,?, ?,?,?,?, ?,?,?,?,?, ?,?,?, ?,?,?,?, ?,?,?, ?,?,?)""",
        (
            data["source_pdf"], data["source_page"], src_num,
            data["source_kind"],
            book, source_ref, page_book, dedup_key,
            data["latex_body"], data["stem_text"], options_json,
            data["answer_key"], data.get("answer_explanation"),
            saqlanadigan_yol, info["width"], info["height"],
            data.get("figure_kind", "none"),
            taxonomy["section_no"], taxonomy["topic_id"], taxonomy["subtopic_id"],
            taxonomy["method_type_id"], taxonomy["level"],
            data.get("classify_reason"),
            data.get("difficulty_ball"), data.get("difficulty_level"),
            qc["qc_visual"], qc["qc_answer"], qc["qc_classify"], data.get("qc_notes"),
            status, reason, PRIORITY.get(data["source_kind"], 2),
            subject_id, answer_kind, data.get("method_proposal_id"),
        ),
    )
    conn.commit()
    conn.close()

    return {"status": status, "image": str(image_path), **info,
            "method": taxonomy["label"], "level": taxonomy["level"], "reason": reason}


def cmd_save(json_path: str) -> None:
    payload = json.loads(Path(json_path).read_text(encoding="utf-8"))
    items = payload if isinstance(payload, list) else [payload]
    for item in items:
        result = save_question(item)
        if result["status"] == "duplicate":
            # Bankka kirmadi, lekin bet tekshirilgan hisoblanadi —
            # yozuvi `qbank_skipped_duplicates` jadvalida qoladi.
            print(f"DUP {'duplicate':12} b{item['source_page']} "
                  f"#{item.get('source_number', '?')}")
            print(f"     {result['reason']}")
            continue
        mark = "OK " if result["status"] == "qc_passed" else "!! "
        print(f"{mark}{result['status']:12} {result['image']}  "
              f"{result['width']}x{result['height']}  -> {result['method'][:50]}")
        if result["reason"]:
            print(f"     sabab: {result['reason']}")


# ---------------------------------------------------------------- hisobot

def cmd_rerender() -> None:
    """Barcha savollarni bazadagi LaTeX'dan qayta render qiladi.

    Preamble yoki watermark o'zgarganda kerak: eski rasmlar yangi standartga keltiriladi
    va overflow tekshiruvidan o'tkaziladi. QC natijalari tegilmaydi — faqat rasm va
    overflow sababli `needs_human` bo'lish holati yangilanadi.
    """
    conn = db()
    rows = conn.execute(
        "SELECT id, latex_body, image_path, status, needs_human_reason, "
        "qc_visual, qc_answer, qc_classify FROM question_bank_v2 ORDER BY id"
    ).fetchall()

    changed = 0
    for row in rows:
        info = render_question(row["latex_body"], row["image_path"])
        qc_failed = [k for k in ("qc_visual", "qc_answer", "qc_classify") if row[k] != "pass"]

        if qc_failed:
            status, reason = "needs_human", f"QC o'tmadi: {', '.join(qc_failed)}"
        elif info["overflow"]:
            status, reason = "needs_human", "mazmun chekkadan chiqib kesilgan (overfull hbox)"
        elif info["too_tall"]:
            status, reason = "needs_human", f"rasm juda baland ({info['height']}px)"
        else:
            status, reason = "qc_passed", None

        conn.execute(
            "UPDATE question_bank_v2 SET image_width=?, image_height=?, status=?, "
            "needs_human_reason=? WHERE id=?",
            (info["width"], info["height"], status, reason, row["id"]),
        )
        if status != row["status"]:
            changed += 1
            print(f"  id={row['id']}: {row['status']} -> {status}"
                  + (f"  ({reason})" if reason else ""))

    conn.commit()
    conn.close()
    print(f"{len(rows)} savol qayta render qilindi, {changed} tasining holati o'zgardi")


def cmd_report() -> None:
    conn = db()
    total_methods = conn.execute("SELECT count(*) FROM method_types").fetchone()[0]
    row = conn.execute(
        "SELECT count(*) total, sum(status='qc_passed') ok, "
        "sum(status='needs_human') human, sum(status='rejected') rej "
        "FROM question_bank_v2"
    ).fetchone()
    covered = conn.execute(
        "SELECT count(DISTINCT method_type_id) FROM question_bank_v2 WHERE status='qc_passed'"
    ).fetchone()[0]

    print(f"Savollar:  jami {row['total'] or 0}  |  qc_passed {row['ok'] or 0}  |  "
          f"needs_human {row['human'] or 0}  |  rejected {row['rej'] or 0}")
    print(f"Usul qamrovi: {covered} / {total_methods}")

    print("\nBo'limlar bo'yicha:")
    for r in conn.execute(
        "SELECT section_no, count(*) n FROM question_bank_v2 WHERE status='qc_passed' "
        "GROUP BY section_no ORDER BY 1"
    ):
        print(f"  bo'lim {r['section_no']:2}: {r['n']:5}")


# ---------------------------------------------------------------- CLI

def main(argv: list[str]) -> None:
    if not argv:
        raise SystemExit(__doc__)
    cmd, *rest = argv

    if cmd == "pages":
        cmd_pages(rest[0], int(rest[1]), int(rest[2]))
    elif cmd == "ledger":
        {"init": cmd_ledger_init, "status": cmd_ledger_status}[rest[0]]()
    elif cmd == "taxonomy":
        if rest[0] == "topics":
            cmd_taxonomy_topics(rest[1] if len(rest) > 1 else None)
        elif rest[0] == "methods":
            cmd_taxonomy_methods(int(rest[1]))
        else:
            raise SystemExit(__doc__)
    elif cmd == "save":
        cmd_save(rest[0])
    elif cmd == "rerender":
        cmd_rerender()
    elif cmd == "report":
        cmd_report()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
