# -*- coding: utf-8 -*-
"""«Davom ettirish» — o'quvchi qaytganda QAYERDAN davom etishi.

MUAMMO (PROMPT 6, §10–11). Botga qaytgan o'quvchi har safar «Salom» va
bosh menyuni ko'rardi: kecha qaysi mavzuda to'xtagani, qaysi takror
kutayotgani ekranda yo'q edi — «endi qayerga bosaman?» degan savol
o'quvchiga qolardi. Mini ilovada esa bosh sahifa `adaptiv.keyingi_mavzu`
ga tayanardi va botdagidan boshqa narsani ko'rsatishi mumkin edi.

YECHIM. Bitta, DETERMINISTIK tanlov — bot ham, mini ilova ham shu
funksiyani chaqiradi. Ustuvorlik:

    1. sessiya  — tugallanmagan test sessiyasi (faqat botda: FSM);
    2. qayta    — yaqinda ishlangan, lekin o'zlashtirilmagan mavzu
                  (tarixda: yaqinda ishlangan mavzu — 80% qulfi yo'q);
    3. takror   — muddati kelgan takror;
    4. keyingi  — tavsiya etilgan keyingi mavzu;
    5. bosh     — fan bosh sahifasi (hammasi tugagan / kontent yo'q).

Tasodif yo'q: bir xil holatda har doim bir xil natija. Hamma so'rov
JORIY FAN bilan cheklanadi — matematika holati fizikaga aralashmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select

from bot.database import Topic, User, UserTopicProgress

# Botdagi test sessiyasi holati (`bot.states.JourneyFlow.in_test`).
# Satr bo'lib turadi: xizmat handler modullarini import qilmasin.
SESSIYA_HOLATI = "JourneyFlow:in_test"

# «Yaqinda» — shu kun ichida ishlangan mavzu qaytarib taklif qilinadi.
# Undan eski mavzu «to'xtagan joy» emas: o'quvchi uni allaqachon
# tashlab ketgan va tavsiya (4-band) foydaliroq.
YAQIN_KUN = 14

# Kunlik norma bilan ishlaydigan fanlar (80% qulfi yo'q).
KUNLIK_FANLAR = frozenset({"history"})

TZ = timedelta(hours=5)          # Toshkent — kun chegarasi shu bo'yicha


def fan_turi(fan) -> str:
    """`mastery` (80% bilan mavzu yopiladi) yoki `daily` (kunlik 100 ta)."""
    kod = fan if isinstance(fan, str) else (getattr(fan, "code", "") or "")
    return "daily" if kod in KUNLIK_FANLAR else "mastery"


def kun_boshi_utc(hozir: Optional[datetime] = None) -> datetime:
    """Toshkent vaqtida bugungi kun boshi — UTC da."""
    hozir = hozir or datetime.utcnow()
    mahalliy = hozir + TZ
    return mahalliy.replace(hour=0, minute=0, second=0, microsecond=0) - TZ


def vaqt_matni(vaqt: Optional[datetime], hozir: Optional[datetime] = None) -> str:
    """«bugun» / «kecha» / «3 kun oldin» — Toshkent kuni bo'yicha."""
    if vaqt is None:
        return ""
    hozir = hozir or datetime.utcnow()
    farq = ((hozir + TZ).date() - (vaqt + TZ).date()).days
    if farq <= 0:
        return "bugun"
    if farq == 1:
        return "kecha"
    return f"{farq} kun oldin"


async def bugungi_hisob(session, user: User, fan_id: int,
                        hozir: Optional[datetime] = None) -> dict:
    """Bugun (Toshkent kuni) shu FANDA nechta javob, nechtasi to'g'ri.

    Bot ham, mini ilova ham shu hisobni ko'rsatadi — ikki joyda ikki
    xil raqam chiqmasin.
    """
    from sqlalchemy import case, func

    from bot.database import TestAttempt, Topic

    togri = case((TestAttempt.is_correct.is_(True), 1), else_=0)
    soni, togri_soni = (await session.execute(
        select(func.count(TestAttempt.id), func.coalesce(func.sum(togri), 0))
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.user_id == user.id, Topic.subject_id == fan_id,
               TestAttempt.attempted_at >= kun_boshi_utc(hozir))
    )).one()
    return {"javob": int(soni or 0), "togri": int(togri_soni or 0)}


@dataclass
class Davom:
    turi: str                              # sessiya | qayta | takror | keyingi | bosh
    fan_id: int
    fan_kodi: str = ""
    fan_nomi: str = ""
    topic_id: Optional[int] = None
    mavzu: str = ""
    foiz: Optional[int] = None             # mavzudagi umumiy natija
    oxirgi_vaqt: Optional[datetime] = None
    savol_qoldi: int = 0                   # faqat `sessiya`
    takror_soni: int = 0                   # muddati kelgan takrorlar
    qoshimcha: dict = field(default_factory=dict)

    @property
    def fan_turi(self) -> str:
        return fan_turi(self.fan_kodi)

    def json(self, hozir: Optional[datetime] = None) -> dict:
        return {
            "turi": self.turi,
            "fan_id": self.fan_id,
            "fan_turi": self.fan_turi,
            "topic_id": self.topic_id,
            "mavzu": self.mavzu,
            "foiz": self.foiz,
            "vaqt": vaqt_matni(self.oxirgi_vaqt, hozir),
            "savol_qoldi": self.savol_qoldi,
            "takror_soni": self.takror_soni,
        }


def _sessiya_qoldigi(holat: Optional[str], data: Optional[dict]) -> tuple[Optional[int], int]:
    """FSM dan tugallanmagan test: (topic_id, qolgan savol)."""
    if holat != SESSIYA_HOLATI or not data:
        return None, 0
    ids = data.get("jrn_test_ids") or []
    indeks = int(data.get("jrn_index") or 0)
    mavzu = data.get("jrn_topic_id")
    if not mavzu or indeks >= len(ids):
        return None, 0
    return int(mavzu), len(ids) - indeks


async def aniqla(session, user: User, *, fsm_holat: Optional[str] = None,
                 fsm_data: Optional[dict] = None,
                 hozir: Optional[datetime] = None) -> Davom:
    """O'quvchi uchun keyingi qadam — ustuvorlik moduldagi izohda.

    QAROR BU YERDA EMAS. U `bot/services/oquv/davom.py` da — bot va
    Mini App AYNAN bir xil javob olishi uchun yagona manba. Bu
    funksiya faqat ikki ish qiladi:

      1. botdagi TUGALLANMAGAN FSM sessiyasini tekshiradi (u faqat
         botda bor va uni davom ettirish mumkin);
      2. kanonik qarorni ekran tushunadigan shaklga o'giradi.
    """
    from bot.services.oquv import davom as qaror
    from bot.services.oquv.subject import joriy_fan

    hozir = hozir or datetime.utcnow()
    fan = await joriy_fan(session, user)
    fan_id = fan.id if fan is not None else (getattr(user, "current_subject_id", None) or 1)
    asos = dict(fan_id=fan_id, fan_kodi=getattr(fan, "code", "") or "",
                fan_nomi=getattr(fan, "name_uz_lat", "") or "")

    async def _mavzu(tid: Optional[int]) -> Optional[Topic]:
        if not tid:
            return None
        return (await session.execute(
            select(Topic).where(Topic.id == tid, Topic.subject_id == fan_id)
        )).scalar_one_or_none()

    # 1) Tugallanmagan sessiya (bot FSM) — tiklash mumkin bo'lgan yagona holat
    sid, qoldi = _sessiya_qoldigi(fsm_holat, fsm_data)
    if sid:
        mavzu = await _mavzu(sid)
        if mavzu is not None:
            return Davom(turi="sessiya", topic_id=mavzu.id, mavzu=mavzu.name_uz_lat,
                         savol_qoldi=qoldi, **asos)

    try:
        k = await qaror.davom_konteksti(session, user, fan_id, hozir)
    except Exception:
        k = None
    if k is None:
        return Davom(turi="bosh", **asos)

    # Kanonik takror ro'yxati — kartada «bugun jami N ta» deb ko'rsatiladi.
    try:
        from bot.services.oquv import takrorlash as T

        asos["takror_soni"] = len(
            await T.muddati_kelgan_mavzular(session, user.id, fan_id, hozir))
    except Exception:
        asos["takror_soni"] = 0

    mavzu = await _mavzu(k.topic_id)
    nomi = k.topic_nomi or (mavzu.name_uz_lat if mavzu is not None else "")

    if k.turi == qaror.TAKROR:
        return Davom(turi="takror", topic_id=k.topic_id, mavzu=nomi,
                     foiz=k.oxirgi_ball, oxirgi_vaqt=k.vaqt, **asos)
    if k.turi == qaror.KEYINGI_MAVZU:
        return Davom(turi="keyingi", topic_id=k.topic_id, mavzu=nomi, **asos)
    if mavzu is None:
        # Mavzu o'chirilgan / boshqa fanga ko'chgan — xavfsiz zaxira.
        return Davom(turi="bosh", **asos)
    return Davom(turi="qayta", topic_id=mavzu.id, mavzu=nomi,
                 foiz=k.oxirgi_ball, oxirgi_vaqt=k.vaqt, **asos)
