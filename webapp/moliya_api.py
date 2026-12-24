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
import logging
from pathlib import Path
from urllib.parse import parse_qsl
import re
import sqlite3
from typing import Callable, Optional

from fastapi import APIRouter, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.routing import APIRoute
from starlette.concurrency import run_in_threadpool

from bot.moliya import Moliya, MoliyaError, Takror, connect, migrate, tiyin
from bot.moliya import integrations as I
from bot.moliya import jadvallar as J
from bot.moliya import narx as X, narx_banner as NB, narx_nazorat as NZ, narx_post as NP
from bot.moliya import tarix as T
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
    try:
        X.boshla(Moliya(con))
    except Exception:  # noqa: BLE001 — narx bo‘limi ochilmasa ham moliya paneli ishlayveradi
        logging.getLogger("moliya").exception("narx katalogi ochilmadi")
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
    kalit = (request.headers.get("X-Amal-Kaliti") or "")[:64]
    con = connect(_CFG["db"])
    try:
        r = con.execute("SELECT * FROM fin_roles WHERE tg_id=?", (tg,)).fetchone()
        if not r:
            raise HTTPException(403, "ruxsat_yoq")
        subs = set(int(x) for x in r["subjects"].split(",")) if r["subjects"] else None
        c = Ctx(Moliya(con, actor=tg), tg, r["role"], r["partner_id"], subs)
        c.kalit = f"{tg}:{request.url.path}:{kalit}" if kalit else None
        yield c
    finally:
        con.close()


def _err(e: Exception):
    if isinstance(e, Takror):
        raise HTTPException(409, {"xato": "takror", "entry_id": e.entry_id})
    if isinstance(e, (MoliyaError, ValueError, KeyError)):
        raise HTTPException(400, {"xato": str(e)})
    if isinstance(e, (ArithmeticError, TypeError, OverflowError)):       # «abc», «1000,5», 1e30
        raise HTTPException(400, {"xato": "sana_yoki_summa_notogri"})
    if isinstance(e, sqlite3.Error) and "binding" in str(e):            # matn o‘rniga ro‘yxat yoki obyekt kelgan
        raise HTTPException(400, {"xato": "malumot_notogri"})
    if isinstance(e, sqlite3.IntegrityError):
        raise HTTPException(400, {"xato": "bunday_nom_bor" if "UNIQUE" in str(e) else str(e)})
    raise e


def _rng(davr: str = "oy", d0: str = None, d1: str = None, ref: str = None):
    try:
        if davr == "hammasi":
            return "2020-01-01", f"{dt.date.today().year}-12-31"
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
    try:
        t = tiyin(str(v).replace(" ", "").replace("\u00a0", "").replace(",", "."))
    except (ArithmeticError, ValueError, OverflowError):
        raise MoliyaError("sana_yoki_summa_notogri") from None
    if abs(t) > 10 ** 14:                      # 1 trillion so‘m: terishdagi xato
        raise MoliyaError("sana_yoki_summa_notogri")
    return t


def _sana(b: dict):
    """2020-yildan bir yil keyingi kungacha bo‘lgan haqiqiy sana."""
    try:
        s = str(b.get("sana"))
        if not re.fullmatch(r"\d{4}-\d\d-\d\d([T ]\d\d:\d\d(:\d\d)?)?", s, re.A):          # 20261224 yoki 2026-W52-4 davr va qulflarni aylanib o‘tardi
            raise ValueError
        dt.datetime.fromisoformat(s)
        d = dt.date.fromisoformat(s[:10])
    except ValueError:
        raise MoliyaError("sana_yoki_summa_notogri") from None
    if not dt.date(2020, 1, 1) <= d <= dt.date.today() + dt.timedelta(days=366):
        raise MoliyaError("sana_yoki_summa_notogri")


class XavfsizYol(APIRoute):
    """Buzilgan so‘rov (JSON emas, maydon yo‘q, turi noto‘g‘ri) server xatosi emas, tushunarli 400 bo‘ladi."""
    def get_route_handler(self):
        asl = super().get_route_handler()

        async def h(request: Request):
            try:
                return await asl(request)
            except (ValueError, KeyError, TypeError, AttributeError, OverflowError, json.JSONDecodeError, UnicodeDecodeError, StopIteration) as e:
                logging.getLogger("moliya").warning("so‘rov xatosi %s: %r", request.url.path, e)
                raise HTTPException(400, {"xato": "malumot_notogri"}) from None
        return h


router = APIRouter(prefix="/api/moliya", route_class=XavfsizYol)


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
    if nom == "bank" and c.role != "super":
        sql += " AND t.status<>'etiborsiz'"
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
            "hamkorlar": [dict(r) for r in con.execute("SELECT id,name,role,active,kreditor FROM partners")],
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
    if not c.m.con.execute("SELECT 1 FROM partners WHERE id=? AND kreditor=0", (pid,)).fetchone():
        raise HTTPException(404)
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
        pay = [dict(x) for x in con.execute("SELECT p.entry_id,p.amount FROM profit_payments p JOIN profit_shares s ON s.id=p.share_id "
                                            "JOIN journal_entries e ON e.id=p.entry_id WHERE s.distribution_id=? AND e.reversed_by_id IS NULL", (d["id"],))]
        out.append({**dict(d), "ulushlar": sh, "tolovlar": pay})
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
def _write(c: Ctx, fn, body: dict = None):
    c.need(WRITE)
    try:
        with c.m.tx():
            if c.kalit:                    # tarmoq uzilib qayta yuborilgan so‘rov ikkinchi marta yozilmaydi
                r = c.m.con.execute("SELECT javob FROM fin_amal WHERE kalit=?", (c.kalit,)).fetchone()
                if r:
                    return json.loads(r["javob"])
            if body is not None:
                if "sana" in body:
                    _sana(body)
                if body.get("fan_id") and not c.m.con.execute("SELECT 1 FROM subjects WHERE id=?", (body["fan_id"],)).fetchone():
                    raise MoliyaError("fan_topilmadi")
            n = fn()
            if c.kalit:
                c.m.con.execute("INSERT INTO fin_amal(kalit,javob,vaqt) VALUES (?,?,?)", (c.kalit, json.dumps(n, default=str), dt.datetime.now().isoformat()))
            return n
    except Exception as e:  # noqa: BLE001
        _err(e)


def _tekshir(b: dict, kerak):
    for k in kerak:
        if b.get(k) in (None, ""):
            raise HTTPException(400, {"xato": f"{k}_kerak"})
    try:
        _sana(b)
        _money(b, "summa" if "summa" in kerak else "narx")
        for k in ("kurs_boshi", "kurs_oxiri"):
            if b.get(k):
                _sana({"sana": b[k]})
        if b.get("kurs_boshi") and b.get("kurs_oxiri") and b["kurs_oxiri"] < b["kurs_boshi"]:
            raise MoliyaError("kurs_sanalari_notogri")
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
            data["source"] = old["source"]           # tahrirdan keyin ham bot sotuvi bot sotuvi bo‘lib qoladi
            if kind == "chiqim":
                data.update(bank_txn_id=old["bank_txn_id"], receipt_id=old["receipt_id"])
            else:
                r = c.m.con.execute("SELECT customer_id,subscription_id,tg_id,payment_type,received_by FROM revenue_records WHERE entry_id=?", (eid,)).fetchone()
                data.update({k: data[k] if data.get(k) not in (None, "") else r[k] for k in r.keys()} if r else {})
            c.m.narx_nusxa = eid if kind == "kirim" else None
            replacement = post(**data)
            c.m.narx_nusxa = None
            c.m.con.execute("UPDATE bank_transactions SET entry_id=? WHERE entry_id=?", (replacement, eid))
            c.m.con.execute("UPDATE receipts SET entry_id=? WHERE entry_id=?", (replacement, eid))
            c.m.audit("yozuv_tahrirlandi", "journal_entries", eid, replacement=replacement)
            T.almashdi(c.m, eid, replacement)
            return replacement
        return repost
    return post


def _oxshash(c: Ctx, b: dict, jadval: str, summa: str, sana: str, kun: int):
    """Bitta pul ikki marta yozilmasin: summasi teng, sanasi yaqin yozuv yoki bank qatori bo‘lsa, avval so‘raladi."""
    if b.get("tahrir_id") or b.get("takror_emas"):
        return
    s = _money(b, "summa" if jadval == "expense_records" else "narx")
    if jadval == "revenue_records":
        s = s * int(b.get("miqdor") or 1) - (_money(b, "chegirma", False) or 0)
    mijoz = (b.get("mijoz") or "").strip().casefold()
    topildi = []
    for r in c.m.con.execute(f"""SELECT x.*, e.entry_date FROM {jadval} x JOIN journal_entries e ON e.id=x.entry_id
            WHERE e.status IN ('posted','draft') AND e.reversed_by_id IS NULL AND x.{summa}=?
            AND ABS(julianday(e.entry_date)-julianday(?))<=?""", (s, b["sana"][:10], kun)):
        if jadval == "revenue_records":            # bir xil narxli sotuv ko‘p: faqat shu mijoz bo‘lsa takror
            if not mijoz or (r["customer_name"] or "").strip().casefold() != mijoz:
                continue
            topildi.append(f"{r['entry_date']} · {r['product_name'] or 'sotuv'} · {r['customer_name']}")
        else:
            topildi.append(f"{r['entry_date']} · {J._maqsad(r['title'], None, 'karta to‘lovi')}")
    if jadval == "expense_records":
        topildi += [f"{r['txn_date']} · bankdagi belgilanmagan chiqim" for r in c.m.con.execute(
            "SELECT txn_date FROM bank_transactions WHERE amount=? AND status IN ('kutilmoqda','moslandi') AND entry_id IS NULL "
            "AND ABS(julianday(txn_date)-julianday(?))<=?", (-s, b["sana"][:10], kun))]
    if topildi:
        raise HTTPException(409, {"xato": "oxshash_yozuv", "yozuvlar": topildi[:3]})


FARQ_SABABLARI = {"qisman": "Bo‘lib to‘lash", "kelishuv": "Kelishilgan chegirma", "eski_narx": "Eski narxda va’da qilingan", "ortiqcha": "Mijoz ortiqcha to‘lagan"}


def _farq_sababi(b, kerak, summa):
    if b.get("farq_sababi") not in FARQ_SABABLARI:
        raise HTTPException(409, {"xato": "summa_mos_emas", "kerak": kerak, "summa": summa, "sabablar": FARQ_SABABLARI})
    b["izoh"] = " · ".join(filter(None, [b.get("izoh"), f"{FARQ_SABABLARI[b['farq_sababi']]}: hisobdagi narx {kerak // 100}"]))


def _summa_tekshir(c: Ctx, b: dict) -> int:
    """Sotuv summasini server hisoblaydi: katalogdan tanlangan bo‘lsa ham, nomi bilan yozilgan bo‘lsa ham, tahrirda ham. Boshqacha bo‘lsa, sababi so‘raladi va izohda qoladi. Qaytaradi: ishlagan aksiya raqami yoki 0."""
    m, soni = c.m, int(b.get("miqdor", 1))
    summa = _money(b, "narx") * soni - (_money(b, "chegirma", False) or 0)
    kid, fan = int(b["katalog_id"]) if b.get("katalog_id") not in (None, "", 0, False) else None, b.get("fan_id")
    b["katalog_id"] = kid
    if b.get("tahrir_id"):
        e = int(b["tahrir_id"])
        o, z = m.con.execute("SELECT * FROM revenue_records WHERE entry_id=?", (e,)).fetchone(), m.con.execute("SELECT * FROM narx_sotuv WHERE entry_id=?", (e,)).fetchone()
        if o and kid in (None, z and z["mahsulot_id"]):            # mahsulot o‘sha: sotuv paytidagi muhrlangan narx bilan solishtiriladi
            if (o["unit_price"], o["qty"], o["discount"]) != (_money(b, "narx"), soni, _money(b, "chegirma", False) or 0) and z and z["katalog_narx"]:
                kerak = z["katalog_narx"] * z["soni"] // o["qty"] * soni
                if summa > kerak or summa < kerak * 97 // 100:
                    _farq_sababi(b, kerak, summa)
            return 0
    if kid:
        p, dona = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=?", (kid,)).fetchone(), 1
        if not p:
            raise MoliyaError("mahsulot_topilmadi")
    else:
        if fan is None and b.get("mahsulot"):
            from bot.moliya.integrations import infer_subject
            fan = infer_subject(b["mahsulot"], {r["id"]: [r["name"].casefold()] for r in m.con.execute("SELECT id,name FROM subjects")})
        p, dona = X.mahsulotni_top(m, b.get("mahsulot_turi"), str(b.get("mahsulot") or ""), fan)
        if not p or p["holat"] != "faol" or b.get("promo") is None and not X.versiya(m, p["id"], str(b["sana"])[:10]):
            return 0
    if p["fan_id"] and b.get("fan_id") and p["fan_id"] != b["fan_id"]:
        raise MoliyaError("mahsulot_fani_boshqa")
    b["fan_id"] = b.get("fan_id") or p["fan_id"]
    kun = str(b["sana"])[:10]
    if kun == X.bugun():
        vaqtlar = [X.hozir().strftime("%H:%M")]
    else:                                                          # o‘tgan kunning soati noma’lum: kun ichida boshlangan yoki tugagan aksiya ham hisobga olinadi
        vaqtlar = ["12:00"] + sorted({t[11:16] for r in m.con.execute("SELECT boshi,oxiri FROM narx_aksiya WHERE holat='tasdiqlandi'") for t in r if t and t[:10] == kun and t[11:16]})
    x = None
    for t in vaqtlar:
        y = X.tolov_tekshir(m, p["id"], summa, soni * dona, vaqt=f"{kun} {t}", promo=str(b.get("promo") or "")[:30], tel=b.get("telefon"), tg=b.get("tg_id"))
        x = x or y
        if y["holat"] in ("mos", "komissiya") and not (b.get("promo") and y["izoh"]):
            x = y
            break
    if b.get("promo") and x["izoh"]:
        raise HTTPException(400, {"xato": "promo_ishlamadi", "izoh": x["izoh"]})
    if x["holat"] in ("kam", "ortiq"):
        _farq_sababi(b, x["kerak"], summa)
    return x["qoida"]["id"] if x["qoida"] else 0


@router.post("/kirim")
async def kirim(request: Request, c: Ctx = Depends(ctx)):
    c.need(WRITE)
    b = await request.json()
    _tekshir(b, ("sana", "narx", "kassa_id"))

    def yoz():                                                     # tekshiruv va yozish bitta tranzaksiyada: promo limiti va takror bosish aldanmaydi
        aksiya = _summa_tekshir(c, b)
        _oxshash(c, b, "revenue_records", "total", "sold_at", 1)
        return {"entry_id": _replace(c, b, "kirim", c.m.record_sale)(
            sold_at=b["sana"], cash_account_id=int(b["kassa_id"]), unit_price=_money(b, "narx"), qty=int(b.get("miqdor", 1)),
            discount=_money(b, "chegirma", False) or 0, subject_id=b.get("fan_id"), product_type=b.get("mahsulot_turi"),
            product_name=b.get("mahsulot"), customer_name=b.get("mijoz"), phone=b.get("telefon"), tg_id=b.get("tg_id"),
            payment_type=b.get("tolov_turi"), received_by=b.get("qabul_qilgan"), course_start=b.get("kurs_boshi"),
            course_end=b.get("kurs_oxiri"), note=b.get("izoh"), source_key=b.get("kalit"), receipt_file=b.get("chek"),
            customer_id=b.get("mijoz_id"), subscription_id=b.get("obuna_id"), mahsulot_id=b["katalog_id"], aksiya_id=aksiya, auto_post=c.role in FULL)}
    return _write(c, yoz, b)


@router.post("/chiqim")
async def chiqim(request: Request, c: Ctx = Depends(ctx)):
    c.need(WRITE)
    b = await request.json()
    _tekshir(b, ("sana", "summa", "nomi", "kategoriya_id"))

    def yoz():
        _oxshash(c, b, "expense_records", "amount", "spent_at", 3)
        return {"entry_id": _replace(c, b, "chiqim", c.m.record_expense)(
        spent_at=b["sana"], amount=_money(b, "summa"), title=b["nomi"], category=int(b["kategoriya_id"]),
        cash_account_id=b.get("kassa_id"), paid_by_partner_id=b.get("tolagan_hamkor_id"), subject_id=b.get("fan_id"),
        purpose=b.get("maqsad"), product=b.get("mahsulot"), from_whom=b.get("kimdan"), to_whom=b.get("kimga"),
        for_whom=b.get("kim_uchun"), payment_type=b.get("tolov_turi"), orig_currency=b.get("valyuta"),
        orig_amount=_money(b, "asl_summa", False), bank_fee=_money(b, "komissiya", False) or 0,
        note=b.get("izoh"), receipt_file=b.get("chek"), tg_link=b.get("telegram"),
        bank_txn_ref=b.get("bank_ref"), auto_post=c.role in FULL)}
    return _write(c, yoz, b)


@router.post("/otkazma")
async def otkazma(request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()
    return _write(c, lambda: {"entry_id": c.m.transfer(
        from_cash=int(b["kimdan"]), to_cash=int(b["kimga"]), amount=_money(b, "summa"), date=b["sana"],
        fee=_money(b, "komissiya", False) or 0, memo=b.get("izoh"), auto_post=c.role in FULL)}, b)


@router.post("/oldi_berdi")
async def oldi_berdi(request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    tur = b.get("tur")

    def go():
        if b.get("tahrir_id"):
            original = c.m.con.execute("SELECT id,kind,entry_date FROM journal_entries WHERE id=?",
                                       (int(b["tahrir_id"]),)).fetchone()
            expected = {"qarz_berish":"qarz_berilgan", "qarz_olish":"qarz_olingan", "qarz_qaytarish":"qarz_qaytarish", "foyda_avans":"avans"}
            if not original or original["kind"] != expected.get(tur, tur):
                raise MoliyaError("yozuv_topilmadi")
            if c.m.con.execute("SELECT 1 FROM kredit_yozuv WHERE entry_id=?", (original["id"],)).fetchone():
                raise MoliyaError("kredit_tolovini_qayta_yozing")
            eski = c.m.con.execute("SELECT foyda,pul_entry_id FROM loans WHERE entry_id=?", (original["id"],)).fetchone()
            c.m.reverse(original["id"], date=c.m._open_date(original["entry_date"]), reason="Tahrir")
            pul = T.joriy(c.m, eski["pul_entry_id"]) if eski and eski["pul_entry_id"] else None
            if pul:
                c.m.reverse(pul, date=c.m._open_date(b["sana"]), reason="Tahrir")
            if eski and eski["foyda"]:                # foyda avansi tahrirda ham foyda avansi bo‘lib qoladi
                lid = c.m.foyda_avansi(partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"), cash_account_id=int(b["kassa_id"]), date=b["sana"], purpose=b.get("maqsad"), note=b.get("izoh"), receipt_file=b.get("chek"))
                yangi = c.m.con.execute("SELECT pul_entry_id FROM loans WHERE id=?", (lid,)).fetchone()[0]
                if pul and yangi:
                    c.m.audit("yozuv_tahrirlandi", "journal_entries", pul, replacement=yangi)
                    T.almashdi(c.m, pul, yangi)
                    c.m.con.execute("UPDATE bank_transactions SET entry_id=? WHERE entry_id=?", (yangi, pul))
                return {"loan_id": lid}
        if tur == "foyda_avans":
            return {"loan_id": c.m.foyda_avansi(partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"), cash_account_id=int(b["kassa_id"]), date=b["sana"],
                                                purpose=b.get("maqsad"), note=b.get("izoh"), receipt_file=b.get("chek"))}
        if tur in ("qarz_berish", "qarz_olish", "avans"):
            return {"loan_id": c.m.loan(direction="olingan" if tur == "qarz_olish" else "berilgan",
                                        partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"),
                                        cash_account_id=int(b["kassa_id"]), date=b["sana"], purpose=b.get("maqsad"),
                                        due_at=b.get("muddat"), kind="avans" if tur == "avans" else "qarz",
                                        note=b.get("izoh"), receipt_file=b.get("chek"))}
        if tur == "qarz_qaytarish":
            return {"entry_id": c.m.repay_loan(loan_id=int(b["qarz_id"]), amount=_money(b, "summa"),
                                               cash_account_id=int(b["kassa_id"]), date=b["sana"],
                                               purpose=b.get("maqsad"), receipt_file=b.get("chek"))}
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

    def yoz():
        n = go()
        if b.get("tahrir_id"):                 # qarz, qaytim, investitsiya tahriri ham izli: reyestr yangi yozuvga ko‘chadi
            e = n.get("entry_id") or next((c.m.con.execute(f"SELECT entry_id FROM {t} WHERE id=?", (n[k],)).fetchone()[0]
                                           for t, k in (("loans", "loan_id"), ("investments", "investment_id")) if n.get(k)), None)
            if e:
                c.m.audit("yozuv_tahrirlandi", "journal_entries", int(b["tahrir_id"]), replacement=e)
                T.almashdi(c.m, int(b["tahrir_id"]), e)
                c.m.con.execute("UPDATE bank_transactions SET entry_id=? WHERE entry_id=?", (e, int(b["tahrir_id"])))
                c.m.con.execute("UPDATE receipts SET entry_id=? WHERE entry_id=?", (e, int(b["tahrir_id"])))
        return n
    return _write(c, yoz, b)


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
    if amal not in ("yop", "och") or not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", oy):
        raise HTTPException(400, {"xato": "malumot_notogri"})
    if amal == "och" and not (b.get("sabab") or "").strip():
        raise HTTPException(400, {"xato": "sabab_kerak"})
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
            if b["kalit"] == "umumiy_taqsimot_tashqari" and not re.fullmatch(r"(\d+(,\d+)*)?", b["qiymat"]):
                raise MoliyaError("sozlama_notogri")
            if b["kalit"] not in ("kurs_siyosati", "umumiy_taqsimot", "umumiy_taqsimot_tashqari"):
                raise MoliyaError("sozlama_nomalum")
            m.set_setting(b["kalit"], b["qiymat"])
            return {"ok": True}
        if tur == "rol":
            c.need({"super"})
            if X.tasdiqlovchimi(m, int(b["tg_id"])) and int(b["tg_id"]) != c.tg:
                raise MoliyaError("egasi_roli_ozgarmaydi")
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


# ───────────────────────── 8 ta asosiy jadval ─────────────────────────
_XIZMAT = {"davr", "d0", "d1", "q", "offset", "limit", "sort", "teskari"}


def _jadval(nom, request: Request, c: Ctx, davr, d0, d1, q, sort=None, teskari=False):
    c.need(READ_ALL)
    if nom not in J.JADVAL:
        raise HTTPException(404)
    a, b = _rng(davr, d0, d1)
    ruxsat = {f["k"] for f in J.filtrlar(c.m, nom)}
    filtr = {k: v for k, v in request.query_params.items() if k not in _XIZMAT and k in ruxsat}
    return a, b, filtr, J.jadval(c.m, nom, a, b, q, filtr, sort, teskari)


@router.get("/jadval/{nom}")
def jadval_ol(nom: str, request: Request, davr: str = "oy", d0: str = None, d1: str = None, q: str = "", offset: int = 0,
              limit: int = 25, sort: str = None, teskari: bool = False, c: Ctx = Depends(ctx)):
    *_, d = _jadval(nom, request, c, davr, d0, d1, q, sort, teskari)
    d["qatorlar"] = d["qatorlar"][max(0, offset):max(0, offset) + max(1, min(limit, 500))]
    d["filtrlar"] = J.filtrlar(c.m, nom)
    return d


def _jadval_excel(nom, request, c, davr, d0, d1, q):
    a, b, filtr, _ = _jadval(nom, request, c, davr, d0, d1, q)
    fayl = J.excel(c.m, [nom], a, b, q, filtr)
    c.m.audit("eksport", None, None, fmt="xlsx", hisobot=nom, davr=[a, b], filtr=filtr)
    return a, b, fayl


@router.get("/jadval/{nom}/excel")
def jadval_excel(nom: str, request: Request, davr: str = "oy", d0: str = None, d1: str = None, q: str = "", c: Ctx = Depends(ctx)):
    a, b, fayl = _jadval_excel(nom, request, c, davr, d0, d1, q)
    return Response(fayl, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="UZZEHN_{nom}.xlsx"'})


@router.post("/jadval/{nom}/excel-yubor")
def jadval_excel_yubor(nom: str, request: Request, davr: str = "oy", d0: str = None, d1: str = None, q: str = "", c: Ctx = Depends(ctx)):
    a, b, fayl = _jadval_excel(nom, request, c, davr, d0, d1, q)
    _botdan_yubor(c.tg, f"UZZEHN_{nom}.xlsx", fayl, f"📊 {J.USTUNLAR[nom][0]}" + ("" if davr == "hammasi" else f": {a} — {b}"))
    return {"ok": True}


@router.get("/kassa/{cid}/harakat")
def kassa_harakat(cid: int, davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    if not c.m.cash_row(cid):
        raise HTTPException(404)
    a, b = _rng(davr, d0, d1)
    return J.kassa_harakati(c.m, cid, a, b)


@router.post("/ulush-fan")
async def ulush_fan(request: Request, c: Ctx = Depends(ctx)):
    c.need({"super"})
    b = await request.json()
    return _write(c, lambda: J.ulush_saqla(c.m, b.get("fan_id"), {p: tiyin(f or 0) for p, f in (b.get("foizlar") or {}).items()},
                                           b.get("boshlanish") or dt.date.today().isoformat()) or {"ok": True})


@router.post("/yozuv-fan")
async def yozuv_fan(request: Request, c: Ctx = Depends(ctx)):
    """Fani ko‘rsatilmagan kirim yoki xarajatga fan belgilash; summa va saldolar o‘zgarmaydi."""
    c.need(FULL)
    b = await request.json()

    def go():
        eid, fan = int(b["entry_id"]), int(b["fan_id"])
        e = c.m.con.execute("SELECT kind,subject_id,status,reversed_by_id FROM journal_entries WHERE id=?", (eid,)).fetchone()
        if not e or e["kind"] not in ("kirim", "chiqim") or e["status"] != "posted" or e["reversed_by_id"]:
            raise MoliyaError("yozuv_topilmadi")
        if e["subject_id"] is not None:
            raise MoliyaError("fan_belgilangan_tahrirlang")
        if not c.m.con.execute("SELECT 1 FROM subjects WHERE id=?", (fan,)).fetchone():
            raise MoliyaError("fan_topilmadi")
        c.m.con.execute("INSERT INTO fin_revenue_subjects(entry_id,subject_id) VALUES (?,?) "
                        "ON CONFLICT(entry_id) DO UPDATE SET subject_id=excluded.subject_id", (eid, fan))
        c.m.audit("fan_belgilandi", "journal_entries", eid, fan_id=fan)
        return {"ok": True}
    return _write(c, go)


@router.post("/juftlik-yozuv/{mid}/{amal}")
async def juftlik_yozuv(mid: int, amal: str, request: Request, c: Ctx = Depends(ctx)):
    c.need(FULL)
    b = await request.json()
    if amal == "bekor":
        return _write(c, lambda: c.m.cancel_pair_movement(mid, b.get("sabab", "")) or {"ok": True})
    if amal != "tahrir":
        raise HTTPException(404)
    return _write(c, lambda: {"id": c.m.edit_pair_movement(
        mid, sender=int(b["kimdan_id"]), receiver=int(b["kimga_id"]), amount=_money(b, "summa"), date=b["sana"],
        kind=b.get("tur"), purpose=b.get("maqsad"), receipt=b.get("chek"), note=b.get("izoh"))}, b)


@router.get("/solishtirma")
def solishtirma(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return J.solishtirma(c.m)


@router.get("/solishtirma/{cid}")
def solishtirma_kassa(cid: int, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    if not c.m.cash_row(cid):
        raise HTTPException(404)
    q = J.solishtirma_qatorlar(c.m, cid)
    # Hamkorning shaxsiy kartasidagi UZZEHNga oid bo‘lmagan qatorlar faqat bosh administratorga ko‘rinadi
    return q if c.role == "super" or not c.m.cash_row(cid)["partner_id"] else [r for r in q if r["holat"] != "Kitobga kirmaydi"]


@router.get("/farq")
def farq(davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return J.farq_reyestri(c.m, *_rng(davr, d0, d1))


@router.post("/kassa/{cid}/qoplash")
async def kassa_qoplash(cid: int, request: Request, c: Ctx = Depends(ctx)):
    """Hamkorning shaxsiy kartasi manfiy: yetmaganini egasi o‘z pulidan qo‘shgan deb yozadi."""
    c.need(FULL)
    b = await request.json()
    return _write(c, lambda: {"entry_id": c.m.egasi_qoplash(cid, b["sana"])}, b)


@router.post("/kredit")
async def kredit(request: Request, c: Ctx = Depends(ctx)):
    """Kreditor: foiz va komissiya hisoblash yoki to‘lovni qismlarga bo‘lib yozish."""
    c.need(FULL)
    b = await request.json()

    def go():
        pid = int(b["hamkor_id"])
        if b.get("tur") in ("foiz", "komissiya"):
            return {"entry_id": c.m.kredit_haq(partner_id=pid, tur=b["tur"], amount=_money(b, "summa"), date=b["sana"], izoh=b.get("izoh"), receipt_file=b.get("chek"))}
        if b.get("tur") != "tolov":
            raise MoliyaError("tur_notogri")
        q = {k: (_money(b, k, required=False) or 0) if b.get(k) not in (None, "", 0, "0") else 0 for k in ("asosiy", "foiz", "komissiya")}
        return {"entry_id": c.m.kredit_tola(partner_id=pid, cash_account_id=int(b["kassa_id"]), date=b["sana"], izoh=b.get("izoh"), receipt_file=b.get("chek"), **q)}
    return _write(c, go, b)


@router.post("/oz-investitsiya")
async def oz_investitsiya(request: Request, c: Ctx = Depends(ctx)):
    """Hamkorning biznesga kiritgan o‘z puli investitsiyaga aylantiriladi. Kelishuv bo‘lgani uchun faqat bosh administrator."""
    c.need(("super",))
    b = await request.json()
    return _write(c, lambda: {"investment_id": c.m.ozidan_investitsiya(partner_id=int(b["hamkor_id"]), amount=_money(b, "summa"), date=b["sana"], purpose=b.get("maqsad"))}, b)


@router.get("/savollar")
def savollar(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return T.savollar(c.m)


@router.post("/savollar/javob")
async def savol_javob(request: Request, c: Ctx = Depends(ctx)):
    """Bitta yoki bir nechta bir xil savolga javob; bittasi o‘tmasa, hech biri yozilmaydi."""
    c.need(FULL)
    b = await request.json()
    ids = b.get("idlar")
    if not isinstance(ids, list) or not ids or len(ids) > 500 or not all(isinstance(i, int) for i in ids):
        raise HTTPException(400, {"xato": "savol_tanlanmagan"})
    if not b.get("takror_emas"):
        bor = [x for i in ids for x in T.oxshash(c.m, i, b.get("javob"))]
        if bor:
            raise HTTPException(409, {"xato": "oxshash_yozuv", "yozuvlar": bor[:3]})
    return _write(c, lambda: {"soni": len([T.javob_ber(c.m, i, b.get("javob"), b.get("kassa_id"), b.get("hamkor_id"), b.get("kategoriya_id"),
                                                       b.get("fan_id"), b.get("izoh")) for i in ids])}, b)


@router.post("/savollar/{rid}/qaytar")
def savol_qaytar(rid: int, c: Ctx = Depends(ctx)):
    c.need(FULL)
    return _write(c, lambda: T.javob_qaytar(c.m, rid))


@router.get("/reyestr")
def reyestr(q: str = "", daraja: str = None, holat: str = None, offset: int = 0, limit: int = 50, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return T.reyestr(c.m, q, daraja or None, holat or None, max(0, offset), max(1, min(limit, 200)), shaxsiy=c.role == "super")


@router.get("/hamkor/{pid}/kartochka")
def hamkor_kartochka(pid: int, c: Ctx = Depends(ctx)):
    if c.role not in READ_ALL and c.partner_id != pid:
        raise HTTPException(403, "ruxsat_yoq")
    if not c.m.con.execute("SELECT 1 FROM partners WHERE id=?", (pid,)).fetchone():
        raise HTTPException(404)
    k = T.kartochka(c.m, pid)
    if c.role not in READ_ALL:                       # hamkorning o‘ziga ichki izohlar va guruh havolalari berilmaydi
        for s in k["bolimlar"]:
            for o in s["yozuvlar"]:
                o["dalillar"], o["chek"] = [], None
        k["savollar"] = 0
    return k


def _chek_papka() -> Path:
    return Path(os.environ.get("MOLIYA_CHEK_DIR", Path(__file__).resolve().parents[1] / "data" / "moliya_chek"))


@router.post("/chek-yukla")
async def chek_yukla(fayl: UploadFile = File(...), c: Ctx = Depends(ctx)):
    c.need(WRITE)
    data = await fayl.read(10 * 1024 * 1024 + 1)
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "Chek 10 MB dan oshmasin")
    tur = ("jpg" if data[:3] == b"\xff\xd8\xff" else "png" if data[:8] == b"\x89PNG\r\n\x1a\n" else
           "webp" if data[:4] == b"RIFF" and data[8:12] == b"WEBP" else "pdf" if data[:5] == b"%PDF-" else None)
    if not tur:
        raise HTTPException(400, "Chek rasm (JPG, PNG, WEBP) yoki PDF bo‘lishi kerak")
    nom = f"{hashlib.sha256(data).hexdigest()[:40]}.{tur}"
    papka = _chek_papka()
    papka.mkdir(parents=True, exist_ok=True)
    (papka / nom).write_bytes(data)
    c.m.audit("chek_yuklandi", None, None, fayl=nom)
    return {"chek": f"yuk:{nom}"}


def _yuklangan(nom: str) -> Path:
    path = _chek_papka() / nom
    if not re.fullmatch(r"[0-9a-f]{40}\.(jpg|png|webp|pdf)", nom) or not path.is_file():
        raise HTTPException(404)
    return path


@router.get("/chek-fayl/{nom}")
def chek_fayl_yuklangan(nom: str, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return FileResponse(_yuklangan(nom))


@router.post("/chek-yubor")
async def chek_yubor(request: Request, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    b = await request.json()
    path = _yuklangan(b["fayl"][4:]) if b.get("fayl") else Path(chek_fayl(int(b["id"]), c).path)
    _botdan_yubor(c.tg, path.name, path.read_bytes(), "🧾 Chek")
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
    return _write(c, lambda: {"entry_id": c.m.return_investment(iid, _money(b, "summa"), b["sana"], int(b["kassa_id"]) if b.get("kassa_id") else None)}, b)


@router.get("/bank-qator/{tid}")
def bank_qator(tid: int, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    r = c.m.con.execute("SELECT * FROM bank_transactions WHERE id=?", (tid,)).fetchone()
    if not r:
        raise HTTPException(404)
    if c.role != "super" and r["status"] == "etiborsiz":
        raise HTTPException(403, "ruxsat_yoq")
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


# ───────────────────────── Mahsulotlar va narxlar ─────────────────────────
@page_router.get("/api/narxlar.json")
def narxlar_ochiq():
    """Sayt serveri shu yerdan oladi. Bu ochiq narxlar: mijozlar saytda ko‘radigan raqamlarning o‘zi."""
    d = X.N.fayl_oqi()
    if not d:
        raise HTTPException(503)
    return Response(json.dumps(d, ensure_ascii=False).encode(), media_type="application/json", headers={"Cache-Control": "no-store"})


@router.get("/narx/katalog")
def narx_katalog(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return {**X.katalog(c.m), "taklif_bera_oladi": c.role in WRITE, "tasdiqlay_oladi": X.tasdiqlovchimi(c.m, c.tg)}


@router.get("/narx/mahsulot/{pid}")
def narx_mahsulot(pid: int, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    try:
        return X.mahsulot(c.m, pid)
    except MoliyaError as e:
        _err(e)


@router.get("/narx/solishtir")
def narx_solishtir(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return X.solishtir(c.m)


@router.post("/narx/tekshir")
def narx_tekshir(c: Ctx = Depends(ctx)):
    c.need(WRITE)
    return X.tekshir(c.m)


@router.get("/narx/takliflar")
def narx_takliflar(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return X.takliflar(c.m)


def _egasi(c):
    if not X.tasdiqlovchimi(c.m, c.tg) or c.role != "super":
        raise HTTPException(403, {"xato": "narx_tasdiq_huquqi_yoq"})


def _ids(b, kalit="idlar") -> list[int]:
    q = b.get(kalit)
    if not isinstance(q, list) or not 1 <= len(q) <= 300 or any(type(x) is not int for x in q):
        raise MoliyaError("yozuv_topilmadi")
    return q


def _ozgarish(b) -> tuple:
    """(mahsulotlar, usul, qiymat). Foizda butun son (−90…200), qolganida so‘m."""
    usul = b.get("usul") or "narx"
    ids = _ids(b, "mahsulotlar") if b.get("mahsulotlar") is not None else [int(b["mahsulot_id"])]
    try:
        if usul == "foiz":
            q = int(str(b["qiymat"]))
            if not -90 <= q <= 200 or q == 0:
                raise MoliyaError("foiz_notogri")
        elif usul == "summa":
            t = str(b["qiymat"]).replace(" ", "")
            q = int(t) * 100
            if not 0 < abs(q) <= 100_000_000_00:
                raise ValueError
        else:
            q = _money(b, "qiymat" if b.get("qiymat") is not None else "narx")
    except MoliyaError:
        raise
    except (ValueError, KeyError, TypeError):
        raise MoliyaError("foiz_notogri" if usul == "foiz" else "sana_yoki_summa_notogri") from None
    return ids, usul, q


@router.get("/narx/bosh")
def narx_bosh(fan_id: int = None, tur: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return {**NZ.bosh(c.m, fan_id, tur if tur in X.TURLAR else None), "turlar": X.TURLAR, "fanlar": X.katalog(c.m)["fanlar"], "tasdiqlay_oladi": X.tasdiqlovchimi(c.m, c.tg)}


@router.get("/narx/pasport")
def narx_pasport(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return NZ.pasport(c.m)


@router.post("/narx/pasport/excel-yubor")
def narx_pasport_excel(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    d = NZ.pasport(c.m)
    q = [[x["kod"], x["nomi"], x["fan"], x["narx"] / 100 if x["narx"] else None, *[x["tekshiruv"][k] for k, _ in d["ustunlar"]], x["natija"], x["izoh"]] for x in d["qatorlar"]]
    kun = X.bugun()
    _botdan_yubor(c.tg, "UZZEHN_mahsulotlar_tekshiruvi.xlsx", R.tables_xlsx([("Tekshiruv", ["ID", "Mahsulot", "Fan", "Katalog narxi", *[n for _, n in d["ustunlar"]], "Natija", "Izoh"], q)], kun, kun), "🏷 Mahsulotlar tekshiruvi")
    return {"ok": True}


@router.post("/narx/nazorat")
def narx_nazorat(c: Ctx = Depends(ctx)):
    c.need(WRITE)
    return NZ.nazorat(c.m)


@router.post("/narx/oldindan")
async def narx_oldindan(request: Request, c: Ctx = Depends(ctx)):
    """Tasdiqdan oldingi ko‘rinish. Hech narsa yozilmaydi."""
    c.need(WRITE)
    try:
        b = await request.json()
        ids, usul, q = _ozgarish(b)
        return await run_in_threadpool(X.oldindan, c.m, ids, usul, q, b.get("amal_dan"))
    except MoliyaError as e:
        _err(e)
    except (ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(400, {"xato": "malumot_notogri"}) from None


@router.post("/narx/hisobla")
async def narx_hisobla(request: Request, c: Ctx = Depends(ctx)):
    """To‘lov summasi: serverda hisoblanadi, `summa` kelsa solishtiriladi."""
    c.need(READ_ALL)
    try:
        b = await request.json()
        k = {"promo": str(b.get("promo") or "")[:30], "tel": str(b.get("telefon") or "")[:20], "tg": str(b.get("tg_id") or "")[:15]}
        if b.get("summa") not in (None, ""):
            return X.tolov_tekshir(c.m, int(b["mahsulot_id"]), _money(b, "summa"), max(1, min(1000, int(b.get("soni") or 1))), **k)
        return X.hisobla(c.m, int(b["mahsulot_id"]), **k)
    except MoliyaError as e:
        _err(e)
    except (ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(400, {"xato": "malumot_notogri"}) from None


@router.post("/narx/taklif")
async def narx_taklif(request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()

    def yoz():
        ids, usul, q = _ozgarish(b)
        return {"id": X.taklif(c.m, ids, q, str(b.get("sabab") or ""), b.get("amal_dan"), b.get("hammasi") is True, b.get("katta") is True, usul)}
    return _write(c, yoz)


@router.post("/narx/taklif/{tid}/qaytar")
async def narx_qaytar(tid: int, c: Ctx = Depends(ctx)):
    _egasi(c)
    r = _write(c, lambda: X.qaytar(c.m, tid))
    if r.get("kuchda") and not c.m.con.execute("SELECT 1 FROM narx_uzatish WHERE taklif_id=?", (r["id"],)).fetchone():
        r["uzatish"] = await run_in_threadpool(X.uzat, c.m, r["id"])
    return r


@router.post("/narx/mahsulot/{mid}/{amal}")
async def narx_mahsulot_holat(mid: int, amal: str, c: Ctx = Depends(ctx)):
    if amal not in ("sotuvdan-ol", "sotuvga-qaytar"):
        raise HTTPException(404)
    _egasi(c)
    r = _write(c, lambda: X.sotuvdan_ol(c.m, mid, amal == "sotuvdan-ol"))
    r["uzatish"] = await run_in_threadpool(X.uzat, c.m)
    return r


# ── Kanal postlari ──
@router.get("/narx/postlar")
def narx_postlar(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    kan = [dict(r) for r in c.m.con.execute("""SELECT k.*, (SELECT COUNT(*) FROM narx_post p WHERE p.kanal=k.username AND p.holat='faol') faol, (SELECT COUNT(*) FROM narx_post p WHERE p.kanal=k.username AND p.holat='tarixiy') tarixiy,
        (SELECT COUNT(*) FROM narx_post p WHERE p.kanal=k.username AND p.holat='tugagan') tugagan FROM narx_kanal k ORDER BY k.rowid""")]
    post = [{**dict(r), "havola": f"https://t.me/{r['kanal']}/{r['xabar']}", "narxlar": [{**dict(n), "nomi": X.GURUH.get(n["kalit"], n["kalit"])} for n in c.m.con.execute("SELECT kalit,fan_id,narx,eski FROM narx_post_narx WHERE post_id=? ORDER BY tartib", (r["id"],))]}
            for r in c.m.con.execute("SELECT p.id,p.kanal,p.xabar,p.sana,p.holat,p.media,substr(p.matn,1,120) bosh,k.nomi kanal_nomi FROM narx_post p JOIN narx_kanal k ON k.username=p.kanal ORDER BY p.sana DESC,p.xabar DESC LIMIT 300")]
    return {"kanallar": kan, "postlar": post, "tahrirlar": NP.royxat(c.m), "qadalgan_tugagan": NP.qadalgan_tugagan(c.m), "guruh_nomlari": X.GURUH, "tahrir_yoqilgan": NP.yoqilgan(), "tasdiqlay_oladi": X.tasdiqlovchimi(c.m, c.tg)}


@router.post("/narx/postlar/yangila")
def narx_post_yangila(c: Ctx = Depends(ctx)):
    c.need(WRITE)
    if os.environ.get("NARX_KANAL") == "1":
        r = NP.yangila(c.m)
    else:
        r = {"oqildi": 0, "ochirilgan": True}
    NP.tahrir_takliflari(c.m)
    return r


@router.post("/narx/postlar/{amal}")
async def narx_post_qaror(amal: str, request: Request, c: Ctx = Depends(ctx)):
    if amal not in ("tasdiqla", "rad", "bekor", "tarixiy", "bajarildi"):
        raise HTTPException(404)
    if amal != "bajarildi":
        _egasi(c)
    b = await request.json()
    return _write(c, lambda: NP.qolda_bajarildi(c.m, _ids(b)[0]) if amal == "bajarildi" else NP.qaror(c.m, _ids(b), amal))


@router.get("/narx/elon/{pid}")
def narx_elon(pid: int, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    try:
        return NP.elon(c.m, pid)
    except MoliyaError as e:
        _err(e)


# ── Bannerlar ──
@router.get("/narx/bannerlar")
def narx_bannerlar(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return {"qatorlar": NB.royxat(c.m), "tasdiqlay_oladi": X.tasdiqlovchimi(c.m, c.tg)}


@router.get("/narx/banner/{bid}.jpg")
def narx_banner_rasm(bid: str, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    try:
        y = NB.fayl_yoli(c.m, int(bid)) if bid.isascii() and bid.isdigit() else NB.eski_yoli(bid + ".jpg")
    except MoliyaError as e:
        _err(e)
    return FileResponse(y, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=600"})


@router.post("/narx/bannerlar/yangila")
def narx_banner_yangila(c: Ctx = Depends(ctx)):
    c.need(WRITE)
    return NB.yangila(c.m)


@router.post("/narx/bannerlar/{amal}")
async def narx_banner_qaror(amal: str, request: Request, c: Ctx = Depends(ctx)):
    if amal not in ("tasdiqla", "rad"):
        raise HTTPException(404)
    _egasi(c)
    b = await request.json()
    r = _write(c, lambda: NB.qaror(c.m, _ids(b), amal == "tasdiqla"))
    if amal == "tasdiqla":
        r["joylandi"] = await run_in_threadpool(NB.joyla, c.m)
    return r


# ── Sotuv zanjiri ──
@router.get("/narx/zanjir")
def narx_zanjir(davr: str = "oy", d0: str = None, d1: str = None, faqat: str = None, offset: int = 0, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return X.zanjir(c.m, *_rng(davr, d0, d1), faqat if faqat in ("savol", "toliq", "uzuq") else None, max(0, offset), 50)


@router.post("/narx/zanjir/{eid}")
async def narx_zanjir_javob(eid: int, request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()
    return _write(c, lambda: X.sotuv_javob(c.m, eid, int(b["mahsulot_id"]), int(b.get("soni") or 1), b.get("qisman") in (True, "ha"), str(b.get("mijoz") or ""), str(b.get("izoh") or "")))


@router.post("/narx/taklif/{tid}/{amal}")
async def narx_qaror(tid: int, amal: str, request: Request, c: Ctx = Depends(ctx)):
    if amal not in ("tasdiqla", "rad", "uzat"):
        raise HTTPException(404)
    if not X.tasdiqlovchimi(c.m, c.tg) or c.role != "super":
        raise HTTPException(403, {"xato": "narx_tasdiq_huquqi_yoq"})
    if amal == "uzat":
        if not c.m.con.execute("SELECT 1 FROM narx_taklif WHERE id=? AND holat='tasdiqlandi' AND amal_dan<=?", (tid, X.bugun())).fetchone():
            raise HTTPException(400, {"xato": "yozuv_topilmadi"})
        return {"uzatish": await run_in_threadpool(X.uzat, c.m, tid)}
    try:
        b = await request.json()
    except ValueError:
        b = {}
    r = _write(c, lambda: X.qaror(c.m, tid, amal == "tasdiqla", str((b or {}).get("izoh") or "")[:300] if isinstance(b, dict) else None))
    # Tasdiq bazaga yozilgandan keyingina uzatiladi; uzatishda xato chiqsa, tasdiq saqlanadi va qayta uriniladi
    if r.get("kuchda") and not c.m.con.execute("SELECT 1 FROM narx_uzatish WHERE taklif_id=?", (tid,)).fetchone():
        r["uzatish"] = await run_in_threadpool(X.uzat, c.m, tid)
    return r


@router.post("/narx/uzat")
def narx_uzat(c: Ctx = Depends(ctx)):
    """Katalogdagi amaldagi narxlarni tizimlarga qayta yozadi: narx o‘zgarmaydi, faqat tizimlar tenglashadi."""
    if not X.tasdiqlovchimi(c.m, c.tg) or c.role != "super":
        raise HTTPException(403, {"xato": "narx_tasdiq_huquqi_yoq"})
    return {"uzatish": X.uzat(c.m)}


@router.post("/narx/uzatish/{uid}/bajarildi")
def narx_bajarildi(uid: int, c: Ctx = Depends(ctx)):
    return _write(c, lambda: X.qolda_bajarildi(c.m, uid))


@router.get("/narx/aksiyalar")
def narx_aksiyalar(c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return {"qatorlar": X.aksiyalar(c.m), "kimga": list(X.KIMGA.items()), "tasdiqlay_oladi": X.tasdiqlovchimi(c.m, c.tg), "taklif_bera_oladi": c.role in WRITE}


@router.post("/narx/aksiya")
async def narx_aksiya(request: Request, c: Ctx = Depends(ctx)):
    b = await request.json()

    def yoz():
        try:
            q = _money(b, "qiymat") if b.get("tur") != "foiz" else int(str(b["qiymat"]))
            if isinstance(b.get("fan_id"), (list, dict, bool)) or not isinstance(b.get("izoh") or "", str) or not isinstance(b.get("nomi") or "", str):
                raise ValueError
        except ValueError:
            raise MoliyaError("aksiya_notogri") from None
        k = b.get("kalitlar")
        return {"id": X.aksiya_taklif(c.m, b.get("nomi"), b.get("tur"), q, k if isinstance(k, list) else [k], b.get("boshi"), b.get("oxiri"), b.get("fan_id"), b.get("izoh"), b.get("katta") is True,
                                      str(b.get("kimga") or "hamma"), b.get("promo"), b.get("mijoz"), int(b.get("ustuvorlik") or 0), int(b["limit_soni"]) if b.get("limit_soni") not in (None, "") else None)}
    return _write(c, yoz, {"fan_id": b["fan_id"]} if type(b.get("fan_id")) is int else None)


@router.post("/narx/aksiya/{aid}/{amal}")
def narx_aksiya_qaror(aid: int, amal: str, c: Ctx = Depends(ctx)):
    if amal not in ("tasdiqla", "rad", "toxtat"):
        raise HTTPException(404)
    if not X.tasdiqlovchimi(c.m, c.tg) or c.role != "super":
        raise HTTPException(403, {"xato": "narx_tasdiq_huquqi_yoq"})
    r = _write(c, lambda: X.aksiya_qaror(c.m, aid, amal))
    if amal != "rad":
        r["uzatish"] = X.uzat(c.m, aksiya_id=aid)
    return r


@router.post("/narx/sotuv/excel-yubor")
def narx_sotuv_excel(davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    a, b = _rng(davr, d0, d1)
    d = X.sotuv_hisoboti(c.m, a, b)
    s = lambda t: t / 100 if t is not None else None          # noqa: E731
    q = [[g["nomi"], g["fan"], g["soni"], g["dona"], s(g["ortacha"]), s(g["jami"]), s(g["chegirma"])] for g in d["guruhlar"]] + [["Mahsuloti yozilmagan", "", d["nomalum_soni"], None, None, s(d["nomalum_jami"]), None], ["JAMI", "", d["soni"], None, None, s(d["jami"]), None]]
    fayl = R.tables_xlsx([("Mahsulotlar", ["Mahsulot", "Fan", "Sotuv", "Dona", "O‘rtacha narxi", "Tushum", "Katalog narxidan kam olingani"], q)], a, b)
    _botdan_yubor(c.tg, "UZZEHN_mahsulotlar_sotuvi.xlsx", fayl, f"📊 Mahsulotlar bo‘yicha sotuv: {a} — {b}")
    return {"ok": True}


@router.get("/narx/sotuv")
def narx_sotuv(davr: str = "oy", d0: str = None, d1: str = None, c: Ctx = Depends(ctx)):
    c.need(READ_ALL)
    return X.sotuv_hisoboti(c.m, *_rng(davr, d0, d1))


def mount(app: FastAPI, db: str = None, src: str = None):
    configure(db or _CFG["db"], src or _CFG["src"])
    app.include_router(router)
    app.include_router(page_router)


def standalone_app() -> FastAPI:
    app = FastAPI(title="UZZEHN Control Center", docs_url=None, redoc_url=None, openapi_url=None)
    app.include_router(router)
    app.include_router(page_router)
    return app
