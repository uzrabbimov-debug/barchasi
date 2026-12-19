"""💰 Moliya — admin bot menyusi.

/moliya            — menyu (faqat fin_roles yoki ADMIN_IDS)
/kirim 199000 Tarix kurs Ali Valiyev     — kirim (TBC)
/chiqim 240000 Claude Claude Max obunasi — chiqim (Uzum Bank)
Rasm/hujjat + izohda «#chek»            — chek loyihasi
MOLIYA_CHEK_CHAT guruhidagi rasm/hujjatlar ham chek loyihasi bo‘ladi.
Mavjud buyruqlarga tegmaydi: faqat o‘z prefiksi (`ml:`) va buyruqlarini ushlaydi.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import logging
import os
from contextlib import closing
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo

from bot.config import settings
from bot.moliya import Moliya, MoliyaError, Takror, connect, migrate, som, tiyin
from bot.moliya import integrations as I
from bot.moliya import reports as R
from bot.moliya import jobs

log = logging.getLogger(__name__)
router = Router(name="moliya")

DB = os.environ.get("MOLIYA_DB", "data/moliya.db")
SRC = os.environ.get("MOLIYA_SRC_DB", "data/ai_ustoz.db")
CHEK_CHAT = int(os.environ.get("MOLIYA_CHEK_CHAT", "0") or 0)


def _m(actor=None) -> Moliya:
    con = connect(DB)
    migrate(con)
    m = Moliya(con, actor)
    m.seed_defaults()
    with m.tx():
        for t in settings.admin_ids_list:
            if con.execute("INSERT OR IGNORE INTO fin_roles(tg_id,role) VALUES (?, 'super')", (t,)).rowcount:
                m.audit("moliya_roli_berildi", "fin_roles", t, role="super")
    return m


def _role(m: Moliya, uid: int):
    return m.role_of(uid)


def _kb() -> InlineKeyboardMarkup:
    url = (settings.WEBAPP_URL or "").rstrip("/") + "/moliya"
    items = [
        ("📊 Umumiy hisobot", "oy"), ("📥 Kirimlar", "kirim"),
        ("📤 Chiqimlar", "chiqim"), ("💳 Kassalar", "kassa"),
        ("🔄 Oldi-berdi", "qarz"), ("🤝 Hamkorlar", "hamkor"),
        ("💼 Investitsiyalar", "inv"), ("📚 Fanlar hisoboti", "fan"),
        ("💵 Foyda taqsimoti", "foyda"), ("📢 Reklama", "reklama"),
        ("🧾 Cheklar", "chek"), ("📑 Bank", "bank"), ("⚠️ Tasdiqlanmagan", "kutish"),
    ]
    rows = [[InlineKeyboardButton(text=text, callback_data="ml:" + key) for text, key in items[i:i+2]]
            for i in range(0, len(items), 2)]
    rows.append([InlineKeyboardButton(text="📜 Eski to‘lov statistikasi", callback_data="adv:finance:old")])
    if url.startswith("https://"):
        rows.append([InlineKeyboardButton(text="🌐 To‘liq moliya paneli", web_app=WebAppInfo(url=url))])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def open_menu(callback: CallbackQuery):
    with closing(_m(callback.from_user.id).con) as con:
        if not Moliya(con).role_of(callback.from_user.id):
            return await callback.answer("Ruxsat yo‘q", show_alert=True)
    await callback.message.answer("💰 UZZEHN Finance 2.0", reply_markup=_kb())
    await callback.answer()


@router.message(Command("moliya"))
async def menyu(msg: Message):
    m = _m(msg.from_user.id)
    if not _role(m, msg.from_user.id):
        return
    await msg.answer("💰 <b>Moliya va buxgalteriya</b>\n\n"
                     "<code>/kirim 199000 Tarix kurs Mijoz ismi</code>\n"
                     "<code>/chiqim 240000 Claude izoh</code>\n"
                     "Chek: rasm yoki PDF yuborib, izohga <code>#chek</code> yozing.",
                     reply_markup=_kb(), parse_mode="HTML")


def _report(m: Moliya, davr: str) -> str:
    a, b = R.period(davr)
    d = R.dashboard(m, a, b)
    fan = "\n".join(f"  • {escape(f['fan'])}: {som(f['sotuv'])} / sof {som(f['sof'])}" for f in d["fanlar"] if f["sotuv"] or f["sof"])
    return (f"📊 <b>{'Bugungi' if davr == 'kun' else 'Oylik'} hisobot</b> ({a} — {b})\n\n"
            f"Daromad: <b>{som(d['daromad'])}</b> so‘m\nXarajat: <b>{som(d['xarajat'])}</b> so‘m\n"
            f"Tasdiqlangan sof foyda: <b>{som(d['sof_foyda'])}</b> so‘m\n"
            f"Hamma kutilayotganlar bilan (taxminiy): <b>{som(d['taxminiy_sof_foyda'])}</b> so‘m\n"
            f"Sotuvlar: {d['sotuvlar_soni']} ta\n"
            f"Reklama: {som(d['reklama'])} · AI/IT: {som(d['ai_it'])}\n"
            f"Kassalar qoldig‘i: {som(d['kassalar_qoldigi'])} so‘m\n"
            f"{d['tasdiqlanmagan']} ta yozuv ({som(d['tasdiq_kutayotgan_summa'])} so‘m) tasdiq kutmoqda" + (f"\n\nFanlar:\n{fan}" if fan else ""))


@router.callback_query(F.data.startswith("ml:"))
async def tugma(cb: CallbackQuery):
    m = _m(cb.from_user.id)
    role = _role(m, cb.from_user.id)
    if not role:
        return await cb.answer("Ruxsat yo‘q", show_alert=True)
    k = cb.data[3:]
    if role in ("hamkor", "ustoz") and k not in ("hamkor",):
        return await cb.answer("Bu bo‘lim siz uchun yopiq", show_alert=True)
    if k in ("kun", "oy"):
        txt = _report(m, k)
    elif k == "kassa":
        txt = "💰 <b>Kassalar</b>\n" + "\n".join(
            f"• {escape(c['name'])}: <b>{som(c['saldo'])}</b>" + (f" (bankda {som(c['bank_balance'])})" if c["bank_balance"] is not None else "")
            for c in m.cash_summary() if c["active"])
    elif k == "hamkor":
        rows = R.partner_balances(m)
        if role in ("hamkor", "ustoz"):
            pid = m.con.execute("SELECT partner_id FROM fin_roles WHERE tg_id=?", (cb.from_user.id,)).fetchone()[0]
            rows = [r for r in rows if r["id"] == pid]
        txt = "🤝 <b>Hamkorlar</b>\n" + "\n".join(f"• {escape(r['izoh'])}" for r in rows)
    elif k == "qarz":
        rows = [r for r in R.loans_report(m) if r["qoldiq"] > 0]
        txt = "📌 <b>Ochiq qarzlar</b>\n" + ("\n".join(
            f"• {'Biz berdik' if r['direction'] == 'berilgan' else 'Biz oldik'} — {escape(r['kontragent'])}: "
            f"{som(r['qoldiq'])} (muddat {r['due_at'] or '—'})" for r in rows) or "Ochiq qarz yo‘q")
    elif k == "kutish":
        n = m.con.execute("SELECT (SELECT COUNT(*) FROM journal_entries WHERE status='draft'),"
                          "(SELECT COUNT(*) FROM bank_transactions WHERE status IN ('kutilmoqda','moslandi')),"
                          "(SELECT COUNT(*) FROM receipts WHERE status IN ('loyiha','moslandi'))").fetchone()
        txt = f"⏳ <b>Tasdiqlanmagan</b>\nYozuvlar: {n[0]}\nBank qatorlari: {n[1]}\nCheklar: {n[2]}\n\nPanel orqali tasdiqlang."
    else:
        first, last = R.period("oy")
        queries = {
            "kirim": ("Kirimlar", "revenue_records", "sold_at"),
            "chiqim": ("Chiqimlar", "expense_records", "spent_at"),
            "inv": ("Investitsiyalar", "investments", "invested_at"),
            "foyda": ("Foyda taqsimoti", "profit_distributions", "created_at"),
            "chek": ("Cheklar", "receipts", "created_at"),
            "bank": ("Bank", "bank_transactions", "txn_date"),
        }
        if k in queries:
            title, table, column = queries[k]
            count = m.con.execute(f"SELECT COUNT(*) FROM {table} WHERE substr({column},1,10) BETWEEN ? AND ?",
                                  (first, last)).fetchone()[0]
            txt = f"<b>{title}</b> • {first} — {last}\n{count} ta yozuv"
        elif k == "fan":
            txt = "📚 <b>Fanlar hisoboti</b>\n" + "\n".join(
                f"{escape(r['fan'])}: {som(r['sof'])} so‘m" for r in R.by_subject(m, first, last))
        elif k == "reklama":
            spend = R.expense_by_group(m, first, last).get("reklama", 0)
            txt = f"📢 <b>Reklama</b>\n{som(spend)} so‘m"
        else:
            return await cb.answer()

    await cb.message.answer(txt, parse_mode="HTML", reply_markup=_kb())
    await cb.answer()


def _parse_amount(s: str) -> int:
    return tiyin(s.replace(" ", "").replace(",", "."))


@router.message(Command("kirim"))
async def kirim(msg: Message, command: CommandObject):
    m = _m(msg.from_user.id)
    role = _role(m, msg.from_user.id)
    if role not in ("super", "buxgalter", "admin"):
        return
    parts = (command.args or "").split()
    if len(parts) < 3:
        return await msg.answer("Namuna: <code>/kirim 199000 Tarix kurs Mijoz ismi</code>", parse_mode="HTML")
    try:
        fan = m.con.execute("SELECT id FROM subjects WHERE lower(name)=lower(?)", (parts[1],)).fetchone()
        tbc = m.con.execute("SELECT id FROM cash_accounts WHERE name='TBC'").fetchone()[0]
        eid = m.record_sale(sold_at=dt.date.today().isoformat(), cash_account_id=tbc, unit_price=_parse_amount(parts[0]),
                            subject_id=fan[0] if fan else None, product_type=parts[2].lower(),
                            product_name=parts[2], customer_name=" ".join(parts[3:]) or None, source="telegram",
                            auto_post=role in ("super", "buxgalter"))
        await msg.answer(f"✅ Kirim #{eid} saqlandi" + ("" if role in ("super", "buxgalter") else " (tasdiq kutmoqda)"))
    except (MoliyaError, ValueError) as e:
        await msg.answer(f"❌ {e}")


@router.message(Command("chiqim"))
async def chiqim(msg: Message, command: CommandObject):
    m = _m(msg.from_user.id)
    role = _role(m, msg.from_user.id)
    if role not in ("super", "buxgalter", "admin"):
        return
    parts = (command.args or "").split(maxsplit=2)
    if len(parts) < 2:
        return await msg.answer("Namuna: <code>/chiqim 240000 Claude izoh</code>", parse_mode="HTML")
    try:
        cat = m.con.execute("SELECT name FROM expense_categories WHERE lower(name)=lower(?)", (parts[1],)).fetchone()
        uzum = m.con.execute("SELECT id FROM cash_accounts WHERE name='Uzum Bank'").fetchone()[0]
        eid = m.record_expense(spent_at=dt.date.today().isoformat(), amount=_parse_amount(parts[0]),
                               title=parts[2] if len(parts) > 2 else parts[1], category=cat[0] if cat else "Boshqa xarajatlar",
                               cash_account_id=uzum, source="telegram", auto_post=role in ("super", "buxgalter"))
        await msg.answer(f"✅ Chiqim #{eid} saqlandi" + ("" if role in ("super", "buxgalter") else " (tasdiq kutmoqda)"))
    except (MoliyaError, ValueError) as e:
        await msg.answer(f"❌ {e}")


def _save_receipt(msg: Message, m: Moliya) -> int:
    fid = msg.photo[-1].file_id if msg.photo else (msg.document.file_id if msg.document else None)
    return I.add_receipt(m, chat_id=msg.chat.id, message_id=msg.message_id, sender_tg=msg.from_user.id,
                         sender_name=msg.from_user.full_name, file_id=fid, caption=msg.caption,
                         reply_text=(msg.reply_to_message.text or msg.reply_to_message.caption)
                         if msg.reply_to_message else None,
                         payer_partner_id=None)   # to‘lovchini admin tasdiqlashda aniq belgilaydi


def _moliya_xodimi(msg: Message) -> bool:
    """Faqat moliya xodimlari; boshqalarning xabari botning boshqa bo‘limlariga o‘tadi."""
    try:
        return bool(msg.from_user) and _role(_m(msg.from_user.id), msg.from_user.id) in ("super", "buxgalter", "admin")
    except Exception:  # noqa: BLE001
        return False


@router.message(F.chat.type == "private", (F.photo | F.document), F.caption.contains("#chek"), _moliya_xodimi)
async def chek_shaxsiy(msg: Message):
    m = _m(msg.from_user.id)
    rid = _save_receipt(msg, m)
    r = m.con.execute("SELECT amount, paid_at FROM receipts WHERE id=?", (rid,)).fetchone()
    await msg.answer(f"🧾 Chek #{rid} loyiha sifatida saqlandi. Summa: {som(r[0]) if r[0] else 'aniqlanmadi'}, "
                     f"sana: {r[1] or 'aniqlanmadi'}. Panelda tasdiqlang.")


if CHEK_CHAT:
    @router.message(F.chat.id == CHEK_CHAT, (F.photo | F.document))
    async def chek_guruh(msg: Message):
        try:
            _save_receipt(msg, _m(msg.from_user.id))
        except Exception:  # noqa: BLE001 — guruhda jim ishlaydi
            log.exception("chek saqlanmadi")


async def sinxron_loop(interval: int = 600, bot: Bot = None):
    while True:
        try:
            def check_jobs():
                m = _m(None)
                with closing(m.con):
                    jobs.due_jobs(m, SRC)
            await asyncio.to_thread(check_jobs)
            if bot is not None:
                m = _m(None)
                with closing(m.con):
                    await jobs.notify_failures(m, bot.send_message)
        except Exception:
            log.exception("moliya sinxron xatosi")
        await asyncio.sleep(interval)


@router.startup()
async def start_finance_jobs(bot: Bot):
    task = getattr(router, "finance_task", None)
    if task is None or task.done():
        router.finance_task = asyncio.create_task(sinxron_loop(bot=bot))


@router.shutdown()
async def stop_finance_jobs():
    task = getattr(router, "finance_task", None)
    if task:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
