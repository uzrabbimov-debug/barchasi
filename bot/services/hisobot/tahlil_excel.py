# -*- coding: utf-8 -*-
"""📤 Excel tahlil — bitta faylda barcha tahlil (👑 Admin panel).

MANBA — faqat mavjud jadvallar: `test_attempts`, `tests`, `topics`,
`user_topic_progress`, `user_skill_mastery`, `attempt_errors`,
`mock_attempts`, `sales`, `user_subject_subscriptions`, `lessons`.
Admin analytics v2 jadvallariga (`user_events`) TAYANMAYDI — ular
productionda hali yo'q.

HUQUQ — `huquq.py` bayroqlari, har biri o'z fanlari bo'yicha:
  can_export          tugmani bosish sharti
  can_view_students   o'quvchi / test / javob / savol / mavzu / mahorat / mock
  can_manage_sales    sotuv / obuna varaqlari va TO'LIQ telefon
  can_manage_content  kontent varag'i
Bosh admin — hammasi. Sotuv huquqi bo'lmagan fanda telefon maskalanadi.

«TEST» alohida jadvalda saqlanmaydi: bu bir mavzudagi ketma-ket javoblar;
mavzu almashsa yoki 30 daqiqa tanaffus bo'lsa — yangi test.

YASASH. Ma'lumot async o'qiladi, xlsx esa `asyncio.to_thread` da
yoziladi — katta faylda bot boshqa o'quvchilar uchun to'xtab qolmasin.
"""
from __future__ import annotations

import asyncio
import io
import logging
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy import and_, case, func, or_, select, text

from bot.database import (Lesson, MethodType, Subject, Subtopic, Test, TestAttempt, Topic, User,
                          UserTopicProgress)
from bot.services.oquv import kunlik_norma as KN

log = logging.getLogger(__name__)

TZ = timedelta(hours=5)                 # Toshkent
RUN_TANAFFUS = timedelta(minutes=30)
JAVOB_CHEGARA = 100_000                 # «Javoblar» varag'idagi eng ko'p qator
RANG_CHEGARA = 50_000                   # shundan ko'p qatorda ✅/❌ bo'yalmaydi

DAVRLAR = (("7", "7 kun", 7), ("30", "30 kun", 30), ("90", "90 kun", 90),
           ("hammasi", "Barchasi", None))
DAVR_NOMLARI = {kod: nom for kod, nom, _ in DAVRLAR}

SARLAVHA = PatternFill("solid", fgColor="DDEBF7")
YASHIL = PatternFill("solid", fgColor="C6EFCE")
QIZIL = PatternFill("solid", fgColor="FFC7CE")
SARIQ = PatternFill("solid", fgColor="FFEB9C")
MOCK_KUN_CHEGARA = 31                   # «Mock kunlik» jadvalidagi eng ko'p kun
QULF = "🔒"

# xlsx qabul qilmaydigan boshqaruv belgilari (PDF dan tushib qolganlari bor)
_YAROQSIZ = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


# ── huquq doirasi ─────────────────────────────────────────────────

@dataclass
class Doira:
    """`None` — barcha fanlar, bo'sh to'plam — huquq yo'q."""
    bosh: bool
    akademik: Optional[set] = field(default_factory=set)
    sotuv: Optional[set] = field(default_factory=set)
    kontent: Optional[set] = field(default_factory=set)


def bor(fanlar: Optional[set]) -> bool:
    return fanlar is None or bool(fanlar)


def ichida(fanlar: Optional[set], fan_id: Optional[int]) -> bool:
    return fanlar is None or (fan_id is not None and fan_id in fanlar)


async def eksport_mumkinmi(session, user) -> bool:
    from bot.services.sotuv import huquq as H

    h = await H.yukla(session, user)
    return bool(h.bosh_admin or h.qila_oladimi("can_export"))


async def doira(session, user) -> Doira:
    from bot.services.sotuv import huquq as H

    h = await H.yukla(session, user)
    if h.bosh_admin:
        return Doira(bosh=True, akademik=None, sotuv=None, kontent=None)
    return Doira(bosh=False, akademik=h.fanlari("can_view_students"),
                 sotuv=h.fanlari("can_manage_sales"), kontent=h.fanlari("can_manage_content"))


def _shart(ustun, fanlar: Optional[set]) -> list:
    return [] if fanlar is None else [ustun.in_(sorted(fanlar) or [-1])]


def varaq_nomlari(d: Doira) -> list[str]:
    nomlar = ["Xulosa"]
    if bor(d.akademik):
        nomlar += ["O'quvchilar", "Kunlik", "Testlar", "Javoblar", "Savollar tahlili", "Mavzular",
                   "Mahorat", "Mock kunlik", "Mock natijalari", "Mock xulosa"]
    if bor(d.kontent) and _kontent_doirasi(d) is not False:
        nomlar.append("Kontent")
    if bor(d.sotuv):
        nomlar += ["Sotuvlar", "Obunalar", "Fanlar kesimi", "Sotuv adminlari"]
    return nomlar


def _kontent_doirasi(d: Doira):
    """Alohida «Kontent» varag'i fanlari; `False` — kerak emas («Mavzular» qamraydi)."""
    if not bor(d.kontent) or d.akademik is None:
        return False
    if d.kontent is None:
        return None
    qolgan = d.kontent - (d.akademik or set())
    return qolgan if qolgan else False


# ── katak qiymati ─────────────────────────────────────────────────

def mahalliy(dt: Optional[datetime]):
    return dt + TZ if isinstance(dt, datetime) else dt


def katak(qiymat):
    if qiymat is None:
        return ""
    if isinstance(qiymat, bool):
        return "ha" if qiymat else "yo'q"
    if isinstance(qiymat, datetime):
        return qiymat.replace(microsecond=0)
    if isinstance(qiymat, str):
        s = _YAROQSIZ.sub("", qiymat)
        # Formula in'ektsiyasi: openpyxl «=» bilan boshlangan matnni FORMULA qilib
        # yozadi (ism, savol matni foydalanuvchidan keladi). «+998…» kabi qolganlari
        # xlsx ichida oddiy matn bo'lib qoladi — ular tegilmaydi.
        if s[:1] == "=":
            s = "'" + s
        return s[:32000]
    return qiymat


def maskala(telefon: Optional[str]) -> str:
    if not telefon:
        return ""
    raqam = re.sub(r"\D", "", telefon)
    if len(raqam) < 4:
        return "***"
    return f"+{raqam[:3]} ** *** ** {raqam[-2:]}"


def foiz(togri: int, jami: int) -> float:
    return round(100 * togri / jami, 1) if jami else 0.0


# ── varaq ─────────────────────────────────────────────────────────

@dataclass
class Varaq:
    nom: str
    ustunlar: list
    qatorlar: list = field(default_factory=list)
    natija_ustun: Optional[int] = None      # 0-asosli; ✅ yashil, ❌ qizil
    izoh: Optional[str] = None
    filtr: bool = True
    rang_dan: Optional[int] = None          # 0-asosli; shu ustundan oxirigacha ✅/⏳/❌ bo'yaladi


def yoz(varaqlar: list[Varaq]) -> bytes:
    """Sof funksiya — fon oqimida chaqiriladi."""
    wb = Workbook()
    wb.remove(wb.active)
    for v in varaqlar:
        ws = wb.create_sheet(v.nom[:31])
        bosh = 1
        if v.izoh:
            ws.append([katak(v.izoh)])
            ws.cell(row=1, column=1).font = Font(italic=True, color="666666")
            bosh = 2
        ws.append([katak(x) for x in v.ustunlar])
        for k in ws[bosh]:
            k.font = Font(bold=True)
            k.fill = SARLAVHA
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for q in v.qatorlar:
            ws.append([katak(x) for x in q])
        for i, sarlavha in enumerate(v.ustunlar, start=1):
            namuna = [len(str(q[i - 1])) for q in v.qatorlar[:300] if len(q) >= i]
            ws.column_dimensions[get_column_letter(i)].width = min(60, max(9, max([len(str(sarlavha))] + namuna) + 2))
        ws.freeze_panes = ws.cell(row=bosh + 1, column=1)
        if v.filtr and v.qatorlar:
            ws.auto_filter.ref = f"A{bosh}:{get_column_letter(len(v.ustunlar))}{bosh + len(v.qatorlar)}"
        if v.natija_ustun is not None and len(v.qatorlar) <= RANG_CHEGARA:
            for r in range(bosh + 1, bosh + 1 + len(v.qatorlar)):
                c = ws.cell(row=r, column=v.natija_ustun + 1)
                if c.value == "✅":
                    c.fill = YASHIL
                elif c.value == "❌":
                    c.fill = QIZIL
                elif c.value == "⏳":
                    c.fill = SARIQ
        if v.rang_dan is not None and len(v.qatorlar) * max(1, len(v.ustunlar) - v.rang_dan) <= 400_000:
            for r in range(bosh + 1, bosh + 1 + len(v.qatorlar)):
                for col in range(v.rang_dan + 1, len(v.ustunlar) + 1):
                    c = ws.cell(row=r, column=col)
                    t = str(c.value or "")
                    if t.startswith("✅"):
                        c.fill = YASHIL
                    elif t.startswith("❌"):
                        c.fill = QIZIL
                    elif t.startswith("⏳"):
                        c.fill = SARIQ
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ── testlarga ajratish ────────────────────────────────────────────

def runlarga_ajrat(qatorlar: list, tanaffus: timedelta = RUN_TANAFFUS) -> list[list]:
    """`user_id`, `attempted_at` bo'yicha tartiblangan javoblar → testlar."""
    guruhlar: list[list] = []
    for q in qatorlar:
        oxirgi = guruhlar[-1][-1] if guruhlar else None
        if (oxirgi is None or oxirgi.user_id != q.user_id or oxirgi.topic_id != q.topic_id
                or q.attempted_at - oxirgi.attempted_at > tanaffus):
            guruhlar.append([q])
        else:
            guruhlar[-1].append(q)
    return guruhlar


def davr_boshi(davr: str) -> Optional[datetime]:
    kun = next((k for kod, _n, k in DAVRLAR if kod == davr), None)
    return datetime.utcnow() - timedelta(days=kun) if kun else None


def fayl_nomi(davr: str) -> str:
    return f"uzzehn_tahlil_{davr}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"


# ── yig'ish ───────────────────────────────────────────────────────

async def yasa(session, d: Doira, davr: str = "hammasi") -> tuple[bytes, dict[str, int]]:
    """(xlsx baytlari, {varaq: qatorlar soni})."""
    varaqlar, izohlar = await yig(session, d, davr)
    fayl = await asyncio.to_thread(yoz, varaqlar)
    return fayl, {v.nom: len(v.qatorlar) for v in varaqlar if v.nom != "Xulosa"}


async def yig(session, d: Doira, davr: str) -> tuple[list[Varaq], list[str]]:
    boshi = davr_boshi(davr)
    fan_nomi = {i: n for i, n in (await session.execute(select(Subject.id, Subject.name_uz_lat))).all()}
    varaqlar: list[Varaq] = []
    izohlar: list[str] = []
    kpi: dict[int, dict] = defaultdict(dict)

    if bor(d.akademik):
        await _akademik(session, d, boshi, fan_nomi, varaqlar, izohlar, kpi)
    kd = _kontent_doirasi(d)
    if bor(d.kontent) and kd is not False:
        varaqlar.append(await _mavzular(session, kd, fan_nomi, None, None, "Kontent"))
    if bor(d.sotuv):
        await _sotuv(session, d, davr, boshi, fan_nomi, varaqlar, izohlar, kpi)

    varaqlar.insert(0, _xulosa(d, davr, fan_nomi, varaqlar, izohlar, kpi))
    return varaqlar, izohlar


async def _akademik(session, d, boshi, fan_nomi, varaqlar, izohlar, kpi) -> None:
    from bot.models_sotuv import Customer, UserSubjectSubscription

    so = (select(TestAttempt.id, TestAttempt.user_id, TestAttempt.attempted_at,
                 TestAttempt.selected_option_id, TestAttempt.is_correct, TestAttempt.time_seconds,
                 TestAttempt.solution_used, TestAttempt.test_id, TestAttempt.topic_id,
                 Topic.subject_id, Topic.section, Topic.name_uz_lat.label("mavzu"),
                 Test.correct_option_id, MethodType.name.label("usul"), Subtopic.name.label("qism"))
          .join(Topic, Topic.id == TestAttempt.topic_id)
          .outerjoin(Test, Test.id == TestAttempt.test_id)
          .outerjoin(MethodType, MethodType.id == Test.method_type_id)
          .outerjoin(Subtopic, Subtopic.id == MethodType.subtopic_id)
          .where(*_shart(Topic.subject_id, d.akademik)))
    if boshi:
        so = so.where(TestAttempt.attempted_at >= boshi)
    javoblar = (await session.execute(so.order_by(TestAttempt.user_id, TestAttempt.attempted_at,
                                                   TestAttempt.id))).all()
    runlar = runlarga_ajrat(javoblar)

    # ── o'quvchilar doirasi ──
    izli = select(TestAttempt.user_id).join(Topic, Topic.id == TestAttempt.topic_id).where(
        *_shart(Topic.subject_id, d.akademik))
    so_u = select(User)
    if d.akademik is not None:
        so_u = so_u.where(or_(User.id.in_(izli), and_(
            User.current_subject_id.in_(sorted(d.akademik) or [-1]), User.fan_tanlandi.is_(True))))
    userlar = list((await session.execute(so_u.order_by(User.id))).scalars())
    uid_lar = [u.id for u in userlar]
    ism = {u.id: (u.first_name or "") for u in userlar}

    mijoz: dict[int, Customer] = {}
    obuna: dict[int, list] = defaultdict(list)
    ozlashtirgan: dict[int, int] = {}
    for bolak in _bolaklar(uid_lar):
        for c in (await session.execute(select(Customer).where(Customer.user_id.in_(bolak))
                                        .order_by(Customer.id))).scalars():
            mijoz[c.user_id] = c
        for uid, fid, tugash in (await session.execute(
                select(UserSubjectSubscription.user_id, UserSubjectSubscription.subject_id,
                       UserSubjectSubscription.ends_at)
                .where(UserSubjectSubscription.user_id.in_(bolak),
                       UserSubjectSubscription.status == "active",
                       UserSubjectSubscription.ends_at > datetime.utcnow()))).all():
            obuna[uid].append((fid, tugash))
        for uid, soni in (await session.execute(
                select(UserTopicProgress.user_id, func.count())
                .join(Topic, Topic.id == UserTopicProgress.topic_id)
                .where(UserTopicProgress.user_id.in_(bolak), UserTopicProgress.mastered.is_(True),
                       *_shart(Topic.subject_id, d.akademik))
                .group_by(UserTopicProgress.user_id))).all():
            ozlashtirgan[uid] = soni

    stat: dict[int, dict] = defaultdict(lambda: {"n": 0, "togri": 0, "oxirgi": None, "fanlar": set()})
    for j in javoblar:
        s = stat[j.user_id]
        s["n"] += 1
        s["togri"] += 1 if j.is_correct else 0
        s["oxirgi"] = max(filter(None, (s["oxirgi"], j.attempted_at)))
        s["fanlar"].add(j.subject_id)
    run_soni = Counter(g[0].user_id for g in runlar)

    # ── kunlik (Toshkent sanasi) — norma: kuniga 100 ta test ──
    kunlik: dict[tuple, dict] = defaultdict(lambda: {"n": 0, "togri": 0, "fanlar": set()})
    for j in javoblar:
        k = kunlik[(mahalliy(j.attempted_at).date(), j.user_id)]
        k["n"] += 1
        k["togri"] += 1 if j.is_correct else 0
        k["fanlar"].add(j.subject_id)
    kun_runlari = Counter((mahalliy(g[0].attempted_at).date(), g[0].user_id) for g in runlar)
    faol_kun = Counter(uid for _, uid in kunlik)

    # ── kunlik mock: kim qaysi kuni mock ishlagan (yakunlagan / boshlagan) ──
    mock_kun = await _mock_kunlari(session, d, boshi)

    q_oquvchi = []
    for u in userlar:
        s = stat[u.id]
        fanlari = set(s["fanlar"]) | {f for f, _ in obuna.get(u.id, [])}
        if u.fan_tanlandi and u.current_subject_id:
            fanlari.add(u.current_subject_id)
        m = mijoz.get(u.id)
        telefon = (m.phone if m and m.phone else None) or u.phone
        if not (d.sotuv is None or (d.sotuv & fanlari)):
            telefon = maskala(telefon)
        oxirgi = max(filter(None, (u.last_active_at, s["oxirgi"])), default=None)
        q_oquvchi.append([
            u.id, u.tg_user_id, u.tg_username, u.first_name, m.last_name if m else "", telefon or "",
            u.role or "", ", ".join(fan_nomi.get(f, str(f)) for f in sorted(fanlari)),
            fan_nomi.get(u.current_subject_id, "") if u.fan_tanlandi else "", u.placement_level or "",
            mahalliy(u.created_at), mahalliy(oxirgi), s["n"], s["togri"], s["n"] - s["togri"],
            foiz(s["togri"], s["n"]), run_soni.get(u.id, 0), ozlashtirgan.get(u.id, 0),
            faol_kun.get(u.id, 0), ortacha := (round(s["n"] / faol_kun[u.id]) if faol_kun.get(u.id) else 0),
            KN.hajm_darajasi(ortacha), KN.aniqlik_darajasi(s["togri"], s["n"]),
            "; ".join(f"{fan_nomi.get(f, f)} · {mahalliy(t):%d.%m.%Y}" for f, t in obuna.get(u.id, [])),
        ])
    varaqlar.append(Varaq("O'quvchilar", [
        "user_id", "telegram_id", "username", "ism", "familiya", "telefon", "rol", "fanlari", "joriy_fan",
        "daraja", "ro'yxatdan_o'tgan", "oxirgi_faollik", "javoblar", "to'g'ri", "xato", "accuracy_%",
        "testlar", "o'zlashtirgan_mavzu", "faol_kun", "kunlik_o'rtacha", "kunlik_daraja", "aniqlik_daraja",
        "faol_obuna"], q_oquvchi,
        izoh="Javob/test ustunlari tanlangan davr bo'yicha; ro'yxat — doiradagi barcha o'quvchilar. "
             "kunlik_o'rtacha — ishlagan kunlari bo'yicha. " + KN.izoh_satri()))

    # ── kunlik ──
    q_kun = []
    for kalit in set(kunlik) | set(mock_kun):
        sana, uid = kalit
        k = kunlik.get(kalit) or {"n": 0, "togri": 0, "fanlar": set()}
        mk = mock_kun.get(kalit)
        fanlar = set(k["fanlar"]) | (mk["fanlar"] if mk else set())
        q_kun.append([sana, uid, ism.get(uid, ""), ", ".join(fan_nomi.get(f, str(f)) for f in sorted(fanlar)),
                      k["n"], k["togri"], k["n"] - k["togri"], foiz(k["togri"], k["n"]),
                      KN.norma_foizi(k["n"]), KN.hajm_darajasi(k["n"]), KN.aniqlik_darajasi(k["togri"], k["n"]),
                      kun_runlari.get((sana, uid), 0),
                      _mock_belgi(mk), (mk["yakun"] if mk else 0), (mk["boshlangan"] if mk else 0),
                      "; ".join(mk["nomlar"]) if mk else ""])
    q_kun.sort(key=lambda q: (q[0], q[4]), reverse=True)
    varaqlar.append(Varaq("Kunlik", [
        "sana", "user_id", "ism", "fan", "testlar_soni", "to'g'ri", "xato", "accuracy_%", "norma_%",
        "hajm_darajasi", "aniqlik_darajasi", "mavzu_bloklari",
        "mock_ishladi", "mock_yakunlagan", "mock_tugatilmagan", "mocklar (ball / T-ball)"], q_kun,
        natija_ustun=12,
        izoh="Bir qator = bir o'quvchining bir kuni (Toshkent sanasi); test yoki mock ishlagan kunlar. "
             "mock_ishladi: ✅ yakunlagan, ⏳ boshlagan-tugatmagan, ❌ mock ishlamagan. " + KN.izoh_satri()))

    # ── mock kunlik jadvali: har o'quvchi × har kun ──
    varaqlar.append(_mock_kunlik_varaq(userlar, mock_kun, kunlik, boshi))

    # ── testlar ──
    q_test = []
    for g in runlar:
        b, o = g[0], g[-1]
        togri = sum(1 for x in g if x.is_correct)
        vaqtlar = [x.time_seconds for x in g if x.time_seconds is not None]
        q_test.append([b.user_id, ism.get(b.user_id, ""), fan_nomi.get(b.subject_id, ""), b.section or "",
                       b.mavzu, mahalliy(b.attempted_at), mahalliy(o.attempted_at),
                       round((o.attempted_at - b.attempted_at).total_seconds() / 60, 1), len(g), togri,
                       len(g) - togri, foiz(togri, len(g)),
                       round(sum(vaqtlar) / len(vaqtlar)) if vaqtlar else ""])
    q_test.sort(key=lambda q: q[5], reverse=True)
    varaqlar.append(Varaq("Testlar", [
        "user_id", "ism", "fan", "bo'lim", "mavzu", "boshlanish", "tugash", "davomiylik_daq", "savollar",
        "to'g'ri", "xato", "foiz_%", "o'rtacha_vaqt_s"], q_test,
        izoh="Test = bir mavzudagi ketma-ket javoblar; mavzu almashsa yoki 30 daqiqa tanaffus bo'lsa — yangi test."))

    # ── javoblar ──
    tartibli = sorted(javoblar, key=lambda j: (j.attempted_at, j.id), reverse=True)
    if len(tartibli) > JAVOB_CHEGARA:
        izohlar.append(f"«Javoblar» varag'i eng yangi {JAVOB_CHEGARA} ta javob bilan cheklandi "
                       f"(jami {len(tartibli)}). Kichikroq davr tanlang.")
    varaqlar.append(Varaq("Javoblar", [
        "vaqt", "user_id", "ism", "fan", "bo'lim", "mavzu", "qism_mavzu", "usul", "test_id", "tanlagan",
        "kalit", "natija", "vaqt_s", "yechim_ko'rilgan"],
        [[mahalliy(j.attempted_at), j.user_id, ism.get(j.user_id, ""), fan_nomi.get(j.subject_id, ""),
          j.section or "", j.mavzu, j.qism or "", j.usul or "", j.test_id, j.selected_option_id,
          j.correct_option_id or "", "✅" if j.is_correct else "❌", j.time_seconds, bool(j.solution_used)]
         for j in tartibli[:JAVOB_CHEGARA]], natija_ustun=11))

    # ── savollar tahlili ──
    savol: dict[int, dict] = {}
    for j in javoblar:
        s = savol.setdefault(j.test_id, {"j": j, "n": 0, "togri": 0, "xato_variant": Counter()})
        s["n"] += 1
        if j.is_correct:
            s["togri"] += 1
        elif j.selected_option_id:
            s["xato_variant"][j.selected_option_id] += 1
    matn: dict[int, tuple] = {}
    for bolak in _bolaklar(list(savol)):
        for tid, qt, ex in (await session.execute(select(Test.id, Test.question_text, Test.explanation)
                                                  .where(Test.id.in_(bolak)))).all():
            matn[tid] = (qt, ex)
    q_savol = []
    for tid, s in savol.items():
        j = s["j"]
        qt, ex = matn.get(tid, ("", ""))
        eng = s["xato_variant"].most_common(1)
        q_savol.append([tid, fan_nomi.get(j.subject_id, ""), j.mavzu, j.qism or "", j.usul or "", s["n"],
                        s["togri"], s["n"] - s["togri"], foiz(s["n"] - s["togri"], s["n"]),
                        j.correct_option_id or "", f"{eng[0][0]} ({eng[0][1]})" if eng else "",
                        bool((ex or "").strip()), " ".join((qt or "").split())[:200]])
    q_savol.sort(key=lambda q: (q[5] >= 5, q[8], q[5]), reverse=True)
    varaqlar.append(Varaq("Savollar tahlili", [
        "test_id", "fan", "mavzu", "qism_mavzu", "usul", "urinish", "to'g'ri", "xato", "xato_%", "kalit",
        "eng_ko'p_xato_variant", "tushuntirish_bor", "savol_matni"], q_savol,
        izoh="Avval 5+ urinishli, eng ko'p yiqilinadigan savollar. 25% dan past natija ko'pincha savol "
             "(kalit yoki matn) muammosi — mutaxassis tekshirsin."))

    # ── mavzular (kontent + natija) ──
    varaqlar.append(await _mavzular(session, d.akademik, fan_nomi, javoblar, runlar, "Mavzular"))

    # ── mahorat ──
    varaqlar.append(await _mahorat(session, d.akademik, fan_nomi))

    # ── mock ──
    await _mock(session, d, boshi, fan_nomi, varaqlar, kpi)

    # ── KPI ──
    for fid in {j.subject_id for j in javoblar}:
        fj = [j for j in javoblar if j.subject_id == fid]
        kpi[fid].update(faol_oquvchi=len({j.user_id for j in fj}), javoblar=len(fj),
                        accuracy=foiz(sum(1 for j in fj if j.is_correct), len(fj)),
                        testlar=sum(1 for g in runlar if g[0].subject_id == fid))
        kun_juft = Counter((mahalliy(j.attempted_at).date(), j.user_id) for j in fj)
        kpi[fid].update(kunlik_ortacha=round(len(fj) / len(kun_juft)) if kun_juft else 0,
                        norma_kun=sum(1 for n in kun_juft.values() if n >= KN.KUNLIK_NORMA),
                        past_kun=sum(1 for n in kun_juft.values() if n < KN.PAST_CHEGARA))
    for fid, soni in (await session.execute(
            select(Topic.subject_id, func.count())
            .select_from(UserTopicProgress)
            .join(Topic, Topic.id == UserTopicProgress.topic_id)
            .where(UserTopicProgress.mastered.is_(True), *_shart(Topic.subject_id, d.akademik))
            .group_by(Topic.subject_id))).all():
        kpi[fid]["ozlashtirilgan_mavzu"] = soni


async def _mavzular(session, fanlar, fan_nomi, javoblar, runlar, nom) -> Varaq:
    mavzular = (await session.execute(
        select(Topic.id, Topic.subject_id, Topic.section_no, Topic.section, Topic.name_uz_lat)
        .where(*_shart(Topic.subject_id, fanlar))
        .order_by(Topic.subject_id, Topic.section_no, Topic.order, Topic.id))).all()
    video = dict((await session.execute(select(Lesson.topic_id, func.count()).group_by(Lesson.topic_id))).all())
    qism = dict((await session.execute(select(Subtopic.topic_id, func.count()).group_by(Subtopic.topic_id))).all())
    savol = {t: (n, bosh) for t, n, bosh in (await session.execute(
        select(Test.topic_id, func.count(),
               func.sum(case((func.trim(func.coalesce(Test.explanation, "")) == "", 1), else_=0)))
        .where(Test.is_published.is_(True)).group_by(Test.topic_id))).all()}
    ustunlar = ["topic_id", "fan", "bo'lim_no", "bo'lim", "mavzu", "qism_mavzu", "video", "nashr_savol",
                "tushuntirishsiz_savol"]
    natijali = javoblar is not None
    if natijali:
        ustunlar += ["o'quvchi", "javoblar", "accuracy_%", "testlar", "o'zlashtirgan", "o'rganayotgan"]
        jm: dict[int, list] = defaultdict(list)
        for j in javoblar:
            jm[j.topic_id].append(j)
        run_m = Counter(g[0].topic_id for g in runlar)
        progress = {t: (jami, ozl) for t, jami, ozl in (await session.execute(
            select(UserTopicProgress.topic_id, func.count(),
                   func.sum(case((UserTopicProgress.mastered.is_(True), 1), else_=0)))
            .group_by(UserTopicProgress.topic_id))).all()}
    qatorlar = []
    for t in mavzular:
        n, bosh = savol.get(t.id, (0, 0))
        q = [t.id, fan_nomi.get(t.subject_id, ""), t.section_no, t.section or "", t.name_uz_lat,
             qism.get(t.id, 0), video.get(t.id, 0), n, bosh or 0]
        if natijali:
            tj = jm.get(t.id, [])
            jami, ozl = progress.get(t.id, (0, 0))
            q += [len({j.user_id for j in tj}), len(tj), foiz(sum(1 for j in tj if j.is_correct), len(tj)),
                  run_m.get(t.id, 0), ozl or 0, (jami or 0) - (ozl or 0)]
        qatorlar.append(q)
    return Varaq(nom, ustunlar, qatorlar,
                 izoh=("Natija ustunlari tanlangan davr bo'yicha; o'zlashtirgan/o'rganayotgan — umumiy holat."
                       if natijali else "Kontent holati: video, nashr qilingan savol, tushuntirishsiz savol."))


async def _mahorat(session, fanlar, fan_nomi) -> Varaq:
    from bot.services.hisobot import oquv_tahlil as OT

    if fanlar is None:
        fid_lar = [i for (i,) in (await session.execute(select(Subject.id).where(Subject.is_active.is_(True))))]
    else:
        fid_lar = sorted(fanlar)
    qatorlar = []
    for fid in fid_lar:
        fan = fan_nomi.get(fid, str(fid))
        bolimlar = (
            ("Zaif mahorat", lambda: OT.zaif_mahoratlar(session, fid, limit=30)),
            ("Zaif bo'lim", lambda: OT.zaif_bolimlar(session, fid, limit=30)),
        )
        for tur, chaqir in bolimlar:
            try:
                for z in await chaqir():
                    qatorlar.append([fan, tur, z.nomi, z.foiz, z.oquvchi])
            except Exception:
                log.exception("Excel tahlil: %s (%s) olinmadi", tur, fan)
        try:
            for nomi, ball, soni in await OT.kompetensiya_kesimi(session, fid):
                qatorlar.append([fan, "Kompetensiya", nomi, ball, soni])
        except Exception:
            log.exception("Excel tahlil: kompetensiya (%s) olinmadi", fan)
        try:
            for nomi, soni in await OT.xato_toifalari(session, fid, kun=30):
                qatorlar.append([fan, "Xato toifasi (30 kun)", nomi, "", soni])
        except Exception:
            log.exception("Excel tahlil: xato toifalari (%s) olinmadi", fan)
    return Varaq("Mahorat", ["fan", "tur", "nomi", "o'rtacha_ball", "o'quvchi / soni"], qatorlar,
                 izoh="Mahorat = usul turi (method_types). Kamida 3 o'quvchi ishlagan mahoratlar olinadi.")


def _mock_belgi(mk) -> str:
    if not mk:
        return "❌"
    return "✅" if mk["yakun"] else "⏳"


async def _mock_kunlari(session, d, boshi) -> dict:
    """{(Toshkent sanasi, user_id): {yakun, boshlangan, nomlar, fanlar}}.

    Yakunlangan urinish tugagan kuniga, tugatilmagani boshlangan kuniga
    yoziladi. Ko'rib chiqish (preview) urinishlari hisobga olinmaydi."""
    from bot.mock_models import MockAttempt, MockTest

    so = (select(MockAttempt, MockTest.name, MockTest.subject_id)
          .join(MockTest, MockTest.id == MockAttempt.mock_id)
          .where(text("coalesce(mock_attempts.is_preview, 0) = 0"),  # ustun modelda yo'q, bazada bor
                 *_shart(MockTest.subject_id, d.akademik)))
    if boshi:
        so = so.where(func.coalesce(MockAttempt.finished_at, MockAttempt.started_at) >= boshi)
    natija: dict = {}
    for a, mnom, fid in (await session.execute(so)).all():
        vaqt = a.finished_at if a.is_finished and a.finished_at else a.started_at
        if not vaqt:
            continue
        k = natija.setdefault((mahalliy(vaqt).date(), a.user_id),
                              {"yakun": 0, "boshlangan": 0, "nomlar": [], "fanlar": set()})
        k["fanlar"].add(fid)
        if a.is_finished:
            k["yakun"] += 1
            baho = f"{a.ball:g}" if a.ball is not None else "—"
            if a.t_ball is not None:
                baho += f" / T {a.t_ball:g}"
            k["nomlar"].append(f"{mnom} ({baho})")
        else:
            k["boshlangan"] += 1
            k["nomlar"].append(f"{mnom} (tugatilmagan)")
    return natija


def _mock_kunlik_varaq(userlar, mock_kun, kunlik, boshi) -> Varaq:
    """O'quvchi × kun jadvali: har kuni mock ishlaganmi."""
    bugun = (datetime.utcnow() + TZ).date()
    birinchi = mahalliy(boshi).date() if boshi else None
    kunlar = [bugun - timedelta(days=i) for i in range(MOCK_KUN_CHEGARA)]
    if birinchi:
        kunlar = [k for k in kunlar if k >= birinchi]
    faol = {uid for _, uid in mock_kun} | {uid for _, uid in kunlik}
    qatorlar = []
    for u in userlar:
        if u.id not in faol:
            continue
        katakchalar, mock_kunlar, jami = [], 0, 0
        for k in kunlar:
            mk = mock_kun.get((k, u.id))
            if mk and mk["yakun"]:
                katakchalar.append(f"✅ {mk['yakun']}" if mk["yakun"] > 1 else "✅")
                mock_kunlar += 1
                jami += mk["yakun"]
            elif mk:
                katakchalar.append("⏳")
            else:
                katakchalar.append("❌")
        qatorlar.append([u.id, u.first_name or "", u.tg_username or "",
                         _mock_belgi(mock_kun.get((bugun, u.id))), mock_kunlar, jami] + katakchalar)
    qatorlar.sort(key=lambda q: (q[4], q[5]), reverse=True)
    return Varaq("Mock kunlik",
                 ["user_id", "ism", "username", "bugun", "mock_ishlagan_kunlar", "jami_mock"]
                 + [k.strftime("%d.%m") for k in kunlar],
                 qatorlar, rang_dan=3,
                 izoh=f"Har o'quvchi × har kun (oxirgi {len(kunlar)} kun, Toshkent vaqti; eng yangi kun chapda). "
                      "✅ mock yakunlagan (son — bir kunda nechta), ⏳ boshlagan-tugatmagan, ❌ mock ishlamagan. "
                      "Ro'yxatda davr ichida test yoki mock ishlagan o'quvchilar.")


async def _mock(session, d, boshi, fan_nomi, varaqlar, kpi) -> None:
    from bot.mock_models import MockAttempt, MockTest

    so = (select(MockAttempt, MockTest.name, MockTest.subject_id, User.first_name, User.tg_user_id)
          .join(MockTest, MockTest.id == MockAttempt.mock_id)
          .join(User, User.id == MockAttempt.user_id)
          .where(MockAttempt.is_finished.is_(True), *_shart(MockTest.subject_id, d.akademik)))
    if boshi:
        so = so.where(MockAttempt.finished_at >= boshi)
    qatorlar, guruh = [], defaultdict(list)
    for a, mnom, fid, fism, tg in (await session.execute(so.order_by(MockAttempt.finished_at.desc()))).all():
        qatorlar.append([a.id, mnom, fan_nomi.get(fid, ""), a.user_id, fism or "", tg, a.ball, a.max_ball,
                         round(a.percent or 0, 1), a.level or "", a.correct_count, a.wrong_count,
                         a.blank_count, round((a.total_seconds or 0) / 60, 1), bool(a.timed_out),
                         mahalliy(a.finished_at)])
        guruh[(mnom, fid)].append(a)
        kpi[fid]["mock_yakunlangan"] = kpi[fid].get("mock_yakunlangan", 0) + 1
    varaqlar.append(Varaq("Mock natijalari", [
        "attempt_id", "mock", "fan", "user_id", "ism", "telegram_id", "ball", "max_ball", "foiz_%", "daraja",
        "to'g'ri", "xato", "javobsiz", "vaqt_daq", "vaqt_tugagan", "yakunlangan"], qatorlar))
    xulosa = []
    for (mnom, fid), ur in sorted(guruh.items(), key=lambda x: -len(x[1])):
        foizlar = [a.percent or 0 for a in ur]
        darajalar = Counter(a.level or "—" for a in ur)
        xulosa.append([mnom, fan_nomi.get(fid, ""), len(ur), round(sum(foizlar) / len(foizlar), 1),
                       round(max(foizlar), 1), round(min(foizlar), 1),
                       ", ".join(f"{k}: {v}" for k, v in sorted(darajalar.items()))])
    varaqlar.append(Varaq("Mock xulosa", ["mock", "fan", "qatnashchi", "o'rtacha_%", "eng_yuqori_%",
                                          "eng_past_%", "darajalar"], xulosa))


async def _sotuv(session, d, davr, boshi, fan_nomi, varaqlar, izohlar, kpi) -> None:
    from bot.models_sotuv import Customer, Sale, Tariff, UserSubjectSubscription
    from bot.services.hisobot import sotuv_excel as SX

    try:
        varaqlar.append(Varaq("Sotuvlar", SX.SOTUV_USTUNLARI,
                              await SX._sotuv_qatorlari(session, d.sotuv, boshi)))
    except Exception:
        log.exception("Excel tahlil: sotuvlar olinmadi")
        izohlar.append("«Sotuvlar» varag'i yasalmadi (jurnalga yozildi).")

    hozir = datetime.utcnow()
    so = (select(UserSubjectSubscription, User, Tariff.name)
          .outerjoin(User, User.id == UserSubjectSubscription.user_id)
          .outerjoin(Tariff, Tariff.id == UserSubjectSubscription.tariff_id)
          .where(*_shart(UserSubjectSubscription.subject_id, d.sotuv)))
    obunalar = (await session.execute(so.order_by(UserSubjectSubscription.ends_at.desc()))).all()
    tel = {}
    for bolak in _bolaklar([ob.user_id for ob, _u, _t in obunalar if ob.user_id]):
        for c in (await session.execute(select(Customer).where(Customer.user_id.in_(bolak)))).scalars():
            if c.phone:
                tel[c.user_id] = c.phone
    q_obuna = []
    for ob, u, tarif in obunalar:
        faol = ob.status == "active" and ob.ends_at is not None and ob.ends_at > hozir
        q_obuna.append([ob.id, fan_nomi.get(ob.subject_id, ""), ob.user_id, (u.first_name or "") if u else "",
                        u.tg_user_id if u else "", tel.get(ob.user_id) or ((u.phone or "") if u else ""),
                        tarif or "", mahalliy(ob.starts_at), mahalliy(ob.ends_at), ob.status, faol,
                        max(0, (ob.ends_at - hozir).days) if faol else 0, ob.source or "", ob.sale_id or ""])
        if faol:
            kpi[ob.subject_id]["faol_obuna"] = kpi[ob.subject_id].get("faol_obuna", 0) + 1
    varaqlar.append(Varaq("Obunalar", ["id", "fan", "user_id", "ism", "telegram_id", "telefon", "tarif",
                                       "boshlanish", "tugash", "holat", "faol", "qolgan_kun", "manba",
                                       "sale_id"], q_obuna, izoh="Barcha obunalar (davrdan qat'i nazar)."))

    try:
        kesim = await SX.fan_kesimi(session, d.sotuv, davr)
        varaqlar.append(Varaq("Fanlar kesimi", ["fan", "sotuv_soni", "summa", "o'rtacha_chek", "aktiv_obuna"],
                              [[k["nom"], k["soni"], k["summa"], k["ortacha"], k["obuna"]] for k in kesim]))
        for k in kesim:
            kpi[k["fan_id"]].update(sotuv_soni=k["soni"], sotuv_summa=k["summa"])
    except Exception:
        log.exception("Excel tahlil: fan kesimi olinmadi")

    so = (select(Sale.sales_admin_id, Sale.subject_id, func.count(Sale.id),
                 func.coalesce(func.sum(Sale.amount_paid), 0))
          .where(*_shart(Sale.subject_id, d.sotuv)).group_by(Sale.sales_admin_id, Sale.subject_id))
    if boshi:
        so = so.where(Sale.created_at >= boshi)
    adminlar = (await session.execute(so)).all()
    ismlar = {i: (n or str(t)) for i, n, t in (await session.execute(
        select(User.id, User.first_name, User.tg_user_id)
        .where(User.id.in_([a for a, *_ in adminlar if a] or [-1])))).all()}
    varaqlar.append(Varaq("Sotuv adminlari", ["user_id", "ism", "fan", "sotuv_soni", "summa", "o'rtacha_chek"],
                          sorted([[a, ismlar.get(a, ""), fan_nomi.get(f, ""), n, s, int(s / n) if n else 0]
                                  for a, f, n, s in adminlar], key=lambda q: -q[4])))


def _xulosa(d: Doira, davr, fan_nomi, varaqlar, izohlar, kpi) -> Varaq:
    hozir = mahalliy(datetime.utcnow())
    if d.bosh:
        doira_matni = "Bosh admin — barcha fanlar"
    else:
        qism = []
        for nom, fanlar in (("akademik", d.akademik), ("sotuv", d.sotuv), ("kontent", d.kontent)):
            if bor(fanlar):
                qism.append(f"{nom}: " + ("barcha fanlar" if fanlar is None else
                                          ", ".join(fan_nomi.get(f, str(f)) for f in sorted(fanlar))))
        doira_matni = "; ".join(qism) or "—"

    ustunlar = ["fan", "faol_o'quvchi", "javoblar", "accuracy_%", "testlar", "kunlik_o'rtacha",
                "norma_bajarilgan_kun", "past_kun", "o'zlashtirilgan_mavzu",
                "mock_yakunlangan", "faol_obuna", "sotuv_soni", "sotuv_summa"]
    qatorlar = []
    for fid in sorted(kpi, key=lambda f: fan_nomi.get(f, "")):
        k = kpi[fid]
        ak = ichida(d.akademik, fid) and bor(d.akademik)
        sv = ichida(d.sotuv, fid) and bor(d.sotuv)
        qatorlar.append([fan_nomi.get(fid, str(fid))]
                        + [k.get(x, 0) if ak else QULF for x in ("faol_oquvchi", "javoblar", "accuracy",
                                                                 "testlar", "kunlik_ortacha", "norma_kun",
                                                                 "past_kun", "ozlashtirilgan_mavzu",
                                                                 "mock_yakunlangan")]
                        + [k.get(x, 0) if sv else QULF for x in ("faol_obuna", "sotuv_soni", "sotuv_summa")])
    qatorlar += [[], ["Varaq", "Qatorlar"]] + [[v.nom, len(v.qatorlar)] for v in varaqlar]
    qatorlar += [[], ["Izohlar"],
                 ["Vaqtlar Toshkent vaqti (UTC+5)."],
                 ["Test = bir mavzudagi ketma-ket javoblar; 30 daqiqa tanaffus — yangi test."],
                 [KN.izoh_satri()],
                 ["kunlik_o'rtacha — o'quvchi-kun bo'yicha; norma_bajarilgan_kun — 100+ test ishlangan "
                  f"o'quvchi-kunlar; past_kun — {KN.PAST_CHEGARA} tadan kam."],
                 ["🔒 — shu fan bo'yicha bu ma'lumotga huquqingiz yo'q."]]
    if not (d.bosh or d.sotuv is None):
        qatorlar.append(["Telefon: sotuv huquqi bo'lmagan fandagi o'quvchilarda maskalangan."])
    qatorlar += [[x] for x in izohlar]
    return Varaq("Xulosa", ustunlar, qatorlar, filtr=False,
                 izoh=f"UZZEHN tahlil · {hozir:%d.%m.%Y %H:%M} · davr: {DAVR_NOMLARI.get(davr, davr)} · "
                      f"doira: {doira_matni}")


def _bolaklar(royxat: list, hajm: int = 900):
    for i in range(0, len(royxat), hajm):
        yield royxat[i:i + hajm]
