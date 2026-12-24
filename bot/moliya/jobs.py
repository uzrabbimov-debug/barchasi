"""Sinxron va tekshiruv natijalari, navbatdagi bot bildirishnomasi."""
from contextlib import closing
import datetime as dt
import json
from pathlib import Path
import sqlite3

from . import integrations as I
from . import narx, narx_banner, narx_nazorat, narx_post
from .core import _now


def integrity(m, source):
    c = m.con
    debit, credit = m.trial_balance()
    sqlite_result = [r[0] for r in c.execute("PRAGMA integrity_check")]
    fk_errors = len(c.execute("PRAGMA foreign_key_check").fetchall())
    duplicates = c.execute("""SELECT count(*) FROM (SELECT source_key FROM revenue_records
        WHERE source_key IS NOT NULL GROUP BY source_key HAVING COUNT(*)>1)""").fetchone()[0]
    with closing(sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro", uri=True)) as src:
        src.row_factory = sqlite3.Row
        expected = set()
        for adapter in I.PRODUCT_ADAPTERS.values():
            expected.update(row["source_key"] for row in adapter(src, "0001-01-01",
                            {"otkazildi": 0, "boglangan": 0}))
    actual = {r[0] for r in c.execute("""SELECT r.source_key FROM revenue_records r
        JOIN journal_entries e ON e.id=r.entry_id WHERE e.status='posted' AND e.reversed_by_id IS NULL
        AND (r.source_key LIKE 'bot_sales:%' OR r.source_key LIKE 'bot_payments:%' OR r.source_key LIKE 'bot_guide:%')""")}
    # ataylab bekor qilingan yoki takror deb tekshiruvga chiqqanlari «yetishmaydi» emas
    bekor = {r[0] for r in c.execute("""SELECT r.source_key FROM revenue_records r JOIN journal_entries e
        ON e.id=r.entry_id WHERE e.reversed_by_id IS NOT NULL AND r.source_key IS NOT NULL""")}
    bekor |= {r[0][5:] for r in c.execute("SELECT source_key FROM fin_confirmations WHERE source_key LIKE 'sync:%'")}
    missing, extra = sorted(expected - actual - bekor), sorted(actual - expected)
    result = dict(farq=debit-credit, sqlite=sqlite_result, tashqi_kalit_xatosi=fk_errors,
                  takror=duplicates, manbada=len(expected), moliyada=len(actual), yetishmaydi=missing, ortiqcha=extra, bekor_qilingan=len(expected & bekor))
    error = ("Jurnal, baza yoki manbadagi kirimlar mos kelmadi"
             if debit != credit or sqlite_result != ["ok"] or fk_errors or duplicates or missing or extra else None)
    return result, error


def record_job(m, name, result, error):
    with m.tx():
        m.con.execute("""INSERT INTO fin_jobs(name,last_run,ok,result,error,consecutive_failures)
            VALUES (?,?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET last_run=excluded.last_run,
            ok=excluded.ok,result=excluded.result,error=excluded.error,
            consecutive_failures=CASE WHEN excluded.ok THEN 0 ELSE fin_jobs.consecutive_failures+1 END,
            notified_at=CASE WHEN excluded.ok THEN NULL ELSE fin_jobs.notified_at END,
            notification_claim=CASE WHEN excluded.ok THEN NULL ELSE fin_jobs.notification_claim END""",
            (name, _now(), int(error is None), json.dumps(result, ensure_ascii=False), error, int(error is not None)))
        m.audit("avtomatika_natijasi", "fin_jobs", name=name, error=error)


def run_job(m, name, work, *, every=None, is_check=False):
    failure = None
    with m.tx():
        previous = m.con.execute("SELECT last_run FROM fin_jobs WHERE name=?", (name,)).fetchone()
        if every is not None and previous:
            elapsed = dt.datetime.fromisoformat(_now()) - dt.datetime.fromisoformat(previous[0])
            if elapsed.total_seconds() < every:
                return None
        m.con.execute("SAVEPOINT fin_job_work")
        result = None
        error = None
        try:
            if is_check:
                result, error = work()
            else:
                result = work()
        except Exception as exc:
            m.con.execute("ROLLBACK TO fin_job_work")
            failure = exc
            error = str(exc) or type(exc).__name__
        finally:
            m.con.execute("RELEASE fin_job_work")
        record_job(m, name, result, error)
    if failure:
        raise failure
    return result


def due_jobs(m, source):
    for name, interval, work, is_check in (
        ("sinxron", 600, lambda: I.sync_work(m, source), False),
        ("narx_tekshiruv", 3600, lambda: narx.tekshir(m), False),
        ("yaxlitlik", 86400, lambda: integrity(m, source), True),
    ):
        try:
            run_job(m, name, work, every=interval, is_check=is_check)
        except Exception:
            # run_job recorded the traceback's exception; the other job still runs.
            continue
    oldin = m.con.execute("SELECT last_run FROM fin_jobs WHERE name='narx_uzatish'").fetchone()
    if oldin and (dt.datetime.fromisoformat(_now()) - dt.datetime.fromisoformat(oldin[0])).total_seconds() < 290:
        return
    try:                                                    # fayl va bot bazasi kutilishi moliya bazasini band qilmasin: tranzaksiyadan tashqarida
        natija, xato = narx.navbat(m), None
    except Exception as exc:  # noqa: BLE001
        natija, xato = None, str(exc) or type(exc).__name__
    record_job(m, "narx_uzatish", natija, xato)
    _tashqi(m, "narx_banner", 3600, lambda: {**narx_banner.yangila(m), "joylandi": narx_banner.joyla(m)})
    _tashqi(m, "narx_nazorat", 6 * 3600, lambda: {k: len(v) if isinstance(v, list) else v for k, v in narx_nazorat.nazorat(m).items()})


def _tashqi(m, nom, har, ish):
    """Tarmoq va fayl bilan ishlaydigan ish: moliya bazasini band qilmasligi uchun tranzaksiyadan tashqarida."""
    oldin = m.con.execute("SELECT last_run FROM fin_jobs WHERE name=?", (nom,)).fetchone()
    if oldin and (dt.datetime.fromisoformat(_now()) - dt.datetime.fromisoformat(oldin[0])).total_seconds() < har - 10:
        return
    try:
        natija, xato = ish(), None
    except Exception as exc:  # noqa: BLE001
        natija, xato = None, str(exc) or type(exc).__name__
    record_job(m, nom, natija, xato)


async def _narx_xabar(m, send):
    """Narx nazorati xabari va tasdiqlangan kanal postlarini tahrirlash. Xato chiqsa, moliya ishlari to‘xtamaydi."""
    try:
        await narx_nazorat.xabar_yubor(m, lambda tg, t: send(tg, t, parse_mode="HTML"))
        bot = getattr(send, "__self__", None)                   # chaqiruvchi bot.send_message beradi: post tahriri uchun o‘sha botning o‘zi kerak
        if bot is not None:
            async def tahrirla(kanal, xabar, html, media, tugmalar):
                from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
                kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t["text"], url=t["url"])] for t in tugmalar]) if tugmalar else None
                k = dict(chat_id="@" + kanal, message_id=xabar, parse_mode="HTML", reply_markup=kb)
                await (bot.edit_message_caption(caption=html, **k) if media else bot.edit_message_text(text=html, **k))
            await narx_post.bajar(m, tahrirla)
    except Exception:  # noqa: BLE001
        import logging
        logging.getLogger("moliya.narx").exception("narx xabari")


async def notify_failures(m, send):
    """send(tg_id, message) bot adapter; send once per failure streak."""
    await _narx_xabar(m, send)
    names = [r[0] for r in m.con.execute("""SELECT name FROM fin_jobs
        WHERE consecutive_failures>=2 AND notified_at IS NULL""")]
    recipients = [r[0] for r in m.con.execute("SELECT tg_id FROM fin_roles WHERE role='super' ORDER BY tg_id")]
    if not recipients:
        return
    for name in names:
        claim = _now()
        cutoff = (dt.datetime.fromisoformat(claim) - dt.timedelta(minutes=15)).isoformat()
        with m.tx():
            job = m.con.execute("""UPDATE fin_jobs SET notification_claim=? WHERE name=?
                AND consecutive_failures>=2 AND notified_at IS NULL
                AND (notification_claim IS NULL OR notification_claim<?) RETURNING consecutive_failures,error""",
                                (claim, name, cutoff)).fetchone()
            if job:
                m.audit("bildirishnoma_band", "fin_jobs", name=name)
        if not job:
            continue
        failures = []
        for recipient in recipients:
            try:
                await send(recipient, f"Moliya: {name} ketma-ket {job[0]} marta bajarilmadi. Paneldagi Avtomatika holatini tekshiring.")
            except Exception:
                failures.append(recipient)
        with m.tx():
            m.con.execute("""UPDATE fin_jobs SET notification_claim=NULL,notified_at=?
                WHERE name=? AND notification_claim=?""", (None if failures else _now(), name, claim))
            m.audit("bildirishnoma_natijasi", "fin_jobs", name=name, failed=failures)
