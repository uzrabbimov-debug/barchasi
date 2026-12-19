"""Kanal postidagi «Shu mavzu bo'yicha savollar davom etadi» tugmasi.

Havola: t.me/uzzehn_bot?start=mavzu_<topic_id>  (yoki mavzu_<topic_id>_<manba>)
- Tanishuvdan o'tgan o'quvchi: fani shu mavzu faniga o'tadi va to'g'ri
  shu mavzu ekrani ochiladi.
- Yangi odam: odatiy tanishuv, lekin reklama havolasidagi kabi shu fan
  oldindan tanlanadi (daraja testi shu fandan).
27.11.2026
"""
import re

from aiogram import Router, F
from aiogram.filters import CommandStart, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy import select

from bot.database import User, Topic, Subject

router = Router(name="mavzu_havola")

_RE = re.compile(r"^mavzu_(\d{1,7})(?:_[a-z0-9]{1,20})?$")
_FAN = {"history": "tarix", "physics": "fizika", "geography": "geografiya",
        "biology": "biologiya", "math": "matematika", "math_sert": "matematika"}


@router.message(CommandStart(deep_link=True, magic=F.args.regexp(_RE.pattern)))
async def mavzu_havola(message: Message, command: CommandObject, state: FSMContext,
                       session, user: User):
    topic_id = int(_RE.match(command.args).group(1))
    row = (await session.execute(
        select(Topic.id, Topic.subject_id, Subject.code)
        .join(Subject, Subject.id == Topic.subject_id)
        .where(Topic.id == topic_id))).first()

    from bot.handlers import common
    if not row:
        await common.cmd_start(message, CommandObject(prefix="/", command="start", args=None),
                               state, session, user)
        return
    _, subject_id, subj_code = row

    if not user.onboarded:
        fan = _FAN.get(subj_code)
        args = f"src_tga_{fan}_{topic_id}" if fan else None
        await common.cmd_start(message, CommandObject(prefix="/", command="start", args=args),
                               state, session, user)
        return

    await state.clear()
    if user.current_subject_id != subject_id or not getattr(user, "fan_tanlandi", False):
        user.current_subject_id = subject_id
        user.fan_tanlandi = True
        await session.commit()

    from bot.handlers.oquv.journey import _mavzu_ekrani
    await _mavzu_ekrani(message, session, user, topic_id)
