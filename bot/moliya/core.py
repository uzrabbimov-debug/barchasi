"""UZZEHN Moliya — ikkiyoqlama buxgalteriya yadrosi.

Qoidalar:
- Summalar butun son, tiyinda (1 so‘m = 100). `som()` / `tiyin()` yordamchilari bor.
- Har bir tasdiqlangan (posted) yozuvda debet = kredit (bazadagi trigger ham tekshiradi).
- Tasdiqlangan yozuv o‘chirilmaydi va o‘zgartirilmaydi: xato `reverse()` bilan tuzatiladi.
- Takror yozuvdan `idempotency_key` UNIQUE himoya qiladi.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterable, Optional
from zoneinfo import ZoneInfo

SCHEMA_VERSION = 3
_HERE = os.path.dirname(os.path.abspath(__file__))


class MoliyaError(Exception):
    """Foydalanuvchiga ko‘rsatiladigan biznes xatosi."""


class Takror(MoliyaError):
    """Shu kalitli operatsiya allaqachon bor."""

    def __init__(self, entry_id: int):
        super().__init__(f"takror_operatsiya:{entry_id}")
        self.entry_id = entry_id


def tiyin(som: int | float | str) -> int:
    """So‘mni tiyinga aylantiradi. Float kelsa ham yaxlitlab, aniqlikni yo‘qotmaydi."""
    from decimal import Decimal, ROUND_HALF_UP
    return int((Decimal(str(som)) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def som(tiyin_: int) -> str:
    s = abs(tiyin_) // 100
    t = abs(tiyin_) % 100
    txt = f"{s:,}".replace(",", " ")
    if t:
        txt += f",{t:02d}"
    return ("−" if tiyin_ < 0 else "") + txt


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _today() -> str:
    return dt.datetime.now(ZoneInfo("Asia/Tashkent")).date().isoformat()


# ─────────────────────────── ulanish ───────────────────────────
def connect(path: str) -> sqlite3.Connection:
    con = sqlite3.connect(path, timeout=30, isolation_level=None, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA journal_mode = WAL")
    con.execute("PRAGMA busy_timeout = 30000")
    return con


SYSTEM_ACCOUNTS = [
    ("2100", "Oldindan olingan to‘lovlar (kurslar)", "liability"),
    ("2200", "Investorlar oldidagi qarz", "liability"),
    ("2400", "Soliq majburiyatlari", "liability"),
    ("3000", "Kiritilgan kapital", "equity"),
    ("3100", "Taqsimlanmagan foyda", "equity"),
    ("3200", "Taqsimlangan foyda", "equity"),
    ("4000", "Sotuv daromadi", "revenue"),
    ("4100", "Mijozlarga qaytarilgan to‘lovlar", "revenue"),
    ("4900", "Boshqa daromadlar (cashback va h.k.)", "revenue"),
    ("5000", "Xarajatlar", "expense"),
    ("5900", "Soliq xarajati", "expense"),
]

DEFAULT_CASH = [
    ("TBC", "bank", "Asosiy kirim kartasi"),
    ("Uzum Bank", "bank", "Asosiy xarajat kartasi"),
    ("Ilyos kassasi", "hamkor", None),
    ("Rufat kassasi", "hamkor", None),
    ("Naqd pul", "naqd", None),
    ("Javohir kassasi", "hamkor", None), ("Sohib kassasi", "hamkor", None),
]

DEFAULT_CATEGORIES = [
    ("Meta Target", "reklama"), ("Telegram reklama", "reklama"),
    ("Claude", "ai_it"), ("ChatGPT", "ai_it"), ("Gemini", "ai_it"), ("API", "ai_it"),
    ("Server", "ai_it"), ("Hosting", "ai_it"), ("Domen", "ai_it"), ("Canva", "ai_it"),
    ("Dasturchilar", "oylik"), ("O‘qituvchilar", "oylik"), ("Administratorlar", "oylik"), ("Oylik", "oylik"),
    ("Video montaj", "kontent"), ("Dizayn", "kontent"), ("Kontent", "kontent"), ("Bosmaxona", "kontent"),
    ("Soliq", "soliq"), ("Soliqlar", "soliq"), ("Xizmat haqi", "oylik"),
    ("Kontent tayyorlash", "kontent"), ("Bank komissiyalari", "bank"), ("Boshqa", "boshqa"), ("Bank komissiyasi", "bank"), ("Boshqa xarajatlar", "boshqa"),
]

DEFAULT_SUBJECTS = [(4, "Fizika"), (5, "Tarix"), (9, "Geografiya"), (1, "Matematika"), (7, "Biologiya"), (8, "Ona tili")]


def migrate(con: sqlite3.Connection) -> None:
    with open(os.path.join(_HERE, "schema.sql"), encoding="utf-8") as f:
        schema = f.read()
    try:
        con.executescript("BEGIN IMMEDIATE;\n" + schema + "\nCOMMIT;")
    except sqlite3.Error:
        if con.in_transaction:
            con.rollback()
        raise
    m = Moliya(con)
    with m.tx():
        for table, field, declaration in (
            ("partners", "needs_confirmation", "INTEGER NOT NULL DEFAULT 0"),
            ("revenue_records", "customer_id", "INTEGER"),
            ("revenue_records", "subscription_id", "INTEGER"),
            ("journal_entries", "payment_type", "TEXT"),
            ("loans", "receipt_file", "TEXT"),
            ("fin_jobs", "consecutive_failures", "INTEGER NOT NULL DEFAULT 0"),
            ("fin_jobs", "notified_at", "TEXT"),
            ("fin_jobs", "notification_claim", "TEXT"),
        ):
            if field not in {r[1] for r in con.execute(f"PRAGMA table_info({table})")}:
                con.execute(f"ALTER TABLE {table} ADD COLUMN {field} {declaration}")
        if con.execute("INSERT OR IGNORE INTO schema_version VALUES (?,?)", (SCHEMA_VERSION, _now(),)).rowcount:
            m.audit("sxema_yangilandi", "schema_version", SCHEMA_VERSION)
    with m.tx():
        for table, rows, sql in (
            ("accounts", SYSTEM_ACCOUNTS, "INSERT OR IGNORE INTO accounts(code,name,type,is_system) VALUES (?,?,?,1)"),
            ("expense_categories", DEFAULT_CATEGORIES,
             "INSERT OR IGNORE INTO expense_categories(name,group_code) VALUES (?,?)"),
            ("subjects", DEFAULT_SUBJECTS, "INSERT OR IGNORE INTO subjects(id,name) VALUES (?,?)"),
        ):
            for values in rows:
                inserted = con.execute(sql, values)
                if inserted.rowcount:
                    m.audit("malumotnoma_yaratildi", table, inserted.lastrowid)


@dataclass
class Line:
    account_id: int
    debit: int = 0
    credit: int = 0
    subject_id: Optional[int] = None
    partner_id: Optional[int] = None
    cash_account_id: Optional[int] = None
    category_id: Optional[int] = None
    product: Optional[str] = None
    note: Optional[str] = None


class Moliya:
    def __init__(self, con: sqlite3.Connection, actor: Optional[int] = None):
        self.con = con
        self.actor = actor

    # ───────────── tranzaksiya ─────────────
    @contextmanager
    def tx(self):
        """BEGIN IMMEDIATE: bir vaqtda ikki yozuvchi bo‘lsa, ikkinchisi kutadi."""
        if self.con.in_transaction:
            yield self.con
            return
        self.con.execute("BEGIN IMMEDIATE")
        try:
            yield self.con
            self.con.execute("COMMIT")
        except BaseException:
            self.con.execute("ROLLBACK")
            raise

    def audit(self, action: str, entity: str = None, entity_id: int = None, **details):
        self.con.execute(
            "INSERT INTO audit_log(at,actor,action,entity,entity_id,details) VALUES (?,?,?,?,?,?)",
            (_now(), self.actor, action, entity, entity_id, json.dumps(details, ensure_ascii=False) if details else None))

    # ───────────── ma’lumotnomalar ─────────────
    def _new_account(self, prefix: str, name: str, typ: str) -> int:
        n = self.con.execute("SELECT COUNT(*) c FROM accounts WHERE code LIKE ?", (prefix + "%",)).fetchone()["c"]
        code = f"{prefix}{n + 1:03d}"
        return self.con.execute("INSERT INTO accounts(code,name,type) VALUES (?,?,?)", (code, name, typ)).lastrowid

    def add_cash_account(self, name: str, kind: str = "bank", purpose: str = None, opening_balance: int = 0) -> int:
        with self.tx():
            acc = self._new_account("11", f"Kassa: {name}", "asset")
            cid = self.con.execute(
                "INSERT INTO cash_accounts(name,kind,purpose,account_id,opening_balance) VALUES (?,?,?,?,?)",
                (name, kind, purpose, acc, 0)).lastrowid
            if opening_balance:
                self.set_opening(cid, opening_balance, _today())
            self.audit("kassa_qoshildi", "cash_accounts", cid, name=name)
            return cid

    def add_partner(self, name: str, role: str = "hamkor", tg_id: int = None) -> int:
        with self.tx():
            acc = self._new_account("13", f"Hisob-kitob: {name}", "asset")
            pid = self.con.execute("INSERT INTO partners(name,role,tg_id,account_id) VALUES (?,?,?,?)",
                                   (name, role, tg_id, acc)).lastrowid
            self.audit("hamkor_qoshildi", "partners", pid, name=name)
            return pid

    def seed_defaults(self):
        with self.tx():
            for name, kind, purpose in DEFAULT_CASH:
                if not self.con.execute("SELECT 1 FROM cash_accounts WHERE name=?", (name,)).fetchone():
                    cid = self.add_cash_account(name, kind, purpose)
                    self.queue(f"opening:{cid}", "opening", cash_id=cid, name=name)
            for name in ("Ilyos", "Rufat", "Javohir", "Sohib", "Furqat", "Akrom domla"):
                if not self.con.execute("SELECT 1 FROM partners WHERE name=?", (name,)).fetchone():
                    pid = self.add_partner(name, "ustoz" if name in ("Rufat", "Akrom domla") else "hamkor")
                    if name in ("Javohir", "Sohib"):
                        self.con.execute("UPDATE partners SET needs_confirmation=1 WHERE id=?", (pid,))
                        self.queue(f"partner:{pid}", "partner", partner_id=pid, name=name)
            for row in self.con.execute("SELECT id,name FROM cash_accounts WHERE opening_balance=0"):
                self.queue(f"opening:{row['id']}", "opening", cash_id=row["id"], name=row["name"])
            self.queue("pair:ilyos-rufat", "pair", names=["Ilyos", "Rufat"])
            if self.queue("rules:sheet", "rules", subject_id=5):
                for name, bp in (("Rufat", 4000), ("Ilyos", 2000), ("Sohib", 2000)):
                    pid = self.con.execute("SELECT id FROM partners WHERE name=?", (name,)).fetchone()[0]
                    self.set_profit_rule(partner_id=pid, subject_id=5, percent_bp=bp, source="Egasi varag‘i")

    def queue(self, key, kind, **details):
        row = self.con.execute(
            "INSERT OR IGNORE INTO fin_confirmations(source_key,kind,details) VALUES (?,?,?)",
            (key, kind, json.dumps(details, ensure_ascii=False)))
        if row.rowcount:
            self.audit("tekshirishga", "fin_confirmations", row.lastrowid, kind=kind)
        return bool(row.rowcount)

    def set_opening(self, cash_id, amount, date):
        cash = self.cash(cash_id)
        dt.date.fromisoformat(date)
        with self.tx():
            if cash["opening_balance"] or self.con.execute(
                    "SELECT 1 FROM journal_entries WHERE idempotency_key=?", (f"opening:cash:{cash_id}",)).fetchone():
                raise MoliyaError("boshlangich_qoldiq_belgilangan")
            if amount:
                self._post_entry("boshlangich_qoldiq", date, "Boshlang‘ich qoldiq",
                                 [Line(cash["account_id"], debit=max(amount, 0), credit=max(-amount, 0),
                                       cash_account_id=cash_id),
                                  Line(self.acc("3100"), debit=max(-amount, 0), credit=max(amount, 0))],
                                 idem=f"opening:cash:{cash_id}")
            self.con.execute("UPDATE cash_accounts SET opening_balance=? WHERE id=?", (amount, cash_id))
            self.audit("boshlangich_qoldiq", "cash_accounts", cash_id, amount=amount)

    def acc(self, code: str) -> int:
        r = self.con.execute("SELECT id FROM accounts WHERE code=?", (code,)).fetchone()
        if not r:
            raise MoliyaError(f"hisob_topilmadi:{code}")
        return r["id"]

    def cash(self, cid: int) -> sqlite3.Row:
        r = self.con.execute("SELECT * FROM cash_accounts WHERE id=?", (cid,)).fetchone()
        if not r:
            raise MoliyaError("kassa_topilmadi")
        if not r["active"]:
            raise MoliyaError("kassa_faol_emas")
        return r

    def partner(self, pid: int) -> sqlite3.Row:
        r = self.con.execute("SELECT * FROM partners WHERE id=?", (pid,)).fetchone()
        if not r:
            raise MoliyaError("hamkor_topilmadi")
        return r

    def category_id(self, name: str) -> int:
        r = self.con.execute("SELECT id FROM expense_categories WHERE name=?", (name,)).fetchone()
        if not r:
            raise MoliyaError(f"kategoriya_topilmadi:{name}")
        return r["id"]

    # ───────────── yozuv yaratish ─────────────
    def _insert_entry(self, kind, date, memo, lines: Iterable[Line], idem=None, source="qolda",
                      source_ref=None, subject_id=None, partner_id=None, status="draft", **extra) -> int:
        lines = list(lines)
        if not lines:
            raise MoliyaError("qator_yoq")
        for ln in lines:
            if ln.debit < 0 or ln.credit < 0 or (ln.debit and ln.credit) or not (ln.debit or ln.credit):
                raise MoliyaError("qator_notogri")
        if sum(l.debit for l in lines) != sum(l.credit for l in lines):
            raise MoliyaError("debet_kredit_teng_emas")
        dt.date.fromisoformat(date)
        if idem:
            ex = self.con.execute("SELECT id FROM journal_entries WHERE idempotency_key=?", (idem,)).fetchone()
            if ex:
                raise Takror(ex["id"])
        try:
            eid = self.con.execute(
                """INSERT INTO journal_entries(entry_date,kind,memo,status,idempotency_key,source,source_ref,
                   subject_id,partner_id,receipt_id,bank_txn_id,created_by,created_at)
                   VALUES (?,?,?,'draft',?,?,?,?,?,?,?,?,?)""",
                (date, kind, memo, idem, source, source_ref, subject_id, partner_id,
                 extra.get("receipt_id"), extra.get("bank_txn_id"), self.actor, _now())).lastrowid
        except sqlite3.IntegrityError:
            ex = self.con.execute("SELECT id FROM journal_entries WHERE idempotency_key=?", (idem,)).fetchone()
            if ex:
                raise Takror(ex["id"])
            raise
        for ln in lines:
            self.con.execute(
                """INSERT INTO journal_lines(entry_id,account_id,debit,credit,subject_id,partner_id,
                   cash_account_id,category_id,product,note) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (eid, ln.account_id, ln.debit, ln.credit, ln.subject_id, ln.partner_id,
                 ln.cash_account_id, ln.category_id, ln.product, ln.note))
        cash_ids = [ln.cash_account_id for ln in lines if ln.cash_account_id]
        if cash_ids or kind not in ("daromad_tan_olish", "foyda_taqsimoti"):
            mode = "naqd" if cash_ids and all(self.cash_row(cid)["kind"] == "naqd" for cid in cash_ids) else "plastik"
            self.con.execute("UPDATE journal_entries SET payment_type=? WHERE id=?", (mode, eid))
        if status == "posted":
            self._post(eid)
        self.audit("yozuv_yaratildi", "journal_entries", eid, kind=kind, status=status)
        return eid

    def _post_entry(self, *a, **kw) -> int:
        kw["status"] = "posted"
        return self._insert_entry(*a, **kw)

    def _post(self, eid: int):
        cur = self.con.execute(
            "UPDATE journal_entries SET status='posted', approved_by=?, approved_at=?, version=version+1 "
            "WHERE id=? AND status='draft'", (self.actor, _now(), eid))
        if cur.rowcount != 1:
            raise MoliyaError("allaqachon_tasdiqlangan_yoki_yoq")
        self.con.execute("UPDATE bank_transactions SET status='kiritildi' WHERE entry_id=?", (eid,))
        self.con.execute("UPDATE receipts SET status='tasdiqlandi' WHERE entry_id=?", (eid,))
        self.con.execute("UPDATE receipts SET status='tasdiqlandi',entry_id=? WHERE bank_txn_id IN "
                         "(SELECT id FROM bank_transactions WHERE entry_id=?)", (eid, eid))
        for queued in self.con.execute("""UPDATE fin_confirmations SET resolved_at=?,resolved_by=?,resolution=?
            WHERE kind='history' AND resolved_at IS NULL AND json_extract(details,'$.entry_id')=?
            RETURNING id""", (_now(), self.actor, '{"amal":"tasdiqla"}', eid)).fetchall():
            self.audit("tekshirish_yakunlandi", "fin_confirmations", queued["id"], entry_id=eid)

    def approve(self, eid: int, expected_version: Optional[int] = None) -> None:
        """Ikki admin bir vaqtda tasdiqlasa — faqat bittasi o‘tadi."""
        with self.tx():
            row = self.con.execute("SELECT status,version FROM journal_entries WHERE id=?", (eid,)).fetchone()
            if not row:
                raise MoliyaError("yozuv_topilmadi")
            if row["status"] != "draft" or (expected_version and row["version"] != expected_version):
                raise MoliyaError("allaqachon_tasdiqlangan_yoki_yoq")
            self._post(eid)
            self.audit("tasdiqlandi", "journal_entries", eid)

    def reject(self, eid: int, reason: str = None):
        with self.tx():
            cur = self.con.execute("UPDATE journal_entries SET status='void', version=version+1 "
                                   "WHERE id=? AND status='draft'", (eid,))
            if cur.rowcount != 1:
                raise MoliyaError("faqat_loyihani_rad_etish_mumkin")
            self.con.execute("UPDATE bank_transactions SET entry_id=NULL,status='kutilmoqda' WHERE entry_id=?", (eid,))
            self.con.execute("UPDATE receipts SET entry_id=NULL,status='loyiha' WHERE entry_id=?", (eid,))
            self.con.execute("""UPDATE fin_confirmations SET resolved_at=?,resolved_by=?,resolution=?
                              WHERE kind='history' AND resolved_at IS NULL AND json_extract(details,'$.entry_id')=?""",
                             (_now(), self.actor, json.dumps({"amal":"rad","izoh":reason}), eid))
            self.audit("rad_etildi", "journal_entries", eid, reason=reason)

    def reverse(self, eid: int, date: str = None, reason: str = "") -> int:
        """Tasdiqlangan yozuvni teskari yozuv bilan bekor qiladi (izi qoladi)."""
        with self.tx():
            e = self.con.execute("SELECT * FROM journal_entries WHERE id=?", (eid,)).fetchone()
            if not e or e["status"] != "posted":
                raise MoliyaError("faqat_tasdiqlangan_yozuv_bekor_qilinadi")
            if e["reversed_by_id"]:
                raise MoliyaError("allaqachon_bekor_qilingan")
            if e["reverses_id"] or e["kind"] in ("boshlangich_qoldiq", "foyda_taqsimoti", "foyda_tolovi"):
                raise MoliyaError("bu_yozuv_uchun_alohida_tuzatish_kerak")
            if e["kind"] == "kirim":
                revenue = self.con.execute("SELECT id FROM revenue_records WHERE entry_id=?", (eid,)).fetchone()
                if revenue:
                    recognized = self.con.execute(
                        "SELECT id FROM journal_entries WHERE kind='tan_olish' AND source_ref=? "
                        "AND status='posted' AND reversed_by_id IS NULL AND reverses_id IS NULL",
                        (str(revenue["id"]),)).fetchall()
                    for row in recognized:
                        self.reverse(row["id"], date=date, reason=reason)
            if e["kind"] == "investitsiya" and self.con.execute(
                    "SELECT 1 FROM investments WHERE entry_id=? AND returned>0", (eid,)).fetchone():
                raise MoliyaError("qaytarimni_avval_bekor_qiling")
            loan = self.con.execute("SELECT id,principal FROM loans WHERE entry_id=?", (eid,)).fetchone()
            if loan and self.loan_outstanding(loan["id"]) != loan["principal"]:
                raise MoliyaError("qaytarimni_avval_bekor_qiling")
            date = date or self._open_date(_today())
            lines = [Line(r["account_id"], debit=r["credit"], credit=r["debit"], subject_id=r["subject_id"],
                          partner_id=r["partner_id"], cash_account_id=r["cash_account_id"],
                          category_id=r["category_id"], product=r["product"], note="bekor")
                     for r in self.con.execute("SELECT * FROM journal_lines WHERE entry_id=?", (eid,))]
            rid = self._insert_entry("bekor_qilish", date, f"#{eid} bekor: {reason}", lines,
                                     idem=f"reverse:{eid}", source="tizim", subject_id=e["subject_id"],
                                     partner_id=e["partner_id"], status="posted")
            self.con.execute("UPDATE journal_entries SET reverses_id=? WHERE id=?", (eid, rid))
            self.con.execute("UPDATE journal_entries SET reversed_by_id=? WHERE id=?", (rid, eid))
            self.con.execute("UPDATE investments SET returned=returned-COALESCE("
                             "(SELECT amount FROM investment_returns WHERE entry_id=?),0) "
                             "WHERE id=(SELECT investment_id FROM investment_returns WHERE entry_id=?)", (eid, eid))
            self.audit("bekor_qilindi", "journal_entries", eid, reversal=rid, reason=reason)
            return rid

    def _open_date(self, date: str) -> str:
        """Yopilgan oyga tushsa — birinchi ochiq oyning 1-kuniga suriladi."""
        d = dt.date.fromisoformat(date)
        while True:
            m = d.strftime("%Y-%m")
            r = self.con.execute("SELECT status FROM periods WHERE month=?", (m,)).fetchone()
            if not r or r["status"] == "open":
                return d.isoformat()
            d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)

    # ───────────── biznes operatsiyalari ─────────────
    def record_sale(self, *, sold_at: str, cash_account_id: int, unit_price: int, qty: int = 1, discount: int = 0,
                    subject_id: int = None, product_type: str = None, product_name: str = None,
                    customer_name: str = None, phone: str = None, tg_id: int = None, payment_type: str = None,
                    received_by: str = None, receipt_file: str = None, course_start: str = None,
                    course_end: str = None, source_key: str = None, source: str = "qolda", note: str = None,
                    auto_post: bool = True, customer_id: int = None, subscription_id: int = None, journal_date: str = None) -> int:
        if subject_id is None and product_name:
            from .integrations import infer_subject
            subject_id = infer_subject(product_name, {r["id"]: [r["name"].casefold()]
                                                       for r in self.con.execute("SELECT id,name FROM subjects")})
        total = unit_price * qty - discount
        if total <= 0 or qty <= 0 or unit_price <= 0 or discount < 0:
            raise MoliyaError("summa_musbat_bolishi_kerak")
        self.cash(cash_account_id)
        deferred = bool(course_start and course_end and product_type == "kurs"
                        and self.setting("kurs_siyosati", "muddat") == "muddat")
        with self.tx():
            cr_acc = self.acc("2100") if deferred else self.acc("4000")
            lines = [Line(self.cash(cash_account_id)["account_id"], debit=total, cash_account_id=cash_account_id,
                          subject_id=subject_id, product=product_name),
                     Line(cr_acc, credit=total, subject_id=subject_id, product=product_name)]
            eid = self._insert_entry("kirim", journal_date or sold_at[:10], f"Sotuv: {product_name or ''} · {customer_name or ''}",
                                     lines, idem=f"sale:{source_key}" if source_key else None, source=source,
                                     source_ref=source_key, subject_id=subject_id,
                                     status="posted" if auto_post else "draft")
            self.con.execute(
                """INSERT INTO revenue_records(entry_id,sold_at,subject_id,product_type,product_name,unit_price,qty,
                   discount,total,customer_name,phone,tg_id,payment_type,cash_account_id,received_by,receipt_file,
                   course_start,course_end,payment_status,sub_status,source_key,note)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (eid, sold_at, subject_id, product_type, product_name, unit_price, qty, discount, total,
                 customer_name, phone, tg_id, payment_type, cash_account_id, received_by, receipt_file,
                 course_start, course_end, "tolangan", "faol" if product_type == "kurs" else None, source_key, note))
            self.con.execute("UPDATE revenue_records SET customer_id=?,subscription_id=?,payment_type=? WHERE entry_id=?",
                             (customer_id, subscription_id, self.payment_mode(payment_type, cash_account_id), eid))
            self.con.execute("UPDATE journal_entries SET payment_type=? WHERE id=?",
                             (self.payment_mode(payment_type, cash_account_id), eid))
            return eid

    def payment_mode(self, method, cash_id=None):
        return "naqd" if method == "naqd" or (not method and cash_id and self.cash(cash_id)["kind"] == "naqd") else "plastik"

    def recognize_deferred(self, as_of: str) -> list[int]:
        """Kurs to‘lovini o‘tgan kunlar ulushida daromadga o‘tkazadi (oylik, idempotent)."""
        made = []
        asof = dt.date.fromisoformat(as_of)
        with self.tx():
            rows = self.con.execute(
                """SELECT r.* FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id
                   JOIN journal_lines l ON l.entry_id=e.id AND l.account_id=?
                   WHERE e.status='posted' AND e.reversed_by_id IS NULL""", (self.acc("2100"),)).fetchall()
            for r in rows:
                start = dt.date.fromisoformat(r["course_start"])
                end = max(dt.date.fromisoformat(r["course_end"]), start + dt.timedelta(days=1))
                through = min(asof, end)
                duration = (end - start).days
                recognized = self.con.execute(
                    """SELECT COALESCE(SUM(l.debit),0) FROM journal_lines l JOIN journal_entries j ON j.id=l.entry_id
                       WHERE j.kind='tan_olish' AND j.status='posted' AND j.reversed_by_id IS NULL
                       AND j.source_ref=? AND l.account_id=?""", (str(r["id"]), self.acc("2100"))).fetchone()[0]
                cursor = start
                while cursor < through:
                    next_month = (cursor.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
                    cutoff = min(next_month, through)
                    elapsed = (cutoff - start).days
                    amount = r["total"] * elapsed // duration - recognized
                    if amount > 0:
                        date = (cutoff - dt.timedelta(days=1)).isoformat()
                        made.append(self._post_entry(
                            "tan_olish", self._open_date(date), f"Kurs daromadini tan olish #{r['id']}",
                            [Line(self.acc("2100"), debit=amount, subject_id=r["subject_id"]),
                             Line(self.acc("4000"), credit=amount, subject_id=r["subject_id"],
                                  product=r["product_name"])],
                            idem=f"tan:v2:{r['id']}:{cutoff.isoformat()}", source="tizim",
                            source_ref=str(r["id"]), subject_id=r["subject_id"]))
                        recognized += amount
                    cursor = cutoff
        return made

    def refund(self, revenue_entry_id: int, amount: int, cash_account_id: int, date: str, reason: str = "") -> int:
        with self.tx():
            r = self.con.execute("SELECT * FROM revenue_records WHERE entry_id=?", (revenue_entry_id,)).fetchone()
            if not r:
                raise MoliyaError("sotuv_topilmadi")
            refunded = self.con.execute(
                "SELECT COALESCE(SUM(l.debit),0) s FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id "
                "WHERE e.kind='qaytarish' AND e.status='posted' AND e.source_ref=? AND l.account_id=?",
                (str(revenue_entry_id), self.acc("4100"))).fetchone()["s"]
            if amount <= 0 or refunded + amount > r["total"]:
                raise MoliyaError("qaytarish_summasi_notogri")
            eid = self._post_entry("qaytarish", date, f"Mijozga qaytarildi: {reason}",
                                   [Line(self.acc("4100"), debit=amount, subject_id=r["subject_id"]),
                                    Line(self.cash(cash_account_id)["account_id"], credit=amount,
                                         cash_account_id=cash_account_id, subject_id=r["subject_id"])],
                                   source_ref=str(revenue_entry_id), subject_id=r["subject_id"])
            self.con.execute("UPDATE revenue_records SET payment_status=? WHERE id=?",
                             ("qaytarilgan" if refunded + amount == r["total"] else "qisman_qaytarilgan", r["id"]))
            return eid

    def record_expense(self, *, spent_at: str, amount: int, title: str, category: str | int,
                       cash_account_id: int = None, paid_by_partner_id: int = None, subject_id: int = None,
                       purpose: str = None, product: str = None, qty: int = 1, from_whom: str = None,
                       to_whom: str = None, for_whom: str = None, payment_type: str = None, orig_currency: str = None,
                       orig_amount: int = None, bank_fee: int = 0, receipt_file: str = None, tg_link: str = None,
                       bank_txn_ref: str = None, note: str = None, idem: str = None, source: str = "qolda",
                       auto_post: bool = True, receipt_id: int = None, bank_txn_id: int = None) -> int:
        """Kassadan yoki hamkorning shaxsiy pulidan to‘langan xarajat.
        Hamkor to‘lasa: Dt Xarajat / Kt Hamkor (biznes unga qarzdor bo‘ladi)."""
        if amount <= 0 or bank_fee < 0 or qty <= 0:
            raise MoliyaError("summa_musbat_bolishi_kerak")
        if bool(cash_account_id) == bool(paid_by_partner_id):
            raise MoliyaError("kassa_yoki_hamkordan_bittasi")
        cat = category if isinstance(category, int) else self.category_id(category)
        with self.tx():
            lines = [Line(self.acc("5000"), debit=amount, subject_id=subject_id, category_id=cat, product=product)]
            if bank_fee:
                lines.append(Line(self.acc("5000"), debit=bank_fee, category_id=self.category_id("Bank komissiyasi"),
                                  subject_id=subject_id))
            total = amount + bank_fee
            if cash_account_id:
                lines.append(Line(self.cash(cash_account_id)["account_id"], credit=total,
                                  cash_account_id=cash_account_id, subject_id=subject_id))
            else:
                p = self.partner(paid_by_partner_id)
                lines.append(Line(p["account_id"], credit=total, partner_id=p["id"], subject_id=subject_id))
            eid = self._insert_entry("chiqim", spent_at[:10], title, lines, idem=idem, source=source,
                                     subject_id=subject_id, partner_id=paid_by_partner_id,
                                     status="posted" if auto_post else "draft",
                                     receipt_id=receipt_id, bank_txn_id=bank_txn_id)
            self.con.execute(
                """INSERT INTO expense_records(entry_id,title,purpose,category_id,subject_id,product,qty,spent_at,
                   from_whom,to_whom,for_whom,paid_by_partner_id,cash_account_id,payment_type,amount,orig_currency,
                   orig_amount,bank_fee,receipt_file,tg_link,bank_txn_ref,note)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (eid, title, purpose, cat, subject_id, product, qty, spent_at, from_whom, to_whom, for_whom,
                 paid_by_partner_id, cash_account_id, self.payment_mode(payment_type, cash_account_id), amount, orig_currency, orig_amount, bank_fee,
                 receipt_file, tg_link, bank_txn_ref, note))
            self.con.execute("UPDATE journal_entries SET payment_type=? WHERE id=?",
                             (self.payment_mode(payment_type, cash_account_id), eid))
            return eid

    def transfer(self, *, from_cash: int, to_cash: int, amount: int, date: str, fee: int = 0, memo: str = None,
                 idem: str = None, bank_txn_id: int = None, auto_post: bool = True) -> int:
        """Kassalararo o‘tkazma: daromad ham, xarajat ham emas (faqat komissiya xarajat)."""
        if from_cash == to_cash or amount <= 0 or fee < 0:
            raise MoliyaError("otkazma_notogri")
        a, b = self.cash(from_cash), self.cash(to_cash)
        lines = [Line(b["account_id"], debit=amount, cash_account_id=to_cash),
                 Line(a["account_id"], credit=amount + fee, cash_account_id=from_cash)]
        if fee:
            lines.append(Line(self.acc("5000"), debit=fee, category_id=self.category_id("Bank komissiyasi")))
        with self.tx():
            return self._insert_entry("otkazma", date, memo or f"{a['name']} → {b['name']}", lines, idem=idem,
                                    source="qolda", bank_txn_id=bank_txn_id, status="posted" if auto_post else "draft")

    # Oldi-berdi
    def loan(self, *, direction: str, partner_id: int, amount: int, cash_account_id: int, date: str,
             purpose: str = None, due_at: str = None, kind: str = "qarz", note: str = None, idem=None, bank_txn_id=None, receipt_file=None) -> int:
        """berilgan: biz pul berdik (u bizdan qarzdor); olingan: biz pul oldik (biz qarzdormiz)."""
        if direction not in ("berilgan", "olingan") or amount <= 0:
            raise MoliyaError("qarz_notogri")
        p, c = self.partner(partner_id), self.cash(cash_account_id)
        if direction == "berilgan":
            lines = [Line(p["account_id"], debit=amount, partner_id=partner_id),
                     Line(c["account_id"], credit=amount, cash_account_id=cash_account_id)]
        else:
            lines = [Line(c["account_id"], debit=amount, cash_account_id=cash_account_id),
                     Line(p["account_id"], credit=amount, partner_id=partner_id)]
        with self.tx():
            eid = self._post_entry("avans" if kind == "avans" else f"qarz_{direction}", date,
                                   purpose or f"Qarz {direction}: {p['name']}", lines, partner_id=partner_id, idem=idem, bank_txn_id=bank_txn_id)
            lid = self.con.execute(
                "INSERT INTO loans(direction,partner_id,principal,purpose,issued_at,due_at,kind,entry_id,note) "
                "VALUES (?,?,?,?,?,?,?,?,?)", (direction, partner_id, amount, purpose, date, due_at, kind, eid, note)
            ).lastrowid
            self.con.execute("UPDATE loans SET receipt_file=? WHERE id=?", (receipt_file, lid))
            return lid

    def loan_outstanding(self, loan_id: int) -> int:
        r = self.con.execute(
            "SELECT l.principal - COALESCE((SELECT SUM(r.amount) FROM loan_repayments r "
            "JOIN journal_entries e ON e.id=r.entry_id WHERE r.loan_id=l.id AND e.reversed_by_id IS NULL),0) o "
            "FROM loans l JOIN journal_entries j ON j.id=l.entry_id WHERE l.id=? AND j.reversed_by_id IS NULL", (loan_id,)).fetchone()
        if not r:
            raise MoliyaError("qarz_topilmadi")
        return r["o"]

    def repay_loan(self, *, loan_id: int, amount: int, cash_account_id: int, date: str) -> int:
        with self.tx():
            ln = self.con.execute("SELECT * FROM loans WHERE id=?", (loan_id,)).fetchone()
            if not ln:
                raise MoliyaError("qarz_topilmadi")
            if amount <= 0 or amount > self.loan_outstanding(loan_id):
                raise MoliyaError("qaytarish_qoldiqdan_kop")
            p, c = self.partner(ln["partner_id"]), self.cash(cash_account_id)
            if ln["direction"] == "berilgan":   # u bizga qaytaradi
                lines = [Line(c["account_id"], debit=amount, cash_account_id=cash_account_id),
                         Line(p["account_id"], credit=amount, partner_id=p["id"])]
            else:                                # biz qaytaramiz
                lines = [Line(p["account_id"], debit=amount, partner_id=p["id"]),
                         Line(c["account_id"], credit=amount, cash_account_id=cash_account_id)]
            eid = self._post_entry("qarz_qaytarish", date, f"Qarz qaytarildi: {p['name']}", lines,
                                   partner_id=p["id"])
            self.con.execute("INSERT INTO loan_repayments(loan_id,amount,paid_at,entry_id) VALUES (?,?,?,?)",
                             (loan_id, amount, date, eid))
            return eid

    def reimburse_partner(self, *, partner_id: int, amount: int, cash_account_id: int, date: str,
                          memo: str = None) -> int:
        """Hamkor biznes uchun o‘z pulidan to‘lagan xarajatni qaytarish (xarajat takrorlanmaydi)."""
        p, c = self.partner(partner_id), self.cash(cash_account_id)
        with self.tx():
            owed = -self.partner_balance(partner_id)
            if amount <= 0 or amount > owed:
                raise MoliyaError("qaytariladigan_summa_majburiyatdan_kop")
            return self._post_entry("hamkor_qoplash", date, memo or f"{p['name']}ga qoplandi",
                                    [Line(p["account_id"], debit=amount, partner_id=partner_id),
                                     Line(c["account_id"], credit=amount, cash_account_id=cash_account_id)],
                                    partner_id=partner_id)

    def invest(self, *, partner_id: int, amount: int, cash_account_id: int, date: str, kind: str = "kapital",
               purpose: str = None, subject_id: int = None, currency: str = "UZS", orig_amount: int = None,
               note: str = None, project=None, receipt_file=None, agreement_file=None) -> int:
        """Investitsiya daromad emas: kapital (3000) yoki qarz (2200)."""
        if kind not in ("kapital", "qarz") or amount <= 0:
            raise MoliyaError("investitsiya_notogri")
        p, c = self.partner(partner_id), self.cash(cash_account_id)
        cr = self.acc("3000") if kind == "kapital" else self.acc("2200")
        with self.tx():
            eid = self._post_entry("investitsiya", date, f"Investitsiya ({kind}): {p['name']}",
                                   [Line(c["account_id"], debit=amount, cash_account_id=cash_account_id,
                                         subject_id=subject_id),
                                    Line(cr, credit=amount, partner_id=partner_id, subject_id=subject_id)],
                                   partner_id=partner_id, subject_id=subject_id)
            return self.con.execute(
                """INSERT INTO investments(partner_id,invested_at,amount,currency,orig_amount,cash_account_id,purpose,
                   subject_id,kind,note,entry_id,project,receipt_file,agreement_file) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (partner_id, date, amount, currency, orig_amount, cash_account_id, purpose, subject_id, kind, note,
                 eid, project, receipt_file, agreement_file)).lastrowid

    def return_investment(self, investment_id, amount, date):
        with self.tx():
            r = self.con.execute("""SELECT i.* FROM investments i JOIN journal_entries e ON e.id=i.entry_id
                                    WHERE i.id=? AND e.reversed_by_id IS NULL""", (investment_id,)).fetchone()
            if not r or amount <= 0 or amount > r["amount"] - r["returned"]:
                raise MoliyaError("qaytarish_qoldiqdan_kop")
            cash = self.cash(r["cash_account_id"])
            eid = self._post_entry("investitsiya_qaytarish", date, "Investitsiya qaytarildi",
                                   [Line(self.acc("3000" if r["kind"] == "kapital" else "2200"),
                                         debit=amount, partner_id=r["partner_id"]),
                                    Line(cash["account_id"], credit=amount, cash_account_id=cash["id"])],
                                   partner_id=r["partner_id"])
            self.con.execute("INSERT INTO investment_returns(investment_id,entry_id,amount) VALUES (?,?,?)",
                             (investment_id, eid, amount))
            self.con.execute("UPDATE investments SET returned=returned+? WHERE id=?", (amount, investment_id))
            return eid

    def add_pair_movement(self, sender, receiver, amount, date, kind, purpose=None, receipt=None, note=None):
        """Ikki shaxs o‘rtasidagi hisob-kitob, biznes kassasidan mustaqil."""
        self.partner(sender)
        self.partner(receiver)
        dt.date.fromisoformat(date)
        if kind not in ("opening", "qarz", "qaytarish", "avans", "qoplash") or sender == receiver or amount < 0 or (amount == 0 and kind != "opening"):
            raise MoliyaError("oldi_berdi_notogri")
        with self.tx():
            if kind == "opening" and self.con.execute(
                    """SELECT 1 FROM pair_movements WHERE kind='opening' AND
                       ((from_partner_id=? AND to_partner_id=?) OR (from_partner_id=? AND to_partner_id=?))""",
                    (sender, receiver, receiver, sender)).fetchone():
                raise MoliyaError("juftlik_qoldigi_belgilangan")
            rid = self.con.execute("""INSERT INTO pair_movements(from_partner_id,to_partner_id,entry_date,amount,
                                      kind,purpose,receipt_file,note) VALUES (?,?,?,?,?,?,?,?)""",
                                   (sender, receiver, date, amount, kind, purpose, receipt, note)).lastrowid
            self.audit("juftlik_harakati", "pair_movements", rid, kind=kind)
            return rid

    def edit_profit_rule(self, rule_id, percent_bp, valid_from):
        dt.date.fromisoformat(valid_from)
        with self.tx():
            old = self.con.execute("SELECT * FROM profit_rules WHERE id=? AND valid_to IS NULL", (rule_id,)).fetchone()
            if not old:
                raise MoliyaError("qoida_topilmadi")
            if old["status"] == "tasdiqlanmagan":
                self.con.execute("UPDATE profit_rules SET percent_bp=?,valid_from=? WHERE id=?",
                                 (percent_bp, valid_from, rule_id))
                action = "edited"
            else:
                return self.set_profit_rule(partner_id=old["partner_id"], subject_id=old["subject_id"],
                                            percent_bp=percent_bp, valid_from=valid_from, source=f"edit:{rule_id}")
            self.con.execute("INSERT INTO profit_rule_history(rule_id,action,percent_bp,at,actor) VALUES (?,?,?,?,?)",
                             (rule_id, action, percent_bp, _now(), self.actor))
            self.audit("ulush_tahrirlandi", "profit_rules", rule_id, percent_bp=percent_bp)
            return rule_id

    # ───────────── foyda taqsimoti ─────────────
    def set_profit_rule(self, *, partner_id: int, percent_bp: int, subject_id: int = None,
                        valid_from: str = "2026-01-01", source: str = None) -> int:
        with self.tx():
            rid = self.con.execute(
                "INSERT INTO profit_rules(subject_id,partner_id,percent_bp,valid_from,source) VALUES (?,?,?,?,?)",
                (subject_id, partner_id, percent_bp, valid_from, source)).lastrowid
            self.con.execute("INSERT INTO profit_rule_history(rule_id,action,percent_bp,at,actor) VALUES (?,?,?,?,?)",
                             (rid, "draft", percent_bp, _now(), self.actor))
            self.audit("ulush_qoidasi_qoshildi", "profit_rules", rid, percent_bp=percent_bp)
            return rid

    def approve_profit_rules(self, subject_id: Optional[int]):
        with self.tx():
            rows = self._rules(subject_id, include_unapproved=True)
            drafts = [r for r in rows if r["status"] == "tasdiqlanmagan"]
            replacements = {int(r["source"].split(":")[1]): r for r in drafts
                            if (r["source"] or "").startswith("edit:")}
            if any(sum(r["partner_id"] == row["partner_id"] for r in rows if r["id"] not in replacements) > 1
                   for row in drafts):
                raise MoliyaError("bir_hamkor_uchun_bitta_qoida")
            if sum(r["percent_bp"] for r in rows if r["id"] not in replacements) > 10000:
                raise MoliyaError("ulushlar_100_foizdan_oshdi")
            for old_id, replacement in replacements.items():
                self.con.execute("UPDATE profit_rules SET valid_to=? WHERE id=?",
                                 (replacement["valid_from"], old_id))
            self.con.execute(
                "UPDATE profit_rules SET status='tasdiqlangan', approved_by=?, approved_at=? "
                "WHERE subject_id IS ? AND status='tasdiqlanmagan' AND valid_to IS NULL",
                (self.actor, _now(), subject_id))
            self.con.executemany("INSERT INTO profit_rule_history(rule_id,action,percent_bp,at,actor) VALUES (?,?,?,?,?)",
                                 [(r["id"], "approved", r["percent_bp"], _now(), self.actor) for r in drafts])
            self.audit("ulushlar_tasdiqlandi", "profit_rules", None, subject_id=subject_id)

    def _rules(self, subject_id, include_unapproved=False):
        q = "SELECT * FROM profit_rules WHERE subject_id IS ? AND valid_to IS NULL"
        if not include_unapproved:
            q += " AND status='tasdiqlangan'"
        return self.con.execute(q, (subject_id,)).fetchall()

    def pnl(self, date_from: str, date_to: str, subject_id: Optional[int] = None, all_subjects=False) -> dict:
        """Hisoblangan daromad va xarajat (tasdiqlangan yozuvlar)."""
        cond, args = "", [date_from, date_to]
        if not all_subjects:
            cond = """ AND COALESCE(l.subject_id, (
                SELECT map.subject_id FROM fin_revenue_subjects map WHERE map.entry_id=CASE original.kind
                WHEN 'tan_olish' THEN (SELECT entry_id FROM revenue_records WHERE id=CAST(original.source_ref AS INTEGER))
                WHEN 'qaytarish' THEN CAST(original.source_ref AS INTEGER)
                ELSE original.id END)) IS ?"""
            args.append(subject_id)
        q = f"""SELECT a.code, a.type, COALESCE(SUM(l.credit-l.debit),0) s FROM journal_lines l
                JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
                JOIN journal_entries original ON original.id=COALESCE(e.reverses_id,e.id)
                WHERE e.status='posted' AND e.kind<>'yopish' AND e.entry_date BETWEEN ? AND ?{cond}
                AND a.type IN ('revenue','expense') GROUP BY a.code, a.type"""
        rows = self.con.execute(q, args).fetchall()
        revenue = sum(r["s"] for r in rows if r["type"] == "revenue")
        tax = -sum(r["s"] for r in rows if r["code"] == "5900")
        expenses = -sum(r["s"] for r in rows if r["type"] == "expense" and r["code"] != "5900")
        return {"revenue": revenue, "expenses": expenses, "taxes": tax, "net": revenue - expenses - tax}

    def compute_distribution(self, month: str, subject_id: Optional[int]) -> int:
        d0 = f"{month}-01"
        d1 = ((dt.date.fromisoformat(d0).replace(day=28) + dt.timedelta(days=4)).replace(day=1)
              - dt.timedelta(days=1)).isoformat()
        rules = self.con.execute("""SELECT * FROM profit_rules WHERE subject_id IS ? AND status='tasdiqlangan'
                                    AND valid_from<=? AND (valid_to IS NULL OR valid_to>?)""",
                                 (subject_id, d1, d1)).fetchall()
        if not rules:
            raise MoliyaError("tasdiqlangan_ulush_qoidasi_yoq")
        total_bp = sum(r["percent_bp"] for r in rules)
        if total_bp > 10000:
            raise MoliyaError("ulushlar_100_foizdan_oshdi")
        from .reports import by_subject
        report = next((r for r in by_subject(self, d0, d1) if r["id"] == subject_id), None)
        if report is None:
            raise MoliyaError("fan_topilmadi")
        p = {"revenue": report["sotuv"], "expenses": report["bevosita_xarajat"] + report["umumiy_ulush"],
             "taxes": report["soliq"], "net": report["sof"]}
        with self.tx():
            self.con.execute("DELETE FROM profit_shares WHERE distribution_id IN (SELECT id FROM profit_distributions "
                             "WHERE month=? AND subject_id IS ? AND status='hisoblangan')", (month, subject_id))
            self.con.execute("DELETE FROM profit_distributions WHERE month=? AND subject_id IS ? AND status='hisoblangan'",
                             (month, subject_id))
            if self.con.execute("SELECT 1 FROM profit_distributions WHERE month=? AND subject_id IS ? AND "
                                "status='tasdiqlangan'", (month, subject_id)).fetchone():
                raise MoliyaError("bu_oy_taqsimoti_tasdiqlangan")
            distributable = max(p["net"], 0)     # zarar taqsimlanmaydi (kelishuvsiz)
            shares = [(r["partner_id"], r["percent_bp"], distributable * r["percent_bp"] // 10000) for r in rules]
            retained = p["net"] - sum(s[2] for s in shares)
            did = self.con.execute(
                """INSERT INTO profit_distributions(month,subject_id,revenue,expenses,taxes,net_profit,distributable,
                   retained,created_at) VALUES (?,?,?,?,?,?,?,?,?)""",
                (month, subject_id, p["revenue"], p["expenses"], p["taxes"], p["net"], distributable, retained,
                 _now())).lastrowid
            for pid, bp, amt in shares:
                self.con.execute("INSERT INTO profit_shares(distribution_id,partner_id,percent_bp,amount) "
                                 "VALUES (?,?,?,?)", (did, pid, bp, amt))
            self.audit("foyda_hisoblandi", "profit_distributions", did, net=p["net"])
            return did

    def approve_distribution(self, did: int, date: str) -> int:
        with self.tx():
            d = self.con.execute("SELECT * FROM profit_distributions WHERE id=?", (did,)).fetchone()
            cur = self.con.execute("UPDATE profit_distributions SET status='tasdiqlangan', approved_by=?, "
                                   "approved_at=? WHERE id=? AND status='hisoblangan'", (self.actor, _now(), did))
            if cur.rowcount != 1:
                raise MoliyaError("taqsimot_tasdiqlanmaydi")
            shares = self.con.execute("SELECT * FROM profit_shares WHERE distribution_id=? AND amount>0",
                                      (did,)).fetchall()
            if not shares:
                self.audit("taqsimot_tasdiqlandi", "profit_distributions", did)
                return 0
            lines = [Line(self.acc("3200"), debit=sum(s["amount"] for s in shares), subject_id=d["subject_id"])]
            for s in shares:
                lines.append(Line(self.partner(s["partner_id"])["account_id"], credit=s["amount"],
                                  partner_id=s["partner_id"], subject_id=d["subject_id"]))
            eid = self._post_entry("foyda_taqsimoti", date, f"Foyda taqsimoti {d['month']}", lines,
                                   idem=f"dist:{did}", source="tizim", subject_id=d["subject_id"])
            self.con.execute("UPDATE profit_distributions SET entry_id=? WHERE id=?", (eid, did))
            self.audit("taqsimot_tasdiqlandi", "profit_distributions", did, entry_id=eid)
            return eid

    def pay_profit(self, *, share_id: int, amount: int, cash_account_id: int, date: str) -> int:
        """Haqiqiy pul to‘lovi faqat qo‘lda qayd etiladi."""
        with self.tx():
            s = self.con.execute("SELECT s.*, d.status ds FROM profit_shares s JOIN profit_distributions d "
                                 "ON d.id=s.distribution_id WHERE s.id=?", (share_id,)).fetchone()
            if not s or s["ds"] != "tasdiqlangan":
                raise MoliyaError("taqsimot_tasdiqlanmagan")
            if amount <= 0 or s["paid"] + amount > s["amount"]:
                raise MoliyaError("tolov_ulushdan_kop")
            p, c = self.partner(s["partner_id"]), self.cash(cash_account_id)
            eid = self._post_entry("foyda_tolovi", date, f"Foyda to‘landi: {p['name']}",
                                   [Line(p["account_id"], debit=amount, partner_id=p["id"]),
                                    Line(c["account_id"], credit=amount, cash_account_id=cash_account_id)],
                                   partner_id=p["id"])
            self.con.execute("UPDATE profit_shares SET paid=paid+? WHERE id=?", (amount, share_id))
            return eid

    # ───────────── davrlar ─────────────
    def close_month(self, month: str):
        with self.tx():
            if self.con.execute("SELECT 1 FROM journal_entries WHERE status='draft' AND substr(entry_date,1,7)=?",
                                (month,)).fetchone():
                raise MoliyaError("oyda_tasdiqlanmagan_yozuvlar_bor")
            self.con.execute("INSERT INTO periods(month,status,closed_by,closed_at) VALUES (?, 'closed', ?, ?) "
                             "ON CONFLICT(month) DO UPDATE SET status='closed', closed_by=excluded.closed_by, "
                             "closed_at=excluded.closed_at", (month, self.actor, _now()))
            self.audit("oy_yopildi", "periods", None, month=month)

    def reopen_month(self, month: str, reason: str):
        if self.role_of(self.actor) != "super":
            raise MoliyaError("faqat_super_admin")
        with self.tx():
            self.con.execute("UPDATE periods SET status='open' WHERE month=?", (month,))
            self.audit("oy_qayta_ochildi", "periods", None, month=month, reason=reason)

    # ───────────── qoldiqlar ─────────────
    def balance(self, account_id: int, as_of: str = None) -> int:
        q = ("SELECT COALESCE(SUM(l.debit-l.credit),0) b FROM journal_lines l JOIN journal_entries e "
             "ON e.id=l.entry_id WHERE e.status='posted' AND l.account_id=?")
        args = [account_id]
        if as_of:
            q += " AND e.entry_date<=?"
            args.append(as_of)
        return self.con.execute(q, args).fetchone()["b"]

    def cash_balance(self, cid: int, as_of: str = None) -> int:
        return self.balance(self.cash_row(cid)["account_id"], as_of)

    def cash_row(self, cid):
        return self.con.execute("SELECT * FROM cash_accounts WHERE id=?", (cid,)).fetchone()

    def partner_balance(self, pid: int) -> int:
        """+ : hamkor biznesdan qarzdor; − : biznes hamkordan qarzdor."""
        return self.balance(self.partner(pid)["account_id"])

    def trial_balance(self) -> tuple[int, int]:
        r = self.con.execute("SELECT COALESCE(SUM(debit),0) d, COALESCE(SUM(credit),0) c FROM journal_lines l "
                             "JOIN journal_entries e ON e.id=l.entry_id WHERE e.status='posted'").fetchone()
        return r["d"], r["c"]

    def cash_summary(self, d0=None, d1=None) -> list[dict]:
        out = []
        for c in self.con.execute("SELECT * FROM cash_accounts ORDER BY id"):
            q = """WITH movement AS (
                   SELECT l.debit,l.credit,COALESCE(original.kind,e.kind) kind FROM journal_lines l
                   JOIN journal_entries e ON e.id=l.entry_id LEFT JOIN journal_entries original ON original.id=e.reverses_id
                   WHERE e.status='posted' AND l.account_id=? AND (? IS NULL OR e.entry_date>=?)
                   AND (? IS NULL OR e.entry_date<=?))
                   SELECT COALESCE(SUM(CASE WHEN kind NOT IN ('otkazma','boshlangich_qoldiq') THEN debit END),0) kirim,
                          COALESCE(SUM(CASE WHEN kind NOT IN ('otkazma','boshlangich_qoldiq') THEN credit END),0) chiqim,
                          COALESCE(SUM(CASE WHEN kind='otkazma' THEN debit-credit END),0) ichki
                   FROM movement"""
            r = self.con.execute(q, (c["account_id"], d0, d0, d1, d1)).fetchone()
            bal = self.balance(c["account_id"], d1)
            opening = c["opening_balance"]
            if d0:
                opening = bal - r["kirim"] + r["chiqim"] - r["ichki"]
            out.append({"id": c["id"], "name": c["name"], "kind": c["kind"], "active": c["active"],
                        "opening": opening, "kirim": r["kirim"], "chiqim": r["chiqim"],
                        "ichki": r["ichki"], "saldo": bal, "bank_balance": c["bank_balance"],
                        "tafovut": (c["bank_balance"] - bal) if c["bank_balance"] is not None else None,
                        "reconciled_at": c["reconciled_at"]})
        return out

    # ───────────── sozlamalar va rollar ─────────────
    def setting(self, key, default=None):
        r = self.con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r["value"] if r else default

    def set_setting(self, key, value):
        self.con.execute("INSERT INTO settings(key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                         (key, value))
        self.audit("sozlama", "settings", None, key=key, value=value)

    def role_of(self, tg_id) -> Optional[str]:
        if tg_id is None:
            return None
        r = self.con.execute("SELECT role FROM fin_roles WHERE tg_id=?", (tg_id,)).fetchone()
        return r["role"] if r else None
