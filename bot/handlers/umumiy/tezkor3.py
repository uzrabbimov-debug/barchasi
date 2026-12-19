"""⚡ Tezkor 3 savol — yangi odam fan tanlashdan oldin (12.12.2026).

Muzey kanalidan kelgan 14 kishidan 8 tasi fan tanlash ekranida to'xtab
qolgan edi. Endi /start dan keyin (reklama havolasi fan aytmagan bo'lsa)
darhol 3 ta aralash savol beriladi, keyin fan so'raladi. Fan tanlangach
odatdagidek o'sha fandan birinchi savol keladi.
Javoblar test bazasiga yozilmaydi — bu faqat tanishuv.
"""
from html import escape

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton as IKB,
                           InlineKeyboardMarkup as IKM, Message)

router = Router(name="tezkor3")

HARF = "ABCD"
# (fan, savol, variantlar, to'g'ri indeks, izoh)
SAVOLLAR = [
    ("📜 Tarix", "Amir Temur davlatining poytaxti qaysi shahar bo‘lgan?",
     ["Buxoro", "Samarqand", "Xiva", "Toshkent"], 1,
     "Amir Temur Samarqandni poytaxt qilib, uni saltanatning eng obod shahriga aylantirgan."),
    ("🌍 Geografiya", "O‘zbekistonning eng baland nuqtasi — Hazrat Sulton cho‘qqisi qaysi tog‘ tizmasida joylashgan?",
     ["Turkiston tizmasi", "Chotqol tizmasi", "Hisor tizmasi", "Zarafshon tizmasi"], 2,
     "Hazrat Sulton cho‘qqisi (4 643 m) Hisor tizmasida, Surxondaryo viloyatida joylashgan."),
    ("⚡ Fizika", "Yer sirtida erkin tushish tezlanishi taxminan nechaga teng?",
     ["9,8 m/s²", "3·10⁸ m/s", "1,6·10⁻¹⁹ C", "6,67·10⁻¹¹ N·m²/kg²"], 0,
     "g ≈ 9,8 m/s². Qolganlari — yorug‘lik tezligi, elementar zaryad va gravitatsiya doimiysi."),
]


def _kb(i: int) -> IKM:
    var = SAVOLLAR[i][2]
    rows = [[IKB(text=f"{HARF[j]}) {v}", callback_data=f"tz3:{i}:{j}")] for j, v in enumerate(var)]
    if i == 0:
        rows.append([IKB(text="⏭ O‘tkazib yuborish — fanni tanlash", callback_data="tz3:skip")])
    return IKM(inline_keyboard=rows)


def _matn(i: int, oldin: str = "") -> str:
    fan, savol = SAVOLLAR[i][0], SAVOLLAR[i][1]
    return f"{oldin}<b>{i + 1}/3 · {fan}</b>\n\n{escape(savol)}"


async def boshla(message: Message, state: FSMContext) -> None:
    """cmd_start dan chaqiriladi (holat allaqachon Onboarding.fan)."""
    await state.update_data(tz3=[])
    await message.answer(
        "🧠 <b>UZZEHN</b> — Milliy sertifikat va DTMga tayyorlov boti\n\n"
        "⚡ Boshlashdan oldin <b>3 ta savol</b> — bir daqiqa ham ketmaydi. "
        "Javob bering, keyin o‘zingizga kerakli fanni tanlaysiz 👇")
    await message.answer(_matn(0), reply_markup=_kb(0))


async def _yakun(cb: CallbackQuery, state: FSMContext, session, ball) -> None:
    from bot.handlers.umumiy.common import fan_tugmalari
    from bot.states import Onboarding

    await state.set_state(Onboarding.fan)
    bosh = ""
    if ball is not None:
        baho = {3: "🔥 Zo‘r start!", 2: "👍 Yaxshi start!", 1: "💪 Boshlanishi bor!",
                0: "🙂 Hech gap emas — hamma shu yerdan boshlaydi."}[ball]
        bosh = f"<b>Natija: {ball}/3</b> — {baho}\n\n"
    await cb.message.answer(
        bosh + "👇 <b>Qaysi fan bo‘yicha tayyorlanasiz?</b>\n"
        "Tanlaysiz — o‘sha fandan birinchi savol darhol keladi.\n"
        "<i>Keyin «🔄 Fan» bilan o‘zgartirasiz.</i>",
        reply_markup=await fan_tugmalari(session))


@router.callback_query(F.data.startswith("tz3:"))
async def tz3_javob(callback: CallbackQuery, state: FSMContext, session, user) -> None:
    qism = callback.data.split(":")
    if qism[1] == "skip":
        await callback.answer()
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        await _yakun(callback, state, session, None)
        return
    try:
        i, j = int(qism[1]), int(qism[2])
        _, _, var, togri, izoh = SAVOLLAR[i]
    except (ValueError, IndexError):
        await callback.answer()
        return
    natija = list((await state.get_data()).get("tz3") or [])
    if len(natija) != i:          # eski tugma yoki ikki marta bosildi
        await callback.answer()
        return
    ok = j == togri
    natija.append(1 if ok else 0)
    await state.update_data(tz3=natija)
    await callback.answer("✅ To‘g‘ri!" if ok else "❌ Xato")
    fikr = ("✅ <b>To‘g‘ri!</b> " if ok else
            f"❌ To‘g‘ri javob: <b>{HARF[togri]}) {escape(var[togri])}</b>. ") + escape(izoh)
    if i + 1 < len(SAVOLLAR):
        await callback.message.edit_text(fikr + "\n\n" + _matn(i + 1), reply_markup=_kb(i + 1))
    else:
        await callback.message.edit_text(fikr)
        await _yakun(callback, state, session, sum(natija))
