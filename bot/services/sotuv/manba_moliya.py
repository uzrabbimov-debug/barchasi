"""Manbalar hisobotiga Meta reklama xarajati va grafik (19.12.2026).

Jadvallar (shu modul yaratadi):
  reklama_xarajat(sana, kabinet, ad_id, ad_nomi, kampaniya, fan, belgi, spend_usd, impressions, clicks)
  valyuta_kurs(sana, usd)  — CBU kursi
Ma'lumot `manba_sinx.py` orqali kunlik to'ldiriladi (Meta token bo'lsa) yoki JSON importi bilan.
"""
from __future__ import annotations

import html
import io
import json
import urllib.request
from datetime import date, datetime, timedelta

from PIL import Image, ImageDraw, ImageFont

from bot.services.sotuv import manba

FANLAR = [("tarix", "Tarix"), ("fizika", "Fizika"), ("geografiya", "Geografiya"), ("onatili", "Ona tili"),
          ("biologiya", "Biologiya"), ("matematika", "Matematika"), ("umumiy", "Umumiy")]
FAN_NOM = dict(FANLAR)
SUBJ = {1: "matematika", 4: "fizika", 5: "tarix", 7: "biologiya", 8: "onatili", 9: "geografiya"}
PKG = {"int_tarix": "tarix", "int_geo": "geografiya"}


def _ulan():
    c = manba._ulan()
    c.execute("""CREATE TABLE IF NOT EXISTS reklama_xarajat (
        sana TEXT NOT NULL, kabinet TEXT, ad_id TEXT NOT NULL, ad_nomi TEXT, kampaniya TEXT,
        fan TEXT, belgi TEXT, spend_usd REAL NOT NULL DEFAULT 0, impressions INTEGER, clicks INTEGER,
        PRIMARY KEY (sana, ad_id))""")
    c.execute("CREATE TABLE IF NOT EXISTS valyuta_kurs (sana TEXT PRIMARY KEY, usd REAL NOT NULL)")
    return c


def xarajat_import(qatorlar) -> int:
    c = _ulan()
    try:
        c.executemany("""INSERT INTO reklama_xarajat(sana,kabinet,ad_id,ad_nomi,kampaniya,fan,belgi,spend_usd,impressions,clicks)
                         VALUES (:sana,:kabinet,:ad_id,:ad_nomi,:kampaniya,:fan,:belgi,:spend_usd,:impressions,:clicks)
                         ON CONFLICT(sana, ad_id) DO UPDATE SET spend_usd=excluded.spend_usd, impressions=excluded.impressions,
                         clicks=excluded.clicks, fan=excluded.fan, belgi=excluded.belgi, ad_nomi=excluded.ad_nomi""", qatorlar)
        c.commit()
        return len(qatorlar)
    finally:
        c.close()


def kurs_yangila() -> float:
    r = json.load(urllib.request.urlopen("https://cbu.uz/uz/arkhiv-kursov-valyut/json/USD/", timeout=10))
    usd = float(r[0]["Rate"])
    c = _ulan()
    try:
        c.execute("INSERT OR REPLACE INTO valyuta_kurs(sana, usd) VALUES (?, ?)", (date.today().isoformat(), usd))
        c.commit()
    finally:
        c.close()
    return usd


def moliya(kun: int) -> dict:
    kun = max(1, min(int(kun or 7), 90))
    dan_dt = datetime.utcnow() - timedelta(days=kun)
    dan, dan_sana = dan_dt.isoformat(sep=" "), dan_dt.date().isoformat()
    c = _ulan()
    try:
        r = c.execute("SELECT usd FROM valyuta_kurs ORDER BY sana DESC LIMIT 1").fetchone()
        usd = r[0] if r else 12100.0
        xar = {f: 0.0 for f, _ in FANLAR}
        for fan, s in c.execute("SELECT COALESCE(fan,'umumiy'), SUM(spend_usd) FROM reklama_xarajat WHERE sana >= ? GROUP BY 1", (dan_sana,)):
            xar[fan if fan in xar else "umumiy"] += s or 0
        oxirgi = c.execute("SELECT MAX(sana) FROM reklama_xarajat").fetchone()[0]
        yangi = c.execute("SELECT COUNT(*) FROM users WHERE created_at >= ?", (dan,)).fetchone()[0]
        tol = {f: [0, 0] for f, _ in FANLAR}
        for pkg, summa, ps, cs in c.execute(
                """SELECT p.package_code, p.amount_uzs, u.premium_subject_id, u.current_subject_id FROM payments p
                   JOIN users u ON u.id = p.user_id WHERE p.status = 'verified' AND p.amount_uzs > 0 AND p.created_at >= ?""", (dan,)):
            fan = PKG.get(pkg) or SUBJ.get(ps) or SUBJ.get(cs) or "umumiy"
            tol[fan][0] += 1; tol[fan][1] += summa or 0
    finally:
        c.close()
    jami_usd = sum(xar.values())
    return {"kun": kun, "usd": usd, "xar_usd": xar, "jami_usd": jami_usd, "jami_som": jami_usd * usd, "oxirgi": oxirgi,
            "yangi": yangi, "tol": tol, "tol_soni": sum(v[0] for v in tol.values()), "tushum": sum(v[1] for v in tol.values())}


def _som(x: float) -> str:
    return f"{round(x):,}".replace(",", " ")


def matn_bloki(kun: int) -> str:
    m = moliya(kun)
    if not m["oxirgi"]:
        return "\n💸 <b>Reklama (Meta)</b>: xarajat ma’lumoti hali yuklanmagan."
    q = [f"\n💸 <b>Reklama (Meta) · {m['kun']} kun</b>: ${m['jami_usd']:.0f} ≈ <b>{_som(m['jami_som'])} so‘m</b>"]
    if m["yangi"]:
        q.append(f"Yangi foydalanuvchi: {m['yangi']} ta → bittasi ≈ <b>{_som(m['jami_som'] / m['yangi'])} so‘m</b>")
    if m["tol_soni"]:
        q.append(f"To‘lov: {m['tol_soni']} ta, tushum {_som(m['tushum'])} so‘m → bitta to‘lovga ≈ "
                 f"<b>{_som(m['jami_som'] / m['tol_soni'])} so‘m</b> reklama")
        if m["jami_som"]:
            q.append(f"Tushum reklamadan <b>{m['tushum'] / m['jami_som']:.1f} barobar</b> ko‘p")
    satr = [f"{'Fan':<11}{'Reklama':>9}{'To‘lov':>7}{'Tushum':>9}"]
    for f, nom in FANLAR:
        x, (n, s) = m["xar_usd"][f] * m["usd"], m["tol"][f]
        if x or n:
            satr.append(f"{nom:<11}{manba._pul(round(x)):>9}{n:>7}{manba._pul(s):>9}")
    q.append("<pre>" + html.escape("\n".join(satr)) + "</pre>")
    q.append("<i>Fan bo‘yicha taqqoslash: shu fanga qancha reklama sarflangani va shu fandan qancha to‘lov tushgani. "
             "Bu aniq bog‘lanish emas, chunki hozirgi reklamalar botga emas, kanal va Direct’ga olib boradi.</i>")
    if m["oxirgi"] < (date.today() - timedelta(days=2)).isoformat():
        q.append(f"⚠️ Reklama ma’lumoti {m['oxirgi']} gacha.")
    return "\n".join(q)


# ───────────────────────── grafik (PNG) ─────────────────────────
SURF, PANEL, T1, T2, GRID = "#191919", "#232323", "#efefef", "#9c9c9c", "#2e2e2e"
KOK, TOQ = "#338ced", "#e76624"  # 1-slot (tushum / yangi), 2-slot (reklama)
_F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"


def _f(w, s):
    return ImageFont.truetype(_F % w, s)


def _bar(d, x0, y0, w, h, rang):
    if w < 1:
        return
    r = min(4, h // 2, int(w))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], r, fill=rang)
    d.rectangle([x0, y0, x0 + min(r, w), y0 + h], fill=rang)  # asos tomoni to'g'ri burchak


def _manbalar(kun):
    dan = (datetime.utcnow() - timedelta(days=kun)).isoformat(sep=" ")
    c = manba._ulan()
    try:
        return c.execute("""WITH b AS (SELECT CASE WHEN COALESCE(belgi,'')<>'' THEN belgi WHEN COALESCE(asosiy,'')<>'' THEN '#'||asosiy
                            ELSE 'belgisiz /start' END AS m, MAX(yangi) y FROM start_manbalar WHERE created_at >= ? GROUP BY tg_user_id)
                            SELECT m, SUM(y) FROM b GROUP BY m HAVING SUM(y) > 0 ORDER BY 2 DESC LIMIT 7""", (dan,)).fetchall()
    finally:
        c.close()


def grafik(kun: int) -> bytes:
    m = moliya(kun)
    W, H = 1080, 1350
    im = Image.new("RGB", (W, H), SURF); d = ImageDraw.Draw(im)
    X = 60
    d.text((X, 52), f"Manbalar va reklama · oxirgi {m['kun']} kun", font=_f("Bold", 44), fill=T1)
    bosh = (date.today() - timedelta(days=m["kun"])).strftime("%d.%m"); d.text((X, 110), f"{bosh} – {date.today():%d.%m.%Y} · UZZEHN", font=_f("Medium", 26), fill=T2)
    # KPI kartochkalari
    kpi = [("Yangi foydalanuvchi", f"{m['yangi']}"), ("To‘lovlar", f"{m['tol_soni']}"),
           ("Tushum, so‘m", manba._pul(m["tushum"])), ("Reklama, so‘m", manba._pul(round(m["jami_som"])))]
    tw, gap, y = (W - 2 * X - 3 * 16) // 4, 16, 170
    for i, (lab, val) in enumerate(kpi):
        x = X + i * (tw + gap)
        d.rounded_rectangle([x, y, x + tw, y + 132], 18, fill=PANEL)
        d.text((x + 22, y + 20), lab, font=_f("Medium", 21), fill=T2)
        d.text((x + 22, y + 56), val, font=_f("Bold", 48), fill=T1)
    y = 330
    if m["yangi"] and m["jami_som"]:
        d.text((X, y), f"Bitta yangi foydalanuvchi ≈ {_som(m['jami_som'] / m['yangi'])} so‘m reklama", font=_f("SemiBold", 27), fill=T1); y += 44
    # 1-panel: fan bo'yicha
    y += 24
    d.text((X, y), "Fan bo‘yicha: reklama va tushum (so‘m)", font=_f("Bold", 32), fill=T1); y += 52
    for j, (rang, lab) in enumerate([(TOQ, "Reklama"), (KOK, "Tushum")]):
        lx = X + j * 190; d.rounded_rectangle([lx, y + 6, lx + 22, y + 28], 4, fill=rang); d.text((lx + 32, y), lab, font=_f("Medium", 24), fill=T2)
    y += 48
    qator = [(nom, m["xar_usd"][f] * m["usd"], m["tol"][f][1]) for f, nom in FANLAR if m["xar_usd"][f] or m["tol"][f][1]]
    mx = max([max(a, b) for _, a, b in qator] + [1])
    lw, bx, bw = 190, X + 190, W - 2 * X - 190 - 130
    for nom, a, b in qator:
        d.text((X, y + 8), nom, font=_f("Medium", 25), fill=T1)
        for k, (v, rang) in enumerate([(a, TOQ), (b, KOK)]):
            yy = y + k * 22; _bar(d, bx, yy, bw * v / mx, 20, rang)
            d.text((bx + bw * v / mx + 10, yy - 3), manba._pul(round(v)) if v else "0", font=_f("Medium", 21), fill=T2)
        y += 64
    if not qator:
        d.text((X, y), "Bu davrda reklama ham, to‘lov ham yo‘q.", font=_f("Medium", 24), fill=T2); y += 50
    # 2-panel: yangi foydalanuvchilar manbasi
    y += 24; d.line([(X, y), (W - X, y)], fill=GRID, width=2); y += 28
    d.text((X, y), "Yangi foydalanuvchilar qayerdan keldi", font=_f("Bold", 32), fill=T1); y += 60
    man = _manbalar(m["kun"])
    if not man:
        d.text((X, y), "Hali belgili havolalardan kelganlar yo‘q. Banner va postlarga", font=_f("Medium", 24), fill=T2)
        d.text((X, y + 34), "belgili havola qo‘yilgach, shu yerda ko‘rinadi.", font=_f("Medium", 24), fill=T2)
    else:
        mx2 = max(v for _, v in man) or 1
        for nom, v in man:
            if y > H - 70:
                break
            nom = nom if len(nom) <= 16 else nom[:15] + "…"
            d.text((X, y), nom, font=_f("Medium", 24), fill=T1)
            _bar(d, X + 260, y + 4, (W - 2 * X - 260 - 80) * v / mx2, 22, KOK)
            d.text((X + 260 + (W - 2 * X - 260 - 80) * v / mx2 + 10, y), str(v), font=_f("SemiBold", 24), fill=T1)
            y += 44
    d.text((X, H - 48), "Reklama — Meta (Instagram/Facebook). Tushum — tasdiqlangan to‘lovlar.", font=_f("Medium", 20), fill=T2)
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
