# -*- coding: utf-8 -*-
"""Mock variantining matnini `*-variant.md` dan o'qish.

Nega bankdan emas. `mock_test_items.question_id` savol bankasiga ishora
qiladi, lekin Y-2 (moslashtirish) va ba'zi O (ochiq) topshiriqlari bankdagi
4 variantli savoldan **qayta ishlangan** (`derived = 1`). Bankdagi asl
rasmni ko'rsatish ikki xato tug'diradi: moslashtirish savoli A–D bo'lib
qoladi va ochiq savolda javob variantlar ichida ko'rinib turadi.

Variant `.md` — mock qurilishining yakuniy mahsuloti va PDF bilan bir xil
matn. Shuning uchun botdagi savol matni ham shu yerdan olinadi.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

_SLOT_RE = re.compile(r"^\*\*(\d{1,2})\.\*\*", re.M)
_QISM_RE = re.compile(r"^##\s+(I{1,3})\s+qism", re.M)
_JAVOB_CHIZIQ_RE = re.compile(r"^\s*\*Javob:\*.*$", re.M)
_BALL_RE = re.compile(r"`\[[^\]]*ball\]`")
_RASM_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
# Qog'ozdagi varaqaga tegishli ko'rsatma — botda ma'nosiz
_VARAQA_RE = re.compile(r"^\s*\*\*Diqqat!\*\*.*$", re.M)


@dataclass
class Variant:
    slug: str
    slotlar: dict[int, str] = field(default_factory=dict)
    # Bo'lim muqaddimasi: {boshlanish_slot: matn}. Y-2 da javob variantlari
    # jadvali uch topshiriq uchun umumiy — u alohida saqlanadi.
    muqaddima: dict[int, str] = field(default_factory=dict)
    # Chizmali topshiriqlar: {slot_no: rasm fayli yo'li}
    rasmlar: dict[int, str] = field(default_factory=dict)
    # Rasm chizish uchun xom ma'lumot (HTML'siz):
    #   savol matni variantlarsiz va variantlar ro'yxati alohida
    xom_savol: dict[int, str] = field(default_factory=dict)
    xom_variantlar: dict[int, list[dict]] = field(default_factory=dict)

    def savol_va_variantlar(self, slot_no: int) -> tuple[str, list[dict]]:
        """Rasm chizish uchun: (savol matni, variantlar ro'yxati)."""
        return (self.xom_savol.get(slot_no, ""),
                self.xom_variantlar.get(slot_no, []))

    def matn(self, slot_no: int) -> Optional[str]:
        return self.slotlar.get(slot_no)

    def rasm(self, slot_no: int) -> Optional[str]:
        return self.rasmlar.get(slot_no)

    def muqaddima_matni(self, slot_no: int) -> Optional[str]:
        """Shu slotdan oldin keladigan eng yaqin umumiy muqaddima."""
        mos = [s for s in self.muqaddima if s <= slot_no]
        return self.muqaddima[max(mos)] if mos else None


def _tozala(matn: str) -> str:
    """Bo'sh javob chizig'i, ball yorlig'i va varaqa ko'rsatmasini olib tashlaydi."""
    matn = _JAVOB_CHIZIQ_RE.sub("", matn)
    matn = _BALL_RE.sub("", matn)
    matn = _VARAQA_RE.sub("", matn)
    matn = _RASM_RE.sub("", matn)
    matn = matn.replace("\\medskip", "").replace("\\smallskip", "")
    matn = re.sub(r"_{3,}", "____", matn)
    matn = re.sub(r"\n{3,}", "\n\n", matn)
    return matn.strip()


_VARIANT_RE = re.compile(r"^\s*-?\s*([A-F])\)\s*(.+?)\s*$", re.M)


def _savolni_ajrat(matn: str) -> tuple[str, list[dict]]:
    """Matndan javob variantlarini ajratib oladi.

    Variant `.md` da variantlar `- A) $n+1$` ko'rinishida alohida qatorda
    turadi. Rasm chizish uchun ular savol matnidan ajratilishi kerak:
    `latex_render.render_test_card_png` savol va variantlarni alohida
    joylashtiradi (variant yorlig'i qalin, matni chapga tekislangan).
    """
    variantlar = [{"id": m.group(1), "text": m.group(2)}
                  for m in _VARIANT_RE.finditer(matn)]
    if not variantlar:
        return matn.strip(), []
    savol = _VARIANT_RE.sub("", matn).strip()
    savol = re.sub(r"\n{3,}", "\n\n", savol)
    return savol, variantlar


def _telegram_html(matn: str) -> str:
    """Markdown ta'kidini Telegram HTML ga o'giradi.

    `$...$` ichiga tegilmaydi — uni `latex_render` o'zi qayta ishlaydi.
    """
    qatorlar = []
    for q in matn.split("\n"):
        s = q.strip()
        if s.startswith("- "):            # "- A) ..." -> "A) ..."
            s = s[2:]
        qatorlar.append(s)
    matn = "\n".join(qatorlar)
    matn = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", matn, flags=re.S)
    return matn


def _jadvalni_qatorga(matn: str) -> str:
    """Markdown jadvalini oddiy qatorlarga aylantiradi (Telegram jadvalni
    ko'rsatmaydi — ustun chiziqlari faqat shovqin qo'shadi)."""
    qatorlar = []
    for q in matn.split("\n"):
        s = q.strip()
        if s.startswith("|") and set(s) <= set("|-: "):
            continue                              # ajratgich qatori
        if s.startswith("|"):
            hujayralar = [h.strip() for h in s.strip("|").split("|") if h.strip()]
            if len(hujayralar) == 1 and hujayralar[0].lower().startswith("javob variant"):
                qatorlar.append(f"<b>{hujayralar[0]}</b>")
            else:
                qatorlar.append("  ".join(hujayralar))
            continue
        qatorlar.append(q)
    return "\n".join(qatorlar)


def parse(matn: str, slug: str = "", bazaviy: Optional[Path] = None) -> Variant:
    """Variant markdown matnidan slot matnlarini ajratadi.

    `bazaviy` — `.md` faylning papkasi; chizma yo'llari shunga nisbatan
    hisoblanadi.
    """
    v = Variant(slug=slug)

    # Hujjat oxiridagi metadata bo'limi savol emas — kesib tashlanadi
    kesim = re.split(r"^##\s+Metadata", matn, maxsplit=1, flags=re.M)[0]

    joylar = [(m.start(), int(m.group(1))) for m in _SLOT_RE.finditer(kesim)]
    if not joylar:
        return v

    for i, (boshi, slot_no) in enumerate(joylar):
        oxiri = joylar[i + 1][0] if i + 1 < len(joylar) else len(kesim)
        bolak = kesim[boshi:oxiri]
        # `**12.**` sarlavhasini olib tashlaymiz — raqam prefiksda ko'rsatiladi
        bolak = _SLOT_RE.sub("", bolak, count=1)
        # Keyingi `## qism` sarlavhasi shu bo'lakka tushib qolmasin
        bolak = re.split(r"^##\s", bolak, maxsplit=1, flags=re.M)[0]
        bolak = bolak.rstrip().rstrip("-").rstrip()

        rasm = _RASM_RE.search(bolak)
        if rasm:
            yol = Path(rasm.group(1))
            v.rasmlar[slot_no] = str((bazaviy / yol) if bazaviy and not yol.is_absolute() else yol)

        tozalangan = _jadvalni_qatorga(_tozala(bolak))
        v.slotlar[slot_no] = _telegram_html(tozalangan)

        # Rasm uchun xom ko'rinish: HTML yo'q, variantlar alohida
        savol, variantlar = _savolni_ajrat(tozalangan)
        v.xom_savol[slot_no] = savol
        v.xom_variantlar[slot_no] = variantlar

    # Muqaddima: `## II qism` sarlavhasi bilan birinchi topshiriq orasi
    for m in _QISM_RE.finditer(kesim):
        keyingi = [(b, n) for b, n in joylar if b > m.start()]
        if not keyingi:
            continue
        boshi, slot_no = keyingi[0]
        blok = kesim[m.end():boshi]
        blok = re.sub(r"^[^\n]*\n", "", blok, count=1)     # sarlavha qoldig'i
        blok = _telegram_html(_jadvalni_qatorga(_tozala(blok)))
        if blok:
            v.muqaddima[slot_no] = blok

    return v


_KESH: dict[str, Variant] = {}


def yukla(variant_path: Optional[str], slug: str = "") -> Optional[Variant]:
    """Variantni fayldan o'qiydi (natija keshlanadi).

    Fayl topilmasa None qaytadi — chaqiruvchi "botda ishlash" rejimini
    o'chirib, "javob topshirish" rejimini taklif qilishi kerak.
    """
    if not variant_path:
        return None
    if variant_path in _KESH:
        return _KESH[variant_path]

    yol = Path(variant_path)
    if not yol.is_absolute():
        yol = Path.cwd() / yol
    if not yol.exists():
        return None

    try:
        matn = yol.read_text(encoding="utf-8")
    except OSError:
        return None

    v = parse(matn, slug=slug, bazaviy=yol.parent)
    _KESH[variant_path] = v
    return v
