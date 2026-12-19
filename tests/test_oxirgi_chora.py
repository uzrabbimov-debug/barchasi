# -*- coding: utf-8 -*-
"""«Oxirgi chora» handleri faqat shaxsiy suhbatda ishlashi.

Nega. Bot kanalga admin qilib qo'yilgan bo'lsa, kanal postlari ham
yangilanish bo'lib keladi. Filtrsiz handler ularga «Buni tushunmadim»
deb javob berardi — bot o'z kanalini axlatga to'ldirardi. Bu jonli
botda ko'rindi: Telegram xizmat akkaunti (777000) orqali kelgan kanal
posti shu javobni qo'zg'atdi.

Filtrlar xulq-atvori bo'yicha tekshiriladi — ularning matn ko'rinishi
emas: `MagicFilter` obyektining `str()` i hech narsa aytmaydi.
"""
from types import SimpleNamespace

from bot.handlers import oxirgi_chora


def _filtrlar(nomi: str):
    """Handlerga biriktirilgan MagicFilter obyektlari.

    `h.filters[i].callback` — aiogram o'rab qo'ygan chaqiriladigan
    obyekt; MagicFilter ning o'zi uning `magic` maydonida turadi.
    """
    for h in (list(oxirgi_chora.router.message.handlers)
              + list(oxirgi_chora.router.callback_query.handlers)):
        if h.callback.__name__ == nomi:
            return [getattr(f.callback, "magic", f.callback) for f in h.filters]
    raise AssertionError(f"{nomi} topilmadi")


def _otadimi(filtrlar, hodisa) -> bool:
    """Hamma filtr rozi bo'lsa — handler ishga tushadi."""
    natija = []
    for f in filtrlar:
        rezolver = getattr(f, "resolve", None)
        natija.append(bool(rezolver(hodisa)) if rezolver else bool(f(hodisa)))
    return all(natija)


def _xabar(chat_turi: str = "private", user_id: int = 555,
           matn: str = "salom"):
    return SimpleNamespace(
        text=matn,
        chat=SimpleNamespace(type=chat_turi),
        from_user=SimpleNamespace(id=user_id),
    )


def test_shaxsiy_suhbatdagi_xabar_ushlanadi():
    assert _otadimi(_filtrlar("ushlanmagan_matn"), _xabar())


def test_kanal_postiga_javob_berilmaydi():
    assert not _otadimi(_filtrlar("ushlanmagan_matn"),
                        _xabar(chat_turi="channel"))
    assert not _otadimi(_filtrlar("ushlanmagan_matn"),
                        _xabar(chat_turi="supergroup"))


def test_telegram_xizmat_akkaunti_chetlab_otiladi():
    """777000 — Telegram'ning o'z akkaunti (kanal posti shundan keladi)."""
    assert not _otadimi(_filtrlar("ushlanmagan_matn"), _xabar(user_id=777000))


def test_matnsiz_xabar_ushlanmaydi():
    """Rasm yoki stiker — «tushunmadim» demasin."""
    assert not _otadimi(_filtrlar("ushlanmagan_matn"), _xabar(matn=None))


def test_tugma_faqat_shaxsiy_suhbatda():
    filtrlar = _filtrlar("ushlanmagan_tugma")
    shaxsiy = SimpleNamespace(
        data="test", message=SimpleNamespace(chat=SimpleNamespace(type="private")),
        from_user=SimpleNamespace(id=555))
    kanal = SimpleNamespace(
        data="test", message=SimpleNamespace(chat=SimpleNamespace(type="channel")),
        from_user=SimpleNamespace(id=555))
    assert _otadimi(filtrlar, shaxsiy)
    assert not _otadimi(filtrlar, kanal)


def test_router_eng_oxirida_ulangan():
    """Bu router boshqa hammasidan keyin turishi shart.

    Aks holda u o'zidan keyingi routerlarning xabarlarini yeb qo'yadi va
    bot butunlay ishlamay qoladi.
    """
    import ast
    from pathlib import Path

    daraxt = ast.parse(Path("bot/main.py").read_text(encoding="utf-8"))
    tartib = []
    for tugun in ast.walk(daraxt):
        if (isinstance(tugun, ast.Call)
                and getattr(tugun.func, "attr", "") == "include_router"):
            for arg in tugun.args:
                qiymat = getattr(arg, "value", None)
                if isinstance(qiymat, ast.Name):
                    tartib.append(qiymat.id)

    assert tartib and tartib[-1] == "oxirgi_chora", (
        f"oxirgi_chora eng oxirida emas: {tartib[-3:]}")
