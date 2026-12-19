from aiogram.fsm.state import State, StatesGroup


class Onboarding(StatesGroup):
    lang = State()
    # Fan daraja testidan OLDIN so'raladi: aks holda birinchi test
    # sukut bo'yicha matematikadan bo'lardi va tarixga kelgan odam
    # begona savollarga javob berardi (05.09.2026).
    fan = State()
    placement = State()


class TestFlow(StatesGroup):
    in_session = State()
    awaiting_answer = State()


class JourneyFlow(StatesGroup):
    """Adaptiv o'quv sikli: mavzu videosi → test → 80% gate."""
    watching_video = State()
    in_test = State()


class SavolFikri(StatesGroup):
    """«💬 Fikr bildirish» — o'quvchi savol haqida izoh yozadi.

    ALOHIDA HOLAT: test oqimidagi `JourneyFlow.in_test` da yozilgan
    matn OCHIQ JAVOB deb qabul qilinadi (`msg_ochiq_javob`). Fikr
    matni o'sha yerga tushib qolmasin — u javob emas.
    """
    matn = State()


class PlacementFlow(StatesGroup):
    """Daraja aniqlash (diagnostika) testi — kurs a'zosi kirganda."""
    in_test = State()


class AdminVideoFlow(StatesGroup):
    """Admin mutaxassis videolarini mavzularga biriktiradi."""
    choosing_topic = State()
    awaiting_main_video = State()
    awaiting_micro_video = State()


class ExpertUploadFlow(StatesGroup):
    """Mutaxassis usul turiga video yuklaydi.

    Oqim: usul turi tanlash → 🎲 misol (AI rasm) → video yuklash → qiyinlik so'rash.
    """
    awaiting_video = State()       # generatsiya qilingan misol yuborildi, video kutilmoqda
    awaiting_difficulty = State()  # video keldi, qiyinlik darajasi so'ralmoqda
    awaiting_edit = State()        # mutaxassis misol matnini tahrirlamoqda
    awaiting_channel = State()     # admin yopiq kanal ID/forward yuboryapti
    awaiting_rename = State()      # mutaxassis mavzu/qism/usul turi nomini tahrirlamoqda


class AiTutor(StatesGroup):
    chatting = State()


class MavzuUstozi(StatesGroup):
    """Mavzuga qulflangan ustoz suhbati.

    `AiTutor` dan farqi: u umumiy suhbat, bu esa BITTA mavzu ichida
    qoladi va o'sha mavzuning qo'llanmasi bilan ishlaydi.
    """

    suhbat = State()


class PaymentFlow(StatesGroup):
    selecting_package = State()
    awaiting_receipt = State()


class AdminFlow(StatesGroup):
    broadcast_text = State()
    add_test_topic = State()


class SotuvYozish(StatesGroup):
    """Sotuvni ketma-ket so'rash: ism -> telefon -> summa.

    Bir qatorlik yozuv ham qabul qilinadi (`/sotuv Ali +998... 200000`);
    bu holat faqat tugma bosilganda ishlaydi.
    """

    ism = State()
    telefon = State()
    summa = State()


class YangiSotuv(StatesGroup):
    """Sotuv admini yangi sotuvni ketma-ket kiritadi.

    `SotuvYozish` dan farqi: bu oqim mijoz, tarif, real to'langan
    summa va to'lov usulini ham so'raydi va OXIRIDA tasdiqlash
    oynasini ko'rsatadi — bazaga faqat «✅ Tasdiqlash» dan keyin
    yoziladi. Eski oqim joyida qoladi.
    """

    tur = State()
    ism = State()
    familiya = State()
    telefon = State()
    fan = State()
    kitob = State()
    tarif = State()
    muddat = State()
    muddat_sana = State()
    summa = State()
    tolov = State()
    chek = State()
    izoh = State()
    tasdiq = State()


class ObunaBerish(StatesGroup):
    """Sotuvsiz, qo'lda obuna berish: mijoz qidirish → fan → tarif."""

    qidiruv = State()
    fan = State()
    tarif = State()
    tasdiq = State()


class MijozQidiruv(StatesGroup):
    """Telefon / Telegram ID / username / ism bo'yicha qidirish."""

    sorov = State()


class SavolNazorati(StatesGroup):
    """Mutaxassis savolni tekshiradi."""

    qidiruv = State()
    izoh = State()
