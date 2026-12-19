"""Ma'lumot darvozalari: buzilgan qator keyingi partiyalarga tarqalmasligi kafolati."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "qbank"))

import gates as G  # noqa: E402


def _violations(results, name):
    for r in results:
        if r.name == name:
            return r.violations
    raise AssertionError(f"'{name}' darvozasi topilmadi: {[r.name for r in results]}")


def test_clean_database_passes_all_gates(store, payload):
    """Toza baza barcha darvozalardan o'tadi."""
    store.save_question(payload)
    results = G.run_all(store.db(), image_root=Path("."))

    assert all(not r.violations for r in results), \
        {r.name: r.violations for r in results if r.violations}


def test_gate_catches_missing_required_field(store, payload):
    """VC-010 / TEST-010: qc_passed qatorda bo'sh majburiy maydon tutiladi."""
    store.save_question(payload)
    conn = store.db()
    conn.execute("UPDATE question_bank_v2 SET classify_reason = NULL")
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path(".")), "rows_complete")


def test_gate_catches_missing_image_file(store, payload):
    """VC-011 / TEST-011: diskda yo'q rasm tutiladi."""
    store.save_question(payload)
    conn = store.db()
    conn.execute("UPDATE question_bank_v2 SET image_path = 'yoq/rasm.jpg'")
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path(".")), "images_exist")


def test_gate_catches_wrong_image_width(store, payload):
    """VC-011 / TEST-011: noto'g'ri enli rasm tutiladi."""
    store.save_question(payload)
    conn = store.db()
    conn.execute("UPDATE question_bank_v2 SET image_width = 640")
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path(".")), "images_exist")


def test_gate_catches_inconsistent_qc(store, payload):
    """VC-012 / TEST-012: qc_passed bo'lib QC o'tmagan qator tutiladi."""
    store.save_question(payload)
    conn = store.db()
    conn.execute("UPDATE question_bank_v2 SET qc_visual = 'fail'")
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path(".")), "qc_consistent")


def test_final_gate_catches_unfinished_pages(store):
    """VC-013 / TEST-013: tugallanmagan bet yakuniy darvozada tutiladi."""
    conn = store.db()
    conn.execute(
        "INSERT INTO qbank_pages (source_pdf, page_no, source_kind, status) "
        "VALUES ('a.pdf', 1, 'mock', 'pending')"
    )
    conn.commit()

    assert not _violations(G.run_all(conn, image_root=Path(".")), "pages_finished")
    assert _violations(G.run_all(conn, image_root=Path("."), final=True), "pages_finished")


def test_final_gate_requires_skip_reason(store):
    """VC-013 / TEST-013: sababsiz 'skipped' bet tutiladi."""
    conn = store.db()
    conn.execute(
        "INSERT INTO qbank_pages (source_pdf, page_no, source_kind, status, notes) "
        "VALUES ('a.pdf', 1, 'mock', 'skipped', NULL)"
    )
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path("."), final=True), "pages_finished")


def test_no_external_api_imports():
    """VC-014 / TEST-014: pipeline tashqi servisga ulanmaydi."""
    assert not G.scan_forbidden_imports()


def test_forbidden_import_would_be_caught(tmp_path):
    """VC-014 kafolati bo'sh emas: taqiqlangan import chindan tutiladi."""
    (tmp_path / "bad.py").write_text("import openai\n", encoding="utf-8")

    assert G.scan_forbidden_imports([tmp_path])


def test_gate_catches_missing_options(store, payload):
    """Har savolda variantlar bo'lishi shart (foydalanuvchi talabi)."""
    store.save_question(payload)
    conn = store.db()
    conn.execute("UPDATE question_bank_v2 SET options_json = NULL")
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path(".")), "options_present")


def test_gate_catches_answer_not_in_options(store, payload):
    """To'g'ri javob variantlar orasida bo'lishi shart."""
    store.save_question(payload)
    conn = store.db()
    conn.execute("UPDATE question_bank_v2 SET answer_key = 'Z'")
    conn.commit()

    assert _violations(G.run_all(conn, image_root=Path(".")), "options_present")


# ═════════════ Ko'p fanlilik darvozalari (Faza 6) ═════════════

def _fizika_taksonomiya(store):
    """Fizika mavzusi/qism mavzusi/usuli — fizika darvozalarini sinash uchun."""
    conn = __import__("sqlite3").connect(store.DB_PATH)
    conn.executescript("""
        INSERT INTO topics (id, name_uz_lat, subject_id, section_no)
            VALUES (267, '1. Kinematika', 4, 1);
        INSERT INTO subtopics (id, topic_id, name) VALUES (10001, 267, 'Mexanik harakat');
        INSERT INTO method_types (id, subtopic_id, topic_id, section_no, name)
            VALUES (2141, 10001, 267, 1, 'Tekis harakatda yo''l');
    """)
    conn.commit()
    conn.close()


def test_ochiq_savol_options_darvozasidan_otadi(store, payload):
    """TEST-028: `answer_kind='ochiq'` da variant talab qilinmaydi."""
    payload.update(answer_kind="ochiq", options=None, answer_key="4\\sqrt{3}")
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        assert _violations(G.run_all(conn), "options_present") == []
    finally:
        conn.close()


def test_ochiq_savolda_javob_bosh_bolsa_buziladi(store, payload):
    """TEST-028: ochiq savolda `answer_key` bo'sh bo'lsa darvoza ushlaydi."""
    payload.update(answer_kind="ochiq", options=None, answer_key="12")
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        conn.execute("UPDATE question_bank_v2 SET answer_key=''")
        conn.commit()
        assert _violations(G.run_all(conn), "options_present")
    finally:
        conn.close()


def test_usulsiz_savol_rows_complete_dan_otadi(store, payload):
    """TEST-049: karantindagi savol (`method_type_id` yo'q) darvozani buzmaydi.

    `REQUIRED_COLUMNS` dan `method_type_id` ataylab olib tashlangan —
    aks holda usul karantini g'oyasi darvoza bilan ziddiyatga kirardi.
    """
    payload.pop("method_type_id")
    payload["subtopic_id"] = 45
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        assert _violations(G.run_all(conn), "rows_complete") == []
    finally:
        conn.close()


def test_subject_consistent_nomuvofiqlikni_ushlaydi(store, payload):
    """TEST-053: `subject_id` `topics` bilan mos kelmasa darvoza buziladi."""
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        conn.execute("UPDATE question_bank_v2 SET subject_id=4")
        conn.commit()
        buzilish = _violations(G.run_all(conn), "subject_consistent")
        assert buzilish, "noto'g'ri subject_id sezilmadi"
    finally:
        conn.close()


def test_rasm_notogri_fan_papkasida_ushlanadi(store, payload):
    """TEST-033: rasm boshqa fan papkasida bo'lsa darvoza buziladi."""
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        conn.execute(
            "UPDATE question_bank_v2 SET image_path='data/qbank_v2_images/fizika/x.jpg'")
        conn.commit()
        assert _violations(G.run_all(conn), "rasm_fan_papkasi")
    finally:
        conn.close()


def test_izotop_darvozasi_faqat_fizikaga(store, payload):
    """TEST-050: fizika darvozasi matematika savoliga qo'llanmaydi."""
    payload["stem_text"] = "88225Ra yadrosi haqida"      # yalang'och izotop
    store.save_question(payload)                          # topic 183 -> matematika

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        assert _violations(G.run_all(conn), "izotop_shakli") == [], \
            "fizika darvozasi matematika savolini ushladi"
    finally:
        conn.close()


def test_izotop_darvozasi_fizikada_ushlaydi(store, payload):
    """TEST-031: fizika savolida yalang'och izotop tutiladi."""
    _fizika_taksonomiya(store)
    payload.update(method_type_id=2141, stem_text="88225Ra yadrosi yemirildi")
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        buzilish = _violations(G.run_all(conn), "izotop_shakli")
        assert buzilish, "yalang'och izotop sezilmadi"
    finally:
        conn.close()


def test_tikz_makros_orqali_chizma_qabul_qilinadi(store, payload):
    r"""TEST-032: kutubxona makrosi ham chizma hisoblanadi.

    Savol `\shakl{\grafikXT{...}}` yozishi mumkin — u yerda «tikzpicture»
    so'zi YO'Q, u kompilyatsiyada paydo bo'ladi.
    """
    # Fizika savoli: matematika preambulasi bu makroslarni YUKLAMAYDI
    # (ustuvor cheklov), shuning uchun test fizika taksonomiyasidan boradi.
    _fizika_taksonomiya(store)
    payload.update(method_type_id=2141, figure_kind="tikz")
    payload["latex_body"] = (payload["latex_body"] +
                             "\n\\shakl{\\grafikXT{6}{6}{(0,1) (2,3)}{s}{m}}\n")
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        conn.execute("UPDATE question_bank_v2 SET status='qc_passed'")
        conn.commit()
        assert _violations(G.run_all(conn), "tikz_bor") == [], \
            "makros orqali chizma tanilmadi"
    finally:
        conn.close()


def test_tikz_deb_belgilangan_chizmasiz_savol_ushlanadi(store, payload):
    """TEST-032: `figure_kind='tikz'`, lekin chizma umuman yo'q."""
    payload["figure_kind"] = "tikz"
    store.save_question(payload)

    conn = __import__("sqlite3").connect(store.DB_PATH)
    try:
        conn.execute("UPDATE question_bank_v2 SET status='qc_passed'")
        conn.commit()
        assert _violations(G.run_all(conn), "tikz_bor")
    finally:
        conn.close()


def test_migrations_papkasi_api_darvozasida():
    """TEST-054: `SCAN_DIRS` butun `migrations/` ni qamraydi."""
    yollar = [str(p) for p in G.SCAN_DIRS]
    assert any(p.endswith("migrations") for p in yollar), \
        f"migrations papkasi skanlanmaydi: {yollar}"
