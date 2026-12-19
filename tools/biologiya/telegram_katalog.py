# -*- coding: utf-8 -*-
"""Ochiq Telegram kanallaridagi hujjatlarni RO'YXATGA OLADI.

NIMA QILA OLMAYDI — va nega.

Bu skript fayllarni YUKLAB OLMAYDI. Telegram kanalidagi hujjatni
olish uchun ikki yo'ldan biri kerak:

  · bot o'sha kanalning a'zosi bo'lishi (uchinchi tomon kanalida
    bu mumkin emas), yoki
  · foydalanuvchi hisobi orqali MTProto sessiyasi (api_id/api_hash).

Ikkalasi ham hozir yo'q. Shuning uchun skript ochiq `t.me/s/<kanal>`
ko'rinishidan FAQAT metama'lumot yig'adi: hujjat nomi, hajmi,
sanasi va post havolasi. Bu ham qimmatli — jamoa qaysi kanalda
nima borligini ko'rib, kerakligini qo'lda oladi.

HUQUQ. Faqat ochiq (public) kanallarning ochiq web ko'rinishi
o'qiladi; hech qanday yopiq guruh, pullik kurs materiali yoki
login talab qiladigan joyga kirilmaydi. Kanal tavsifida pullik
kurs belgilari topilsa (narx, «to'lov», «kurs») bu ALOHIDA
belgilanadi: bunday kanalning fayllari mualliflik huquqi bilan
himoyalangan bo'lishi mumkin va ularni UZZEHN bankiga ko'chirish
mumkin emas.

    venv/Scripts/python.exe tools/biologiya/telegram_katalog.py
    venv/Scripts/python.exe tools/biologiya/telegram_katalog.py --bet 5 --excel
"""
from __future__ import annotations

import argparse
import html
import json
import re
import ssl
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "09_import" / "_telegram_katalog.json"
KATALOG = FAN / "Biologiya_materiallar_bazasi.xlsx"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# Nomzodlar faylidagi telegram manbalaridan olinadi
NOMZODLAR = Path(__file__).with_name("nomzodlar.json")

# Pullik kurs belgilari — kanal tavsifi va postlarida
PULLIK_NAQSH = re.compile(
    r"to‘lov|to'lov|so‘m|so'm|ming\s|narx|kurs(ga|imiz)?\s|reklama|"
    r"obuna\s*to|@\w*admin\w*\s*ga", re.I)

# Biologiya/MS ga aloqadorlik belgilari — fayl nomida
FOYDALI_NAQSH = re.compile(
    r"biolog|milliy|sertifikat|test|mock|yozma|genetik|dnk|atf|atp|"
    r"mitoz|meyoz|rash|rasch|blok|variant|javob|kalit|\d{2,3}\s*talik", re.I)

# Aniq foydasiz fayllar (shaxsiy natija varaqalari, reklama)
FOYDASIZ_NAQSH = re.compile(r"test_result_\d+|natija_\d+|reklama|prays", re.I)


@dataclass
class Hujjat:
    kanal: str
    nom: str
    hajm: str
    sana: str
    post: str
    foydali: bool = False
    izoh: str = ""


@dataclass
class Kanal:
    username: str
    sarlavha: str = ""
    tavsif: str = ""
    pullik_belgisi: bool = False
    hujjatlar: list = field(default_factory=list)
    xato: str = ""


def _ctx():
    c = ssl.create_default_context()
    c.check_hostname = False
    c.verify_mode = ssl.CERT_NONE
    return c


def _oqi(url: str, timeout: int = 40) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, context=_ctx(), timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def _hujjatlar(kanal: str, h: str) -> tuple[list[Hujjat], int | None]:
    """Bir betdagi hujjatlar va eng kichik post raqami (paging uchun)."""
    natija: list[Hujjat] = []
    # Har bir post blokini alohida ajratamiz — nom/hajm/sana bir-biriga
    # to'g'ri kelishi uchun (global `findall` ularni aralashtirib
    # yuborardi: hujjatsiz postlar sanani surib qo'yadi).
    bloklar = re.split(r'<div class="tgme_widget_message[ "]', h)
    raqamlar = []
    for b in bloklar:
        m_post = re.search(r'data-post="([^"]+)"', b)
        if m_post:
            try:
                raqamlar.append(int(m_post.group(1).split("/")[-1]))
            except ValueError:
                pass
        m_nom = re.search(
            r'tgme_widget_message_document_title[^>]*>([^<]{2,200})<', b)
        if not m_nom:
            continue
        m_hajm = re.search(
            r'tgme_widget_message_document_extra[^>]*>([^<]{1,40})<', b)
        m_sana = re.search(r'<time[^>]*datetime="([^"]+)"', b)
        nom = html.unescape(m_nom.group(1)).strip()
        natija.append(Hujjat(
            kanal=kanal,
            nom=nom,
            hajm=(m_hajm.group(1).strip() if m_hajm else ""),
            sana=(m_sana.group(1)[:10] if m_sana else ""),
            post=(f"https://t.me/{kanal}/{m_post.group(1).split('/')[-1]}"
                  if m_post else f"https://t.me/{kanal}"),
        ))
    return natija, (min(raqamlar) if raqamlar else None)


def _baho(h: Hujjat, pullik: bool) -> None:
    if FOYDASIZ_NAQSH.search(h.nom):
        h.foydali = False
        h.izoh = "shaxsiy natija varaqasi / reklama — kerak emas"
        return
    if not FOYDALI_NAQSH.search(h.nom):
        h.foydali = False
        h.izoh = "nomidan mavzusi aniqlanmadi — qo'lda ko'rilsin"
        return
    h.foydali = True
    if pullik:
        h.izoh = ("PULLIK KURS kanali — mualliflik huquqi tekshirilmasdan "
                  "bankka olinmaydi")


def kanalni_oqi(username: str, betlar: int) -> Kanal:
    k = Kanal(username=username)
    try:
        h = _oqi(f"https://t.me/s/{username}")
    except (urllib.error.HTTPError, urllib.error.URLError, OSError) as e:
        k.xato = str(e)
        return k

    m = re.search(r'<meta property="og:title" content="([^"]*)"', h)
    k.sarlavha = html.unescape(m.group(1)) if m else ""
    m = re.search(r'<meta property="og:description" content="([^"]*)"', h)
    k.tavsif = html.unescape(m.group(1))[:400] if m else ""
    k.pullik_belgisi = bool(PULLIK_NAQSH.search(k.tavsif))

    korilgan = set()
    oxirgi = None
    for _ in range(max(1, betlar)):
        if oxirgi is not None:
            try:
                h = _oqi(f"https://t.me/s/{username}?before={oxirgi}")
            except (urllib.error.HTTPError, urllib.error.URLError, OSError):
                break
        hujjatlar, eng_kichik = _hujjatlar(username, h)
        yangi = 0
        for d in hujjatlar:
            if d.post in korilgan:
                continue
            korilgan.add(d.post)
            _baho(d, k.pullik_belgisi)
            k.hujjatlar.append(d)
            yangi += 1
        if eng_kichik is None or (oxirgi is not None and eng_kichik >= oxirgi):
            break
        oxirgi = eng_kichik
        if yangi == 0 and oxirgi <= 1:
            break
    return k


def excel_qosh(kanallar: list[Kanal]) -> bool:
    """Mavjud katalogga `Telegram_hujjatlar` varag'ini qo'shadi."""
    if not KATALOG.exists():
        return False
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = load_workbook(KATALOG)
    if "Telegram_hujjatlar" in wb.sheetnames:
        del wb["Telegram_hujjatlar"]
    ws = wb.create_sheet("Telegram_hujjatlar")
    ws.append(["Kanal", "Fayl nomi", "Hajm", "Sana", "Foydali",
               "Izoh", "Post havolasi"])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2F5597")
        c.alignment = Alignment(vertical="center")
    for k in kanallar:
        for d in k.hujjatlar:
            ws.append([f"@{k.username}", d.nom, d.hajm, d.sana,
                       "ha" if d.foydali else "", d.izoh, d.post])
    for i, w in enumerate([26, 62, 10, 12, 8, 52, 46], start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ws.freeze_panes = "A2"

    # Telegram_manbalar varag'ini kanal metama'lumoti bilan yangilaymiz
    if "Telegram_manbalar" in wb.sheetnames:
        tm = wb["Telegram_manbalar"]
        tm.cell(1, 7, "Hujjat").font = Font(bold=True, color="FFFFFF")
        tm.cell(1, 7).fill = PatternFill("solid", fgColor="2F5597")
        tm.cell(1, 8, "Foydali").font = Font(bold=True, color="FFFFFF")
        tm.cell(1, 8).fill = PatternFill("solid", fgColor="2F5597")
        tm.cell(1, 9, "Pullik kurs").font = Font(bold=True, color="FFFFFF")
        tm.cell(1, 9).fill = PatternFill("solid", fgColor="2F5597")
        xarita = {f"@{k.username}".lower(): k for k in kanallar}
        for r in range(2, tm.max_row + 1):
            k = xarita.get(str(tm.cell(r, 2).value or "").lower())
            if k is None:
                continue
            tm.cell(r, 7, len(k.hujjatlar))
            tm.cell(r, 8, sum(1 for d in k.hujjatlar if d.foydali))
            tm.cell(r, 9, "ha" if k.pullik_belgisi else "")

    wb.save(KATALOG)
    return True


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bet", type=int, default=3,
                   help="har kanaldan nechta bet orqaga qaralsin (sukut 3)")
    p.add_argument("--excel", action="store_true",
                   help="katalogga Telegram_hujjatlar varag'ini qo'shadi")
    a = p.parse_args()

    xom = json.loads(NOMZODLAR.read_text(encoding="utf-8"))
    kanallar_ro = [q["manba"].lstrip("@") for q in xom if q["tur"] == "telegram"]
    print(f"Kanal: {len(kanallar_ro)} · har biridan {a.bet} bet\n")

    kanallar = []
    for u in kanallar_ro:
        k = kanalni_oqi(u, a.bet)
        kanallar.append(k)
        if k.xato:
            print(f"❌ @{u}: {k.xato}")
            continue
        foydali = sum(1 for d in k.hujjatlar if d.foydali)
        pul = " · 💰 PULLIK KURS" if k.pullik_belgisi else ""
        print(f"📡 @{u:28s} hujjat: {len(k.hujjatlar):3d} · "
              f"foydali: {foydali:3d}{pul}")
        for d in k.hujjatlar:
            if d.foydali:
                print(f"     • {d.nom[:70]:70s} {d.hajm:>10s}  {d.sana}")

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text(json.dumps(
        [{"kanal": k.username, "sarlavha": k.sarlavha, "tavsif": k.tavsif,
          "pullik_belgisi": k.pullik_belgisi, "xato": k.xato,
          "hujjatlar": [vars(d) for d in k.hujjatlar]} for k in kanallar],
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nRo'yxat: {CHIQISH.relative_to(ILDIZ)}")

    jami = sum(len(k.hujjatlar) for k in kanallar)
    foydali = sum(1 for k in kanallar for d in k.hujjatlar if d.foydali)
    print(f"Jami hujjat: {jami} · foydali deb belgilangan: {foydali}")
    print("\nDIQQAT: fayllar YUKLAB OLINMADI — Telegram kanal tarixiga "
          "kirish uchun\nbot a'zoligi yoki MTProto sessiyasi kerak. "
          "Bu ro'yxat qo'lda olish uchun.")

    if a.excel and excel_qosh(kanallar):
        print(f"Katalogga qo'shildi: {KATALOG.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
