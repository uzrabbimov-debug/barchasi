"""Tashqi manbalar: bot sotuvlari, bank ko‘chirmalari, Telegram cheklari, Meta statistikasi.

Hech biri o‘z-o‘zidan pulni “taxmin bilan” hisobga kiritmaydi: bank va chek qatorlari
avval `kutilmoqda` / `loyiha` holatida saqlanadi, administrator tasdiqlagach yozuv bo‘ladi.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
from contextlib import closing
from pathlib import Path
import re
import sqlite3
from typing import Iterable, Optional

from .core import Line, Moliya, MoliyaError, Takror, _now, _today, tiyin

# ─────────────────────────── bot sotuvlari ───────────────────────────
PAY_TO_CASH = {"karta": "TBC", "click": "TBC", "payme": "TBC", "boshqa": "TBC", "naqd": "Naqd pul"}


def _sales(src, since, stat):
    has_subs = src.execute("SELECT 1 FROM sqlite_master WHERE name='user_subject_subscriptions'").fetchone()
    sub_fields = ("u.id subscription_id, u.starts_at, u.ends_at, u.status subscription_status, u.subject_id subscription_subject" if has_subs else
                  "NULL subscription_id, NULL starts_at, NULL ends_at, NULL subscription_status, NULL subscription_subject")
    sub_join = ("""LEFT JOIN user_subject_subscriptions u ON u.id=(
                     SELECT MAX(id) FROM user_subject_subscriptions WHERE sale_id=s.id)""" if has_subs else "")
    fields = {r[1] for r in src.execute("PRAGMA table_info(sales)")}
    tariff_fields = {r[1] for r in src.execute("PRAGMA table_info(tariffs)")}
    tariff_subject = "t.subject_id" if "subject_id" in tariff_fields else "NULL"
    for r in src.execute(f"""SELECT s.*, c.first_name, c.last_name, c.phone, t.name tariff_name,
            {tariff_subject} tariff_subject, {sub_fields}
            FROM sales s LEFT JOIN customers c ON c.id=s.customer_id LEFT JOIN tariffs t ON t.id=s.tariff_id
            {sub_join} WHERE s.created_at>=? ORDER BY s.id""", (since,)):
        if r["payment_status"] != "paid" or not r["amount_paid"]:
            stat["otkazildi"] += 1
            continue
        kind = (r["product"] if "product" in fields else None) or ("kurs" if r["tariff_id"] else "boshqa")
        start = (r["starts_at"] or r["created_at"])[:10]
        end = r["ends_at"]
        if not end and kind == "kurs" and r["days"]:
            end = (dt.date.fromisoformat(start) + dt.timedelta(days=int(r["days"]))).isoformat()
        yield dict(sold_at=r["created_at"][:19], unit_price=tiyin(r["amount_paid"]), subject_id=r["subject_id"] or r["subscription_subject"] or r["tariff_subject"],
                   product_type=kind, product_name=(r["product_name"] if "product_name" in fields else None) or r["tariff_name"] or kind,
                   customer_name=" ".join(x for x in (r["first_name"], r["last_name"]) if x) or None,
                   customer_id=r["customer_id"], subscription_id=r["subscription_id"],
                   phone=r["phone"], payment_type=r["payment_method"], receipt_file=r["receipt_file_id"],
                   course_start=start if end else None, course_end=end[:10] if end else None,
                   source_key=f"bot_sales:{r['id']}", source="bot_sotuv", note=(r["note"] or "")[:500])


def _payments(src, since, stat):
    ucols = {r[1] for r in src.execute("PRAGMA table_info(users)")} if src.execute(
        "SELECT 1 FROM sqlite_master WHERE name='users'").fetchone() else set()
    subj = "u.premium_subject_id" if "premium_subject_id" in ucols else "NULL"
    kim = ", ".join(f"{'u.' + k if k in ucols else 'NULL'} AS mijoz_{k}" for k in ("first_name", "tg_user_id"))
    ujoin = "LEFT JOIN users u ON u.id=p.user_id" if ucols else ""
    for p in src.execute(f"""SELECT p.*, {subj} AS pay_subject, {kim} FROM payments p {ujoin}
                            WHERE p.status='verified' AND p.amount_uzs>0
                            AND COALESCE(p.verified_at,p.created_at)>=? ORDER BY p.id""", (since,)):
        yield dict(sold_at=(p["verified_at"] or p["created_at"])[:19], unit_price=tiyin(p["amount_uzs"]),
                   product_type="obuna", product_name=p["package_code"], payment_type=p["payment_method"], subject_id=p["pay_subject"],
                   receipt_file=p["receipt_file_id"], source_key=f"bot_payments:{p['id']}", source="bot_tolov",
                   customer_name=p["mijoz_first_name"], tg_id=p["mijoz_tg_user_id"],
                   course_start=(p["activated_at"] or "")[:10] or None, course_end=(p["expires_at"] or "")[:10] or None)


def _guides(src, since, stat):
    for r in src.execute("""SELECT q.*, s.payment_status, c.id customer_id, c.phone FROM qollanma_buyurtma q
                            LEFT JOIN sales s ON s.id=q.sale_id
                            LEFT JOIN customers c ON c.id=s.customer_id WHERE q.yaratildi>=?""", (since,)):
        if r["payment_status"] == "paid":
            stat["boglangan"] += 1
            continue
        if r["holat"] not in ("paid", "tolangan", "to'langan", "tasdiqlandi", "tasdiqlangan", "yetkazildi") or not r["summa"]:
            continue
        subject_codes = {"biologiya": 7, "tarix": 5, "geografiya": 9, "fizika": 4, "matematika": 1, "ona_tili": 8}
        yield dict(sold_at=(r["yangilandi"] or r["yaratildi"])[:19], unit_price=tiyin(r["summa"]),
                   product_type="qollanma", product_name=r["kitoblar"], customer_name=r["ism"],
                   customer_id=r["customer_id"], phone=r["phone"], tg_id=r["tg_id"], receipt_file=r["chek_file_id"],
                   subject_id=subject_codes.get(r["fan"]), source_key=f"bot_guide:{r['id']}", source="bot_qollanma")


def infer_subject(product, subjects):
    text = (product or "").casefold().replace("_", " ")
    matches = {sid for sid, names in subjects.items()
               if any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text) for name in names)}
    return next(iter(matches)) if len(matches) == 1 else None


def source_subjects(m, src, tables):
    subjects = {r["id"]: [r["name"].casefold()] for r in m.con.execute("SELECT id,name FROM subjects")}
    if "subjects" in tables:
        for r in src.execute("SELECT id,code,name_uz_lat,name_uz_cyr FROM subjects"):
            m.con.execute("INSERT OR IGNORE INTO subjects(id,name) VALUES (?,?)", (r["id"], r["name_uz_lat"]))
            if r["id"] not in subjects:
                m.audit("fan_manbadan", "subjects", r["id"], name=r["name_uz_lat"])
            subjects.setdefault(r["id"], []).extend(n.casefold().replace("_", " ") for n in
                                                     (r["name_uz_lat"], r["name_uz_cyr"]) if n)
    return subjects


def save_price(m, amount, product, subject):
    if product and m.con.execute("""INSERT INTO fin_product_prices SELECT ?,?,?
        WHERE NOT EXISTS (SELECT 1 FROM fin_product_prices WHERE amount=? AND product=? AND subject_id IS ?)""",
                                 (amount, product, subject, amount, product, subject)).rowcount:
        m.audit("mahsulot_narxi", "fin_product_prices", amount=amount, product=product, subject_id=subject)


PRODUCT_ADAPTERS = {"sales": _sales, "payments": _payments, "qollanma_buyurtma": _guides}


def sync_bot_sales(m: Moliya, src_path: str, since: str = "0001-01-01") -> dict:
    stat = dict(yangi=0, tasdiqlandi=0, bor=0, otkazildi=0, tekshirish=0, boglangan=0, manbalar={})
    with closing(sqlite3.connect(Path(src_path).resolve().as_uri() + "?mode=ro", uri=True)) as src, m.tx():
        src.row_factory = sqlite3.Row
        tables = {r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        subjects = source_subjects(m, src, tables)
        if "tariffs" in tables:
            for tariff in src.execute("SELECT * FROM tariffs WHERE price>0"):
                subject = tariff["subject_id"] if "subject_id" in tariff.keys() else None
                save_price(m, tiyin(tariff["price"]), tariff["name"], subject or infer_subject(tariff["name"], subjects))
        cash = {r["name"]: r["id"] for r in m.con.execute("SELECT id,name FROM cash_accounts")}
        for name, adapter in PRODUCT_ADAPTERS.items():
            counts = stat["manbalar"][name] = dict(yangi=0, tasdiqlandi=0, bor=0, tekshirish=0)
            if name not in tables or (name == "qollanma_buyurtma" and not {"sales", "customers"} <= tables):
                counts["manba_yoq"] = True
                continue
            for data in adapter(src, since, stat):
                data["subject_id"] = data.get("subject_id") or infer_subject(data.get("product_name"), subjects)
                save_price(m, data["unit_price"], data.get("product_name"), data["subject_id"])
                key = data["source_key"]
                old = m.con.execute("""SELECT r.*, e.status FROM revenue_records r JOIN journal_entries e
                                       ON e.id=r.entry_id WHERE r.source_key=?""", (key,)).fetchone()
                receipt = data.get("receipt_file")
                duplicate = receipt and m.con.execute(
                    """SELECT source_key FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id
                       WHERE receipt_file=? AND total=? AND r.source_key IS NOT ? AND e.status='posted'
                         AND e.reversed_by_id IS NULL ORDER BY r.id LIMIT 1""",
                    (receipt, data["unit_price"], key)).fetchone()
                if not old and not duplicate and data.get("payment_type") != "naqd":
                    # Pul bank ko‘chirmasidan allaqachon kirim bo‘lgan: ikkinchi marta yozilmaydi, tekshiruvga chiqadi
                    duplicate = m.con.execute(
                        """SELECT r.source_key FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id
                           WHERE e.source='bank' AND e.status='posted' AND e.reversed_by_id IS NULL AND r.total=?
                             AND ABS(julianday(substr(r.sold_at,1,10))-julianday(?))<=3
                           ORDER BY ABS(julianday(substr(r.sold_at,1,10))-julianday(?)) LIMIT 1""",
                        (data["unit_price"], data["sold_at"][:10], data["sold_at"][:10])).fetchone()
                if old:
                    subject = data["subject_id"] or infer_subject(old["product_name"], subjects)
                    if subject and old["subject_id"] is None:
                        m.con.execute("UPDATE revenue_records SET subject_id=? WHERE id=?", (subject, old["id"]))
                        if old["status"] == "draft":
                            m.con.execute("UPDATE journal_entries SET subject_id=? WHERE id=?", (subject, old["entry_id"]))
                            m.con.execute("UPDATE journal_lines SET subject_id=? WHERE entry_id=?", (subject, old["entry_id"]))
                        else:
                            m.con.execute("INSERT INTO fin_revenue_subjects VALUES (?,?)", (old["entry_id"], subject))
                        m.audit("kirim_fanga_boglandi", "revenue_records", old["id"], subject_id=subject)
                    additions = {field: data[field] for field in ("customer_id", "subscription_id", "course_start", "course_end",
                                                                            "tg_id", "customer_name")
                                 if data.get(field) is not None and old[field] is None}
                    if additions:
                        assignments = ", ".join(f"{field}=?" for field in additions)
                        m.con.execute(f"UPDATE revenue_records SET {assignments} WHERE id=?",
                                      (*additions.values(), old["id"]))
                        m.audit("sotuv_boglandi", "revenue_records", old["id"], **additions)
                if old and old["status"] != "draft":
                    result = "bor"
                elif duplicate:
                    m.queue("sync:" + key, "duplicate", source_key_candidate=key, existing=duplicate[0])
                    result = "tekshirish"
                elif old:
                    if old["total"] != data["unit_price"]:
                        m.queue("sync:" + key, "amount_mismatch", source_key_candidate=key, entry_id=old["entry_id"])
                        result = "tekshirish"
                    else:
                        m.approve(old["entry_id"])
                        result = "tasdiqlandi"
                else:
                    method = data.get("payment_type")
                    cash_id = cash[PAY_TO_CASH.get(method, "TBC")]
                    m.record_sale(cash_account_id=cash_id, journal_date=m._open_date(data["sold_at"][:10]), **data)
                    result = "yangi"
                counts[result] += 1
                stat[result] += 1
        m.audit("bot_sotuvlari_sinxron", **stat)
    return stat


def sync_work(m, src_path, *, recognize=True, rules=True):
    from .rules import apply_rules
    stat = sync_bot_sales(m, src_path)
    stat["tan_olindi"] = len(m.recognize_deferred(_today())) if recognize else 0
    stat["cheklar"] = match_receipts(m)
    if rules:
        stat["qoidalar"] = apply_rules(m)
    return stat


def run_sync(m, src_path, *, recognize=True, rules=True):
    from .jobs import run_job
    return run_job(m, "sinxron", lambda: sync_work(m, src_path, recognize=recognize, rules=rules))


# ─────────────────────────── bank importi ───────────────────────────
RULES = [  # (regex, taklif turi, kategoriya)
    (r"anthropic|claude", "chiqim", "Claude"),
    (r"openai|chatgpt", "chiqim", "ChatGPT"),
    (r"gemini|google\s*one|google\s*\*", "chiqim", "Gemini"),
    (r"facebk|facebook|meta\s*(platforms|ads)", "chiqim", "Meta Target"),
    (r"telegram\s*ads|fragment", "chiqim", "Telegram reklama"),
    (r"contabo|hetzner|digitalocean|vps|timeweb", "chiqim", "Server"),
    (r"hostinger|ahost|sayt\.uz|hosting", "chiqim", "Hosting"),
    (r"domain|domen|\.uz\s*reg|cctld", "chiqim", "Domen"),
    (r"canva", "chiqim", "Canva"),
    (r"komissiya|комиссия|commission|fee\b", "chiqim", "Bank komissiyasi"),
    (r"cashback|keshbek|кешб[эе]к|кэшб[эе]к", "cashback", None),
    (r"kredit|credit|loan|qarz|рассрочк|кредит|микрозайм|mikrozaim", "kredit", None),
    (r"cash\s*in\s*банкомат", "otkazma", None),
    # Ichki o‘tkazma faqat aniq belgisi bo‘lsa. Oddiy «перевод/P2P» boshqa odamga yoki mijozdan bo‘lishi mumkin —
    # u «tekshirish» bo‘lib qoladi, administrator o‘zi tanlaydi.
    (r"o['‘’`]?z kartam|o['‘’`]?z hisob|между своими|own account|kartalarim orasida", "otkazma", None),
]


def _norm_amount(s) -> Optional[int]:
    if s is None or s == "":
        return None
    if isinstance(s, (int, float)):
        return tiyin(s)
    t = str(s).replace(" ", " ").replace(" ", "").replace("UZS", "").replace("so'm", "").replace("сум", "")
    neg = t.startswith("-") or t.startswith("−")
    t = t.lstrip("+-−")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d{1,2})?", t):
        t = t.replace(".", "").replace(",", ".")
    else:
        t = t.replace(",", "." if t.count(",") == 1 and len(t.split(",")[1]) <= 2 else "")
    try:
        v = tiyin(t)
    except Exception:
        return None
    return -v if neg else v


def _norm_date(s) -> Optional[str]:
    if isinstance(s, (dt.date, dt.datetime)):
        return s.strftime("%Y-%m-%d")
    s = str(s or "").strip()
    for fmt in ("%d.%m.%Y %H:%M:%S", "%d.%m.%Y %H:%M", "%d.%m.%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d",
                "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(s[:len(dt.datetime.now().strftime(fmt))], fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", s)
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def detect_bank(filename: str, text: str) -> str:
    head = text[:600].lower()
    if "uzum bank" in head:
        return "Uzum Bank"
    if "tbc" in head or "tranzaksiya" in head and "tbc bank" in text[:20000].lower():
        return "TBC"
    t = (filename + " " + text[:4000]).lower()
    if "tbc" in t:
        return "TBC"
    if "uzum" in t:
        return "Uzum Bank"
    return "Noma’lum"


def parse_rows(filename: str, data: bytes) -> tuple[str, list[dict]]:
    """CSV / XLSX / PDF dan (sana, summa, kontragent, izoh) qatorlarini ajratadi."""
    name = filename.lower()
    rows: list[dict] = []
    text = ""
    if name.endswith(".csv"):
        text = data.decode("utf-8-sig", errors="replace")
        rd = csv.DictReader(io.StringIO(text), delimiter=";" if text.count(";") > text.count(",") else ",")
        table = [dict(r) for r in rd]
        rows = _rows_from_table(table)
    elif name.endswith((".xlsx", ".xlsm")):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True)
        ws = wb.worksheets[0]
        grid = [list(r) for r in ws.iter_rows(values_only=True)]
        hdr_i = next((i for i, r in enumerate(grid[:30])
                      if sum(1 for c in r if c and re.search(r"sana|date|дата|summa|сумма|amount|kirim|chiqim",
                                                              str(c), re.I)) >= 2), 0)
        hdr = [str(c or f"c{j}").strip() for j, c in enumerate(grid[hdr_i])]
        table = [dict(zip(hdr, r)) for r in grid[hdr_i + 1:] if any(c not in (None, "") for c in r)]
        text = " ".join(hdr)
        rows = _rows_from_table(table)
    elif name.endswith(".pdf"):
        import pymupdf
        doc = pymupdf.open(stream=data, filetype="pdf")
        text = "\n".join(p.get_text() for p in doc).replace("\u200b", "")
        if "Tranzaksiya" in text[:600] and "To'lov sanasi" in text[:300]:
            rows = _rows_tbc_app(doc)
        elif "Hujjat raqami" in text[:3000] and "uzum" in text[:600].lower():
            rows = _rows_uzum(text)
        else:
            rows = _rows_from_pdf_text(text)
    else:
        raise MoliyaError("fayl_turi_qollanmaydi")
    return detect_bank(filename, text), rows


def _pick(row: dict, *pats):
    for k, v in row.items():
        if k and any(re.search(p, str(k), re.I) for p in pats):
            return v
    return None


def _rows_from_table(table: list[dict]) -> list[dict]:
    out = []
    for r in table:
        d = _norm_date(_pick(r, r"sana|date|дата|vaqt|время"))
        amt = _norm_amount(_pick(r, r"^summa|amount|сумма$|^sum$"))
        if amt is None:
            inc = _norm_amount(_pick(r, r"kirim|приход|credit|tushum|поступ"))
            exp = _norm_amount(_pick(r, r"chiqim|расход|debit|списан"))
            amt = (inc or 0) - abs(exp or 0) if (inc or exp) else None
        if not d or not amt:
            continue
        out.append({"date": d, "amount": amt,
                    "counterparty": str(_pick(r, r"kontragent|counterparty|получатель|qabul|merchant|savdo") or "")[:200],
                    "description": str(_pick(r, r"izoh|tavsif|description|назначение|описание|details|operatsiya") or "")[:500],
                    "raw": {k: str(v) for k, v in r.items() if v not in (None, "")}})
    return out


_MASK = re.compile(r"\d{4,6}\*{4,}\d{4}")


def _rows_tbc_app(doc) -> list[dict]:
    """TBC ilovasidan eksport (16 ustun: sana, vaqt, Kirim/Chiqim, yetkazib beruvchi, summa, …, holat)."""
    out = []
    for page in doc:
        for t in page.find_tables().tables:
            for r in t.extract():
                r = [(c or "").replace("\n", " ").strip() for c in r]
                if len(r) < 14 or not re.fullmatch(r"\d{2}-\d{2}-\d{4}", r[0]):
                    continue
                if r[13] and "to'langan" not in r[13].lower():
                    continue            # bekor qilingan/kutilayotgan to‘lovlar olinmaydi
                amt = _norm_amount(r[5])
                if not amt:
                    continue
                amt = abs(amt) if r[2].lower().startswith("kirim") else -abs(amt)
                cp = r[3][:200]
                recv = r[7].replace("Получатель:", "").strip()
                parts = [cp, r[11], recv if recv != cp else "", r[6] if r[6] not in ("перевод", "прочее") else ""]
                desc = " · ".join(dict.fromkeys(x for x in parts if x))
                out.append({"date": _norm_date(r[0]), "time": r[1], "amount": amt, "counterparty": cp,
                            "description": desc[:500], "ref": None,
                            "raw": {"sana": r[0], "vaqt": r[1], "tur": r[2], "kontragent": r[3], "summa": r[5],
                                    "karta": r[9], "kategoriya": r[6], "izoh": r[11], "kvitansiya": r[12], "holat": r[13]}})
    return out


_UZUM_ROW = re.compile(
    r"(\d{4}-\d{2}-\d{2})\n(\d{2}:\d{2}:\d{2})\n(\d{2}\.\d{2}\.\d{4})\n(\d+)\n(\d+\.\d{2})\s*(.*?)"
    r"(?=\n\d{4}-\d{2}-\d{2}\n\d{2}:\d{2}:\d{2}\n|\nOperatsiya|\n“Uzum|\Z)", re.S)
_UZUM_IN = re.compile(r"^(Поступление|Зачисление)", re.I)


def _rows_uzum(text: str) -> list[dict]:
    """Uzum Bank «O‘tkazmalar tarixi to‘g‘risida ma’lumotnoma». Yo‘nalish ustuni yo‘q — tavsifdan aniqlanadi."""
    out = []
    for d_post, tm, d_doc, ref, amt_s, det in _UZUM_ROW.findall(text):
        det = " ".join(det.split())
        kind = re.split(r"\s+(?:UZS|на карту|\d{6}\*)", det)[0].strip()
        m_op = re.search(r"(\d{4}-\d{2}-\d{2}) \d{2}\.\d{2}\.\d{2}", det)
        route = re.search(r"\d{2}\.\d{2}\.\d{2}\s+(.+)$", det)
        route = route.group(1).strip() if route else ""
        mid = re.search(r"по MID (\S+)", det)
        if kind.startswith("Оплата"):
            cp = f"MID {mid.group(1)}" if mid else "Karta orqali to‘lov"
        elif "Микрозайм" in kind:
            cp = "Uzum Mikrozaim"
        elif "Кешбек" in kind or "Кешбэк" in kind:
            cp = "Uzum Cashback"
        else:
            cp = route[:120]
        amt = tiyin(amt_s)
        amt = amt if _UZUM_IN.match(kind) else -amt
        desc = " · ".join(x for x in (kind, route if route and route != cp else "", cp) if x)
        out.append({"date": m_op.group(1) if m_op else d_post, "time": tm, "amount": amt, "counterparty": cp,
                    "description": desc[:500], "ref": ref,
                    "raw": {"otkazilgan": d_post + " " + tm, "hujjat_sanasi": d_doc, "hujjat_raqami": ref,
                            "summa": amt_s, "karta": (_MASK.search(det)[0] if _MASK.search(det) else ""),
                            "tafsilot": _MASK.sub("****", det)[:400]}})
    return out


_PDF_LINE = re.compile(
    r"(?P<date>\d{2}\.\d{2}\.\d{4})(?:\s+\d{2}:\d{2}(?::\d{2})?)?\s+(?P<desc>.*?)\s+(?P<amt>[+\-−]?\s?\d[\d  ]*[.,]\d{2})\s*(?:UZS|so['‘’]m|сум)?\s*$",
    re.M)


def _rows_from_pdf_text(text: str) -> list[dict]:
    """Bank PDF ko‘chirmasi: «sana … izoh … summa» qatorlari. Format TBC/Uzum fayllarida sinab ko‘rilishi kerak."""
    out = []
    flat = re.sub(r"[ \t]+", " ", text)
    for m_ in _PDF_LINE.finditer(flat):
        amt = _norm_amount(m_.group("amt"))
        desc = m_.group("desc").strip()
        if amt is None:
            continue
        if not m_.group("amt").strip().startswith(("+", "-", "−")) and re.search(r"списан|chiqim|to['‘]lov|оплата|payment", desc, re.I):
            amt = -abs(amt)
        out.append({"date": _norm_date(m_.group("date")), "amount": amt, "counterparty": "",
                    "description": desc[:500], "raw": {"line": m_.group(0)[:500]}})
    return out


# Umumiy nomlar (har xil odam/maqsad yashirinadi) — ular bo‘yicha qoida o‘rganilmaydi
_GENERIC_CP = re.compile(r"^(перевод на карту|перевод с карты|karta orqali to‘lov)$|\bto (uzcard|humo|visauzum)$", re.I)


def _rule_key(counterparty: str) -> str:
    return "bank_qoida:" + re.sub(r"\s+", " ", (counterparty or "").strip().lower())[:120]


def classify(desc: str, amount: int, m: Moliya = None, counterparty: str = "") -> tuple[str, Optional[str]]:
    """Avval administrator o‘rgatgan qoida (kontragent bo‘yicha), keyin umumiy qoidalar."""
    if m is not None and counterparty:
        v = m.setting(_rule_key(counterparty))
        if v:
            kind, _, cat = v.partition("|")
            return kind, (cat or None)
    for pat, kind, cat in RULES:
        if re.search(pat, desc or "", re.I):
            return kind, cat
    return ("kirim_tekshirish", None) if amount > 0 else ("chiqim_tekshirish", None)


def learn_rule(m: Moliya, counterparty: str, kind: str, category: str = None) -> int:
    """Kontragent uchun qoida saqlaydi va shu kontragentning kutilayotgan qatorlariga taklifni yangilaydi."""
    if (not counterparty or _GENERIC_CP.search(counterparty)
            or kind not in ("chiqim", "kirim_sotuv", "otkazma", "cashback", "kredit", "etiborsiz")):
        return 0
    with m.tx():
        m.set_setting(_rule_key(counterparty), f"{kind}|{category or ''}")
        cat_id = m.category_id(category) if category else None
        cur = m.con.execute("UPDATE bank_transactions SET suggested_kind=?, suggested_category_id=? "
                            "WHERE status='kutilmoqda' AND lower(counterparty)=lower(?)", (kind, cat_id, counterparty.strip()))
        return cur.rowcount


def import_bank_file(m: Moliya, filename: str, data: bytes, cash_account_id: int = None) -> dict:
    """Preview: qatorlarni `kutilmoqda` holatida saqlaydi. Takror fayl/qator qo‘shilmaydi."""
    sha = hashlib.sha256(data).hexdigest()
    if m.con.execute("SELECT 1 FROM bank_imports WHERE file_sha256=?", (sha,)).fetchone():
        return {"takror_fayl": True, "yangi": 0, "takror": 0, "jami": 0}
    bank, rows = parse_rows(filename, data)
    return store_bank_rows(m, bank, filename, sha, rows, cash_account_id)


def bank_identity(bank, day, amount, raw):
    if bank == "Uzum Bank" and raw.get("hujjat_raqam", raw.get("hujjat_raqami")):
        return f"{bank}|hujjat|{raw.get('hujjat_raqam', raw.get('hujjat_raqami'))}"
    if bank == "TBC" and raw.get("vaqt") and re.search(r"\d{4}$", raw.get("karta") or ""):
        return f"{bank}|{day}|{raw['vaqt']}|{amount}|{raw['karta'][-4:]}"
    return None


def store_bank_rows(m: Moliya, bank: str, filename: str, sha: str, rows: list[dict], cash_account_id: int = None) -> dict:
    """Ajratilgan qatorlarni preview sifatida saqlaydi (import_bank_file va tashqi parserlar uchun umumiy)."""
    if m.con.execute("SELECT 1 FROM bank_imports WHERE file_sha256=?", (sha,)).fetchone():
        return {"takror_fayl": True, "yangi": 0, "takror": 0, "jami": 0}
    if cash_account_id is None:
        r = m.con.execute("SELECT id FROM cash_accounts WHERE name=?", (bank,)).fetchone()
        cash_account_id = r["id"] if r else None
    seen: dict = {}
    new = dup = 0
    with m.tx():
        if m.con.execute("SELECT 1 FROM bank_imports WHERE file_sha256=?", (sha,)).fetchone():
            return {"takror_fayl": True, "yangi": 0, "takror": 0, "jami": 0}
        iid = m.con.execute("INSERT INTO bank_imports(bank,filename,file_sha256,rows_total,uploaded_by,uploaded_at) "
                            "VALUES (?,?,?,?,?,?)", (bank, filename, sha, len(rows), m.actor, _now())).lastrowid
        known = {}
        for old in m.con.execute("SELECT txn_date,amount,raw FROM bank_transactions WHERE bank=?", (bank,)):
            raw = json.loads(old["raw"] or "{}")
            key = bank_identity(bank, old["txn_date"], old["amount"], raw)
            if key:
                known[key] = known.get(key, 0) + 1
        for r in rows:
            identity = bank_identity(bank, r["date"], r["amount"], r["raw"])
            base = identity or (f"{bank}|ref|{r['ref']}" if r.get("ref") else
                    f"{bank}|{r['date']}|{r.get('time') or ''}|{r['amount']}|{r['description'].strip().lower()}")
            seen[base] = seen.get(base, 0) + 1
            if identity and seen[base] <= known.get(identity, 0):
                dup += 1
                continue
            fp = hashlib.sha256(f"{base}|{seen[base]}".encode()).hexdigest()
            kind, cat = classify(r["description"] + " " + r["counterparty"], r["amount"], m, r["counterparty"])
            cat_id = m.category_id(cat) if cat else None
            inserted = m.con.execute(
                """INSERT INTO bank_transactions(import_id,bank,cash_account_id,txn_date,amount,counterparty,
                   description,raw,fingerprint,suggested_kind,suggested_category_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(fingerprint) DO NOTHING""",
                (iid, bank, cash_account_id, r["date"], r["amount"], r["counterparty"], r["description"],
                 json.dumps(r["raw"], ensure_ascii=False), fp, kind, cat_id))
            new += inserted.rowcount
            dup += 1 - inserted.rowcount
        m.con.execute("UPDATE bank_imports SET rows_new=?, rows_dup=? WHERE id=?", (new, dup, iid))
        m.audit("bank_import", "bank_imports", iid, bank=bank, yangi=new, takror=dup)
    return {"takror_fayl": False, "import_id": iid, "bank": bank, "jami": len(rows), "yangi": new, "takror": dup}


def qolda_kiritilgan(m: Moliya, t, kind: str, subject_id: int = None) -> Optional[int]:
    """Bank qatoriga mos, botda oldinroq kiritilgan va hali bankka bog‘lanmagan yozuv (summa aynan, sana ±3 kun)."""
    jadval, ustun, sana = (("expense_records", "amount", "spent_at") if kind == "chiqim"
                           else ("revenue_records", "total", "sold_at"))
    r = m.con.execute(
        f"""SELECT e.id FROM {jadval} x JOIN journal_entries e ON e.id=x.entry_id
            WHERE e.status='posted' AND e.reversed_by_id IS NULL AND x.{ustun}=? AND x.cash_account_id=?
              AND e.source IN ('telegram','qolda','bot_tolov','bot_sotuv','bot_qollanma')
              AND ABS(julianday(substr(x.{sana},1,10))-julianday(?))<=3
              AND NOT EXISTS (SELECT 1 FROM bank_transactions b WHERE b.entry_id=e.id)
            ORDER BY (x.subject_id IS NOT ?), ABS(julianday(substr(x.{sana},1,10))-julianday(?)), e.id LIMIT 1""",
        (abs(t["amount"]), t["cash_account_id"], t["txn_date"], subject_id, t["txn_date"])).fetchone()
    return r["id"] if r else None


def approve_bank_txn(m: Moliya, txn_id: int, kind: str, *, category: str = None, subject_id: int = None,
                     partner_id: int = None, to_cash: int = None, title: str = None,
                     remember: bool = False) -> Optional[int]:
    """Administrator bank qatorini turini tanlab tasdiqlaydi."""
    with m.tx():
        t = m.con.execute("SELECT * FROM bank_transactions WHERE id=?", (txn_id,)).fetchone()
        if not t:
            raise MoliyaError("tranzaksiya_topilmadi")
        if t["entry_id"]:
            raise Takror(t["entry_id"])
        if t["status"] == "etiborsiz":
            raise MoliyaError("bank_qatori_rad_etilgan")
        if kind == "etiborsiz":   # shaxsiy xarajat va h.k. — biznesga kirmaydi
            m.con.execute("UPDATE bank_transactions SET status='etiborsiz' WHERE id=?", (txn_id,))
            m.audit("bank_etiborsiz", "bank_transactions", txn_id)
            if remember:
                learn_rule(m, t["counterparty"], "etiborsiz")
            return None
        mavjud = (qolda_kiritilgan(m, t, kind, subject_id)
                  if (kind == "chiqim" and t["amount"] < 0) or (kind == "kirim_sotuv" and t["amount"] > 0) else None)
        if mavjud:   # yangi yozuv ochilmaydi — bank qatori mavjud yozuvni tasdiqlaydi
            m.con.execute("UPDATE bank_transactions SET status='kiritildi', entry_id=? WHERE id=?", (mavjud, txn_id))
            m.con.execute("UPDATE receipts SET entry_id=?, status='tasdiqlandi' WHERE bank_txn_id=? AND entry_id IS NULL",
                          (mavjud, txn_id))
            m.audit("bank_yozuvga_boglandi", "bank_transactions", txn_id, entry_id=mavjud, kind=kind)
            return mavjud
        idem = f"bank:{t['fingerprint']}"
        if m.con.execute("SELECT 1 FROM journal_entries WHERE idempotency_key=?", (idem,)).fetchone():
            idem += ":" + str(m.con.execute("SELECT COALESCE(MAX(id),0) FROM journal_entries").fetchone()[0])
        amt = abs(t["amount"])
        day = m._open_date((json.loads(t["raw"] or "{}").get("haqiqiy_sana") or t["txn_date"])[:10])      # bank o‘tkazgan kun emas, to‘langan kun
        cash = t["cash_account_id"]
        if not cash:
            raise MoliyaError("bank_kassasi_belgilanmagan")
        if (kind == "chiqim" and t["amount"] >= 0) or (kind in ("kirim_sotuv", "cashback", "qarz_olingan", "investitsiya") and t["amount"] <= 0):
            raise MoliyaError("bank_yonalishi_notogri")
        if kind == "chiqim":
            eid = m.record_expense(spent_at=day, amount=amt, title=title or t["description"][:120],
                                   category=category or "Boshqa xarajatlar", cash_account_id=cash,
                                   subject_id=subject_id, bank_txn_ref=t["fingerprint"][:16], idem=idem, source="bank",
                                   bank_txn_id=txn_id)
        elif kind == "kirim_sotuv":
            eid = m.record_sale(sold_at=t["txn_date"], cash_account_id=cash, unit_price=amt, subject_id=subject_id,
                                product_type="boshqa", product_name=title or "Bank kirimi",
                                source_key=idem, source="bank", journal_date=day)
        elif kind == "otkazma":
            if not to_cash:
                raise MoliyaError("qabul_kassasi_kerak")
            a, b = (cash, to_cash) if t["amount"] < 0 else (to_cash, cash)
            eid = m.transfer(from_cash=a, to_cash=b, amount=amt, date=day, idem=idem, bank_txn_id=txn_id)
        elif kind == "cashback":
            with m.tx():
                eid = m._post_entry("cashback", day, "Boshqa daromad (keshbek)",
                                    [Line(m.cash(cash)["account_id"], debit=amt, cash_account_id=cash),
                                     Line(m.acc("4900"), credit=amt)], idem=idem, source="bank")
        elif kind in ("kredit", "qarz_olingan", "qarz_berilgan", "investitsiya"):
            if not partner_id:
                raise MoliyaError("kontragent_kerak")
            if kind == "investitsiya":
                m.invest(partner_id=partner_id, amount=amt, cash_account_id=cash, date=day)
                eid = m.con.execute("SELECT entry_id FROM investments ORDER BY id DESC LIMIT 1").fetchone()["entry_id"]
            else:
                direction = "olingan" if t["amount"] > 0 else "berilgan"
                lid = m.loan(direction=direction, partner_id=partner_id, amount=amt, cash_account_id=cash,
                             date=day, purpose=t["description"][:120])
                eid = m.con.execute("SELECT entry_id FROM loans WHERE id=?", (lid,)).fetchone()["entry_id"]
        else:
            raise MoliyaError("tur_notogri")
        m.con.execute("UPDATE bank_transactions SET status='kiritildi', entry_id=? WHERE id=?", (eid, txn_id))
        if remember and kind in ("chiqim", "kirim_sotuv", "cashback"):
            learn_rule(m, t["counterparty"], kind, category if kind == "chiqim" else None)
        # chek allaqachon moslangan bo‘lsa — o‘sha yozuvga bog‘lanadi
        m.con.execute("UPDATE receipts SET entry_id=?, status='tasdiqlandi' WHERE bank_txn_id=? AND entry_id IS NULL",
                      (eid, txn_id))
        m.audit("bank_tasdiqlandi", "bank_transactions", txn_id, entry_id=eid, kind=kind)
        return eid


# ─────────────────────────── Telegram cheklari ───────────────────────────
_AMT_RE = re.compile(r"(\d{1,3}(?:[  .]\d{3})+|\d{4,})(?:[.,](\d{2}))?\s*(?:so['‘’]?m|сум|uzs|sum)?", re.I)


def parse_receipt_text(text: str) -> dict:
    """Chek matni/izohidan summa, sana, karta, tranzaksiya raqamini ajratadi (taxmin, tasdiq talab qiladi)."""
    out: dict = {}
    t = text or ""
    am = [m_ for m_ in _AMT_RE.finditer(t)]
    if am:
        best = max(am, key=lambda x: int(re.sub(r"\D", "", x.group(1))))
        out["amount"] = tiyin(re.sub(r"\D", "", best.group(1)) + (("." + best.group(2)) if best.group(2) else ""))
    d = re.search(r"(\d{2}\.\d{2}\.\d{4})", t)
    if d:
        out["paid_at"] = _norm_date(d.group(1))
    c = re.search(r"\*{2,}\s?(\d{4})|(\d{4})\s*$", t, re.M)
    if c:
        out["card_last4"] = c.group(1) or c.group(2)
    x = re.search(r"(?:ID|tranzaksiya|chek)\s*[:№#]?\s*([A-Z0-9\-]{6,})", t, re.I)
    if x:
        out["txn_ref"] = x.group(1)
    for bank in ("TBC", "Uzum", "Click", "Payme", "Humo", "Uzcard"):
        if bank.lower() in t.lower():
            out["bank"] = bank
            break
    return out


def add_receipt(m: Moliya, *, chat_id: int, message_id: int, sender_tg: int = None, sender_name: str = None,
                file_id: str = None, caption: str = None, reply_text: str = None, **fields) -> int:
    """Chek loyihasi. Xabar yuborgan ≠ to‘lagan: `payer_partner_id` alohida belgilanadi."""
    parsed = parse_receipt_text(" ".join(x for x in (caption, reply_text) if x))
    parsed.update({k: v for k, v in fields.items() if v is not None})
    try:
        with m.tx():
            rid = m.con.execute(
                """INSERT INTO receipts(chat_id,message_id,sender_tg,sender_name,file_id,caption,reply_text,amount,
                   paid_at,payer_partner_id,for_whom,purpose,subject_id,category_id,bank,card_last4,txn_ref,created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (chat_id, message_id, sender_tg, sender_name, file_id, caption, reply_text, parsed.get("amount"),
                 parsed.get("paid_at"), parsed.get("payer_partner_id"), parsed.get("for_whom"), parsed.get("purpose"),
                 parsed.get("subject_id"), parsed.get("category_id"), parsed.get("bank"), parsed.get("card_last4"),
                 parsed.get("txn_ref"), _now())).lastrowid
            m.audit("chek_qoshildi", "receipts", rid)
            return rid
    except sqlite3.IntegrityError:
        return m.con.execute("SELECT id FROM receipts WHERE chat_id=? AND message_id=?",
                             (chat_id, message_id)).fetchone()["id"]


def match_receipts(m: Moliya, days: int = 3) -> dict:
    """Chekni bank qatori bilan moslaydi: summa aynan teng, sana ±days. Teng bo‘lmasa — tafovut belgilanadi."""
    linked = mismatched = 0
    with m.tx():
        for r in m.con.execute("SELECT * FROM receipts WHERE status='loyiha' AND amount IS NOT NULL "
                               "AND paid_at IS NOT NULL AND COALESCE(purpose,'')<>'Sotuv cheki'").fetchall():
            d0 = (dt.date.fromisoformat(r["paid_at"]) - dt.timedelta(days=days)).isoformat()
            d1 = (dt.date.fromisoformat(r["paid_at"]) + dt.timedelta(days=days)).isoformat()
            candidates = m.con.execute(
                """SELECT * FROM bank_transactions WHERE amount=? AND txn_date BETWEEN ? AND ?
                   AND receipt_id IS NULL AND status<>'etiborsiz' AND (? IS NULL OR bank=?)
                   ORDER BY abs(julianday(txn_date)-julianday(?)) LIMIT 2""",
                (-r["amount"], d0, d1, r["bank"], r["bank"], r["paid_at"])).fetchall()
            if r["txn_ref"]:
                referenced = m.con.execute(
                    """SELECT * FROM bank_transactions WHERE amount=? AND receipt_id IS NULL AND status<>'etiborsiz'
                       AND (? IS NULL OR bank=?) AND
                       (json_extract(raw,'$.rrn')=? OR json_extract(raw,'$.hujjat_raqam')=? OR fingerprint=?) LIMIT 2""",
                    (-r["amount"], r["bank"], r["bank"], r["txn_ref"], r["txn_ref"], r["txn_ref"])).fetchall()
                if referenced:
                    candidates = referenced
            exact = candidates[0] if len(candidates) == 1 else None
            if len(candidates) > 1:
                m.con.execute("UPDATE receipts SET mismatch=? WHERE id=?", ("Bir nechta mos bank qatori", r["id"]))
                m.audit("chek_noaniq", "receipts", r["id"])
                mismatched += 1
                continue
            if exact:
                m.con.execute("UPDATE receipts SET status='moslandi', bank_txn_id=?, mismatch=NULL WHERE id=?",
                              (exact["id"], r["id"]))
                m.con.execute("UPDATE bank_transactions SET receipt_id=?, status=CASE WHEN status='kutilmoqda' "
                              "THEN 'moslandi' ELSE status END WHERE id=?", (r["id"], exact["id"]))
                if exact["entry_id"]:
                    m.con.execute("""UPDATE receipts SET entry_id=?, status=CASE WHEN ?='kiritildi'
                                     THEN 'tasdiqlandi' ELSE status END WHERE id=?""",
                                  (exact["entry_id"], exact["status"], r["id"]))
                m.audit("chek_moslandi", "receipts", r["id"], bank_txn_id=exact["id"])
                linked += 1
                continue
            near = m.con.execute(
                "SELECT * FROM bank_transactions WHERE amount<0 AND txn_date BETWEEN ? AND ? AND receipt_id IS NULL "
                "AND abs(-amount-?) <= ?*0.1 LIMIT 1", (d0, d1, r["amount"], r["amount"])).fetchone()
            if near:
                m.con.execute("UPDATE receipts SET mismatch=? WHERE id=?",
                              (f"bank #{near['id']}: {-near['amount']} ≠ chek {r['amount']}", r["id"]))
                m.audit("chek_tafovut", "receipts", r["id"], bank_txn_id=near["id"])
                mismatched += 1
    return {"moslandi": linked, "tafovut": mismatched}


def confirm_receipt(m: Moliya, rid: int, *, category: str, cash_account_id: int = None, subject_id: int = None,
                    title: str = None) -> int:
    """Chekni xarajat sifatida tasdiqlash. Bank qatori bilan bog‘langan bo‘lsa — bitta yozuv bo‘ladi."""
    with m.tx():
        r = m.con.execute("SELECT * FROM receipts WHERE id=?", (rid,)).fetchone()
        if not r:
            raise MoliyaError("chek_topilmadi")
        if r["entry_id"]:
            raise Takror(r["entry_id"])
        if not r["amount"]:
            raise MoliyaError("chek_summasi_yoq")
        if r["mismatch"]:
            raise MoliyaError("chek_va_bank_summasi_mos_emas")
        if r["bank_txn_id"]:
            eid = approve_bank_txn(m, r["bank_txn_id"], "chiqim", category=category, subject_id=subject_id, title=title)
        else:
            eid = m.record_expense(spent_at=r["paid_at"] or dt.date.today().isoformat(), amount=r["amount"],
                                   title=title or r["purpose"] or "Chek", category=category,
                                   cash_account_id=None if r["payer_partner_id"] else cash_account_id,
                                   paid_by_partner_id=r["payer_partner_id"], subject_id=subject_id,
                                   tg_link=f"tg://{r['chat_id']}/{r['message_id']}", receipt_file=r["file_id"],
                                   idem=f"receipt:{r['chat_id']}:{r['message_id']}", source="telegram", receipt_id=rid)
        m.con.execute("UPDATE receipts SET status='tasdiqlandi', entry_id=? WHERE id=?", (eid, rid))
        return eid


# ─────────────────────────── Meta Ads (faqat o‘qish) ───────────────────────────
def import_meta_spend(m: Moliya, rows: Iterable[dict]) -> int:
    """Meta sarfi faqat statistika: xarajat bank billing to‘lovi orqali bir marta kiradi."""
    n = 0
    with m.tx():
        for r in rows:
            m.con.execute(
                """INSERT INTO marketing_spend(platform,day,campaign,adset,ad,subject_id,product,spend_minor,currency,
                   impressions,clicks,leads,sales) VALUES ('meta',?,?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(platform,day,campaign,adset,ad) DO UPDATE SET spend_minor=excluded.spend_minor,
                   impressions=excluded.impressions, clicks=excluded.clicks, leads=excluded.leads""",
                (r["day"], r.get("campaign") or "", r.get("adset") or "", r.get("ad") or "", r.get("subject_id"), r.get("product"),
                 int(r["spend_minor"]), r.get("currency", "USD"), r.get("impressions"), r.get("clicks"),
                 r.get("leads"), r.get("sales")))
            n += 1
        m.audit("meta_statistika_importi", "marketing_spend", count=n)
    return n
