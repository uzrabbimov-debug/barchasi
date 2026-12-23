"""Moliya va buxgalteriya API (/api/moliya/*) va panel sahifasi (/moliya).

Kirish: imzolangan Telegram WebApp initData (X-Telegram-Init-Data sarlavhasi).
Rollar `fin_roles` jadvalida; MOLIYA_SUPER_IDS dagi Telegram ID lar avtomatik super administrator.
"""
from __future__ import annotations

import datetime as dt
import os
import hashlib
import hmac
import json
from pathlib import Path
from urllib.parse import parse_qsl
import sqlite3
from typing import Callable, Optional

from fastapi import APIRouter, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, Response

from bot.moliya import Moliya, MoliyaError, Takror, connect, migrate, tiyin
from bot.moliya import integrations as I
from bot.moliya import reports as R

_CFG = {"db": os.environ.get("MOLIYA_DB", "data/moliya.db"),
        "src": os.environ.get("MOLIYA_SRC_DB", "data/ai_ustoz.db"), "auth": None}
_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

WRITE = {"super", "buxgalter", "admin"}
FULL = {"super", "buxgalter"}
READ_ALL = {"super", "buxgalter", "admin", "koruvchi"}


def configure(db: str, src: Optional[str], auth_override: Optional[Callable] = None):
    _CFG.update(db=db, src=src, auth=auth_override)
    con = connect(db)
    migrate(con)
    Moliya(con).seed_defaults()
    from bot.config import settings
    m = Moliya(con)
    ids = set(settings.admin_ids_list)
    ids.update(int(t) for t in os.environ.get("MOLIYA_SUPER_IDS", "").split(",") if t.strip())
    with m.tx():
        for tg_id in ids:
            if con.execute("INSERT OR IGNORE INTO fin_roles(tg_id,role) VALUES (?, 'super')", (tg_id,)).rowcount:
                m.audit("rol", "fin_roles", tg_id, rol="super")
    con.close()


def _tg_id(request: Request) -> int:
    if _CFG["auth"]:
        return _CFG["auth"](request)
    from bot.config import settings
    try:
        pairs = parse_qsl(request.headers.get("X-Telegram-Init-Data", ""), strict_parsing=True)
        data = dict(pairs)
        if len(pairs) != len(data) or not settings.BOT_TOKEN:
            raise ValueError
        signature = data.pop("hash")
        check = "\n".join(f"{key}={value}" for key, value in sorted(data.items()))
        secret = hmac.digest(b"WebAppData", settings.BOT_TOKEN.encode(), hashlib.sha256)
        expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
        age = dt.datetime.now(dt.timezone.utc).timestamp() - int(data["auth_date"])
        if not hmac.compare_digest(signature, expected) or not -30 <= age <= 86400:
            raise ValueError
        return int(json.loads(data["user"])["id"])
    except (ValueError, KeyError, TypeError):
        raise HTTPException(401, "kirish_tasdiqlanmadi") from None


class Ctx:
    def __init__(self, m: Moliya, tg: int, role: str, partner_id: Optional[int], subjects: Optional[set]):
        self.m, self.tg, self.role, self.partner_id, self.subjects = m, tg, role, partner_id, subjects

    def need(self, roles: set):
        if self.role not in roles:
            raise HTTPException(403, "ruxsat_yoq")


def ctx(request: Request):
    tg = _tg_id(request)
    con = connect(_CFG["db"])
    try:
        r = con.execute("SELECT * FROM fin_roles WHERE tg_id=?", (tg,)).fetchone()
        if not r:
            raise HTTPException(403, "ruxsat_yoq")
        subs = set(int(x) for x in r["subjects"].split(",")) if r["subjects"] else None
        yield Ctx(Moliya(con, actor=tg), tg, r["role"], r["partner_id"], subs)
    finally:
        con.close()


def _err(e: Exception):
    if isinstance(e, Takror):
        raise HTTPException(409, {"xato": "takror", "entry_id": e.entry_id})
    if isinstance(e, (MoliyaError, ValueError, KeyError)):
        raise HTTPException(400, {"xato": str(e)})
    if isinstance(e, sqlite3.IntegrityError):
        raise HTTPException(400, {"xato": str(e)})
    raise e


def _rng(davr: str = "oy", d0: str = None, d1: str = None, ref: str = None):
    try:
        if d0 or d1 or davr == "ixt":
            a, b = dt.date.fromisoformat(d0 or ""), dt.date.fromisoformat(d1 or "")
            if a > b:
                raise ValueError
            return a.isoformat(), b.isoformat()
        return R.period(davr, ref)
    except ValueError:
        raise HTTPException(400, "davr_notogri") from None


def _money(body: dict, key: str, required=True) -> Optional[int]:
    v = body.get(key)
    if v in (None, ""):
        if required:
            raise MoliyaError(f"{key}_kerak")
        return None
    return tiyin(v)


router = APIRouter(prefix="/api/moliya")


@router.get("/me")
def me(c: Ctx = Depends(ctx)):
    return {"tg_id": c.tg, "rol": c.role, "partner_id": c.partner_id,
            "subjects": sorted(c.subjects) if c.subjects else None}


@router.get("/dashboard")
def dashboard(davr: str = "oy", d0: str = None, d1: str = None, ref: str = None, c: Ctx = Depends(ctx)):
    a, b = _rng(davr, d0, d1, ref)
    if c.role in READ_ALL:
        c.m.con.execute("BEGIN")
        return R.dashboard(c.m, a, b)
    # hamkor / ustoz: faqat o‘zi va ruxsat etilgan fanlar
    fan = [f for f in R.by_subject(c.m, a, b) if c.subjects and f["id"] in c.subjects]
    own = [p for p in R.partner_balances(c.m) if p["id"] == c.partner_id]
    return {"davr": [a, b], "fanlar": fan, "hamkorlar": own}


@router.get("/royxat/{nom}")
def royxat(nom: str, davr: str = "oy", d0: str = None, d1: str = None, q: str = "", limit: int = 50,
           guruh: str = None,
           offset: int = 0, sort: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    m = c.m
    like = f"%{q.lower()}%"
    queries = {
        "kirimlar": ("""SELECT r.*, e.status, e.source, e.reversed_by_id, s.name fan, k.name kassa FROM revenue_records r
                        JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN subjects s ON s.id=r.subject_id
                        LEFT JOIN cash_accounts k ON k.id=r.cash_account_id
                        WHERE substr(r.sold_at,1,10) BETWEEN ? AND ? AND lower(COALESCE(r.customer_name,'')||
                        COALESCE(r.product_name,'')||COALESCE(r.phone,'')) LIKE ?""", "r.sold_at DESC"),
        "chiqimlar": ("""SELECT x.*, e.status, e.source, e.reversed_by_id, e.receipt_id, e.bank_txn_id, c.name kategoriya, c.group_code guruh, s.name fan,
                         k.name kassa, p.name tolagan FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
                         LEFT JOIN expense_categories c ON c.id=x.category_id LEFT JOIN subjects s ON s.id=x.subject_id
                         LEFT JOIN cash_accounts k ON k.id=x.cash_account_id LEFT JOIN partners p ON p.id=x.paid_by_partner_id
                         WHERE substr(x.spent_at,1,10) BETWEEN ? AND ? AND lower(x.title||COALESCE(x.note,'')) LIKE ?""",
                      "x.spent_at DESC"),
        "jurnal": ("""SELECT e.*, (SELECT SUM(debit) FROM journal_lines WHERE entry_id=e.id) summa FROM journal_entries e
                      WHERE e.entry_date BETWEEN ? AND ? AND lower(COALESCE(e.memo,'')||e.kind) LIKE ?""",
                   "e.entry_date DESC, e.id DESC"),
        "bank": ("""SELECT t.*, c.name taklif_kategoriya FROM bank_transactions t
                    LEFT JOIN expense_categories c ON c.id=t.suggested_category_id
                    WHERE t.txn_date BETWEEN ? AND ? AND lower(COALESCE(t.description,'')||COALESCE(t.counterparty,''))
                    LIKE ?""", "t.txn_date DESC"),
        "cheklar": ("""SELECT r.* FROM receipts r WHERE COALESCE(r.paid_at, substr(r.created_at,1,10)) BETWEEN ? AND ?
                       AND lower(COALESCE(r.caption,'')||COALESCE(r.purpose,'')) LIKE ?""", "r.created_at DESC"),
        "audit": ("""SELECT * FROM audit_log WHERE substr(at,1,10) BETWEEN ? AND ? AND lower(action||COALESCE(details,''))
                     LIKE ?""", "id DESC"),
        "investitsiyalar": ("""SELECT i.*, p.name investor, k.name kassa, i.amount-i.returned qoldiq FROM investments i
                               JOIN partners p ON p.id=i.partner_id JOIN cash_accounts k ON k.id=i.cash_account_id
                               JOIN journal_entries e ON e.id=i.entry_id WHERE e.reversed_by_id IS NULL AND i.invested_at BETWEEN ? AND ? AND lower(p.name||COALESCE(i.purpose,'')) LIKE ?""",
                            "i.invested_at DESC"),
    }
    if nom not in queries:
        raise HTTPException(404)
    sql, order = queries[nom]
    allowed = {"sana": order}
    args = [a, b, like]
    if nom == "chiqimlar" and guruh:
        sql += " AND c.group_code=?"
        args.append(guruh)
    total = m.con.execute(f"SELECT COUNT(*) FROM ({sql})", args).fetchone()[0]
    rows = m.con.execute(f"{sql} ORDER BY {allowed.get(sort, order)} LIMIT ? OFFSET ?",
                         (*args, max(1, min(limit, 500)), max(0, offset))).fetchall()
    return {"jami": total, "qatorlar": [dict(r) for r in rows]}


@router.get("/malumotnoma")
def malumotnoma(c: Ctx = Depends(ctx)):
    con = c.m.con
    if c.role not in READ_ALL:
        return {"hamkorlar": [dict(r) for r in con.execute("SELECT id,name FROM partners WHERE id=?", (c.partner_id,))]}
    return {"kassalar": [dict(r) for r in con.execute("SELECT id,name,kind,active FROM cash_accounts")],
            "hamkorlar": [dict(r) for r in con.execute("SELECT id,name,role,active FROM partners")],
            "kategoriyalar": [dict(r) for r in con.execute("SELECT id,name,group_code,active FROM expense_categories")],
            "fanlar": [dict(r) for r in con.execute("SELECT id,name FROM subjects")],
            "ulushlar": [dict(r) for r in con.execute(
                "SELECT r.*, p.name hamkor FROM profit_rules r JOIN partners p ON p.id=r.partner_id WHERE valid_to IS NULL")],
            "sozlamalar": {r["key"]: r["value"] for r in con.execute("SELECT * FROM settings")}}


@router.get("/kassalar")
def kassalar(davr: str = None, d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return c.m.cash_summary(*_rng(davr or "oy", d0, d1)) if davr or d0 or d1 else c.m.cash_summary()


@router.get("/hamkorlar")
def hamkorlar(c: Ctx = Depends(ctx)):
    rows = R.partner_balances(c.m)
    return rows if c.role in READ_ALL else [r for r in rows if r["id"] == c.partner_id]


@router.get("/hamkor/{pid}")
def hamkor(pid: int, c: Ctx = Depends(ctx)):
    if c.role not in READ_ALL and pid != c.partner_id:
        raise HTTPException(403, "ruxsat_yoq")
    return {"hamkor": dict(c.m.partner(pid)), "harakatlar": R.partner_statement(c.m, pid),
            "profil": next(r for r in R.partner_balances(c.m) if r["id"] == pid)}


@router.get("/qarzlar")
def qarzlar(davr: str = None, d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    rows = R.loans_report(c.m)
    if davr or d0 or d1:
        a, b = _rng(davr or "oy", d0, d1)
        return [r for r in rows if a <= r["issued_at"] <= b]
    return rows


@router.get("/oldi-berdi")
def oldi_berdi_royxat(davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    return [dict(r) for r in c.m.con.execute("""SELECT e.id,e.kind,e.entry_date,e.memo,e.status,
         e.payment_type,e.reversed_by_id, SUM(l.debit) amount,
         group_concat(DISTINCT CASE WHEN l.credit>0 AND k.name IS NOT NULL THEN k.name END) from_cash,
         group_concat(DISTINCT CASE WHEN l.debit>0 AND k.name IS NOT NULL THEN k.name END) to_cash,
         p.name partner FROM journal_entries e JOIN journal_lines l ON l.entry_id=e.id
         LEFT JOIN cash_accounts k ON k.id=l.cash_account_id LEFT JOIN partners p ON p.id=e.partner_id
         WHERE e.kind IN ('otkazma','avans','qarz_berilgan','qarz_olingan','qarz_qaytarish','hamkor_qoplash',
                          'investitsiya','investitsiya_qaytarish') AND e.entry_date BETWEEN ? AND ?
         GROUP BY e.id ORDER BY e.entry_date DESC,e.id DESC""", (a, b))]


@router.get("/fanlar")
def fanlar(davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    a, b = _rng(davr, d0, d1)
    rows = R.by_subject(c.m, a, b)
    return [r for r in rows if c.role in READ_ALL or (c.subjects and r["id"] in c.subjects)]


@router.get("/hisobot/{nom}")
def hisobot(nom: str, davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    try:
        h, rows = R.report_rows(c.m, nom, a, b)
    except ValueError as e:
        _err(e)
    return {"sarlavha": h, "qatorlar": rows, "davr": [a, b]}


@router.get("/taqsimotlar")
def taqsimotlar(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    con = c.m.con
    out = []
    for d in con.execute("SELECT d.*, s.name fan FROM profit_distributions d LEFT JOIN subjects s ON s.id=d.subject_id "
                         "ORDER BY month DESC"):
        sh = [dict(x) for x in con.execute("SELECT s.*, p.name hamkor FROM profit_shares s JOIN partners p "
                                           "ON p.id=s.partner_id WHERE distribution_id=?", (d["id"],))]
        out.append({**dict(d), "ulushlar": sh})
    return out


@router.get("/tasdiqlanmagan")
def tasdiqlanmagan(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    con = c.m.con
    return {"yozuvlar": [dict(r) for r in con.execute(
                "SELECT e.*, (SELECT SUM(debit) FROM journal_lines WHERE entry_id=e.id) summa FROM journal_entries e "
                "WHERE status='draft' ORDER BY entry_date DESC")],
            "bank": [dict(r) for r in con.execute(
                "SELECT t.*, c.name taklif_kategoriya FROM bank_transactions t LEFT JOIN expense_categories c "
                "ON c.id=t.suggested_category_id WHERE status IN ('kutilmoqda','moslandi') ORDER BY txn_date DESC LIMIT 300")],
            "cheklar": [dict(r) for r in con.execute(
                "SELECT * FROM receipts WHERE status IN ('loyiha','moslandi') ORDER BY created_at DESC")]}


# ───────────────────────── yozish ─────────────────────────
def _write(c: Ctx, fn):
    c.need(WRITE)
    try:
        with c.m.tx():
            return fn()
    except Exception as e:  # noqa: BLE001
        _err(e)


def _replace(c, body, kind, post):
    if body.get("tahrir_id"):
        c.need(FULL)
        eid = int(body["tahrir_id"])
        old = c.m.con.execute("SELECT * FROM journal_entries WHERE id=? AND kind=?", (eid, kind)).fetchone()
        if not old:
            raise MoliyaError("yozuv_topilmadi")
        c.m.reverse(eid, date=c.m._open_date(old["entry_date"]), reason="Tahrir")
        def repost(**data):
            if kind == "chiqim":
                data.update(bank_txn_id=old["bank_txn_id"], receipt_id=old["receipt_id"])
            replacement = post(**data)
            c.m.con.execute("UPDATE bank_transactions SET entry_id=? WHERE entry_id=?", (replacement, eid))
            c.m.con.execute("UPDATE receipts SET entry_id=? WHERE entry_id=?", (replacement, eid))
            c.m.audit("yozuv_tahrirlandi", "journal_entries", eid, replacement=replacement)
            return replacement
        return repost
    return post


@router.post("/kirim")
async def kirim(request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()
    return _write(c, lambda: {"entry_id": _replace(c, b, "kirim", c.m.record_sale)(
        sold_at=b["sana"], cash_account_id=int(b["kassa_id"]), unit_price=_money(b, "narx"), qty=int(b.get("miqdor", 1)),
        discount=_money(b, "chegirma", False) or 0, subject_id=b.get("fan_id"), product_type=b.get("mahsulot_turi"),
        product_name=b.get("mahsulot"), customer_name=b.get("mijoz"), phone=b.get("telefon"), tg_id=b.get("tg_id"),
        payment_type=b.get("tolov_turi"), received_by=b.get("qabul_qilgan"), course_start=b.get("kurs_boshi"),
        course_end=b.get("kurs_oxiri"), note=b.get("izoh"), source_key=b.get("kalit"), receipt_file=b.get("chek"),
        customer_id=b.get("mijoz_id"), subscription_id=b.get("obuna_id"),
        auto_post=c.role in FULL)})


@router.post("/chiqim")
async def chiqim(request: Request, c: Ctx = Depends(ctx)):
    c.need(WRITE)
    b = await request.json()
    return _write(c, lambda: {"entry_id": _replace(c, b, "chiqim", c.m.record_expense)(
        spent_at=b["sana"], amount=_money(b, "summa"), title=b["nomi"], category=int(b["kategoriya_id"]),
        cash_account_id=b.get("kassa_id"), paid_by_partner_id=b.get("tolagan_hamkor_id"), subject_id=b.get("fan_id"),
        purpose=b.get("maqsad"), product=b.get("mahsulot"), from_whom=b.get("kimdan"), to_whom=b.get("kimga"),
        for_whom=b.get("kim_uchun"), payment_type=b.get("tolov_turi"), orig_currency=b.get("valyuta"),
        orig_amount=_money(b, "asl_summa", False), bank_fee=_money(b, "komissiya", False) or 0,
        note=b.get("izoh"), receipt_file=b.get("chek"), tg_link=b.get("telegram"),
        bank_txn_ref=b.get("bank_ref"), auto_post=c.role in FULL)})


@router.post("/otkazma")
async def otkazma(request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()
    return _write(c, lambda: {"entry_id": c.m.transfer(
        from_cash=int(b["kimdan"]), to_cash=int(b["kimga"]), amount=_money(b, "summa"), date=b["sana"],
        fee=_money(b, "komissiya", False) or 0, memo=b.get("izoh"), auto_post=c.role in FULL)})


@router.post("/oldi_berdi")
async def oldi_berdi(request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    tur = b.get("tur")

    def go():
        if b.get("tahrir_id"):
            original = c.m.con.execute("SELECT id,kind,entry_date FROM journal_entries WHERE id=?",
                                       (int(b["tahrir_id"]),)).fetchone()
            expected = {"qarz_berish":"qarz_berilgan", "qarz_olish":"qarz_olingan"}
            if not original or original["kind"] != expected.get(tur, tur):
                raise MoliyaError("yozuv_topilmadi")
            c.m.reverse(original["id"], date=c.m._open_date(original["entry_date"]), reason="Tahrir")
        if tur in ("qarz_berish", "qarz_olish", "avans"):
            return {"loan_id": c.m.loan(direction="olingan" if tur == "qarz_olish" else "berilgan",
                                        partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"),
                                        cash_account_id=int(b["kassa_id"]), date=b["sana"], purpose=b.get("maqsad"),
                                        due_at=b.get("muddat"), kind="avans" if tur == "avans" else "qarz",
                                        note=b.get("izoh"), receipt_file=b.get("chek"))}
        if tur == "qarz_qaytarish":
            return {"entry_id": c.m.repay_loan(loan_id=int(b["qarz_id"]), amount=_money(b, "summa"),
                                               cash_account_id=int(b["kassa_id"]), date=b["sana"])}
        if tur == "hamkor_qoplash":
            return {"entry_id": c.m.reimburse_partner(partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"),
                                                      cash_account_id=int(b["kassa_id"]), date=b["sana"],
                                                      memo=b.get("maqsad"))}
        if tur == "investitsiya":
            return {"investment_id": c.m.invest(partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"),
                                                cash_account_id=int(b["kassa_id"]), date=b["sana"],
                                                kind=b.get("investitsiya_turi", "kapital"), purpose=b.get("maqsad"),
                                                subject_id=b.get("fan_id"), currency=b.get("valyuta", "UZS"),
                                                note=b.get("izoh"), project=b.get("loyiha"),
                                                receipt_file=b.get("chek"), agreement_file=b.get("shartnoma"))}
        if tur == "otkazma":
            return {"entry_id": c.m.transfer(from_cash=int(b["kassa_id"]), to_cash=int(b["kimga_kassa_id"]),
                                             amount=_money(b, "summa"), date=b["sana"])}
        raise MoliyaError("tur_notogri")
    return _write(c, go)


@router.post("/yozuv/{eid}/{amal}")
async def yozuv_amal(eid: int, amal: str, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json() if (await request.body()) else {}

    def go():
        if amal == "tasdiqla":
            c.m.approve(eid, b.get("versiya"))
        elif amal == "rad":
            c.m.reject(eid, b.get("sabab"))
        elif amal == "bekor":
            return {"reversal_id": c.m.reverse(eid, reason=b.get("sabab", ""))}
        else:
            raise MoliyaError("amal_notogri")
        return {"ok": True}
    return _write(c, go)


@router.post("/bank/import")
async def bank_import(fayl: UploadFile = File(...), kassa_id: Optional[int] = Form(None), c: Ctx = Depends(ctx)):
    c.need(WRITE)
    data = await fayl.read()
    if len(data) > 20 * 1024 * 1024:
        raise HTTPException(413, "fayl_juda_katta")
    return _write(c, lambda: I.import_bank_file(c.m, fayl.filename or "fayl", data, kassa_id))


@router.post("/bank/{tid}")
async def bank_tasdiq(tid: int, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    cat = c.m.con.execute("SELECT name FROM expense_categories WHERE id=?", (b.get("kategoriya_id"),)).fetchone()
    return _write(c, lambda: {"entry_id": I.approve_bank_txn(
        c.m, tid, b["tur"], category=cat["name"] if cat else None, subject_id=b.get("fan_id"),
        partner_id=b.get("hamkor_id"), to_cash=b.get("kimga_kassa_id"), title=b.get("nomi"),
        remember=str(b.get("eslab_qol", "0")) == "1")})


@router.post("/cheklar")
async def chek_qosh(request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()
    def go():
        if b.get("sana"):
            dt.date.fromisoformat(b["sana"])
        amount = _money(b, "summa", False)
        if amount is not None and amount <= 0:
            raise MoliyaError("summa_musbat_bolishi_kerak")
        chat_id = int(b["chat_id"])
        if chat_id in (-1, -2):
            raise MoliyaError("arxiv_chat_id")
        return {"id": I.add_receipt(c.m, chat_id=chat_id, message_id=int(b["message_id"]),
                                   sender_name=b.get("yuborgan"), file_id=b.get("chek"), caption=b.get("izoh"),
                                   paid_at=b.get("sana"), amount=amount, payer_partner_id=b.get("hamkor_id"),
                                   for_whom=b.get("kim_uchun"), purpose=b.get("maqsad"))}
    return _write(c, go)


@router.post("/cheklar/moslash")
def cheklar_moslash(c: Ctx = Depends(ctx)):
    c.need(FULL)
    return _write(c, lambda: I.match_receipts(c.m))


@router.post("/chek/{rid}")
async def chek_tasdiq(rid: int, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    cat = c.m.con.execute("SELECT name FROM expense_categories WHERE id=?", (b["kategoriya_id"],)).fetchone()
    return _write(c, lambda: {"entry_id": I.confirm_receipt(
        c.m, rid, category=cat["name"], cash_account_id=b.get("kassa_id"), subject_id=b.get("fan_id"),
        title=b.get("nomi"))})


@router.post("/ulush")
async def ulush(request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    if b.get("id"):
        return _write(c, lambda: {"id": c.m.edit_profit_rule(
            int(b["id"]), tiyin(b["foiz"]), b.get("boshlanish", dt.date.today().isoformat()))})
    return _write(c, lambda: {"id": c.m.set_profit_rule(
        partner_id=int(b["hamkor_id"]), percent_bp=tiyin(b["foiz"]), subject_id=b.get("fan_id"),
        valid_from=b.get("boshlanish", "2026-01-01"), source=b.get("manba"))})


@router.post("/ulush/tasdiqla")
async def ulush_tasdiq(request: Request, c: Ctx = Depends(ctx)):
    c.need({"super"})
    b = await request.json()
    return _write(c, lambda: c.m.approve_profit_rules(b.get("fan_id")) or {"ok": True})


@router.post("/taqsimot")
async def taqsimot(request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()

    def go():
        if b.get("amal") == "tasdiqla":
            c.need({"super"})
            return {"entry_id": c.m.approve_distribution(int(b["id"]), b.get("sana") or dt.date.today().isoformat())}
        if b.get("amal") == "tolov":
            return {"entry_id": c.m.pay_profit(share_id=int(b["ulush_id"]), amount=_money(b, "summa"),
                                               cash_account_id=int(b["kassa_id"]), date=b["sana"])}
        return {"id": c.m.compute_distribution(b["oy"], b.get("fan_id"))}
    return _write(c, go)


@router.post("/oy/{oy}/{amal}")
async def oy(oy: str, amal: str, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json() if (await request.body()) else {}
    return _write(c, lambda: (c.m.close_month(oy) if amal == "yop" else c.m.reopen_month(oy, b.get("sabab", "")))
                  or {"ok": True})


@router.post("/malumotnoma/{tur}")
async def malumotnoma_yoz(tur: str, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    m = c.m

    def go():
        if tur == "kassa":
            if b.get("id"):
                m.con.execute("UPDATE cash_accounts SET name=COALESCE(?,name), purpose=COALESCE(?,purpose), "
                              "active=COALESCE(?,active), bank_balance=COALESCE(?,bank_balance), "
                              "reconciled_at=CASE WHEN ? IS NOT NULL THEN datetime('now') ELSE reconciled_at END "
                              "WHERE id=?", (b.get("nomi"), b.get("maqsad"), b.get("faol"),
                                             _money(b, "bank_qoldiq", False), b.get("bank_qoldiq"), b["id"]))
                m.audit("kassa_tahrir", "cash_accounts", b["id"], **b)
                return {"id": b["id"]}
            return {"id": m.add_cash_account(b["nomi"], b.get("tur", "bank"), b.get("maqsad"),
                                             _money(b, "boshlangich", False) or 0)}
        if tur == "hamkor":
            return {"id": m.add_partner(b["nomi"], b.get("rol", "hamkor"), b.get("tg_id"))}
        if tur == "kategoriya":
            if b.get("id"):
                m.audit("kategoriya_tahrirlandi", "expense_categories", b["id"], **b)
                m.con.execute("UPDATE expense_categories SET name=COALESCE(?,name), group_code=COALESCE(?,group_code), "
                              "active=COALESCE(?,active) WHERE id=?", (b.get("nomi"), b.get("guruh"), b.get("faol"), b["id"]))
                return {"id": b["id"]}
            cid = m.con.execute("INSERT INTO expense_categories(name,group_code) VALUES (?,?)",
                                (b["nomi"], b.get("guruh", "boshqa"))).lastrowid
            m.audit("kategoriya_qoshildi", "expense_categories", cid, name=b["nomi"])
            return {"id": cid}
        if tur == "sozlama":
            if b["kalit"] not in ("kurs_siyosati", "umumiy_taqsimot"):
                raise MoliyaError("sozlama_nomalum")
            m.set_setting(b["kalit"], b["qiymat"])
            return {"ok": True}
        if tur == "rol":
            c.need({"super"})
            m.con.execute("INSERT INTO fin_roles(tg_id,role,partner_id,subjects) VALUES (?,?,?,?) ON CONFLICT(tg_id) "
                          "DO UPDATE SET role=excluded.role, partner_id=excluded.partner_id, subjects=excluded.subjects",
                          (int(b["tg_id"]), b["rol"], b.get("hamkor_id"), b.get("fanlar")))
            m.audit("rol", "fin_roles", int(b["tg_id"]), rol=b["rol"])
            return {"ok": True}
        raise MoliyaError("tur_notogri")
    return _write(c, go)


@router.post("/sinxron")
def sinxron(c: Ctx = Depends(ctx)):
    c.need(FULL)
    try:
        return I.run_sync(c.m, _CFG["src"])
    except (sqlite3.Error, OSError):
        raise HTTPException(503, "sinxron_xatosi") from None


@router.get("/eksport")
def eksport(fmt: str = "xlsx", hisobot: str = "pnl,pul_oqimi,fanlar,hamkorlar,kassalar,qarzlar",
            davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    names = [n for n in hisobot.split(",") if n in R.REPORTS]
    if not names or fmt not in ("pdf", "xlsx"):
        raise HTTPException(400, "eksport_notogri")
    c.m.audit("eksport", None, None, fmt=fmt, hisobot=names)
    if fmt == "pdf":
        return Response(R.to_pdf(c.m, names, a, b), media_type="application/pdf",
                        headers={"Content-Disposition": f'attachment; filename="uzzehn_moliya_{a}_{b}.pdf"'})
    return Response(R.to_xlsx(c.m, names, a, b),
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="uzzehn_moliya_{a}_{b}.xlsx"'})



def _botdan_yubor(tg: int, nom: str, fayl: bytes, izoh: str):
    """Faylni foydalanuvchining bot bilan chatiga yuboradi (Telegram ichida brauzer yuklashi ishlamaydi)."""
    import httpx
    from bot.config import settings
    try:
        r = httpx.post(f"https://api.telegram.org/bot{settings.BOT_TOKEN}/sendDocument", timeout=60,
                       data={"chat_id": tg, "caption": izoh}, files={"document": (nom, fayl)})
        ok = r.status_code == 200 and r.json().get("ok")
    except Exception:
        ok = False
    if not ok:
        raise HTTPException(502, "Fayl yuborilmadi. Botga /start bosib, qayta urinib ko‘ring.") from None


@router.post("/excel-yubor")
def excel_yubor(davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    fayl = R.toliq_xlsx(c.m, a, b)
    _botdan_yubor(c.tg, f"UZZEHN_moliya_{a}_{b}.xlsx", fayl, f"📊 Moliya hisoboti: {a} — {b}")
    c.m.audit("eksport", None, None, fmt="xlsx", hisobot="toliq", davr=[a, b])
    return {"ok": True}


SECTION_EXPORTS = {
    "kirimlar": ("Kirimlar", {"id":"ID", "sold_at":"Sana", "fan":"Fan", "product_name":"Mahsulot",
                              "unit_price":"Narx", "qty":"Miqdor", "total":"Jami", "customer_name":"Mijoz",
                              "phone":"Telefon", "tg_id":"Telegram ID", "payment_type":"To‘lov", "kassa":"Kassa",
                              "receipt_file":"Chek", "note":"Izoh", "course_start":"Boshlanish", "course_end":"Tugash"}),
    "chiqimlar": ("Chiqimlar", {"id":"ID", "spent_at":"Sana", "title":"Maqsad", "amount":"Miqdor",
                                "to_whom":"Kimga", "from_whom":"Kimdan", "for_whom":"Kim uchun",
                                "tolagan":"To‘lagan", "fan":"Fan", "product":"Mahsulot", "kategoriya":"Kategoriya",
                                "payment_type":"To‘lov", "kassa":"Kassa", "receipt_file":"Chek", "tg_link":"Telegram",
                                "bank_txn_ref":"Bank raqami", "note":"Izoh", "status":"Holat"}),
    "investitsiyalar": ("Investitsiyalar", {"invested_at":"Sana", "investor":"Investor", "amount":"Summa",
                                            "returned":"Qaytarilgan", "qoldiq":"Qoldiq", "project":"Loyiha",
                                            "kassa":"Kassa", "purpose":"Maqsad", "agreement_file":"Kelishuv"}),
    "bank": ("Bank", {"txn_date":"Sana", "bank":"Bank", "amount":"Summa", "description":"Izoh",
                      "counterparty":"Kontragent", "status":"Holat"}),
    "cheklar": ("Telegram cheklari", {"paid_at":"Sana", "sender_name":"Yuborgan", "amount":"Summa",
                                      "caption":"Izoh", "purpose":"Maqsad", "file_id":"Fayl", "status":"Holat"}),
}


@router.get("/bolim-eksport/{section}")
def bolim_eksport(section: str, fmt: str = "xlsx", davr: str = "oy", d0: str = None, d1: str = None,
                 q: str = "", guruh: str = None, first: int = None, second: int = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    if fmt not in ("xlsx", "pdf"):
        raise HTTPException(400, "eksport_notogri")
    if section == "oldi":
        title, cols = "Oldi-berdi", {"entry_date":"Sana", "kind":"Tur", "from_cash":"Qaysi kassadan",
                                     "to_cash":"Qaysi kassaga", "partner":"Hamkor", "amount":"Summa", "memo":"Maqsad"}
        records = oldi_berdi_royxat(d0=a, d1=b, c=c)
    elif section in SECTION_EXPORTS:
        title, cols = SECTION_EXPORTS[section]
        records, offset = [], 0
        while True:
            result = royxat(section, d0=a, d1=b, q=q, guruh=guruh, limit=500, offset=offset, c=c)
            records.extend(result["qatorlar"])
            offset += len(result["qatorlar"])
            if not result["qatorlar"] or offset >= result["jami"]:
                break
    elif section in ("taqsimot", "juftlik", "avtomatika", "qamrov", "tasdiqlash", "sozlamalar"):
        if section == "taqsimot":
            records = [r for r in taqsimotlar(c) if a[:7] <= r["month"] <= b[:7]]
            title, cols = "Foyda taqsimoti", {"month":"Oy", "fan":"Fan", "net_profit":"Sof foyda",
                                              "retained":"Qolgan", "status":"Holat"}
        elif section == "juftlik":
            if not first or not second or first == second:
                raise HTTPException(400, "juftlik_notogri")
            records = R.pair_statement(c.m, first, second, a, b)["qatorlar"]
            title, cols = "Juftlik", {"entry_date":"Sana", "kirim":"Kirim", "chiqim":"Chiqim", "saldo":"Saldo",
                                      "saldo_izoh":"Kim qarzdor", "purpose":"Maqsad", "receipt_file":"Chek", "note":"Izoh"}
        elif section == "avtomatika":
            records = avtomatika(c)
            title, cols = "Avtomatika", {"name":"Jarayon", "last_run":"Oxirgi ishga tushish", "ok":"Holat",
                                          "result":"Natija", "error":"Xato"}
        elif section == "qamrov":
            records = qamrov(c)
            title, cols = "Ma’lumot qamrovi", {"source":"Manba", "first_date":"Birinchi sana", "last_date":"Oxirgi sana",
                                               "rows":"Qatorlar", "months":"Oylar", "missing_months":"Ma’lumot yo‘q"}
        elif section == "tasdiqlash":
            records = tasdiqlash(c)
            title, cols = "Tasdiqlash", {"source_key":"Manba", "kind":"Tur", "details":"Tafsilot"}
        else:
            c.need(FULL)
            records = [dict(r) for r in c.m.con.execute("SELECT * FROM settings WHERE key NOT LIKE 'bank_rule:%'")]
            title, cols = "Sozlamalar", {"key":"Sozlama", "value":"Qiymat"}
    else:
        raise HTTPException(404)
    money = {"amount", "unit_price", "total", "returned", "qoldiq", "net_profit", "retained", "kirim", "chiqim", "saldo"}
    def value(record, key):
        data = record.get(key)
        if isinstance(data, (dict, list)):
            return json.dumps(data, ensure_ascii=False)
        return data / 100 if data is not None and key in money else data
    tables = [(title, list(cols.values()), [[value(r, k) for k in cols] for r in records])]
    c.m.audit("eksport", hisobot=section, fmt=fmt)
    engine = R.tables_pdf if fmt == "pdf" else R.tables_xlsx
    mime = ("application/pdf" if fmt == "pdf" else
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    return Response(engine(tables, a, b), media_type=mime,
                    headers={"Content-Disposition": f'attachment; filename="moliya-{section}.{fmt}"'})


@router.get("/avtomatika")
def avtomatika(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return [dict(r) for r in c.m.con.execute("SELECT * FROM fin_jobs ORDER BY name")]


@router.get("/qamrov")
def qamrov(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    out = []
    for r in c.m.con.execute("SELECT * FROM fin_coverage ORDER BY source"):
        months = json.loads(r["months"])
        years = {m[:4] for m in months}
        missing = [f"{year}-{month:02}" for year in sorted(years) for month in range(1, 13)
                   if f"{year}-{month:02}" not in months]
        out.append({**dict(r), "months": months, "missing_months": missing})
    return out


@router.get("/tasdiqlash-guruhlar")
def confirmation_groups(c: Ctx = Depends(ctx)):
    from bot.moliya.confirmations import pending
    c.need(READ_ALL)
    return pending(c.m)


@router.post("/tasdiqlash-guruhlar/{gid}")
async def confirmation_group_action(gid: str, request: Request, c: Ctx = Depends(ctx)):
    from bot.moliya.confirmations import finish_group
    c.need(FULL)
    body = await request.json()
    def go():
        if body.get("amal") not in ("tasdiqla", "rad"):
            raise MoliyaError("amal_notogri")
        return {"soni": finish_group(c.m, gid, body.get("version"), body["amal"] == "tasdiqla",
                                     body.get("index"), body.get("hamkor_id"),
                                     body.get("sotuv_tasdiqlangan") is True)}
    return _write(c, go)


@router.get("/avto-qoidalar")
def auto_rules(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return [dict(row) for row in c.m.con.execute("""SELECT r.*, j.entry_date AS sana, j.memo
        FROM fin_rule_runs r LEFT JOIN journal_entries j ON j.id=json_extract(r.entry_ids,'$[0]')
        ORDER BY r.id DESC""")]


@router.post("/avto-qoidalar/{run}/bekor")
def undo_auto_rule(run: int, c: Ctx = Depends(ctx)):
    from bot.moliya.rules import reverse_rule
    c.need(FULL)
    return _write(c, lambda: {"reversals": reverse_rule(c.m, run)})


@router.get("/tasdiqlash")
def tasdiqlash(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return [{**dict(r), "details": json.loads(r["details"])} for r in c.m.con.execute(
        "SELECT * FROM fin_confirmations WHERE resolved_at IS NULL ORDER BY id")]


@router.post("/tasdiqlash/{cid}")
async def tasdiqlash_amal(cid: int, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    m = c.m
    def go():
        r = m.con.execute("SELECT * FROM fin_confirmations WHERE id=? AND resolved_at IS NULL", (cid,)).fetchone()
        if not r:
            raise MoliyaError("tasdiqlash_topilmadi")
        details = json.loads(r["details"])
        accepted = b.get("amal") == "tasdiqla"
        if accepted:
            if r["kind"] == "partner":
                m.con.execute("UPDATE partners SET name=?, needs_confirmation=0 WHERE id=?",
                              (b["nomi"].strip(), details["partner_id"]))
            elif r["kind"] == "opening":
                m.set_opening(details["cash_id"], _money(b, "summa"), b["sana"])
            elif r["kind"] == "pair":
                pair = [m.con.execute("SELECT id FROM partners WHERE name=?", (name,)).fetchone()[0]
                        for name in details["names"]]
                if int(b["kimdan_id"]) not in pair:
                    raise MoliyaError("juftlik_notogri")
                sender = int(b["kimdan_id"])
                m.add_pair_movement(sender, next(p for p in pair if p != sender),
                                    _money(b, "summa"), b["sana"], "opening", note=b.get("izoh"))
            elif r["kind"] == "rules":
                c.need({"super"})
                m.approve_profit_rules(details["subject_id"])
            elif details.get("entry_id") and r["kind"] == "history":
                m.approve(details["entry_id"])
            elif details.get("receipt_id") and not details.get("bank_txn_id") and r["kind"] == "history":
                receipt_id = details["receipt_id"]
                if b.get("hamkor_id"):
                    m.con.execute("UPDATE receipts SET payer_partner_id=? WHERE id=?", (b["hamkor_id"], receipt_id))
                I.confirm_receipt(m, receipt_id, category=b["kategoriya"], cash_account_id=b.get("kassa_id"))
            elif details.get("bank_txn_id") and r["kind"] == "history":
                I.approve_bank_txn(m, details["bank_txn_id"], b["tur"], category=b.get("kategoriya"),
                                   to_cash=b.get("kassa_id"), partner_id=b.get("hamkor_id"))
            else:
                raise MoliyaError("avval_dalilni_tekshiring")
        elif b.get("amal") == "rad":
            if not b.get("izoh", "").strip():
                raise MoliyaError("sabab_kerak")
            if details.get("entry_id") and r["kind"] == "history":
                m.reject(details["entry_id"], b["izoh"])
        else:
            raise MoliyaError("amal_notogri")
        m.con.execute("UPDATE fin_confirmations SET resolution=?,resolved_by=?,resolved_at=datetime('now') WHERE id=?",
                      (json.dumps(b, ensure_ascii=False), c.tg, cid))
        m.audit("tekshirish_yakunlandi", "fin_confirmations", cid, **b)
        return {"ok": True}
    return _write(c, go)


@router.get("/juftlik/{first}/{second}")
def juftlik(first: int, second: int, davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    try:
        return R.pair_statement(c.m, first, second, *_rng(davr, d0, d1))
    except (ValueError, MoliyaError) as e:
        _err(e)


@router.post("/juftlik/{first}/{second}")
async def juftlik_qosh(first: int, second: int, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    return _write(c, lambda: {"id": c.m.add_pair_movement(
        first, second, _money(b, "summa"), b["sana"], b["tur"], b.get("maqsad"), b.get("chek"), b.get("izoh"))})


@router.post("/investitsiya/{iid}/qaytar")
async def investitsiya_qaytar(iid: int, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    return _write(c, lambda: {"entry_id": c.m.return_investment(iid, _money(b, "summa"), b["sana"])})


@router.get("/bank-qator/{tid}")
def bank_qator(tid: int, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    r = c.m.con.execute("SELECT * FROM bank_transactions WHERE id=?", (tid,)).fetchone()
    if not r:
        raise HTTPException(404)
    return dict(r)


@router.get("/chek/{rid}/fayl")
def chek_fayl(rid: int, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    r = c.m.con.execute("SELECT chat_id,message_id,file_id FROM receipts WHERE id=?", (rid,)).fetchone()
    if not r or not r["file_id"]:
        raise HTTPException(404)
    root = Path(os.environ.get("MOLIYA_AUDIT_DIR", Path(__file__).resolve().parents[1] / "audit")).resolve()
    if r["file_id"].startswith("tgchek:"):          # akkaunt orqali yig‘ilgan guruh cheklari
        name = r["file_id"].split(":", 1)[1]
        path = (root / "tgchek" / name).resolve()
        if path.parent != root / "tgchek" or not path.is_file() or not name.endswith("_%d.jpg" % r["message_id"]):
            raise HTTPException(404)
        return FileResponse(path, filename=path.name)
    if r["chat_id"] not in (-1, -2):
        raise HTTPException(404)
    path = (root / r["file_id"]).resolve()
    group = "harajatlar" if r["chat_id"] == -1 else "akamga_berilgan"
    if path.parent != root / "01_RAW_DATA" / group / "media" or path.stem != str(r["message_id"]) or not path.is_file():
        raise HTTPException(404)
    return FileResponse(path, filename=path.name)


@router.get("/ulush-tarixi")
def ulush_tarixi(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return [dict(r) for r in c.m.con.execute("SELECT * FROM profit_rule_history ORDER BY id DESC")]

page_router = APIRouter()


@page_router.get("/moliya")
def moliya_page():
    return FileResponse(os.path.join(_STATIC, "moliya.html"), headers={"Cache-Control": "no-store"})


def mount(app: FastAPI, db: str = None, src: str = None):
    configure(db or _CFG["db"], src or _CFG["src"])
    app.include_router(router)
    app.include_router(page_router)


def standalone_app() -> FastAPI:
    app = FastAPI(title="UZZEHN Finance 2.0", docs_url=None, redoc_url=None, openapi_url=None)
    app.include_router(router)
    app.include_router(page_router)
    return app
