# -*- coding: utf-8 -*-
"""«🎬 Video joylash» tugmasi bo'limlar ro'yxatini ochsin.

Nuqson (skrinshot, 03.09.2026). Video admin tugmani bosdi — javobda
faqat o'sha menyuning o'zi qaytdi, bo'limlar ro'yxati chiqmadi. U
mavzular qayerdaligini topa olmadi.

Sabab: xuddi shu matnni IKKI handler ushlaydi —
`admin_menyu.btn_video` va `expert_flow.open_upload`. `main.py` da
`admin_menyu` routeri OLDIN ulanadi, shuning uchun ro'yxatli handler
hech qachon ishlamasdi. Ekranda xato ko'rinmaydi: menyu «ishlayotgan»
bo'lib tuyuladi.
"""
import ast
import pathlib

ILDIZ = pathlib.Path(__file__).resolve().parents[1]


def _funksiya(fayl: str, nom: str) -> str:
    manba = (ILDIZ / fayl).read_text(encoding="utf-8")
    for tugun in ast.walk(ast.parse(manba)):
        if (isinstance(tugun, (ast.FunctionDef, ast.AsyncFunctionDef))
                and tugun.name == nom):
            return ast.unparse(tugun)
    raise AssertionError(f"{fayl}: {nom} topilmadi")


def test_video_tugmasi_royxat_ochadi():
    """G'olib handler bo'limlar ro'yxatini yuborishi shart."""
    kod = _funksiya("bot/handlers/admin_menyu.py", "btn_video")
    assert "_blocks_view" in kod, (
        "«Video joylash» tugmasi ro'yxatni ochmayapti — video admin "
        "mavzularga yetib bora olmaydi.")


def test_royxat_fan_boyicha_suziladi():
    """Fizika videochisi matematika bloklarini ko'rmasin."""
    kod = _funksiya("bot/handlers/admin_menyu.py", "btn_video")
    assert "faol_fan" in kod


def test_bosh_royxatda_sabab_aytiladi():
    """Bo'sh ekran o'rniga — nima qilish kerakligi."""
    kod = _funksiya("bot/handlers/admin_menyu.py", "btn_video")
    assert "inline_keyboard" in kod, "bo'sh ro'yxat tekshirilmayapti"
    assert "section_no" in kod, "sabab tushuntirilmagan"


def test_ikki_handler_borligi_hujjatlashtirilgan():
    """Kelajakda kimdir `expert_flow` dagisini «ishlamayapti» deb
    o'chirib yubormasin — sabab izohda yozilgan bo'lsin."""
    kod = _funksiya("bot/handlers/admin_menyu.py", "btn_video")
    assert "expert_flow" in kod and "router" in kod


def test_tugma_matni_ozgarmagan():
    """Ikkala handler bir xil matnni ushlaydi — matn o'zgarsa, biri
    jimgina o'lik qoladi."""
    admin = (ILDIZ / "bot" / "handlers" / "admin_menyu.py").read_text(
        encoding="utf-8")
    oqim = (ILDIZ / "bot" / "handlers" / "expert_flow.py").read_text(
        encoding="utf-8")
    assert 'T_VIDEO = "🎬 Video joylash"' in admin
    assert '"🎬 Video joylash"' in oqim
