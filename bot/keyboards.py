from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
)
from bot.config import settings


def miniapp_havolasi(tg_user_id: int = 0, klaviatura: bool = False) -> str:
    """Mini ilova havolasi — bot imzolagan belgi bilan.

    Nega belgi. Telegram odatda mini ilovaga `initData` beradi, lekin
    iOS'da ilova fonda saqlanib qayta ochilganda imzosiz kelishi
    kuzatildi (02.09.2026): o'quvchi «kirish tasdiqlanmadi» ko'radi.
    Havoladagi qisqa muddatli belgi shu bo'shliqni yopadi.
    """
    if not tg_user_id:
        return settings.WEBAPP_URL
    try:
        from webapp.belgi import KLAVIATURA_MUDDATI, havola

        # Reply-klaviatura tugmasi initData'siz ochiladi va uzoq turadi —
        # belgi ham uzoq amal qilsin (webapp/belgi.py, KLAVIATURA_MUDDATI).
        if klaviatura:
            return havola(tg_user_id, KLAVIATURA_MUDDATI)
        return havola(tg_user_id)
    except Exception:
        return settings.WEBAPP_URL


def main_menu(is_premium: bool = False, subject_name: str = "Matematika",
              tg_user_id: int = 0) -> ReplyKeyboardMarkup:
    """Bosh ekran — besh tugma (02.09.2026, mock 07.10.2026).

        🚀 O'rganish  🎓 Mock test
        📈 Rivojim    📊 Tahlil
        ⚙️ Menyu

    «🎓 Mock test» O'rganish yonida (egasi so'rovnomasi, 07.10.2026):
    ilgari u faqat ⚙️ Menyu ichida edi va o'quvchi uni topmasdi.

    Nega faqat to'rttasi. Ilgari bu yerda olti tugma turardi: fan
    almashtirish va «📱 Mini App» ham shu yerda edi. Ekranning yarmi
    klaviatura bilan band bo'lardi va o'quvchi qayerdan boshlashni
    bilmasdi — asosiy harakat («O'rganish») qolganlari orasida
    yo'qolardi.

    Fan tanlash va Mini App yo'qolmadi — ular `more_menu` ichida
    (⚙️ Menyu). Kundalik ishda fan kamdan-kam almashtiriladi, Mini App
    esa Telegram menyu tugmasidan ham ochiladi.
    """
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚀 O'rganish"), KeyboardButton(text="🎓 Mock test")],
            [KeyboardButton(text="📈 Rivojim"), KeyboardButton(text="📊 Tahlil")],
            [KeyboardButton(text="⚙️ Menyu")],
        ],
        resize_keyboard=True,
    )


def more_menu(is_premium: bool = False, subject_name: str = "Matematika",
              tg_user_id: int = 0) -> ReplyKeyboardMarkup:
    """Qo'shimcha bo'limlar — bosh ekranni toza saqlash uchun ajratilgan.

    Fan tugmasi joriy fan nomini ko'rsatadi: u ham tugma, ham holat
    ko'rsatkichi — odam qaysi fanda ishlayotganini ko'rib turadi.
    """
    rows = [
        [KeyboardButton(text=f"🔄 Fan: {subject_name}")],
    ]
    # Mini App — bosh ekrandan shu yerga ko'chdi. Havola imzolangan
    # (`miniapp_havolasi`), shuning uchun `tg_user_id` kerak; berilmasa
    # tugma umuman ko'rsatilmaydi — imzosiz havola «kirish tasdiqlanmadi»
    # beradi va o'quvchi buni botning nosozligi deb o'ylaydi.
    if tg_user_id and settings.WEBAPP_URL.startswith(("https://", "http://localhost")):
        rows.append([KeyboardButton(
            text="📱 Mini App",
            web_app=WebAppInfo(url=miniapp_havolasi(tg_user_id, klaviatura=True)))])
    # Bu to'rt bo'lim ilgari faqat inline tugma yoki komanda bilan
    # ochilardi, lekin xabarlarda «📎 Mock test tugmasini bosing» deb
    # yozilardi — bunday tugma esa hech qayerda yo'q edi. Va'da bilan
    # ekran mos kelsin.
    rows += [
        # 19.12.2026: «🎓 Mock test» bu yerdan olindi — u bosh menyuda turibdi.
        [KeyboardButton(text="🎯 Darajamni aniqlash"),
         KeyboardButton(text="📕 Xato daftari")],
        [KeyboardButton(text="🏆 Reyting"), KeyboardButton(text="🎁 Do'st chaqirish")],
        [KeyboardButton(text="👨‍👩‍👧 Ota-onamni ulash")],
    ]
    if not is_premium:
        rows.append([KeyboardButton(text="💎 Premium"),
                     KeyboardButton(text="🎟 Promokod")])
    rows += [
        [KeyboardButton(text="ℹ️ Yordam")],
        [KeyboardButton(text="🏠 Bosh menyu")],
    ]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def open_webapp_button(text: str = "🚀 Mini App'da ochish") -> InlineKeyboardMarkup:
    if not settings.WEBAPP_URL or not settings.WEBAPP_URL.startswith(("https://", "http://localhost")):
        return None
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=text, web_app=WebAppInfo(url=settings.WEBAPP_URL))]
    ])


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇺🇿 O'zbekcha (Lotin)", callback_data="lang:uz_lat")],
        [InlineKeyboardButton(text="🇺🇿 Ўзбекча (Кирилл)", callback_data="lang:uz_cyr")],
    ])


def start_placement_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Boshlash (10 savol, ~4 daqiqa)", callback_data="placement:start")],
        [InlineKeyboardButton(text="⏰ Keyinroq", callback_data="placement:skip")],
    ])


def test_options_kb(test_id: int, options: list, attempt_id: int = 0) -> InlineKeyboardMarkup:
    from bot.services.kontent.latex_render import to_unicode_inline
    rows = []
    for opt in options:
        label = to_unicode_inline(opt["text"])  # $...$ / \alpha → Unicode (tugmada PNG yo'q)
        rows.append([InlineKeyboardButton(
            text=f"{opt['id']}) {label[:60]}",
            callback_data=f"ans:{test_id}:{opt['id']}:{attempt_id}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def answer_letters_kb(test_id: int, options: list, attempt_id: int = 0) -> InlineKeyboardMarkup:
    """Variantlar matnда (to'liq) ko'rsatilganда — tugmaда faqat A/B/C/D.

    Formula kesilmaydi, tugma toza. Variantlar savol matniга yoziladi.
    """
    rows = []
    row = []
    for opt in options:
        row.append(InlineKeyboardButton(
            text=opt["id"],
            callback_data=f"ans:{test_id}:{opt['id']}:{attempt_id}",
        ))
        if len(row) == 2:  # 2x2 joylashuv — katta tugma, oson bosiladi
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def after_answer_kb(in_session: bool = True) -> InlineKeyboardMarkup:
    rows = []
    if in_session:
        rows.append([InlineKeyboardButton(text="➡️ Keyingi savol", callback_data="test:next")])
        rows.append([InlineKeyboardButton(text="🏁 Tugatish", callback_data="test:finish")])
    else:
        rows.append([InlineKeyboardButton(text="🔁 Yana test", callback_data="test:new")])
        rows.append([InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def topics_keyboard(topics: list) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="🎲 Tasodifiy", callback_data="topic:0")]]
    for t in topics:
        rows.append([InlineKeyboardButton(
            text=f"{t.icon} {t.name_uz_lat}",
            callback_data=f"topic:{t.id}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def journey_topics_keyboard(topics: list, progress_map: dict = None,
                            savolsiz: set = None) -> InlineKeyboardMarkup:
    """Adaptiv sikl uchun mavzular ro'yxati. progress_map: {topic_id: mastered_bool}.

    `savolsiz` — savoli hali yozilmagan mavzular. Ular ro'yxatdan
    OLIB TASHLANMAYDI (nazariyasi bor va u kerak), lekin 📖 bilan
    belgilanadi. Tarixda 339 mavzudan 221 tasi shunday edi
    (06.09.2026): o'quvchi tanlaydi, «Testni boshlash» bosadi va
    «savol yo'q» degan devorga uriladi — nimaga ekanini bilmaydi.
    """
    progress_map = progress_map or {}
    savolsiz = savolsiz or set()
    rows = []
    for t in topics:
        mark = "✅ " if progress_map.get(t.id) else ""
        quyruq = " · 📖 nazariya" if t.id in savolsiz else ""
        rows.append([InlineKeyboardButton(
            text=f"{mark}{t.icon} {t.name_uz_lat}{quyruq}",
            callback_data=f"jrn:topic:{t.id}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def journey_video_kb(topic_id: int, has_video: bool, is_premium: bool = True,
                     savol_bor: bool = True) -> InlineKeyboardMarkup:
    """Mavzu ekrani: video (kurs a'zolariga) + testni boshlash (hammaga).

    `savol_bor=False` bo'lsa «Testni boshlash» KO'RSATILMAYDI. Tugma
    bosilganda baribir «bu mavzuda savol yo'q» chiqardi — ya'ni bot
    bajara olmaydigan narsani va'da qilardi.
    """
    rows = []
    if has_video:
        label = "🎬 Mavzu videosini ko'rish" if is_premium else "🔒 Mavzu videosi (kurs a'zolariga)"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"jrn:video:{topic_id}")])
    if savol_bor:
        rows.append([InlineKeyboardButton(text="✅ Testni boshlash", callback_data=f"jrn:start:{topic_id}")])
    if not is_premium:
        rows.append([InlineKeyboardButton(text="🎓 Milliy Sertifikat kursi", callback_data="course:info")])
    rows.append([InlineKeyboardButton(text="⬅️ Mavzular", callback_data="jrn:topics")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def journey_answer_kb(test_id: int, options: list,
                      yechim_bor: bool = True) -> InlineKeyboardMarkup:
    """Test javob tugmalari (A/B/C/D) va «💡 Yechim».

    `yechim_bor` — o'rganish bosqichida bor, o'lchov testida yo'q:
    o'lchov paytida yechim ko'rsatish o'lchovni buzadi (02.09.2026).

    «🤷 Bilmadim» 03.09.2026 da OLIB TASHLANDI (egasining qarori):
    ekranda ortiqcha tugma o'quvchini chalg'itardi. Uning o'rnini
    ketma-ket xato hisobi bosdi — `journey._bilmadim_chegarasi` endi
    tugmadan emas, xato sonidan ishga tushadi.
    """
    rows = []
    row = []
    for opt in options:
        row.append(InlineKeyboardButton(text=opt["id"], callback_data=f"jans:{test_id}:{opt['id']}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    tugmalar = []
    if yechim_bor:
        # «Yechim» javobdan OLDIN bosiladi: qiynalgan o'quvchi yordam
        # oladi, lekin bunday savol ballga qo'shilmaydi.
        tugmalar.append(InlineKeyboardButton(
            text="💡 Yechim", callback_data=f"jrn:yechim:{test_id}"))
    if tugmalar:
        rows.append(tugmalar)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def journey_after_answer_kb(test_id: int, is_last: bool) -> InlineKeyboardMarkup:
    """Javobdan keyin: keyingi qadam, so'ng savol haqidagi signal.

    TARIX. 03.09.2026 da bu yerdan «🤷 Bilmadim» va «⚠️ Testda xato»
    olib tashlangan edi — javobni ko'rgan o'quvchiga tanlov emas,
    keyingi qadam kerak degan qaror bilan. «Bilmadim» qaytmaydi
    (uning o'rnini xato hisobi bosdi), lekin XATO XABARI qaytdi
    (22.09.2026, 10-band).

    Nega qaytdi. Buzuq savolni faqat mutaxassis statistikasi orqali
    topish KECHIKADI: `/zaif_savollar` savol yuzlab marta
    ishlangandan keyin uni ko'rsatadi, ya'ni xato kalit yuzlab
    o'quvchini adashtirib bo'lgan bo'ladi. Xabarni birinchi
    ko'rgan odam aytadi.

    Joylashuv muhim: signal tugmalari KEYINGI QADAMDAN KEYIN, alohida
    qatorda turadi — oqim birinchi, shikoyat ikkinchi.
    """
    rows = []
    if is_last:
        rows.append([InlineKeyboardButton(text="🏁 Natijani ko'rish", callback_data="jrn:finish")])
    else:
        rows.append([InlineKeyboardButton(text="➡️ Keyingi savol", callback_data="jrn:next")])
    rows.append([
        InlineKeyboardButton(text="⚠️ Savolda xato",
                             callback_data=f"jrn:xato:{test_id}"),
        InlineKeyboardButton(text="💬 Fikr bildirish",
                             callback_data=f"jrn:fikr:{test_id}"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def journey_result_kb(topic_id: int, passed: bool, next_topic_id: int = 0) -> InlineKeyboardMarkup:
    """Yakun ekrani: o'tsa keyingi mavzu, o'tmasa qayta ishlash."""
    rows = []
    if passed:
        if next_topic_id:
            rows.append([InlineKeyboardButton(text="➡️ Keyingi mavzu", callback_data=f"jrn:topic:{next_topic_id}")])
        rows.append([InlineKeyboardButton(text="🔁 Yana ishlash", callback_data=f"jrn:start:{topic_id}")])
    else:
        rows.append([InlineKeyboardButton(text="🎬 Mavzu videosini qayta ko'rish", callback_data=f"jrn:video:{topic_id}")])
        rows.append([InlineKeyboardButton(text="🔁 Qayta ishlash", callback_data=f"jrn:start:{topic_id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Mavzular", callback_data="jrn:topics")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def premium_packages_kb(fan=None) -> InlineKeyboardMarkup:
    """Tariflar — har tugmada oyiga tushadigan narx ham ko'rsatiladi.

    Ilgari «eng tejamli» yorlig'i 6 oyda turardi, lekin hisob boshqacha:
    6 oy → oyiga 150 000, 12 oy → oyiga 133 000. Yorliq eng arzon
    variantda turishi kerak, aks holda u odamni noto'g'ri yo'naltiradi.
    """
    from bot.services import narxlar as _N                # fan: o'quvchi turgan fan, tugmadagi narx to'lov summasi bilan bir xil
    intensiv = [[InlineKeyboardButton(text=f"🔥 {nom} intensiv — {_N.som('kurs_intensiv', k)} so'm", callback_data=f"pkg:{kod}")]
                for nom, k, kod in (("Tarix", "tarix", "int_tarix"), ("Geografiya", "geografiya", "int_geo")) if _N.bor("kurs_intensiv", k)]
    return InlineKeyboardMarkup(inline_keyboard=[
        # 29.09.2026: yagona tarif — kanal postidagi narx bilan bir xil.
        # 11.10.2026: asosiy yo'l — admin. U birinchi turadi.
        [InlineKeyboardButton(text="💬 Adminga yozish — ulanish 2 daqiqa", url=settings.admin_url)],
        *intensiv,
        [InlineKeyboardButton(text="💎 Bot Premium — fan bo'yicha obuna", callback_data="bp:start")],
        [InlineKeyboardButton(text=f"⭐ Oylik kurs — {__import__('bot.services.narxlar', fromlist=['som']).som('kurs_oy', fan)} so'm",
                              callback_data="pkg:prem_1oy")],
        [InlineKeyboardButton(text=f"📅 2 oylik kurs — {__import__('bot.services.narxlar', fromlist=['som']).som('kurs_2oy', fan)} so'm",
                              callback_data="pkg:prem_2oy")],
        [InlineKeyboardButton(text="\U0001F3E0 Bosh menyu", callback_data="menu:home")],
    ])


def services_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 PREMIUM obuna (bot xizmatlari)", callback_data="service:premium")],
        [InlineKeyboardButton(text="🎓 MILLIY SERTIFIKAT (promokod)", callback_data="service:sertifikat")],
        [InlineKeyboardButton(text="💬 Adminga yozish", url=settings.admin_url)],
    ])


def admin_main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 ADMIN PRO PANEL", callback_data="adv:menu")],
        [
            InlineKeyboardButton(text="🩺 Diagnostika", callback_data="exp:diag"),
            InlineKeyboardButton(text="📊 Statistika", callback_data="admin:stats"),
        ],
        [InlineKeyboardButton(text="🎬 Mutaxassislar", callback_data="exp:list")],
        [InlineKeyboardButton(text="💎 Kutilayotgan to'lovlar (Premium)", callback_data="admin:pending_payments")],
        [
            InlineKeyboardButton(text="🎓 Sertifikat ruxsatlari", callback_data="admin:grants"),
            InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin:users"),
        ],
        [InlineKeyboardButton(text="🔍 Testlarni ko'rish", callback_data="tb:start")],
        [InlineKeyboardButton(text="➕ Test qo'shish (avto)", callback_data="admin:add_ai_test")],
        [InlineKeyboardButton(text="📢 Broadcast", callback_data="admin:broadcast")],
    ])


def payment_verify_kb(payment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"pay_verify:{payment_id}"),
         InlineKeyboardButton(text="❌ Rad qilish", callback_data=f"pay_reject:{payment_id}")],
    ])


def ai_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎯 Eng tushadigan testlar", callback_data="ai:test")],
        [InlineKeyboardButton(text="👨‍🏫 Tutor (suhbat)", callback_data="ai:tutor")],
        [InlineKeyboardButton(text="📝 Mavzuni tushuntirish", callback_data="ai:explain")],
        [InlineKeyboardButton(text="🎯 DTM Mock Test", callback_data="ai:mock")],
        [InlineKeyboardButton(text="🎤 Speaking mashq (karaoke)", callback_data="karaoke:start")],
    ])


def journey_birga_kb(test_id: int, options: list) -> InlineKeyboardMarkup:
    """«Birga ishlaymiz» bosqichi — faqat A/B/C/D.

    Yechim allaqachon ekranda ko'rsatilgan, shuning uchun «💡 Yechim»
    tugmasi ortiqcha. Javob `jbirga:` prefiksi bilan ketadi: bu
    savollar ballga qo'shilmaydi va ularni oddiy javobdan ajratish
    kerak (`journey.cb_birga_javob`).
    """
    rows = []
    row = []
    for opt in options:
        row.append(InlineKeyboardButton(
            text=opt["id"], callback_data=f"jbirga:{test_id}:{opt['id']}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def journey_qism_result_kb(topic_id: int, qism_id: int, keyingi_qism,
                           otdi: bool, video_bor: bool = False,
                           keyingi_mavzu=None
                           ) -> InlineKeyboardMarkup:
    """Qism yakuni tugmalari.

    `journey_result_kb` dan alohida: u MAVZU darajasi uchun va
    «Keyingi mavzu» / `jrn:start:` chiqaradi — qism ekranida bular
    noto'g'ri joyga olib boradi.

    KEYINGI MAVZU TUGMASI (06.09.2026 talabi). Qismlar tugagach bu
    yerda yagona tugma «🏁 Mavzu testini qayta ishlash» qolardi — ya'ni
    100% bilan tugatgan o'quvchini ham o'sha mavzuning o'ziga
    qaytarardi. Oldinga yo'l faqat «Mavzular» ro'yxati orqali edi va
    darslik tartibi yo'qolardi.
    """
    rows = []
    if otdi:
        if keyingi_qism is not None:
            rows.append([InlineKeyboardButton(
                text=f"➡️ Keyingi qism: {keyingi_qism.name[:28]}",
                callback_data=f"jrn:qism:{topic_id}:{keyingi_qism.id}")])
        else:
            if keyingi_mavzu is not None:
                rows.append([InlineKeyboardButton(
                    text=f"➡️ Keyingi mavzu: {keyingi_mavzu.name_uz_lat[:26]}",
                    callback_data=f"jrn:topic:{keyingi_mavzu.id}")])
            rows.append([InlineKeyboardButton(
                text="🏁 Mavzu testini qayta ishlash",
                callback_data=f"jrn:start:{topic_id}")])
    else:
        rows.append([InlineKeyboardButton(
            text="🔁 Shu qismni qayta ishlash",
            callback_data=f"jrn:qism:{topic_id}:{qism_id}")])
        rows.append([InlineKeyboardButton(
            text="📖 Nazariyani qayta ko'rish",
            callback_data=f"jrn:nqism:{qism_id}")])
        if video_bor:
            rows.append([InlineKeyboardButton(
                text="🎬 Qism videosini qayta ko'rish",
                callback_data=f"jrn:qvideo:{qism_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
