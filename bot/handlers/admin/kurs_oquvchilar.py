# -*- coding: utf-8 -*-
"""🎓 Kurs o'quvchilari — har fanda kim o'qiyapti va kimning muddati qachon tugaydi.

KIM NIMANI KO'RADI
  admin / bosh admin      barcha fanlar (+ «fan belgilanmagan» obunalar)
  o'qituvchi (mutaxassis, video admin, staff_subject_permissions.can_view_students)
                          faqat o'ziga biriktirilgan fan(lar)
  Telefon raqam faqat adminga ko'rinadi (ekranda ham, Excel'da ham).

MA'LUMOT MANBASI (bot ruxsati qayerdan tekshirsa, o'sha yerdan)
  1. user_subject_subscriptions  (status='active', ends_at > hozir)
  2. users.premium_until + premium_subject_id  (eski maydonlar)
  Bir odam bir fanda ikki manbada bo'lsa — eng kech tugash sanasi olinadi
  (kurs_guruh.faol_obunalar bilan bir xil qoida).
  Qo'shimcha: botga ulanmagan kurs xaridorlari (sales.user_id bo'sh) Excel'da
  alohida varaqda — ularning tugash sanasi bazada yo'q.
"""
from __future__ import annotations

import io
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from html import escape as _esc


def _h(s) -> str:
    return _esc(str(s), quote=False)
from typing import Optional

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (BufferedInputFile, CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import text

from bot.database import User
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router(name="kurs_oquvchilar")

TUGMA = "🎓 Kurs o'quvchilari"
TZ = timedelta(hours=5)          # Toshkent vaqti
SAHIFA = 25
YAQIN_KUN = 7
OY_KUN = 30
TUGAGAN_KUN = 30                 # «yaqinda tugaganlar» oynasi
FANSIZ = 0                       # premium_subject_id bo'sh obunalar


# ─────────────────────────── huquq ───────────────────────────

async def ruxsat_fanlari(session, user: User) -> Optional[set[int]]:
    """None — barcha fanlar; bo'sh to'plam — huquq yo'q."""
    if rollar.admin_mi(user):
        return None
    fanlar: set[int] = set()
    r = rollar.rol(user)
    if r in (rollar.MUTAXASSIS, rollar.VIDEO):
        sid = getattr(user, "role_subject_id", None)
        if sid:
            fanlar.add(int(sid))
        elif r == rollar.MUTAXASSIS:
            return None          # fanga biriktirilmagan umumiy mutaxassis — loyiha qoidasi bo'yicha hamma fan
    try:
        from bot.services.sotuv import huquq
        h = await huquq.yukla(session, user)
        qo = h.fanlari("can_view_students")
        if qo is None and h.xodimmi:
            return None
        if qo:
            fanlar |= set(qo)
    except Exception:
        log.exception("huquq o'qilmadi")
    return fanlar


def _adminmi(user: User) -> bool:
    return rollar.admin_mi(user)


# ─────────────────────────── ma'lumot ───────────────────────────

@dataclass
class Qator:
    fan_id: int
    user_id: Optional[int]
    tg_id: Optional[int]
    ism: str
    username: str
    telefon: str
    boshlangan: Optional[datetime]
    tugaydi: datetime
    manba: str

    @property
    def qolgan(self) -> int:
        return (self.tugaydi.date() - datetime.utcnow().date()).days if self.tugaydi else 0


def _dt(v) -> Optional[datetime]:
    if v is None or isinstance(v, datetime):
        return v
    s = str(v).replace("Z", "").replace("T", " ")
    for f in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def _mahalliy(dt: Optional[datetime]) -> Optional[datetime]:
    return dt + TZ if dt else None


def _sana(dt: Optional[datetime]) -> str:
    d = _mahalliy(dt)
    return d.strftime("%d.%m.%Y") if d else "—"


async def fanlar_nomi(session) -> dict[int, str]:
    rows = (await session.execute(text(
        'select id, name_uz_lat from subjects order by "order"'))).all()
    d = {int(i): n for i, n in rows}
    d[FANSIZ] = "Fan belgilanmagan"
    return d


async def royxat(session, fanlar: Optional[set[int]], *, tugaganlar: bool = False) -> list[Qator]:
    """Faol (yoki tugaganlar=True bo'lsa — oxirgi 30 kunda tugagan) kurs o'quvchilari."""
    hozir = datetime.utcnow()
    dan = hozir - timedelta(days=TUGAGAN_KUN)
    birlash: dict[tuple[int, int], dict] = {}

    for sid, uid, cid, bosh, tug, manba in (await session.execute(text(
            "select subject_id, user_id, customer_id, starts_at, ends_at, source "
            "from user_subject_subscriptions where status in ('active','expired')"))).all():
        tug = _dt(tug)
        if not tug:
            continue
        if tugaganlar:
            if not (dan <= tug <= hozir):
                continue
        elif tug <= hozir:
            continue
        kalit = (int(sid), int(uid) if uid else -int(cid or 0))
        eski = birlash.get(kalit)
        if eski is None or tug > eski["tug"]:
            birlash[kalit] = {"uid": uid, "cid": cid, "bosh": _dt(bosh), "tug": tug,
                              "manba": "obuna" if manba != "legacy_premium" else "premium"}

    for uid, sid, tug in (await session.execute(text(
            "select id, premium_subject_id, premium_until from users "
            "where premium_until is not null"))).all():
        tug = _dt(tug)
        if not tug:
            continue
        if tugaganlar:
            if not (dan <= tug <= hozir):
                continue
        elif tug <= hozir:
            continue
        kalit = (int(sid) if sid else FANSIZ, int(uid))
        eski = birlash.get(kalit)
        if eski is None or tug > eski["tug"]:
            birlash[kalit] = {"uid": uid, "cid": None, "bosh": eski["bosh"] if eski else None,
                              "tug": tug, "manba": "premium"}

    if tugaganlar:   # hozir yangilangan bo'lsa — tugaganlar ro'yxatida turmasin
        faol_kalit = {(q.fan_id, q.user_id) for q in await royxat(session, None)}
        birlash = {k: v for k, v in birlash.items() if (k[0], v["uid"]) not in faol_kalit}

    if fanlar is not None:
        birlash = {k: v for k, v in birlash.items() if k[0] in fanlar}
    if not birlash:
        return []

    uidlar = {v["uid"] for v in birlash.values() if v["uid"]}
    users: dict[int, tuple] = {}
    mijoz_u: dict[int, tuple] = {}
    if uidlar:
        ids = ",".join(str(int(u)) for u in uidlar)
        for r in (await session.execute(text(
                f"select id, tg_user_id, first_name, tg_username, phone from users where id in ({ids})"))).all():
            users[int(r[0])] = r
        for r in (await session.execute(text(
                f"select user_id, first_name, last_name, phone from customers "
                f"where user_id in ({ids}) order by id"))).all():
            mijoz_u[int(r[0])] = r
    cidlar = {v["cid"] for v in birlash.values() if v["cid"]}
    mijoz_c: dict[int, tuple] = {}
    if cidlar:
        ids = ",".join(str(int(c)) for c in cidlar)
        for r in (await session.execute(text(
                f"select id, first_name, last_name, phone from customers where id in ({ids})"))).all():
            mijoz_c[int(r[0])] = r

    natija: list[Qator] = []
    for (sid, _), v in birlash.items():
        uid = v["uid"]
        u = users.get(int(uid)) if uid else None
        m = mijoz_u.get(int(uid)) if uid else mijoz_c.get(int(v["cid"] or 0))
        ism = " ".join(x for x in ((m[1], m[2]) if m else ()) if x).strip() or (u[2] if u and u[2] else "") or "—"
        tel = (m[3] if m and m[3] else "") or (u[4] if u and u[4] else "")
        natija.append(Qator(
            fan_id=sid, user_id=int(uid) if uid else None, tg_id=int(u[1]) if u else None,
            ism=ism, username=f"@{u[3]}" if u and u[3] else "", telefon=tel or "",
            boshlangan=v["bosh"], tugaydi=v["tug"], manba=v["manba"]))
    natija.sort(key=lambda q: (q.tugaydi, q.ism))
    return natija


async def ulanmaganlar(session, fanlar: Optional[set[int]]) -> list[tuple]:
    """Botga ulanmagan kurs xaridorlari (tugash sanasi bazada yo'q)."""
    rows = (await session.execute(text(
        "select s.subject_id, c.first_name, c.last_name, c.phone, s.product_name, s.amount_paid, s.created_at "
        "from sales s join customers c on c.id = s.customer_id "
        "where s.product='kurs' and s.payment_status='paid' and s.user_id is null "
        "and (c.user_id is null) order by s.created_at desc"))).all()
    return [r for r in rows if fanlar is None or int(r[0]) in fanlar]


# ─────────────────────────── ekranlar ───────────────────────────

def _belgi(q: Qator) -> str:
    return "🔴" if q.qolgan <= YAQIN_KUN else ("🟡" if q.qolgan <= OY_KUN else "🟢")


async def _xulosa(session, user: User) -> tuple[str, InlineKeyboardMarkup]:
    fanlar = await ruxsat_fanlari(session, user)
    nomlar = await fanlar_nomi(session)
    faol = await royxat(session, fanlar)
    tugagan = await royxat(session, fanlar, tugaganlar=True)
    korinadigan = sorted({q.fan_id for q in faol} | {q.fan_id for q in tugagan} | (fanlar or set()),
                         key=lambda s: (s == FANSIZ, s))
    if fanlar is None:
        aktiv = [int(r[0]) for r in (await session.execute(text(
            "select id from subjects where is_active=1"))).all()]
        korinadigan = sorted(set(korinadigan) | set(aktiv), key=lambda s: (s == FANSIZ, s))
    satr = ["🎓 <b>KURS O'QUVCHILARI</b>",
            f"<i>{(datetime.utcnow() + TZ).strftime('%d.%m.%Y %H:%M')} holatiga</i>\n"]
    tugma = []
    jami = 0
    for sid in korinadigan:
        f = [q for q in faol if q.fan_id == sid]
        t = [q for q in tugagan if q.fan_id == sid]
        if sid == FANSIZ and not f:
            continue
        yaqin = sum(1 for q in f if q.qolgan <= YAQIN_KUN)
        oy = sum(1 for q in f if YAQIN_KUN < q.qolgan <= OY_KUN)
        jami += len(f)
        satr.append(f"<b>{_h(nomlar.get(sid, str(sid)))}</b> — <b>{len(f)}</b> ta o'qiyapti\n"
                    f"   🔴 7 kunda tugaydi: {yaqin} · 🟡 30 kunda: {oy} · ⚪ yaqinda tugagan: {len(t)}")
        tugma.append([InlineKeyboardButton(text=f"{nomlar.get(sid, sid)} · {len(f)}", callback_data=f"ko:f:{sid}:0")])
    if fanlar is not None and not fanlar:
        satr.append("Sizga hali fan biriktirilmagan. Bosh adminga murojaat qiling.")
    else:
        satr.append(f"\nJami faol: <b>{jami}</b>")
        tugma.append([InlineKeyboardButton(text="📥 Excel — hammasi", callback_data="ko:x:all")])
    tugma.append([InlineKeyboardButton(text="🔄 Yangilash", callback_data="ko:bosh")])
    return "\n".join(satr), InlineKeyboardMarkup(inline_keyboard=tugma)


async def _fan_ekrani(session, user: User, sid: int, sahifa: int) -> tuple[str, InlineKeyboardMarkup]:
    nomlar = await fanlar_nomi(session)
    faol = [q for q in await royxat(session, {sid}) if q.fan_id == sid]
    tugagan = [q for q in await royxat(session, {sid}, tugaganlar=True) if q.fan_id == sid]
    admin = _adminmi(user)
    jami_sah = max(1, (len(faol) + SAHIFA - 1) // SAHIFA)
    sahifa = max(0, min(sahifa, jami_sah - 1))
    satr = [f"🎓 <b>{_h(nomlar.get(sid, str(sid)))}</b> — {len(faol)} ta o'qiyapti",
            "<i>Tugash sanasi bo'yicha: eng yaqini tepada</i>\n"]
    if not faol:
        satr.append("Hozir faol o'quvchi yo'q.")
    for i, q in enumerate(faol[sahifa * SAHIFA:(sahifa + 1) * SAHIFA], start=sahifa * SAHIFA + 1):
        qo = f"{q.qolgan} kun" if q.qolgan > 0 else "bugun"
        qism = [f"{i}. {_belgi(q)} <b>{_h(q.ism)}</b>"]
        if q.username:
            qism.append(_h(q.username))
        if admin and q.telefon:
            qism.append(_h(q.telefon))
        satr.append(" · ".join(qism) + f"\n     tugaydi: <b>{_sana(q.tugaydi)}</b> ({qo})")
    if tugagan and sahifa == jami_sah - 1:
        satr.append(f"\n⚪ <b>Oxirgi {TUGAGAN_KUN} kunda tugaganlar — {len(tugagan)} ta</b>")
        for q in tugagan[-10:][::-1]:
            satr.append(f"• {_h(q.ism)} {_h(q.username)} — {_sana(q.tugaydi)}")
        if len(tugagan) > 10:
            satr.append("… to'liq ro'yxat Excel'da")
    satr.append("\n🔴 7 kun ichida · 🟡 30 kun ichida · 🟢 30 kundan ko'p")
    nav = []
    if sahifa > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"ko:f:{sid}:{sahifa - 1}"))
    if jami_sah > 1:
        nav.append(InlineKeyboardButton(text=f"{sahifa + 1}/{jami_sah}", callback_data="ko:noop"))
    if sahifa < jami_sah - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"ko:f:{sid}:{sahifa + 1}"))
    tugma = [nav] if nav else []
    tugma.append([InlineKeyboardButton(text="📥 Excel — shu fan", callback_data=f"ko:x:{sid}")])
    tugma.append([InlineKeyboardButton(text="⬅️ Fanlar", callback_data="ko:bosh")])
    return "\n".join(satr), InlineKeyboardMarkup(inline_keyboard=tugma)


# ─────────────────────────── Excel ───────────────────────────

async def excel(session, user: User, fanlar: Optional[set[int]]) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    admin = _adminmi(user)
    nomlar = await fanlar_nomi(session)
    faol = await royxat(session, fanlar)
    tugagan = await royxat(session, fanlar, tugaganlar=True)

    wb = Workbook()
    navy = PatternFill("solid", fgColor="0C112F")
    qizil = PatternFill("solid", fgColor="FDE2E1")
    sariq = PatternFill("solid", fgColor="FFF4CC")
    ingichka = Side(style="thin", color="D5DCE6")
    chegara = Border(left=ingichka, right=ingichka, top=ingichka, bottom=ingichka)

    def sarlavha(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for i, w in enumerate(kengliklar, 1):
            c = ws.cell(row=ws.max_row, column=i)
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = f"A{ws.max_row + 1}"

    def yop(ws, bosh_qator):
        if ws.max_row > bosh_qator:
            ws.auto_filter.ref = f"A{bosh_qator}:{get_column_letter(ws.max_column)}{ws.max_row}"
        for row in ws.iter_rows(min_row=bosh_qator, max_row=ws.max_row):
            for c in row:
                c.border = chegara

    # 1) Xulosa
    ws = wb.active
    ws.title = "Xulosa"
    ws.append([f"Kurs o'quvchilari — {(datetime.utcnow() + TZ).strftime('%d.%m.%Y %H:%M')} holatiga"])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([])
    sarlavha(ws, ["Fan", "Faol o'quvchilar", "7 kunda tugaydi", "30 kunda tugaydi",
                  f"Oxirgi {TUGAGAN_KUN} kunda tugagan"], [28, 18, 18, 18, 22])
    for sid in sorted({q.fan_id for q in faol} | {q.fan_id for q in tugagan}, key=lambda s: (s == FANSIZ, s)):
        f = [q for q in faol if q.fan_id == sid]
        ws.append([nomlar.get(sid, str(sid)), len(f),
                   sum(1 for q in f if q.qolgan <= YAQIN_KUN),
                   sum(1 for q in f if YAQIN_KUN < q.qolgan <= OY_KUN),
                   sum(1 for q in tugagan if q.fan_id == sid)])
    ws.append(["Jami", len(faol), sum(1 for q in faol if q.qolgan <= YAQIN_KUN),
               sum(1 for q in faol if YAQIN_KUN < q.qolgan <= OY_KUN), len(tugagan)])
    for c in ws[ws.max_row]:
        c.font = Font(bold=True)
    yop(ws, 3)

    ustun = ["№", "Fan", "Ism familiya", "Username", "Telegram ID"]
    keng = [5, 22, 30, 20, 15]
    if admin:
        ustun.append("Telefon"); keng.append(18)
    ustun += ["Boshlangan", "Tugaydi", "Qolgan kun", "Holat"]
    keng += [13, 13, 11, 16]

    def qator(q: Qator, n: int, tugaganmi: bool):
        r = [n, nomlar.get(q.fan_id, str(q.fan_id)), q.ism, q.username, q.tg_id or ""]
        if admin:
            r.append(q.telefon)
        r += [_mahalliy(q.boshlangan).date() if q.boshlangan else "",
              _mahalliy(q.tugaydi).date(),
              q.qolgan,
              "Tugagan" if tugaganmi else ("7 kun ichida" if q.qolgan <= YAQIN_KUN
                                            else ("30 kun ichida" if q.qolgan <= OY_KUN else "Faol"))]
        return r

    def sana_format(ws):
        b = ustun.index("Boshlangan") + 1
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=b, max_col=b + 1):
            for c in row:
                c.number_format = "DD.MM.YYYY"

    # 2) Faol o'quvchilar (hammasi bitta varaqda)
    ws = wb.create_sheet("Faol o'quvchilar")
    sarlavha(ws, ustun, keng)
    for n, q in enumerate(faol, 1):
        ws.append(qator(q, n, False))
        if q.qolgan <= YAQIN_KUN:
            for c in ws[ws.max_row]:
                c.fill = qizil
        elif q.qolgan <= OY_KUN:
            for c in ws[ws.max_row]:
                c.fill = sariq
    sana_format(ws); yop(ws, 1)

    # 3) Har fan alohida varaq (bir nechta fan bo'lsa)
    fan_idlar = sorted({q.fan_id for q in faol}, key=lambda s: (s == FANSIZ, s))
    if len(fan_idlar) > 1:
        for sid in fan_idlar:
            nom = nomlar.get(sid, str(sid))[:28].replace("/", "-")
            ws = wb.create_sheet(nom)
            sarlavha(ws, ustun, keng)
            for n, q in enumerate([q for q in faol if q.fan_id == sid], 1):
                ws.append(qator(q, n, False))
                if q.qolgan <= YAQIN_KUN:
                    for c in ws[ws.max_row]:
                        c.fill = qizil
            sana_format(ws); yop(ws, 1)

    # 4) Yaqinda tugaganlar
    ws = wb.create_sheet("Yaqinda tugagan")
    sarlavha(ws, ustun, keng)
    for n, q in enumerate(sorted(tugagan, key=lambda q: q.tugaydi, reverse=True), 1):
        ws.append(qator(q, n, True))
    sana_format(ws); yop(ws, 1)

    # 5) Botga ulanmagan kurs xaridorlari (faqat admin)
    if admin:
        ul = await ulanmaganlar(session, fanlar)
        if ul:
            ws = wb.create_sheet("Botga ulanmagan")
            ws.append(["Bu xaridorlar botga ulanmagan: tugash sanasi bazada yo'q. "
                       "Ularni botga ulash uchun sotuv panelidan Telegram ID biriktiring."])
            ws["A1"].font = Font(italic=True, color="7A4B00")
            sarlavha(ws, ["Fan", "Ism familiya", "Telefon", "Mahsulot", "To'langan (so'm)", "Sotuv sanasi"],
                     [22, 30, 18, 40, 16, 14])
            for sid, a, b, tel, prod, summa, sana in ul:
                ws.append([nomlar.get(int(sid), sid), f"{a or ''} {b or ''}".strip(), tel or "", prod or "",
                           int(summa or 0), _mahalliy(_dt(sana)).date() if _dt(sana) else ""])
                ws.cell(row=ws.max_row, column=5).number_format = "#,##0"
                ws.cell(row=ws.max_row, column=6).number_format = "DD.MM.YYYY"
            yop(ws, 2)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ─────────────────────────── handlerlar ───────────────────────────

async def _kira_oladimi(session, user: User) -> bool:
    f = await ruxsat_fanlari(session, user)
    return f is None or bool(f)


@router.message(Command("kurs_oquvchilar"))
@router.message(F.text == TUGMA)
async def cmd_kurs_oquvchilar(message: Message, session, user: User):
    if not await _kira_oladimi(session, user):
        return await message.answer("Bu bo'lim faqat admin va o'qituvchilar uchun.")
    matn, kb = await _xulosa(session, user)
    await message.answer(matn, reply_markup=kb)


@router.callback_query(F.data.startswith("ko:"))
async def cb_kurs_oquvchilar(callback: CallbackQuery, session, user: User):
    fanlar = await ruxsat_fanlari(session, user)
    if fanlar is not None and not fanlar:
        return await callback.answer("Ruxsat yo'q", show_alert=True)
    q = callback.data.split(":")
    if q[1] == "noop":
        return await callback.answer()
    if q[1] == "bosh":
        matn, kb = await _xulosa(session, user)
    elif q[1] == "f":
        sid, sah = int(q[2]), int(q[3])
        if fanlar is not None and sid not in fanlar:
            return await callback.answer("Bu fan sizga biriktirilmagan", show_alert=True)
        matn, kb = await _fan_ekrani(session, user, sid, sah)
    elif q[1] == "x":
        if q[2] == "all":
            tanlov = fanlar
            nom = "hammasi"
        else:
            sid = int(q[2])
            if fanlar is not None and sid not in fanlar:
                return await callback.answer("Bu fan sizga biriktirilmagan", show_alert=True)
            tanlov = {sid}
            nom = (await fanlar_nomi(session)).get(sid, str(sid)).split(" ")[0].lower()
        await callback.answer("Excel tayyorlanmoqda…")
        fayl = await excel(session, user, tanlov)
        sana = (datetime.utcnow() + TZ).strftime("%Y-%m-%d")
        await callback.message.answer_document(
            BufferedInputFile(fayl, filename=f"kurs_oquvchilari_{nom}_{sana}.xlsx"),
            caption="📥 Kurs o'quvchilari ro'yxati. Qizil — 7 kun ichida, sariq — 30 kun ichida tugaydi.")
        return
    else:
        return await callback.answer()
    try:
        await callback.message.edit_text(matn, reply_markup=kb)
    except Exception:
        await callback.message.answer(matn, reply_markup=kb)
    await callback.answer()
