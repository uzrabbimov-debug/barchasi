# -*- coding: utf-8 -*-
"""Savol kartasini telefon o'lchamiga moslash.

Nega bu muhim. A4 betdan kesilgan karta telefonda uch barobar kichrayadi
va savol o'qilmaydi — bu o'quvchi uchun testni buzadigan nuqson, lekin
hech qanday xato bermaydi: rasm «bor», faqat o'qib bo'lmaydi. Shuning
uchun bo'lish mantig'i shu yerda qat'iy tekshiriladi.

Testlar ham numpy'siz: modul serverda ishlaydi va u yerda numpy yo'q.
"""
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from bot.services import mock_rasm as mr


def _karta(yol: Path) -> Path:
    """Sinov kartasi: tor matn, keng chizma, tor variantlar ustuni."""
    rasm = Image.new("RGB", (1000, 700), "white")
    ch = ImageDraw.Draw(rasm)
    ch.rectangle([20, 20, 560, 130], fill="black")         # savol matni
    ch.rectangle([20, 260, 960, 400], fill="black")        # keng chizma
    ch.rectangle([20, 520, 200, 680], fill="black")        # variantlar
    rasm.save(yol)
    return yol


def _ink_kengligi(im: Image.Image, y0: float, y1: float) -> float:
    """Berilgan bo'lakdagi mazmunning eni (rasm eniga nisbatan)."""
    bolak = im.crop((0, int(im.height * y0), im.width, int(im.height * y1)))
    quti = mr._niqob(bolak).getbbox()
    return 0.0 if quti is None else (quti[2] - quti[0]) / im.width


def test_bolaklar_bosh_satrlar_boyicha_ajratiladi(tmp_path):
    b = mr.bolaklar(_karta(tmp_path / "01.png"))
    assert len(b) == 3
    assert all(x.fayl.exists() for x in b)


def test_keng_bolak_butun_enni_egallaydi(tmp_path):
    b = mr.bolaklar(_karta(tmp_path / "01.png"))
    eng_keng = max(b, key=lambda x: x.kenglik)
    assert eng_keng.ulush == 100.0


def test_tor_bolak_kattalashadi_lekin_chegara_bilan(tmp_path):
    """Tor variantlar ustuni kattalashadi — lekin cheksiz emas."""
    b = mr.bolaklar(_karta(tmp_path / "01.png"))
    tor = min(b, key=lambda x: x.kenglik)
    tabiiy = tor.kenglik / max(x.kenglik for x in b) * 100
    assert tor.ulush > tabiiy                       # kattalashdi
    assert tor.ulush <= tabiiy * mr.MAX_KATTALASH + 0.1


def test_mayda_bolak_qoshnisiga_qoshiladi(tmp_path):
    """Savol raqami kabi mayda bo'lak alohida yo'lakcha bo'lib qolmaydi."""
    yol = tmp_path / "02.png"
    rasm = Image.new("RGB", (1000, 500), "white")
    ch = ImageDraw.Draw(rasm)
    ch.rectangle([20, 20, 60, 50], fill="black")           # «1.» — mayda
    ch.rectangle([20, 120, 960, 260], fill="black")        # savol matni
    ch.rectangle([20, 360, 300, 480], fill="black")        # variantlar
    rasm.save(yol)

    b = mr.bolaklar(yol)
    assert len(b) == 2                       # «1.» matn bilan qo'shildi
    assert b[0].balandlik > 200              # raqam + matn bitta bo'lakda


def test_bolaklar_keshlanadi(tmp_path):
    yol = _karta(tmp_path / "01.png")
    birinchi = mr.bolaklar(yol)
    vaqt = birinchi[0].fayl.stat().st_mtime_ns
    ikkinchi = mr.bolaklar(yol)
    assert ikkinchi[0].fayl.stat().st_mtime_ns == vaqt    # qayta yozilmadi


def test_telefon_kartasi_tik_va_matn_kengroq(tmp_path):
    """Yig'ma kartada tor bo'lak asl kartadagidan kengroq joy egallaydi."""
    yol = _karta(tmp_path / "01.png")
    karta = mr.telefon_kartasi(yol)
    assert karta != yol

    asl = Image.open(yol)
    yangi = Image.open(karta)
    assert yangi.width == mr.KARTA_ENI

    # Variantlar ustuni: aslida enning ~18% i, yig'ma kartada ancha kengroq
    assert _ink_kengligi(yangi, 0.7, 1.0) > _ink_kengligi(asl, 0.7, 1.0) * 1.5


def test_bir_bolakli_karta_yigilmaydi(tmp_path):
    """Bo'linmaydigan kartani qayta yasashning ma'nosi yo'q."""
    yol = tmp_path / "03.png"
    rasm = Image.new("RGB", (600, 120), "white")
    ImageDraw.Draw(rasm).rectangle([10, 10, 590, 110], fill="black")
    rasm.save(yol)
    assert mr.telefon_kartasi(yol) == yol


@pytest.mark.parametrize("slug", ["ms-f-01-tayanch", "tarix-mock-2026-03-22",
                                  "mat-mock-3"])
def test_haqiqiy_kartalar_bolinadi(slug):
    """Jonli mock rasmlari ham bo'lina olishi kerak (buzilmagan PNG)."""
    papka = Path("data/mock_rasm") / slug
    if not papka.is_dir():
        pytest.skip(f"{slug} rasmlari yo'q")
    birinchi = sorted(papka.glob("[0-9]*.png"))[0]
    b = mr.bolaklar(birinchi)
    assert b and all(0 < x.ulush <= 100 for x in b)
