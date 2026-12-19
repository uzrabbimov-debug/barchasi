# -*- coding: utf-8 -*-
"""FIZIKA — BOT RELEASE CANDIDATE (clean bank A → botga mos pool).

Clean bankdagi ACTIVATION_READY (A) — kontent jihatidan tayyor degani.
Bu skript har A savolni BOT RUNTIME ga moslik tekshiruvidan o'tkazadi
(namuna emas — 6232 tasining hammasi) va immutable release snapshot quradi:

    data/rebuild/fizika_bot_release_candidate.db
    audit/fizika/bot_release/FIZIKA_RELEASE_MANIFEST.csv
    audit/fizika/bot_release/FIZIKA_BLOCKED.csv
    audit/fizika/bot_release/FIZIKA_RELEASE_COUNTS.json
    audit/fizika/bot_release/FIZIKA_TECH_RECOVERABLE.csv   (C = 16)
    audit/fizika/bot_release/FIZIKA_IMAGE_MANIFEST.csv     (deploy'da sha tekshiruvi)

17 TEKSHIRUV (har biri alohida ustun; talabdagi 16 ta + variant provenansi):
   1 canonical_id      tests da qator bor (yo'q bo'lsa — INSERT, bloker emas)
   2 subject           mavzu Fizika (subject_id=4)
   3 topic_exists      mavzu bazada bor
   4 topic_in_bot      INOVA taksonomiyasi (fzi_*), section_no>0 — o'quvchi ko'radi
   5 type              bot qo'llaydigan tur (mcq; tests.answer_kind bilan mos)
   6 options           variantlar to'liq, bo'sh emas, takrorsiz, harflar noyob
   7 key               manba kaliti (VERIFIED/RECOVERED), variantlar ichida
   8 text              savol matni bo'sh emas
   9 formula           Telegram kartasi (bot `_card_unicode`) va Mini App (KaTeX
                       0.16.11 — index.html bilan bir xil) — qoldiq LaTeX / parse
                       xatosi yo'q; `\\sqrt` → «√» saqlanadi
  10 image_ref         rasm kerak bo'lsa yo'li bor
  11 image_file        fayl bor, ochiladi, o'lchami Telegram cheklovida
  12 media_type        JPEG/PNG
  13 duplicate         kanonik qator; release poolida takror yo'q
  14 encoding          mojibake / U+FFFD / boshqaruv belgisi yo'q
  15 telegram_html     zaxira matn yo'li HTML ni buzmaydi, 4096 dan oshmaydi
  16 miniapp_json      `_savol` yuklamasi JSON orqali o'zgarishsiz o'tadi
  17 option_correction variantlar bankdagidan o'zgarmagan. Clean bank «tuzatgan»
                       variantlar INOVA PDF matn qatlamidan (OCR) olingan: 39198 da
                       «1,5» → «l,5.», 41266 da «1,4·10¹⁵» → «1,4∙1015.» (daraja
                       yo'qolgan). Telegram tayyor JPEG ni ko'rsatadi, Mini App esa
                       variant MATNINI tugmada — noto'g'ri son chiqadi. Ekspert
                       tasdiqlamaguncha bunday savol release qilinmaydi.

BIRLAMCHI BLOKER tartibi (bir nechta muammo bo'lsa birinchisi birlamchi,
qolganlari `secondary_flags` da): KEY → TOPIC → TYPE → MEDIA → FORMULA →
DUPLICATE → OTHER.

Kontent O'ZGARTIRILMAYDI: matn, variant, kalit clean bankdan so'zma-so'z
olinadi. Mavzu faqat clean bankdagi deterministik dalil (TOPIC_DIRECT /
INOVA_EXACT_TWIN / INOVA_BOOK_PAGE) bo'yicha. L1–L5 NULL.

Bot bazasi (`--baza`) faqat `mode=ro` ochiladi.

    python tools/kontent_audit/fizika_bot_release.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_final_clean import ichki_norm  # noqa: E402
from tools.kontent_audit.fizika_tungi_moslik import norm  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ILDIZ = Path("E:/soxb/testyangiloyiha")
CLEAN = Path("data/rebuild/fizika_final_clean.db")
CLEAN_CSV = Path("audit/fizika/FINAL_CLEAN_QUESTION_BANK.csv")
RC = Path("data/rebuild/fizika_bot_release_candidate.db")
CHIQ = Path("audit/fizika/bot_release")
KATEX_JS = Path(__file__).with_name("fizika_katex_tekshir.js")
FIZIKA = 4
BANK_SHA = "800eda5258164ec43580371c2bb77da2e5145b085b6662978c28a9e118ba312d"

KALIT_OK = {"SOURCE_KEY_VERIFIED", "SOURCE_KEY_RECOVERED"}
BLOK_TARTIB = ["KEY", "TOPIC", "TYPE", "MEDIA", "FORMULA", "DUPLICATE", "OTHER"]
TEKSHIRUVLAR = ["canonical_id", "subject", "topic_exists", "topic_in_bot", "type",
                "options", "key", "text", "formula", "image_ref", "image_file",
                "media_type", "duplicate", "encoding", "telegram_html", "miniapp_json",
                "option_correction"]
# tekshiruv → bloker toifasi
TOIFA = {"canonical_id": "OTHER", "subject": "TOPIC", "topic_exists": "TOPIC",
         "topic_in_bot": "TOPIC", "type": "TYPE", "options": "OTHER", "key": "KEY",
         "text": "OTHER", "formula": "FORMULA", "image_ref": "MEDIA",
         "image_file": "MEDIA", "media_type": "MEDIA", "duplicate": "DUPLICATE",
         "encoding": "OTHER", "telegram_html": "OTHER", "miniapp_json": "OTHER",
         "option_correction": "OTHER"}

RASM_KERAK = re.compile(r"rasm|grafik|chizma|sxema|diagramma|shakl(da|dagi)|jadval(da|dagi)",
                        re.I)
JOY_TUTAR = {"(rasmda)", "rasmda", "(rasmga qarang)"}
MOJIBAKE = re.compile(r"\ufffd|Ð[\x80-\xbf]|Ã[\x80-\xbf]|â€")
BOSHQARUV = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
INOVA_MANBA = re.compile(r"^inova:INNOVA_(\d{3}):(\d+)$")
# Telegram sendPhoto: eni+bo'yi <= 10000, nisbat <= 20, hajm <= 10 MB
TG_ENI_BOYI, TG_NISBAT, TG_HAJM = 10000, 20, 10 * 1024 * 1024
TG_MATN = 4096


# ─────────────────────────────── yordamchilar ────────────────────────────
def ro(yol: Path) -> sqlite3.Connection:
    c = sqlite3.connect(f"file:{Path(yol).as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c


def sha_fayl(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def barqaror_kalit(source: str, question_text: str) -> str:
    """Server/lokal `id` lari mos kelmaydi — importer shu kalit bilan topadi.

    INOVA: `tests.source` noyob (inova:INNOVA_NNN:n). Arxiv (bank:) da
    `source` takrorlanadi (2246 ta) — matn xeshi qo'shiladi.
    """
    if INOVA_MANBA.match(source or ""):
        return source
    return f"{source}|{hashlib.sha1((question_text or '').encode('utf-8')).hexdigest()[:16]}"


def formula_lint(t: str) -> list[str]:
    out = []
    if len(re.findall(r"(?<!\\)\$", t or "")) % 2:
        out.append("DOLLAR_TOQ")
    for m in re.finditer(r"(?<!\\)\$(.*?)(?<!\\)\$", t or "", re.S):
        if m.group(1).count("{") != m.group(1).count("}"):
            out.append("QAVS_BALANS")
        if not m.group(1).strip():
            out.append("BOSH_FORMULA")
    return sorted(set(out))


def karta_tekshir(t: str) -> list[str]:
    """Bot Telegram kartasi (`latex_render._card_unicode`) natijasi toza bo'lsinmi."""
    from bot.services.kontent.latex_render import _card_unicode, has_residual_latex

    out = []
    u = _card_unicode(t or "")
    if has_residual_latex(u):
        out.append("KARTA_QOLDIQ_LATEX:" + ",".join(sorted(set(re.findall(r"\\[a-zA-Z]+", u))))[:80])
    if "\\sqrt" in (t or "") and "√" not in u:
        out.append("KARTA_ILDIZ_YOQOLDI")
    return out


def katex_tekshir(yozuvlar: list[tuple[str, str]], katex_dir: str | None) -> dict | None:
    """{kalit: [xato]} — node + katex 0.16.11. Mavjud bo'lmasa None."""
    if not katex_dir or not (Path(katex_dir) / "node_modules" / "katex").exists():
        return None
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
        for k, t in yozuvlar:
            f.write(json.dumps({"k": k, "t": t}, ensure_ascii=False) + "\n")
        yol = f.name
    try:
        r = subprocess.run(["node", str(KATEX_JS), yol], capture_output=True, text=True,
                           encoding="utf-8", env={**os.environ, "KATEX_DIR": katex_dir},
                           timeout=600)
        if r.returncode != 0:
            raise RuntimeError("KaTeX tekshiruvi yiqildi: " + r.stderr[-500:])
        out = {}
        for q in r.stdout.splitlines():
            if q.strip():
                d = json.loads(q)
                out[d["k"]] = d["xato"]
        return out
    finally:
        os.unlink(yol)


def rasm_tekshir(ildiz: Path, yol: str | None, manba: str) -> tuple[dict, dict]:
    """(tekshiruvlar, rasm ma'lumoti)."""
    from PIL import Image

    t = {"image_file": True, "media_type": True}
    info = {"path": yol or "", "exists": False, "bytes": 0, "sha256": "", "w": 0, "h": 0,
            "format": "", "belongs": ""}
    if not yol:
        return t, info
    p = ildiz / yol
    if not p.is_file():
        t["image_file"] = False
        info["belongs"] = "FAYL_YOQ"
        return t, info
    info["exists"] = True
    info["bytes"] = p.stat().st_size
    info["sha256"] = sha_fayl(p)
    try:
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            info["w"], info["h"], info["format"] = im.width, im.height, im.format
    except Exception as e:  # noqa: BLE001
        t["image_file"] = False
        info["belongs"] = f"OCHILMADI:{e.__class__.__name__}"
        return t, info
    if info["format"] not in ("JPEG", "PNG"):
        t["media_type"] = False
    w, h = info["w"], info["h"]
    if not (w > 0 and h > 0 and w + h <= TG_ENI_BOYI and max(w, h) / min(w, h) <= TG_NISBAT
            and info["bytes"] <= TG_HAJM):
        t["image_file"] = False
        info["belongs"] = "TELEGRAM_CHEKLOVI"
        return t, info
    # Savolga aynan tegishlimi: INOVA rasmi nomi manba raqamidan yasalgan
    m = INOVA_MANBA.match(manba or "")
    if m:
        kutilgan = f"INNOVA_{m.group(1)}_{int(m.group(2)):03d}."
        if kutilgan not in Path(yol).name + ".":
            t["image_file"] = False
            info["belongs"] = f"BOSHQA_SAVOL_RASMI (kutilgan {kutilgan}jpg)"
            return t, info
        info["belongs"] = "NOM_MANBA_RAQAMIGA_MOS"
    else:
        info["belongs"] = "ARXIV_RASMI"
    return t, info


def telegram_zaxira(savol: str, variantlar: list[dict]) -> str:
    """`handlers/oquv/tests.py` dagi zaxira matn (karta chizilmasa) — aynan o'sha."""
    from bot.services.kontent.latex_render import to_unicode_inline

    satrlar = [f"<b>{html.escape(o['id'])})</b> {html.escape(to_unicode_inline(o['text']))}"
               for o in variantlar]
    return "❓ " + html.escape(to_unicode_inline(savol)) + "\n\n" + "\n".join(satrlar)


# ─────────────────────────────── asosiy ────────────────────────────────
def qur(baza: Path, rasm_ildiz: Path, katex_dir: str | None, clean: Path = CLEAN,
        rc: Path = RC, chiq: Path = CHIQ) -> dict:
    cs = ro(clean)
    b = ro(baza)
    csvq = {int(r["question_id"]): r for r in
            csv.DictReader(io.open(CLEAN_CSV, encoding="utf-8-sig"), delimiter=";")}

    mavzu = {r["id"]: dict(r) for r in b.execute(
        "SELECT id, code, subject_id, section_no, name_uz_lat FROM topics")}
    usul_mavzu = {r[0]: r[1] for r in b.execute("SELECT id, topic_id FROM method_types")}
    testlar = {r["id"]: dict(r) for r in b.execute(
        "SELECT t.id, t.topic_id, t.source, t.question_text, t.options, t.correct_option_id, "
        "t.answer_kind, t.image_path, t.method_type_id, t.is_published, t.is_premium_only "
        "FROM tests t JOIN topics o ON o.id = t.topic_id WHERE o.subject_id = ?", (FIZIKA,))}

    asl_variant = {r[0]: r[1] for r in cs.execute("SELECT id, options_json FROM asl_savollar")}
    tuzatish = {r[0]: r[1] for r in cs.execute(
        "SELECT question_id, source_file FROM tuzatishlar WHERE field = 'options_json'")}
    nomzod = [dict(r) for r in cs.execute(
        "SELECT * FROM savollar WHERE status_code IN ('A','C') ORDER BY question_id")]

    # ── Mini App formula: KaTeX bitta chaqiruvda ──
    yozuvlar = []
    for r in nomzod:
        v = json.loads(r["options_json"] or "[]")
        yozuvlar.append((f"{r['question_id']}:stem", r["question_text"]))
        for o in v:
            yozuvlar.append((f"{r['question_id']}:{o['id']}", o["text"]))
    ktx = katex_tekshir(yozuvlar, katex_dir)

    qatorlar, rasm_manifest = [], []
    for r in nomzod:
        q = r["question_id"]
        cr = csvq[q]
        t0 = testlar.get(q)
        v = json.loads(r["options_json"] or "[]")
        ok: dict[str, bool] = {}
        izoh: dict[str, str] = {}

        ok["canonical_id"] = t0 is not None and r["canonical_id"] == q
        if not ok["canonical_id"]:
            izoh["canonical_id"] = "tests da yo'q" if t0 is None else f"canonical={r['canonical_id']}"
        mv = mavzu.get(r["topic_id"]) if r["topic_id"] else None
        ok["topic_exists"] = mv is not None
        if not ok["topic_exists"]:
            izoh["topic_exists"] = ("topic_id yo'q (MAPPING_PENDING)" if not r["topic_id"]
                                    else f"mavzu {r['topic_id']} bazada yo'q")
        ok["subject"] = bool(mv) and mv["subject_id"] == FIZIKA
        ok["topic_in_bot"] = bool(mv) and str(mv["code"]).startswith("fzi_") and (mv["section_no"] or 0) > 0
        if mv and not ok["topic_in_bot"]:
            izoh["topic_in_bot"] = f"{mv['code']} section_no={mv['section_no']} (arxiv)"

        ok["type"] = (r["question_type"] == "MCQ" and (t0 is None or t0["answer_kind"] == "mcq")
                      and len(v) >= 2)
        if not ok["type"]:
            izoh["type"] = f"{r['question_type']}/{t0 and t0['answer_kind']}"

        harflar = [o.get("id") for o in v]
        yol = r["image_path"] or (t0 and t0["image_path"]) or None
        # «(rasmda)» — variant matni rasmda (manbada ham shunday). Faqat rasm
        # BOR bo'lsa qabul qilinadi: Telegram rasmni, Mini App rasm + harf
        # tugmalarini ko'rsatadi. Rasmsiz joy tutar — o'qib bo'lmaydigan savol.
        joy_tutar = [o for o in v if (o.get("text") or "").strip().lower() in JOY_TUTAR]
        matnlar = [ichki_norm(o.get("text", "")) for o in v if o not in joy_tutar]
        ok["options"] = (len(v) >= 2 and all((o.get("text") or "").strip() for o in v)
                         and len(set(harflar)) == len(harflar)
                         and harflar == [chr(65 + i) for i in range(len(harflar))]
                         and len(set(matnlar)) == len(matnlar)
                         and (not joy_tutar or bool(yol)))
        if not ok["options"]:
            izoh["options"] = (f"harflar={harflar}" if len(set(harflar)) != len(harflar)
                               or harflar != [chr(65 + i) for i in range(len(harflar))]
                               else "joy tutar variant, rasm yo'q" if joy_tutar and not yol
                               else "takror variant matni")

        ok["key"] = (r["answer_status"] in KALIT_OK and r["correct_option_id"] in harflar
                     and r["source_key"] == r["correct_option_id"])
        if not ok["key"]:
            izoh["key"] = f"{r['answer_status']} source={r['source_key']} bank={r['correct_option_id']}"

        ok["text"] = bool((r["question_text"] or "").strip())

        asl_v = [(o.get("id"), o.get("text")) for o in json.loads(asl_variant.get(q) or "[]")]
        ok["option_correction"] = asl_v == [(o.get("id"), o.get("text")) for o in v]
        if not ok["option_correction"]:
            eski_joy = all((t or "").strip().lower() in JOY_TUTAR for _, t in asl_v)
            izoh["option_correction"] = (
                ("joy tutar «(rasmda)» PDF matn qatlamidan to'ldirilgan" if eski_joy
                 else "bankdagi to'liq variantlar PDF matn qatlamidagi matn bilan almashtirilgan")
                + f" ({tuzatish.get(q, '?')}); ekspert tasdig'i kerak")

        # ── rasm ──
        rasm_kerak = bool(RASM_KERAK.search(r["question_text"] or ""))
        ok["image_ref"] = bool(yol) or not rasm_kerak
        if not ok["image_ref"]:
            izoh["image_ref"] = "matn rasmga ishora qiladi, rasm yo'q"
        rt, info = rasm_tekshir(rasm_ildiz, yol, t0["source"] if t0 else "")
        ok.update(rt)
        if not rt["image_file"]:
            izoh["image_file"] = info["belongs"]
        if yol:
            rasm_manifest.append({"canonical_question_id": q, **info})

        # ── formula ──
        f_bayroq = []
        matn_yuzasi = [("stem", r["question_text"])] if not yol else []
        matn_yuzasi += [(o["id"], o["text"]) for o in v]
        for nom, t in matn_yuzasi:
            for x in formula_lint(t):
                f_bayroq.append(f"{nom}:{x}")
            for x in karta_tekshir(t):
                f_bayroq.append(f"{nom}:{x}")
            if ktx is not None and f"{q}:{nom}" in ktx:
                f_bayroq.append(f"{nom}:KATEX:" + "; ".join(ktx[f"{q}:{nom}"])[:160])
        if not yol:
            # Rasmsiz savolni Telegram Pillow kartasida ko'radi — HAQIQATAN chizilsin
            from bot.services.kontent.latex_render import render_test_card_png

            png = render_test_card_png(r["question_text"], v)
            if not png or not png.startswith(b"\x89PNG"):
                f_bayroq.append("KARTA_CHIZILMADI")
        ikkinchi_darajali = []
        if yol:   # rasm bor — karta faqat zaxira yo'l (fayl o'qilmasa)
            for x in formula_lint(r["question_text"]) + karta_tekshir(r["question_text"]):
                ikkinchi_darajali.append(f"stem_zaxira:{x}")
        ok["formula"] = not f_bayroq and ktx is not None
        if ktx is None:
            izoh["formula"] = "MINIAPP_KATEX_TEKSHIRILMADI"
        elif f_bayroq:
            izoh["formula"] = " | ".join(f_bayroq)[:300]

        butun = r["question_text"] + " " + " ".join(o["text"] for o in v)
        ok["encoding"] = not (MOJIBAKE.search(butun) or BOSHQARUV.search(butun))

        zaxira = telegram_zaxira(r["question_text"], v)
        ok["telegram_html"] = len(zaxira) <= TG_MATN and "\x00" not in zaxira
        if not ok["telegram_html"]:
            izoh["telegram_html"] = f"zaxira matn {len(zaxira)} belgi"

        yuk = {"id": q, "matn": r["question_text"], "variantlar": v,
               "rasm": f"/api/savol-rasm/{q}" if yol else None}
        ok["miniapp_json"] = json.loads(json.dumps(yuk, ensure_ascii=False)) == yuk

        ok["duplicate"] = r["duplicate_of"] in (None, q) and r["status_code"] != "DUP"

        # method_type: mavzu ko'chsa eski usul boshqa mavzuniki bo'lib qoladi
        mt = t0["method_type_id"] if t0 else None
        mt_yangi = mt if (mt and usul_mavzu.get(mt) == r["topic_id"]) else None

        qatorlar.append(dict(
            q=q, r=r, cr=cr, t0=t0, v=v, ok=ok, izoh=izoh, yol=yol, mv=mv,
            rasm_kerak=rasm_kerak, formula_matn=bool(re.search(r"\$|\\[a-zA-Z]", butun)),
            ikkinchi=ikkinchi_darajali, mt_yangi=mt_yangi, mt_eski=mt))

    # ── pool ichida takror (kanonik qatordan boshqasi bloklanadi) ──
    korildi: dict[tuple, int] = {}
    for x in qatorlar:
        if x["r"]["status_code"] != "A":
            continue
        k = (norm(x["r"]["question_text"]), tuple(sorted(ichki_norm(o["text"]) for o in x["v"])))
        if k in korildi:
            x["ok"]["duplicate"] = False
            x["izoh"]["duplicate"] = f"pool ichida takror: {korildi[k]}"
        else:
            korildi[k] = x["q"]

    # ── holat ──
    manifest, bloklangan, c_qator = [], [], []
    for x in qatorlar:
        r, ok = x["r"], x["ok"]
        yiqildi = [t for t in TEKSHIRUVLAR if not ok[t]]
        toifalar = sorted({TOIFA[t] for t in yiqildi}, key=BLOK_TARTIB.index)
        if r["status_code"] == "C":
            toifalar = toifalar or ["OTHER"]
        birlamchi = toifalar[0] if toifalar else ""
        holat = "READY" if not toifalar and r["status_code"] == "A" else "BLOCKED"
        x.update(holat=holat, birlamchi=birlamchi, toifalar=toifalar, yiqildi=yiqildi)
        sabab = "; ".join(f"{t}: {x['izoh'].get(t, 'FAIL')}" for t in yiqildi)
        if r["status_code"] == "C":
            sabab = (sabab + "; " if sabab else "") + "clean bank C: " + x["cr"]["tech_reason"]
        x["sabab"] = sabab
        m = {
            "canonical_question_id": x["q"],
            "stable_key": barqaror_kalit(x["t0"]["source"] if x["t0"] else "", r["question_text"]),
            "subject_id": FIZIKA,
            "topic_id": r["topic_id"] or "",
            "topic_code": x["mv"]["code"] if x["mv"] else "",
            "subtopic_id": r["subtopic_id"] or "",
            "question_type": r["question_type"],
            "source_status": x["cr"]["source_status"],
            "answer_status": r["answer_status"],
            "key_status": "PASS" if ok["key"] else "FAIL",
            "formula_status": "PASS" if ok["formula"] else "BLOCKED",
            "media_status": ("NOT_REQUIRED" if not x["yol"] and not x["rasm_kerak"] else
                             "READY" if ok["image_ref"] and ok["image_file"] and ok["media_type"]
                             else "BLOCKED"),
            "duplicate_status": "CANONICAL" if ok["duplicate"] else "DUPLICATE",
            "bot_compatibility": "PASS" if not yiqildi else "FAIL",
            "release_status": holat,
            "block_reason": (f"ACTIVATION_BLOCKED_{birlamchi}" if holat == "BLOCKED"
                             and r["status_code"] == "A" else
                             "TECH_RECOVERABLE_NOT_PROMOTED" if r["status_code"] == "C" else ""),
            "secondary_flags": ",".join(f"BLOCKED_{t}" for t in toifalar[1:])
                               + ("," if toifalar[1:] and x["ikkinchi"] else "")
                               + ",".join(x["ikkinchi"]),
            "failed_checks": ",".join(yiqildi),
            "block_detail": sabab,
            "source_file": x["cr"]["source"],
            "source_page": x["cr"]["page"],
            "source_hash": x["cr"]["source_hash"],
            "source_question_no": x["cr"]["source_question_no"],
            "clean_status": r["status_code"],
            "image_path": x["yol"] or "",
            "has_formula": int(x["formula_matn"]),
            "option_count": len(x["v"]),
            "method_type_id_before": x["mt_eski"] or "",
            "method_type_id_release": x["mt_yangi"] or "",
            "is_published_before": x["t0"]["is_published"] if x["t0"] else "",
            "topic_id_before": x["t0"]["topic_id"] if x["t0"] else "",
        }
        m.update({f"chk_{t}": int(ok[t]) for t in TEKSHIRUVLAR})
        manifest.append(m)
        if holat == "BLOCKED" and r["status_code"] == "A":
            bloklangan.append(m)
        if r["status_code"] == "C":
            c_qator.append(m)

    # ── RC baza (immutable snapshot) ──
    _rc_yoz(rc, qatorlar, manifest)

    # ── fayllar ──
    chiq.mkdir(parents=True, exist_ok=True)
    asosiy = [m for m in manifest if m["clean_status"] == "A"]
    _csv(chiq / "FIZIKA_RELEASE_MANIFEST.csv", asosiy)
    _csv(chiq / "FIZIKA_BLOCKED.csv", bloklangan, list(asosiy[0]))
    _csv(chiq / "FIZIKA_TECH_RECOVERABLE.csv", c_qator, list(asosiy[0]))
    _csv(chiq / "FIZIKA_IMAGE_MANIFEST.csv", rasm_manifest)

    tayyor = [x for x in qatorlar if x["holat"] == "READY"]
    a = [x for x in qatorlar if x["r"]["status_code"] == "A"]
    birl = Counter(x["birlamchi"] for x in a if x["holat"] == "BLOCKED")
    sanoq = {
        "CLEAN_BANK_A": len(a),
        "BOT_COMPATIBLE": len(tayyor),
        **{f"BLOCKED_{k}": birl.get(k, 0) for k in BLOK_TARTIB},
        "BLOCKED_TOTAL": sum(birl.values()),
        "A_TOTAL": len(a),
        "A_TOPIC_MAPPED": sum(1 for x in a if x["r"]["topic_id"]),
        "A_TOPIC_UNMAPPED": sum(1 for x in a if not x["r"]["topic_id"]),
        "A_TOPIC_BLOCKED": birl.get("TOPIC", 0),
        "RC_KEY_VERIFIED": sum(1 for x in tayyor if x["r"]["answer_status"] == "SOURCE_KEY_VERIFIED"),
        "RC_KEY_RECOVERED": sum(1 for x in tayyor if x["r"]["answer_status"] == "SOURCE_KEY_RECOVERED"),
        "RC_KEY_MISSING": sum(1 for x in tayyor if x["r"]["answer_status"] == "SOURCE_KEY_MISSING"),
        "RC_KEY_CONFLICT": sum(1 for x in tayyor if x["r"]["answer_status"] == "ANSWER_CONFLICT"),
        "RC_FORMULA_PASS": sum(1 for x in a if x["ok"]["formula"]),
        "RC_FORMULA_BLOCKED": sum(1 for x in a if not x["ok"]["formula"]),
        "RC_IMAGE_REQUIRED": sum(1 for x in a if x["yol"] or x["rasm_kerak"]),
        "RC_IMAGE_READY": sum(1 for x in a if (x["yol"] or x["rasm_kerak"]) and x["ok"]["image_ref"]
                              and x["ok"]["image_file"] and x["ok"]["media_type"]),
        "RC_IMAGE_BLOCKED": sum(1 for x in a if (x["yol"] or x["rasm_kerak"]) and not (
            x["ok"]["image_ref"] and x["ok"]["image_file"] and x["ok"]["media_type"])),
        "MCQ_READY": sum(1 for x in tayyor if x["r"]["question_type"] == "MCQ"),
        "OPEN_READY": sum(1 for x in tayyor if x["r"]["question_type"] != "MCQ"),
        "IMAGE_QUESTIONS_READY": sum(1 for x in tayyor if x["yol"]),
        "FORMULA_QUESTIONS_READY": sum(1 for x in tayyor if x["formula_matn"]),
        "OPTION_COUNT_READY": dict(sorted(Counter(len(x["v"]) for x in tayyor).items())),
        "C_BEFORE": sum(1 for x in qatorlar if x["r"]["status_code"] == "C"),
        "C_RESOLVED": 0,
        "C_ACTIVATED": 0,
        "C_REMAINING": sum(1 for x in qatorlar if x["r"]["status_code"] == "C"),
        "READY_TOPICS": len({x["r"]["topic_id"] for x in tayyor}),
        "READY_TOPIC_MOVED_FROM_ARCHIVE": sum(1 for x in tayyor if x["t0"]
                                              and x["t0"]["topic_id"] != x["r"]["topic_id"]),
        "READY_METHOD_TYPE_CLEARED": sum(1 for x in tayyor if x["mt_eski"] and not x["mt_yangi"]),
        "FAILED_CHECK_COUNTS": dict(sorted(Counter(t for x in a for t in x["yiqildi"]).items())),
        "KATEX_VERIFIED": ktx is not None,
        "SOURCE_BANK_SHA256": BANK_SHA,
    }
    sanoq["RECONCILIATION_OK"] = (
        sanoq["CLEAN_BANK_A"] == sanoq["BOT_COMPATIBLE"] + sum(birl.get(k, 0) for k in BLOK_TARTIB))
    (chiq / "FIZIKA_RELEASE_COUNTS.json").write_text(
        json.dumps(sanoq, ensure_ascii=False, indent=1), encoding="utf-8")
    return sanoq


def _csv(yol: Path, qatorlar: list[dict], ustunlar: list[str] | None = None) -> None:
    ustunlar = ustunlar or (list(qatorlar[0]) if qatorlar else ["canonical_question_id"])
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ustunlar, delimiter=";", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(qatorlar)
    print(f"{len(qatorlar):>6} qator -> {yol}")


def _rc_yoz(rc: Path, qatorlar: list[dict], manifest: list[dict]) -> None:
    rc.parent.mkdir(parents=True, exist_ok=True)
    if rc.exists():
        rc.unlink()          # snapshot har safar noldan (deterministik)
    s = sqlite3.connect(rc)
    s.execute("""CREATE TABLE release_items (
        canonical_question_id INTEGER PRIMARY KEY,
        stable_key TEXT NOT NULL UNIQUE,
        subject_id INTEGER NOT NULL CHECK (subject_id = 4),
        topic_id INTEGER, topic_code TEXT, subtopic_id INTEGER,
        question_type TEXT NOT NULL, question_text TEXT NOT NULL,
        option_a TEXT, option_b TEXT, option_c TEXT, option_d TEXT, option_e TEXT,
        options_json TEXT NOT NULL, option_count INTEGER NOT NULL,
        correct_option_id TEXT, source_key TEXT, answer_status TEXT NOT NULL,
        image_path TEXT, media_status TEXT NOT NULL, formula_status TEXT NOT NULL,
        source_file TEXT, source_hash TEXT, source_page TEXT, source_question_no TEXT,
        duplicate_of INTEGER, content_status TEXT NOT NULL, clean_status TEXT NOT NULL,
        method_type_id INTEGER, difficulty_level_5 INTEGER CHECK (difficulty_level_5 IS NULL),
        release_status TEXT NOT NULL CHECK (release_status IN ('READY','BLOCKED')),
        primary_blocker TEXT, secondary_flags TEXT, failed_checks TEXT, block_detail TEXT,
        student_visible INTEGER NOT NULL DEFAULT 0 CHECK (student_visible = 0),
        CHECK (release_status = 'BLOCKED' OR (answer_status IN
               ('SOURCE_KEY_VERIFIED','SOURCE_KEY_RECOVERED') AND topic_id IS NOT NULL
               AND correct_option_id = source_key AND clean_status = 'A'))
    )""")
    s.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    for x, m in zip(qatorlar, manifest):
        r, v = x["r"], x["v"]
        ov = {o["id"]: o["text"] for o in v}
        s.execute("INSERT INTO release_items VALUES (" + ",".join("?" * 36) + ")", (
            x["q"], m["stable_key"], FIZIKA, r["topic_id"], m["topic_code"] or None,
            r["subtopic_id"], r["question_type"], r["question_text"],
            ov.get("A"), ov.get("B"), ov.get("C"), ov.get("D"), ov.get("E"),
            json.dumps(v, ensure_ascii=False), len(v), r["correct_option_id"], r["source_key"],
            r["answer_status"], x["yol"], m["media_status"], m["formula_status"],
            m["source_file"], m["source_hash"], m["source_page"], m["source_question_no"],
            r["duplicate_of"], r["content_status"], r["status_code"], x["mt_yangi"], None,
            x["holat"], x["birlamchi"] or None, m["secondary_flags"], m["failed_checks"],
            m["block_detail"], 0))
    s.executemany("INSERT INTO meta VALUES (?,?)", [
        ("source_bank_sha256", BANK_SHA), ("clean_db", str(CLEAN)),
        ("builder", "tools/kontent_audit/fizika_bot_release.py")])
    s.executescript("""
    CREATE VIEW bot_activation_ready AS
        SELECT * FROM release_items WHERE release_status = 'READY';
    CREATE VIEW bot_activation_blocked AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED';
    CREATE VIEW bot_activation_blocked_topic AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'TOPIC';
    CREATE VIEW bot_activation_blocked_media AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'MEDIA';
    CREATE VIEW bot_activation_blocked_formula AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'FORMULA';
    CREATE VIEW bot_activation_blocked_type AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'TYPE';
    CREATE VIEW bot_activation_blocked_key AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'KEY';
    CREATE VIEW bot_activation_blocked_duplicate AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'DUPLICATE';
    CREATE VIEW bot_activation_blocked_other AS
        SELECT * FROM release_items WHERE release_status = 'BLOCKED' AND primary_blocker = 'OTHER';
    """)
    s.commit()
    for p in ("quick_check", "integrity_check", "foreign_key_check"):
        natija = s.execute(f"PRAGMA {p}").fetchall()
        assert natija in ([("ok",)], []), (p, natija)
    s.close()


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default=str(ILDIZ / "data" / "ai_ustoz.db"),
                   help="bot bazasi (faqat mode=ro ochiladi)")
    p.add_argument("--rasm-ildiz", default=str(ILDIZ),
                   help="image_path nisbiy yo'llari shu papkaga nisbatan (faqat o'qiladi)")
    p.add_argument("--katex", default=os.environ.get("FIZIKA_KATEX_DIR", ""),
                   help="katex@0.16.11 o'rnatilgan papka (npm install katex@0.16.11)")
    a = p.parse_args(argv)
    if sha_fayl(Path("data/rebuild/fizika_bank.db")) != BANK_SHA:
        raise SystemExit("fizika_bank.db SHA o'zgargan — to'xtatildi")
    sanoq = qur(Path(a.baza), Path(a.rasm_ildiz), a.katex or None)
    print(json.dumps({k: v for k, v in sanoq.items() if not isinstance(v, dict)},
                     ensure_ascii=False, indent=1))
    return 0 if sanoq["RECONCILIATION_OK"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
