"""Sotuv bannerlari: fan, mahsulot, narx, aksiya narxi, chegirma, davomiylik va tugash sanasi katalogdan olinadi, rasm shu yerda chiziladi.

Fon va ustoz surati NARX_BANNER papkasidan olinadi (asos2/<fan>.jpg, ustoz/<ism>.png). Fon topilmasa, dasturning o‘z foni chiziladi.
Yangi banner avval «kutilmoqda» bo‘lib turadi: egasi eskisi bilan solishtirib tasdiqlagach amalga kiradi. Meta va Instagram’dagi rasmlarga tegilmaydi.
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from . import narx_tizim as N
from .core import Moliya, MoliyaError, _now

OY = "yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr".split()
TEMA = {"tarix": ("#E3A53B", (30, 16, 7), (92, 52, 18), "TARIX"), "fizika": ("#4FC3F7", (7, 12, 38), (18, 58, 110), "FIZIKA"), "geografiya": ("#3FD6BE", (6, 30, 24), (14, 88, 72), "GEOGRAFIYA"),
        "onatili": ("#F0C067", (36, 10, 24), (104, 30, 62), "ONA TILI"), "matematika": ("#A9B8FF", (14, 16, 46), (52, 56, 132), "MATEMATIKA"), "biologiya": ("#9BDB6C", (12, 30, 12), (40, 92, 38), "BIOLOGIYA"), "umumiy": ("#D9962E", (12, 17, 47), (36, 48, 112), "MILLIY SERTIFIKAT")}
USTOZ = {"tarix": ("rufat", "Rufat Karimov", "16 yillik tajriba"), "fizika": ("akram", "Akram Ruziyev", ""), "geografiya": ("furqat", "Furqat Yovqochev", "8 yillik tajriba")}
KALITLAR = ("kurs_oy", "kurs_2oy", "kurs_intensiv", "bot_premium_birinchi_oy", "bot_premium_2fan", "kitob", "teacher_book", "kitob_olimpiada", "toplam", "toplam_asar")
FAYL = {"kurs_oy": "kurs", "kurs_2oy": "kurs2oy", "kurs_intensiv": "intensiv", "bot_premium_birinchi_oy": "premium", "bot_premium_2fan": "premium2fan", "kitob": "qollanma", "teacher_book": "attestatsiya", "kitob_olimpiada": "olimpiada", "toplam": "toplam", "toplam_asar": "asarlar"}


def papka() -> Path:
    return Path(os.environ.get("NARX_BANNER") or Path(os.environ.get("NARX_ILDIZ", "/root/uzzehn")) / "data/banner/sotuv")


def chiqish() -> Path:
    p = papka() / "katalog"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _s(t):
    return f"{t // 100:,}".replace(",", " ")


def tavsif(m: Moliya, kalit: str, fan_id, narxlar: dict = None) -> dict | None:
    """Bannerga yoziladigan hamma ma’lumot. Kodda tayyor narx yo‘q: hammasi katalog va aksiyadan."""
    from . import narx as X
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE holat='faol' AND kalit=? AND fan_id IS ? ORDER BY id LIMIT 1", (kalit, fan_id)).fetchone()
    if not p or kalit not in KALITLAR:
        return None
    n, oddiy, ak, v = X.samarali(m, p)
    if (narxlar or {}).get((kalit, fan_id)):
        n = oddiy = narxlar[(kalit, fan_id)]
        ak = None
    elif not v:
        return None
    fan = N.FAN_KOD.get(fan_id, "umumiy")
    nom = {"tarix": "Tarix", "fizika": "Fizika", "geografiya": "Geografiya", "onatili": "Ona tili", "matematika": "Matematika", "biologiya": "Biologiya"}.get(fan, "")
    soni = m.con.execute("SELECT COUNT(*) FROM narx_mahsulot WHERE (kalit='kitob' OR kalit='teacher_book' AND ?='toplam') AND fan_id IS ? AND holat='faol'", (kalit, fan_id)).fetchone()[0]          # attestatsiya kitobining narxi boshqa: faqat to‘plamda sanaladi
    sarlavha, izoh, birlik = {
        "kurs_oy": ("Oylik kurs", ["Yopiq guruhda jonli darslar", "Har darsdan keyin botda vazifa", "Mock va xatolar tahlili"], "bir oy uchun"),
        "kurs_2oy": ("2 oylik kurs", ["Yopiq guruhda jonli darslar", "Har darsdan keyin botda vazifa", "Mock va xatolar tahlili"], "ikki oy uchun"),
        "kurs_intensiv": ("Intensiv kurs", ["Imtihongacha jonli darslar", "Mock va xatolar tahlili", "Uyga vazifa botda"], "butun kurs uchun"),
        "bot_premium_birinchi_oy": ("Bot Premium", ["Testlar cheklovsiz", "Har bir xatoga izoh", "Mocklarning to‘liq tahlili"], "birinchi oy"),
        "bot_premium_2fan": ("Bot Premium: 2 fan", ["Ikki fanda testlar cheklovsiz", "Har bir xatoga izoh", "Mocklarning to‘liq tahlili"], "bir oy uchun"),
        "kitob": ("Premium qo‘llanma", [f"{soni} ta kitobdan istalgani", "Milliy sertifikat mavzulari bo‘yicha", "Elektron PDF, telefonda qulay"], "har bir kitob"),
        "teacher_book": ("Attestatsiya to‘plami", ["2026-yil talablari asosida", "Yechimlari bilan", "Elektron PDF"], "bitta to‘plam"),
        "kitob_olimpiada": ("Olimpiada savollari", ["182 ta savol, 11 ta davr", "Har biriga javob va izoh", "Elektron PDF"], "bitta to‘plam"),
        "toplam": ("To‘liq to‘plam", [f"{soni} ta kitob birga", "Alohida olgandan arzon" if soni >= 6 else "Hammasi bitta xaridda", "Elektron PDF, telefonda qulay"], "hamma kitob uchun"),
        "toplam_asar": ("Asarlar to‘plami", ["Mustaqil o‘qish asarlari", "Voqea, qahramon va testlar", "Elektron PDF"], "bitta to‘plam")}[kalit]
    if kalit == "bot_premium_birinchi_oy":
        q = m.con.execute("SELECT * FROM narx_mahsulot WHERE kalit='bot_premium_oy' AND holat='faol' ORDER BY id LIMIT 1").fetchone()
        key = X.samarali(m, q)[0] if q else None
        birlik += f", keyin {_s(key)} so‘m / oy" if key else ""
    tugash = f"{int(ak['oxiri'][8:10])}-{OY[int(ak['oxiri'][5:7]) - 1]}, {ak['oxiri'][11:16]} gacha" if ak and ak["oxiri"] else None
    return {"kalit": kalit, "fan_id": fan_id, "fan": fan, "fan_nomi": nom, "sarlavha": sarlavha, "bandlar": izoh, "narx": n, "eski_narx": oddiy if ak else None, "chegirma": f"−{round((oddiy - n) * 100 / oddiy)} %" if ak else None, "aksiya": ak and ak["nomi"], "aksiya_id": ak and ak["id"],
            "tugash": tugash, "birlik": birlik, "davomiylik": f"{p['muddat_kun']} kun" if p["muddat_kun"] and kalit.startswith("kurs") else None, "chaqiriq": "@uzzehn_bot"}


# ───────────────────────── Chizish ─────────────────────────
def _shrift(w, s):
    from PIL import ImageFont
    for y in (f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", f"/usr/share/fonts/truetype/inter/Inter-{w}.ttf"):
        if os.path.exists(y):
            return ImageFont.truetype(y, s)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)


def _fon(fan, olcham):
    """Fon: tayyor rasm bo‘lsa o‘sha, bo‘lmasa chuqur rangli yorug‘lik va fan ruhidagi nozik chiziqlar."""
    import math
    from PIL import Image, ImageDraw, ImageFilter
    for f in (papka() / "asos2" / f"{fan}.jpg", papka() / "asos" / f"{fan}.jpg"):
        if f.exists():
            return Image.open(f).convert("RGB").resize((olcham, olcham), Image.LANCZOS)
    acc, qora, orta, _ = TEMA[fan]
    kich = 135
    im = Image.new("RGB", (kich, kich))
    px = im.load()
    for y in range(kich):
        for x in range(kich):
            d = min(1, math.hypot(x / kich - .82, y / kich - .30) / .95)
            t = (1 - d) ** 1.7
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(qora, orta))
    im = im.resize((olcham, olcham), Image.BICUBIC)
    lay = Image.new("RGBA", (olcham * 2, olcham * 2))
    d, r = ImageDraw.Draw(lay), tuple(int(acc[i:i + 2], 16) for i in (1, 3, 5))
    cx, cy = int(olcham * 1.62), int(olcham * .62)
    if fan == "geografiya":
        for k in range(1, 15):
            nq = [(cx + (60 * k + 26 * math.sin(3 * a + k * .5) + 16 * math.sin(5 * a - k)) * math.cos(a) * 1.05, cy + (52 * k + 20 * math.cos(2 * a + k * .7)) * math.sin(a)) for a in [i * math.pi / 90 for i in range(181)]]
            d.line(nq, fill=r + (max(12, 78 - 4 * k),), width=4, joint="curve")
    elif fan == "fizika":
        for k in range(4):
            q = Image.new("RGBA", lay.size)
            ImageDraw.Draw(q).ellipse([cx - 640, cy - 230, cx + 640, cy + 230], outline=r + (88 - 12 * k,), width=5)
            lay.alpha_composite(q.rotate(45 * k + 12, center=(cx, cy)))
        ImageDraw.Draw(lay).ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=r + (200,))
    elif fan == "tarix":
        for k in range(7):
            a = 640 - 80 * k
            d.arc([cx - a, cy - a + 80, cx + a, cy + a + 80], 180, 360, fill=r + (92 - 10 * k,), width=6)
            d.line([(cx - a, cy + 80), (cx - a, olcham * 2)], fill=r + (92 - 10 * k,), width=6)
            d.line([(cx + a, cy + 80), (cx + a, olcham * 2)], fill=r + (92 - 10 * k,), width=6)
    else:
        for k in range(1, 12):
            d.ellipse([cx - 70 * k, cy - 70 * k, cx + 70 * k, cy + 70 * k], outline=r + (max(10, 80 - 6 * k),), width=4)
    lay = lay.resize((olcham, olcham), Image.LANCZOS)
    nur = lay.filter(ImageFilter.GaussianBlur(9))
    im = im.convert("RGBA")
    im.alpha_composite(nur)
    im.alpha_composite(lay)
    return im.convert("RGB")


def chiz(t: dict, yol: Path) -> dict:
    """1080×1080 banner. Matn joyiga sig‘masa, shrift kichrayadi; baribir sig‘masa, `sigdi` = False qaytadi va banner taklif qilinmaydi."""
    from PIL import Image, ImageDraw, ImageFilter
    O, X0, E = 1080, 72, 560
    acc, qora, _, yorliq = TEMA[t["fan"]]
    im = _fon(t["fan"], O).convert("RGBA")
    parda = Image.new("L", (O, 1))
    for x in range(O):
        parda.putpixel((x, 0), 226 if x < 430 else int(226 * max(0, 1 - (x - 430) / 420) ** 1.35))
    im.paste(Image.new("RGBA", (O, O), qora + (255,)), (0, 0), parda.resize((O, O)))
    ust = USTOZ.get(t["fan"]) if t["kalit"].startswith("kurs") else None
    sur = papka() / "ustoz" / f"{ust[0]}.png" if ust else None
    rasmli = bool(sur and sur.exists())
    if rasmli:                                                     # ustoz surati: kamida bosh va yelka, pastki chetdan boshlanadi, havoda osilib turmaydi
        u = Image.open(sur).convert("RGBA")
        k = 800 / u.height
        u = u.resize((int(u.width * k), 800), Image.LANCZOS)
        soya = Image.new("RGBA", u.size, (0, 0, 0, 0))
        soya.putalpha(u.split()[3].point(lambda v: v * 5 // 10))
        x = O - u.width + max(0, u.width - 560) // 2
        im.alpha_composite(soya.filter(ImageFilter.GaussianBlur(26)), (max(0, x - 10), O - 800))
        im.alpha_composite(u, (max(0, x), O - 800))
    past = Image.new("L", (1, O))
    for y in range(O):
        past.putpixel((0, y), 0 if y < 760 else int(215 * ((y - 760) / 320) ** .8))
    im.paste(Image.new("RGBA", (O, O), qora + (255,)), (0, 0), past.resize((O, O)))
    d, sigdi = ImageDraw.Draw(im), True

    def en(s, f):
        return d.textlength(s, font=f)

    def bolib(s, w, olch, eni, eng=2):
        while True:
            f, q = _shrift(w, olch), [""]
            for z in s.split():
                q[-1:] = [(q[-1] + " " + z).strip()] if en((q[-1] + " " + z).strip(), f) <= eni else [q[-1], z]
            if (len(q) <= eng and all(en(x, f) <= eni for x in q)) or olch < 26:
                return f, q, olch >= 26
            olch -= 3

    f = _shrift("ExtraBold", 30)
    d.text((X0, 66), "UZZEHN", font=f, fill="white")
    d.text((X0 + en("UZZEHN", f) + 18, 69), yorliq, font=_shrift("SemiBold", 26), fill=acc)
    y = 150
    if t["aksiya"]:
        f = _shrift("Bold", 26)
        s = "AKSIYA" + (f"  {t['chegirma']}" if t["chegirma"] else "")
        d.rounded_rectangle([X0, y, X0 + en(s, f) + 44, y + 50], 25, fill=acc)
        d.text((X0 + 22, y + 8), s, font=f, fill=qora)
        y += 74
    f, q, ok = bolib((t["fan_nomi"] + ": " if t["fan_nomi"] else "") + t["sarlavha"][:1].lower() * bool(t["fan_nomi"] and not t["sarlavha"].startswith("Bot")) + t["sarlavha"][1 if t["fan_nomi"] and not t["sarlavha"].startswith("Bot") else 0:], "ExtraBold", 74, E, 3)
    sigdi &= ok
    for s in q:
        d.text((X0, y), s, font=f, fill="white")
        y += int(f.size * 1.12)
    y += 12
    if ust:
        d.text((X0, y), f"Ustoz: {ust[1]}", font=_shrift("SemiBold", 31), fill="white")
        y += 42
        if ust[2]:
            d.text((X0, y), ust[2], font=_shrift("Medium", 27), fill=acc)
            y += 40
    y += 16
    for s in t["bandlar"] + ([f"Davomiyligi: {t['davomiylik']}"] if t["davomiylik"] else []):
        f, q, ok = bolib(s, "Medium", 29, E - 34, 2)
        sigdi &= ok
        d.ellipse([X0, y + 12, X0 + 12, y + 24], fill=acc)
        for z in q:
            d.text((X0 + 30, y), z, font=f, fill="#EEF1F8")
            y += 39
        y += 7
    past_y = 716 if not t["eski_narx"] else 690
    sigdi &= y <= past_y - 8
    y = max(past_y, min(y + 16, past_y))
    if t["eski_narx"]:
        f = _shrift("SemiBold", 40)
        s = _s(t["eski_narx"])
        d.text((X0, y), s, font=f, fill="#C9CEDC")
        d.line([(X0 - 4, y + 27), (X0 + en(s, f) + 4, y + 27)], fill="#C9CEDC", width=4)
        y += 50
    f, g = _shrift("ExtraBold", 104), _shrift("Bold", 42)
    s = _s(t["narx"])
    d.text((X0 - 4, y - 8), s, font=f, fill=acc)
    d.text((X0 + en(s, f) + 14, y + 50), "so‘m", font=g, fill=acc)
    y += 116
    f, q, ok = bolib(t["birlik"] + (f" · {t['tugash']}" if t["tugash"] else ""), "Medium", 28, 620, 2)
    sigdi &= ok
    for z in q:
        d.text((X0, y), z, font=f, fill="#E6E9F2")
        y += 36
    f = _shrift("Bold", 30)
    s = f"Yozilish: {t['chaqiriq']}" if t["kalit"].startswith("kurs") else f"Olish: {t['chaqiriq']}"
    by = max(y + 14, 968)
    sigdi &= by + 60 <= O - 34
    d.rounded_rectangle([X0, by, X0 + en(s, f) + 60, by + 60], 30, fill="white")
    d.text((X0 + 30, by + 11), s, font=f, fill=qora)
    v = yol.with_name("." + yol.name)
    im.convert("RGB").save(v, "JPEG", quality=91)
    os.replace(v, yol)
    return {"sigdi": bool(sigdi), "suratli": rasmli}


# ───────────────────────── Reyestr ─────────────────────────
def _juftlar(m):
    return [(r["kalit"], r["fan_id"]) for r in m.con.execute(f"SELECT DISTINCT kalit,fan_id FROM narx_mahsulot WHERE holat='faol' AND kalit IN ({','.join('?' * len(KALITLAR))}) ORDER BY id", KALITLAR)]


def _belgi(t):
    return (t["narx"], t["eski_narx"], t["tugash"], t["davomiylik"], t["birlik"])


def yangila(m: Moliya, faqat=None) -> dict:
    """Katalogdan farq qiladigan bannerlarni qayta chizadi va tasdiqqa qo‘yadi. Mos turganiga tegilmaydi."""
    n = {"yangi": 0, "sigmadi": []}
    for k, f in _juftlar(m):
        if faqat and (k, f) not in faqat:
            continue
        t = tavsif(m, k, f)
        if not t:
            continue
        bor = m.con.execute("SELECT * FROM narx_banner WHERE kalit=? AND fan_id IS ? AND holat IN ('kutilmoqda','amalda') ORDER BY holat='amalda', id DESC", (k, f)).fetchall()
        if bor and _belgi(json.loads(bor[0]["tavsif"])) == _belgi(t):
            continue
        amalda = next((b for b in bor if b["holat"] == "amalda"), None)
        fayl = f"{t['fan']}_{FAYL[k]}_{t['narx'] // 100}_{_now().replace(':', '').replace('-', '')[:15]}{m.con.execute('SELECT COALESCE(MAX(id),0)+1 FROM narx_banner').fetchone()[0]}.jpg"
        r = None
        if not (amalda and _belgi(json.loads(amalda["tavsif"])) == _belgi(t)):
            r = chiz(t, chiqish() / fayl)
            if not r["sigdi"]:
                n["sigmadi"].append(f"{t['fan']}_{FAYL[k]}")
        with m.tx():
            m.con.execute("UPDATE narx_banner SET holat='eski' WHERE kalit=? AND fan_id IS ? AND holat='kutilmoqda'", (k, f))
            if r:
                m.con.execute("INSERT INTO narx_banner(kalit,fan_id,narx,eski_narx,aksiya_id,tavsif,fayl,holat,yaratildi) VALUES (?,?,?,?,?,?,?,'kutilmoqda',?)", (k, f, t["narx"], t["eski_narx"], t["aksiya_id"], json.dumps({**t, **r}, ensure_ascii=False), fayl, _now()))
                n["yangi"] += 1
    return n


def royxat(m: Moliya) -> list[dict]:
    """Har mahsulot bo‘yicha: amaldagi (yoki eski qo‘lda chizilgan) banner va katalogdan chizilgan yangisi yonma-yon."""
    from . import narx as X
    fan, out = X._fanlar(m), []
    eskilar = _eski_bannerlar()
    for k, f in _juftlar(m):
        t = tavsif(m, k, f)
        b = {r["holat"]: r for r in m.con.execute("SELECT * FROM narx_banner WHERE kalit=? AND fan_id IS ? AND holat IN ('kutilmoqda','amalda') ORDER BY id", (k, f))}
        qol = eskilar.get((k, f)) or (eskilar.get((k, None)) if f is None else None)
        am = b.get("amalda")
        eski = {"id": am["id"], "narx": am["narx"], "tur": "katalog"} if am else {"fayl": qol["fayl"], "narx": qol["narx"], "tur": "qolda"} if qol else None
        y = b.get("kutilmoqda")
        holat = "kutilmoqda" if y else "mos" if am and _belgi(json.loads(am["tavsif"])) == _belgi(t) else "farq" if eski and eski["narx"] != t["narx"] else "eski_dizayn" if eski else "yoq"
        out.append({"kalit": k, "fan_id": f, "fan": fan.get(f) or "Barcha fanlar", "nomi": t["sarlavha"], "narx": t["narx"], "eski": eski, "yangi": {"id": y["id"], "narx": y["narx"], "sigdi": json.loads(y["tavsif"]).get("sigdi", True), "suratli": json.loads(y["tavsif"]).get("suratli")} if y else None, "holat": holat})
    return out


def _eski_bannerlar() -> dict:
    """Ilgari qo‘lda chizilgan bannerlar (matnlar.json): narxi va fayli."""
    turi = {"intensiv": "kurs_intensiv", "qollanma": "kitob", "premium": "bot_premium_birinchi_oy", "kurs": "kurs_oy"}
    try:
        L = N._json("banner")
    except (OSError, ValueError):
        return {}
    fid = {v: k for k, v in N.FAN_KOD.items()}
    return {("toplam_asar" if x["tur"] == "qollanma" and x["fan"] == "onatili" else turi[x["tur"]], fid.get(x["fan"])): {"narx": N._son(x["price"]) * 100, "fayl": f"{x['fan']}_{x['tur']}.jpg"} for x in L if x["tur"] in turi}


def qaror(m: Moliya, ids: list[int], tasdiq: bool) -> dict:
    from .narx import tasdiqlovchimi
    if not tasdiqlovchimi(m, m.actor):
        raise MoliyaError("narx_tasdiq_huquqi_yoq")
    for i in ids:
        b = m.con.execute("SELECT * FROM narx_banner WHERE id=? AND holat='kutilmoqda'", (i,)).fetchone()
        if not b:
            raise MoliyaError("yozuv_topilmadi")
        if tasdiq:
            t = tavsif(m, b["kalit"], b["fan_id"])
            if not t or _belgi(t) != _belgi(json.loads(b["tavsif"])):
                raise MoliyaError("banner_eskirgan")               # tasdiqlayotganda narx allaqachon boshqacha
            m.con.execute("UPDATE narx_banner SET holat='eski' WHERE kalit=? AND fan_id IS ? AND holat='amalda'", (b["kalit"], b["fan_id"]))
        m.con.execute("UPDATE narx_banner SET holat=?,kim=?,qaror_vaqti=? WHERE id=?", ("amalda" if tasdiq else "rad", m.actor, _now(), i))
    m.audit("banner_" + ("tasdiqlandi" if tasdiq else "rad"), "narx_banner", None, idlar=ids)
    return {"soni": len(ids)}


def joyla(m: Moliya) -> int:
    """Tasdiqlangan bannerlarni bot foydalanadigan doimiy nomga qo‘yadi: katalog/<fan>_<tur>.jpg. Uzatish o‘chiq bo‘lsa, hech narsa ko‘chmaydi."""
    if not N.yoqilgan():
        return 0
    n = 0
    for b in m.con.execute("SELECT * FROM narx_banner WHERE holat='amalda'"):
        manba, nishon = chiqish() / b["fayl"], chiqish() / f"{json.loads(b['tavsif'])['fan']}_{FAYL[b['kalit']]}.jpg"
        if manba.exists() and (not nishon.exists() or nishon.read_bytes() != manba.read_bytes()):
            v = nishon.with_name("." + nishon.name)
            shutil.copyfile(manba, v)
            os.replace(v, nishon)
            n += 1
    return n


def fayl_yoli(m: Moliya, bid: int) -> Path:
    b = m.con.execute("SELECT fayl FROM narx_banner WHERE id=?", (bid,)).fetchone()
    p = chiqish() / b["fayl"] if b and b["fayl"] else None
    if not p or not p.exists():
        raise MoliyaError("yozuv_topilmadi")
    return p


def eski_yoli(nom: str) -> Path:
    """Qo‘lda chizilgan eski banner: faqat matnlar.json’dagi nomlar ochiladi."""
    if nom not in {x["fayl"] for x in _eski_bannerlar().values()}:
        raise MoliyaError("yozuv_topilmadi")
    for d in ("tayyor2", "tayyor"):
        if (papka() / d / nom).exists():
            return papka() / d / nom
    raise MoliyaError("yozuv_topilmadi")


def tasir(m: Moliya, guruh: dict) -> list[dict]:
    from . import narx as X
    fan = X._fanlar(m)
    return [{"nomi": t["sarlavha"], "fan": fan.get(f) or "Barcha fanlar", "yangi": t["narx"]} for k, f in _juftlar(m) if (k, f) in guruh or (k == "bot_premium_birinchi_oy" and any(a == "bot_premium_oy" for a, _ in guruh)) for t in [tavsif(m, k, f, guruh)] if t]
