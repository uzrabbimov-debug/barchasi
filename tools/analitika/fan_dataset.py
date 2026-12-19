# -*- coding: utf-8 -*-
"""Fan izolyatsiyasi — sintetik staging to'plami, crawler va huquq matritsasi.

FAQAT staging yoki xotiradagi bazaga yoziladi (testlar va
`fan_izolyatsiya_staging.py`). Production bazasiga ulanmaydi.

ATAYLAB USTMA-UST: har fanda «Kirish» va «Takrorlash» mavzusi, har
mavzuda «Q1…Q10», barcha javoblar bir kunda. Fanlar aralashsa raqamlar
darhol noto'g'ri chiqadi.

    Ali Valiyev (users.id=1): Matematika 15/20 · Fizika 10/20 · Tarix 18/20
    Mock: Matematika 1 · Fizika 1 · Tarix 2
    Yaxlitlik tuzog'i: Bekzod — Tarix mavzusi ostida yozilgan Matematika savoli
    Legacy: mavzusi yo'q progress (Dilnoza), fansiz akademik hodisa (Jasur)
    Online: Ali Tarixdan Fizikaga o'tgan; Nodir oxirida neytral menyuda;
            Oydin — SYNTHETIC manba
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

MAT, FIZ, TARIX, BIO, INGLIZ = 1, 4, 5, 7, 2
FANLAR = {MAT: ("math", "Matematika", "➗"), FIZ: ("physics", "Fizika", "⚡"),
          TARIX: ("history", "Tarix", "📜"), BIO: ("biology", "Biologiya", "🧬")}
AKTIV_NATIJALI = (MAT, FIZ, TARIX)
MAVZU_NOMLARI = {MAT: ("Kirish", "Takrorlash", "Tenglamalar", "Funksiyalar"),
                 FIZ: ("Kirish", "Takrorlash", "Kinematika", "Dinamika"),
                 TARIX: ("Kirish", "Takrorlash", "Temuriylar", "Shayboniylar"),
                 BIO: ("Kirish", "Takrorlash", "Hujayra", "Genetika")}

SUPER, MAT_EKSPERT, FIZ_EKSPERT, TARIX_EKSPERT, KOP_ROL, VIDEO, SOTUV = range(880000, 880007)
XODIMLAR = {SUPER: (101, "Bosh admin"), MAT_EKSPERT: (102, "Matematika eksperti"),
            FIZ_EKSPERT: (103, "Fizika eksperti"), TARIX_EKSPERT: (104, "Tarix eksperti"),
            KOP_ROL: (105, "Mat ekspert + Tarix sotuv"), VIDEO: (106, "Fizika video admin"),
            SOTUV: (107, "Tarix sotuv admini")}
# Rol → akademik ko'ra oladigan fanlar (kutilgan natija)
KUTILGAN_AKADEMIK = {SUPER: {MAT, FIZ, TARIX, BIO}, MAT_EKSPERT: {MAT}, FIZ_EKSPERT: {FIZ},
                     TARIX_EKSPERT: {TARIX}, KOP_ROL: {MAT}, VIDEO: set(), SOTUV: set()}

ALI, BEKZOD, DILNOZA, JASUR, MADINA, NODIR, OYDIN = 1, 2, 3, 4, 5, 6, 7
ISMLAR = ["Ali Valiyev", "Bekzod Karimov", "Dilnoza Aliyeva", "Jasur To'rayev", "Madina Rahimova",
          "Nodir Qodirov", "Oydin Sobirova", "Sardor Ergashev", "Zarina Yusupova", "Umid Hamidov"]
OQUVCHI_TG = 770000
OQUVCHI_FANLARI = {2: (MAT, FIZ), 3: (FIZ, TARIX), 4: (MAT, TARIX), 5: (MAT, FIZ, TARIX), 6: (TARIX,),
                   7: (MAT,), 8: (FIZ, TARIX), 9: (MAT, TARIX), 10: (MAT, FIZ, TARIX)}
ALI_TOGRI = {MAT: 15, FIZ: 10, TARIX: 18}      # 20 tadan
MOSMAS_URINISH = 999001
YOQ_MAVZU = 99999
MOCKLAR = {5001: (MAT, 70.0, 7, 2, 1), 5002: (FIZ, 55.0, 5, 4, 1),
           5003: (TARIX, 88.0, 9, 1, 0), 5004: (TARIX, 91.0, 9, 0, 1)}


def mavzu_id(sid: int, k: int) -> int:
    return sid * 100 + k                 # 101 «Kirish» (Mat), 401 «Kirish» (Fiz)


def savol_id(sid: int, k: int, n: int) -> int:
    return mavzu_id(sid, k) * 100 + n    # har fanda «Q{n}»


def telefon(uid: int) -> str:
    return f"+99890123{uid:04d}"


async def yarat(s, hozir: datetime | None = None) -> datetime:
    from bot.database import Subject, Test, TestAttempt, Topic, User, UserTopicProgress
    from bot.mock_models import MockAnswer, MockAttempt, MockTest
    from bot.models_analitika import UserEvent, UserSession
    from bot.models_sotuv import StaffRole, StaffSubjectPermission, UserSubjectSubscription
    from bot.services.analitika import jurnal as J

    hozir = (hozir or datetime.utcnow()).replace(microsecond=0)
    t0 = hozir - timedelta(minutes=200)

    s.add(Subject(id=INGLIZ, code="english", name_uz_lat="Ingliz tili", name_uz_cyr="Ingliz tili",
                  icon="🇬🇧", order=2, is_active=False))
    for sid, (kod, nom, belgi) in FANLAR.items():
        s.add(Subject(id=sid, code=kod, name_uz_lat=nom, name_uz_cyr=nom, icon=belgi, order=sid, is_active=True))
        for k, mnom in enumerate(MAVZU_NOMLARI[sid], 1):
            s.add(Topic(id=mavzu_id(sid, k), code=f"{kod}_{k}", name_uz_lat=mnom, name_uz_cyr=mnom, order=k,
                        subject_id=sid, section_no=1, section="Bo'lim"))
            for n in range(1, 11):
                s.add(Test(id=savol_id(sid, k, n), topic_id=mavzu_id(sid, k),
                           question_text=f"Q{n}. {mnom}: sinov savoli",
                           options=[{"id": x, "text": f"{x} variant"} for x in "ABCD"],
                           correct_option_id="A", explanation="", is_published=True,
                           difficulty=(-1.2, -0.5, 0.0, 0.5, 1.2)[n % 5]))
    for i, ism in enumerate(ISMLAR, 1):
        s.add(User(id=i, tg_user_id=OQUVCHI_TG + i, first_name=ism, tg_username=f"oquvchi{i}", phone=telefon(i),
                   role="free", current_subject_id=MAT, fan_tanlandi=True, created_at=t0 - timedelta(days=10)))
    for tg, (uid, ism) in XODIMLAR.items():
        s.add(User(id=uid, tg_user_id=tg, first_name=ism, role="free", current_subject_id=MAT,
                   fan_tanlandi=False, created_at=t0 - timedelta(days=30)))
    await s.flush()

    def urinish(uid, sid, k, n, togri, vaqt, soniya=30, **qosh):
        s.add(TestAttempt(user_id=uid, test_id=savol_id(sid, k, n), topic_id=mavzu_id(sid, k),
                          selected_option_id="A" if togri else "B", is_correct=togri,
                          time_seconds=soniya, attempted_at=vaqt, **qosh))

    for fi, sid in enumerate(AKTIV_NATIJALI):
        for i in range(20):
            k, n = (1, i + 1) if i < 10 else (3, i - 9)
            urinish(ALI, sid, k, n, i < ALI_TOGRI[sid], t0 + timedelta(minutes=fi * 60 + i), 25 + i)
    for uid, fanlar in OQUVCHI_FANLARI.items():
        for fi, sid in enumerate(fanlar):
            for j in range(10):
                urinish(uid, sid, 1, j + 1, (j + uid) % 3 != 0, t0 + timedelta(minutes=fi * 60 + j + 1), 20 + j)
    # Yaxlitlik tuzog'i: urinish Tarix mavzusiga yozilgan, savol esa Matematikaniki.
    s.add(TestAttempt(id=MOSMAS_URINISH, user_id=BEKZOD, test_id=savol_id(MAT, 1, 1), topic_id=mavzu_id(TARIX, 1),
                      selected_option_id="A", is_correct=True, time_seconds=10,
                      attempted_at=t0 + timedelta(minutes=30)))

    for sid in AKTIV_NATIJALI:
        c = ALI_TOGRI[sid]
        for k, togri in ((1, min(c, 10)), (3, max(c - 10, 0))):
            s.add(UserTopicProgress(user_id=ALI, topic_id=mavzu_id(sid, k), total_attempts=10,
                                    correct_attempts=togri, accuracy_percent=10 * togri, mastered=togri >= 8,
                                    last_attempt_at=t0 + timedelta(minutes=AKTIV_NATIJALI.index(sid) * 60 + 19)))
    s.add(UserTopicProgress(user_id=DILNOZA, topic_id=YOQ_MAVZU, total_attempts=5, correct_attempts=1,
                            accuracy_percent=20, mastered=False))

    for sid in AKTIV_NATIJALI:
        s.add(MockTest(id=sid * 10, slug=f"mock-{sid}", name=f"{FANLAR[sid][1]} MOCK-1", subject_id=sid,
                       difficulty="orta", is_published=True))
    await s.flush()
    for i, (aid, (sid, foiz, togri, xato, bosh)) in enumerate(MOCKLAR.items()):
        s.add(MockAttempt(id=aid, user_id=ALI, mock_id=sid * 10, ball=foiz, max_ball=100.0, percent=foiz,
                          correct_count=togri, wrong_count=xato, blank_count=bosh, level="B", is_finished=True,
                          started_at=t0 + timedelta(minutes=i * 50)))
        for slot in range(togri + xato + bosh):
            s.add(MockAnswer(attempt_id=aid, slot_no=slot + 1, part="a" if slot % 2 else "",
                             answer_raw="" if slot >= togri + xato else ("A" if slot < togri else "C"),
                             is_correct=slot < togri, ball_earned=10.0 if slot < togri else 0.0, seconds=60))

    # ── hodisalar ──
    sessiyalar = {}

    async def sessiya(uid, bosh, oxir):
        x = UserSession(user_id=uid, started_at=bosh, last_activity_at=oxir, source="BOT")
        s.add(x)
        await s.flush()
        sessiyalar.setdefault(uid, []).append(x)
        return x

    def hodisa(ss, tur, vaqt, sid=None, **k):
        s.add(UserEvent(user_id=ss.user_id, session_id=ss.session_id, event_time=vaqt, event_type=tur,
                        subject_id=sid, source=k.pop("source", "BOT"), **k))

    a1 = await sessiya(ALI, t0 - timedelta(minutes=1), t0 + timedelta(minutes=140))
    hodisa(a1, J.BOT_START, t0 - timedelta(minutes=1), screen="Start", button_code="/start")
    for fi, sid in enumerate(AKTIV_NATIJALI):
        b = t0 + timedelta(minutes=fi * 60)
        kod, nom, belgi = FANLAR[sid]
        hodisa(a1, J.SUBJECT_OPEN, b - timedelta(seconds=40), sid, screen="Fan", button_text=f"{belgi} {nom}")
        hodisa(a1, J.TOPIC_OPEN, b - timedelta(seconds=30), sid, topic_id=mavzu_id(sid, 1), screen="Mavzu",
               button_text="Kirish")
        hodisa(a1, J.TEST_START, b - timedelta(seconds=20), sid, topic_id=mavzu_id(sid, 1), screen="Test",
               button_text="🧪 Test ishlash")
        for n in range(1, 4):
            v = b + timedelta(minutes=n - 1)
            hodisa(a1, J.QUESTION_VIEW, v - timedelta(seconds=20), sid, test_id=savol_id(sid, 1, n),
                   question_id=savol_id(sid, 1, n), topic_id=mavzu_id(sid, 1), screen="Test")
            hodisa(a1, J.ANSWER_CORRECT, v, sid, test_id=savol_id(sid, 1, n), question_id=savol_id(sid, 1, n),
                   topic_id=mavzu_id(sid, 1), screen="Test", result="correct",
                   metadata_json={"variant": "A", "vaqt_s": 25})
        hodisa(a1, J.TEST_FINISH, b + timedelta(minutes=19, seconds=30), sid, screen="Natija",
               button_text="🏁 Tugatish")
        hodisa(a1, J.ERROR_ANALYSIS_OPEN, b + timedelta(minutes=20), sid, screen="Xatolar",
               button_text="📕 Xato daftari")
        hodisa(a1, J.BUTTON_CLICK, b + timedelta(minutes=21), screen="Bosh menyu", button_text="🏠 Bosh menyu")

    a2 = await sessiya(ALI, hozir - timedelta(minutes=6), hozir - timedelta(minutes=1))
    hodisa(a2, J.TOPIC_OPEN, hozir - timedelta(minutes=4), TARIX, topic_id=mavzu_id(TARIX, 3), screen="Mavzu",
           button_text="Temuriylar")
    hodisa(a2, J.BUTTON_CLICK, hozir - timedelta(minutes=3), screen="Fanlar", button_text="🔄 Fan")
    hodisa(a2, J.SUBJECT_OPEN, hozir - timedelta(minutes=2), FIZ, screen="Fan", button_text="⚡ Fizika")
    hodisa(a2, J.TOPIC_OPEN, hozir - timedelta(seconds=90), FIZ, topic_id=mavzu_id(FIZ, 3), screen="Mavzu",
           button_text="Kinematika")
    hodisa(a2, J.ANSWER_CORRECT, hozir - timedelta(seconds=60), FIZ, test_id=savol_id(FIZ, 3, 1),
           question_id=savol_id(FIZ, 3, 1), topic_id=mavzu_id(FIZ, 3), screen="Test", result="correct",
           metadata_json={"variant": "A", "vaqt_s": 31})

    for uid, fanlar in OQUVCHI_FANLARI.items():
        ss = await sessiya(uid, t0, t0 + timedelta(minutes=len(fanlar) * 60))
        for fi, sid in enumerate(fanlar):
            b = t0 + timedelta(minutes=fi * 60)
            hodisa(ss, J.SUBJECT_OPEN, b, sid, screen="Fan", button_text=f"{FANLAR[sid][2]} {FANLAR[sid][1]}")
            hodisa(ss, J.TOPIC_OPEN, b + timedelta(seconds=10), sid, topic_id=mavzu_id(sid, 1), button_text="Kirish")
            hodisa(ss, J.TEST_START, b + timedelta(seconds=20), sid, topic_id=mavzu_id(sid, 1))
            if uid % 2 == 0:
                hodisa(ss, J.TEST_FINISH, b + timedelta(minutes=11), sid, button_text="🏁 Tugatish")

    m = await sessiya(MADINA, hozir - timedelta(minutes=10), hozir - timedelta(minutes=3))
    hodisa(m, J.TOPIC_OPEN, hozir - timedelta(minutes=3), TARIX, topic_id=mavzu_id(TARIX, 3), button_text="Temuriylar")
    n_ = await sessiya(NODIR, hozir - timedelta(minutes=8), hozir - timedelta(minutes=1))
    hodisa(n_, J.TOPIC_OPEN, hozir - timedelta(minutes=4), TARIX, topic_id=mavzu_id(TARIX, 4), button_text="Shayboniylar")
    hodisa(n_, J.BUTTON_CLICK, hozir - timedelta(minutes=1), screen="Bosh menyu", button_text="🏠 Bosh menyu")
    o = await sessiya(OYDIN, hozir - timedelta(minutes=2), hozir - timedelta(minutes=1))
    hodisa(o, J.TOPIC_OPEN, hozir - timedelta(minutes=1), MAT, topic_id=mavzu_id(MAT, 3), source=J.SYNTHETIC)
    j = sessiyalar[JASUR][0]
    hodisa(j, J.TEST_START, t0 + timedelta(minutes=5), None,
           metadata_json={"subject_status": J.YAROQSIZ_FAN, "sabab": "fan_aniqlanmadi"})

    # ── xodimlar ──
    def rol(tg, nom, sid=None, **bayroq):
        s.add(StaffRole(tg_user_id=tg, role=nom, is_active=True))
        if sid is not None or bayroq:
            s.add(StaffSubjectPermission(tg_user_id=tg, role=nom, subject_id=sid, **bayroq))

    # `huquq.yukla` bosh adminni HUQUQ QATORI bor rol orqali taniydi.
    rol(SUPER, "super_admin", None, all_subjects=True, can_view_students=True, can_manage_sales=True,
        can_manage_content=True, can_export=True)
    rol(MAT_EKSPERT, "expert", MAT, can_view_students=True, can_review_tests=True, can_export=True)
    rol(FIZ_EKSPERT, "expert", FIZ, can_view_students=True, can_review_tests=True)
    rol(TARIX_EKSPERT, "expert", TARIX, can_view_students=True, can_review_tests=True)
    rol(KOP_ROL, "expert", MAT, can_view_students=True)
    rol(KOP_ROL, "sales_admin", TARIX, can_manage_sales=True)
    rol(VIDEO, "video_admin", FIZ, can_manage_content=True)
    rol(SOTUV, "sales_admin", TARIX, can_manage_sales=True)

    # ── sotuv: Tarix — Ali (yangi mijoz) va Madina (eski mijoz); Matematika — Bekzod obunasi bugun tugagan ──
    from bot.database import Lesson
    from bot.models_sotuv import Customer, Sale

    s.add_all([Customer(id=1, user_id=ALI, first_name="Ali", last_name="Valiyev", phone=telefon(ALI), created_at=t0),
               Customer(id=2, user_id=MADINA, first_name="Madina", last_name="Rahimova", phone=telefon(MADINA),
                        created_at=t0 - timedelta(days=40)),
               Customer(id=3, user_id=BEKZOD, first_name="Bekzod", phone=telefon(BEKZOD),
                        created_at=t0 - timedelta(days=30))])
    await s.flush()
    s.add_all([Sale(id=1, customer_id=1, user_id=ALI, subject_id=TARIX, amount_paid=300000, payment_method="karta",
                    payment_status="paid", created_at=t0 + timedelta(minutes=5)),
               Sale(id=2, customer_id=2, user_id=MADINA, subject_id=TARIX, amount_paid=250000, payment_method="naqd",
                    payment_status="paid", created_at=t0 + timedelta(minutes=10)),
               Sale(id=3, customer_id=3, user_id=BEKZOD, subject_id=MAT, amount_paid=200000, payment_method="click",
                    payment_status="paid", created_at=t0 - timedelta(days=30))])
    await s.flush()
    s.add_all([UserSubjectSubscription(user_id=ALI, customer_id=1, subject_id=TARIX, status="active", source="sale",
                                       sale_id=1, starts_at=t0, ends_at=hozir + timedelta(days=30),
                                       created_at=t0 + timedelta(minutes=5)),
               UserSubjectSubscription(user_id=MADINA, customer_id=2, subject_id=TARIX, status="active", source="sale",
                                       sale_id=2, starts_at=t0, ends_at=hozir + timedelta(days=30),
                                       created_at=t0 + timedelta(minutes=10)),
               UserSubjectSubscription(user_id=BEKZOD, customer_id=3, subject_id=MAT, status="active", source="sale",
                                       sale_id=3, starts_at=t0 - timedelta(days=30), ends_at=t0 + timedelta(minutes=20),
                                       created_at=t0 - timedelta(days=30))])

    # ── video: har fanda 2 ta nashr video; juft o'quvchilar 3-mavzu videosini ochib, testga o'tgan ──
    for sid in FANLAR:
        for k in (3, 4):
            s.add(Lesson(id=sid * 100 + k, topic_id=mavzu_id(sid, k), title=f"{MAVZU_NOMLARI[sid][k - 1]} — asosiy video",
                         kind="main", is_published=True))
    for uid, fanlar in OQUVCHI_FANLARI.items():
        if uid % 2:
            continue
        for fi, sid in enumerate(fanlar):
            hodisa(sessiyalar[uid][0], J.VIDEO_OPEN, t0 + timedelta(minutes=fi * 60 - 5), sid,
                   topic_id=mavzu_id(sid, 3), screen="Video", button_text="🎬 Video")
    await s.commit()
    return hozir


# ── crawler ───────────────────────────────────────────────────────

SID_YOL = re.compile(r"^fa:(d|o|on|x|m|z|q|k|mk|p|f|b|e|r|u|ux|ut|ur|ua|um|md|up|uj):(\d+)")


class SoxtaHolat:
    """FSMContext o'rnida (bitta admin uchun)."""

    def __init__(self):
        self.data: dict = {}

    async def get_data(self):
        return dict(self.data)

    async def update_data(self, **kw):
        self.data.update(kw)
        return dict(self.data)

    async def set_state(self, *_):
        return None


def tugmalar(ekran) -> list[tuple[str, str]]:
    return [(b.text, b.callback_data) for q in ekran.tugmalar if q for b in q]


async def admin(s, tg: int):
    from sqlalchemy import select

    from bot.database import User

    return (await s.execute(select(User).where(User.tg_user_id == tg))).scalar_one()


async def crawl(s, xodim, boshlash: list[str], chegara: int = 300, excel: bool = False) -> list[dict]:
    """Faqat boshlang'ich fan ichidagi `fa:` tugmalari bo'ylab yuradi."""
    from bot.handlers.admin import fan_tahlili as FT

    boshlangich = {int(m.group(2)) for m in map(SID_YOL.match, boshlash) if m}
    navbat, korilgan, natija, holat = list(boshlash), set(), [], SoxtaHolat()
    while navbat and len(korilgan) < chegara:
        cb = navbat.pop(0)
        if cb in korilgan:
            continue
        korilgan.add(cb)
        if cb.startswith("fa:e:") and not excel:
            continue
        ekran, st = await FT.ekran_ol(s, xodim, cb, holat)
        btn = tugmalar(ekran)
        natija.append({"cb": cb, "holat": st, "matn": ekran.matn, "tugmalar": btn,
                       "hujjat": ekran.hujjat[1] if ekran.hujjat else None})
        for _, d in btn:
            m = SID_YOL.match(d or "")
            if m and int(m.group(2)) in boshlangich and d not in korilgan:
                navbat.append(d)
    return natija


def tekshir_crawl(natija: list[dict], sid: int) -> list[str]:
    """Sarlavha, begona fan, begona fan tugmasi, boshi berk ekran, holat."""
    _, nom, belgi = FANLAR[sid]
    sarlavha = f"{belgi} {nom.upper()}"
    begona = [f"{b} {n.upper()}" for k, (_, n, b) in FANLAR.items() if k != sid]
    xatolar = []
    for r in natija:
        if r["holat"] != "OK":
            xatolar.append(f"{r['cb']}: holat {r['holat']}")
        if not SID_YOL.match(r["cb"]):
            continue
        if sarlavha not in r["matn"]:
            xatolar.append(f"{r['cb']}: sarlavha yo'q")
        for b in begona:
            if b in r["matn"]:
                xatolar.append(f"{r['cb']}: begona fan sarlavhasi {b}")
        if not any(t.startswith("⬅️") for t, _ in r["tugmalar"]):
            xatolar.append(f"{r['cb']}: orqaga tugmasi yo'q")
        for _, d in r["tugmalar"]:
            m = SID_YOL.match(d or "")
            if m and int(m.group(2)) != sid:
                xatolar.append(f"{r['cb']}: begona fan tugmasi {d}")
    return xatolar


SHABLONLAR = ("fa:d:{sid}:7", "fa:x:{sid}:7", "fa:o:{sid}:0", "fa:u:{sid}:1", "fa:ux:{sid}:1",
              "fa:ut:{sid}:1:0", "fa:um:{sid}:1", "fa:up:{sid}:1", "fa:uj:{sid}:1:0", "fa:f:{sid}:7")


async def huquq_matritsasi(s) -> dict:
    """Rol × fan × ekran. Kutilgan: KUTILGAN_AKADEMIK dan tashqarisi — DENIED."""
    from bot.handlers.admin import fan_tahlili as FT

    rollar = dict(XODIMLAR)
    rollar[OQUVCHI_TG + ALI] = (ALI, "O'quvchi (Ali)")
    kutilgan = dict(KUTILGAN_AKADEMIK)
    kutilgan[OQUVCHI_TG + ALI] = set()
    qatorlar, sizish, ortiqcha = [], [], []
    for tg, (_, nom) in rollar.items():
        xodim = await admin(s, tg)
        for sid in (MAT, FIZ, TARIX, BIO):
            for sh in SHABLONLAR:
                cb = sh.format(sid=sid)
                _, st = await FT.ekran_ol(s, xodim, cb, SoxtaHolat())
                kerak = "OK" if sid in kutilgan[tg] else "DENIED"
                qatorlar.append({"rol": nom, "fan": FANLAR[sid][1], "cb": cb, "holat": st, "kutilgan": kerak})
                if kerak == "DENIED" and st != "DENIED":
                    sizish.append(f"{nom} {cb} → {st}")
                if kerak == "OK" and st != "OK":
                    ortiqcha.append(f"{nom} {cb} → {st}")
    rad_kerak = sum(1 for q in qatorlar if q["kutilgan"] == "DENIED")
    return {"jami": len(qatorlar), "rad_kerak": rad_kerak,
            "rad_bo'ldi": sum(1 for q in qatorlar if q["kutilgan"] == "DENIED" and q["holat"] == "DENIED"),
            "sizish": sizish, "ortiqcha_rad": ortiqcha, "qatorlar": qatorlar}
