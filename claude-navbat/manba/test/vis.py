# -*- coding: utf-8 -*-
"""UZZEHN test vizuallari: brendli PDF to'plam, grafik rasmlari va kanal kartochkalari.
Chromium (Playwright) bilan HTML → PDF/PNG. Shriftlar FONT_CSS orqali beriladi."""
import html
import json
import os
from pathlib import Path

import chizma

E = html.escape
FONT_DIR = os.environ.get("FONT_DIR", "/home/claude/sotuv/fonts")

def font_css():
    d = Path(FONT_DIR)
    if (d / "Inter.ttf").exists():
        return (f"@font-face{{font-family:Inter;src:url('file://{d}/Inter.ttf') format('truetype');font-weight:100 900}}"
                f"@font-face{{font-family:Fraunces;src:url('file://{d}/Fraunces.ttf') format('truetype');font-weight:100 900}}")
    css = ""
    for f in sorted(d.glob("Inter-*.woff2")):
        css += f"@font-face{{font-family:Inter;src:url('file://{f}') format('woff2');font-weight:100 900}}"
    for f in sorted(d.glob("Fraunces-*.woff2")):
        css += f"@font-face{{font-family:Fraunces;src:url('file://{f}') format('woff2');font-weight:100 900}}"
    return css

FAN = {
    "fizika": dict(nom="FIZIKA", ekspert="Akram Ruziyev", kanal="@ruziyevakramfizika1",
                   asosiy="#2B2E83", toq="#0C112F", urgu="#D99B1F", ochiq="#38BDF8", fon="#F4F5FB"),
    "tarix": dict(nom="TARIX", ekspert="Rufat Karimov", kanal="@karimovtarixchi",
                  asosiy="#3A2412", toq="#26150A", urgu="#D9962E", ochiq="#E8B460", fon="#FAF6F0"),
}
DARAJA = {1: ("JUDA OSON", "#2E9E6B"), 2: ("OSON", "#3D8BD0"), 3: ("O‘RTA", "#C98A12"),
          4: ("QIYIN", "#DD6B2C"), 5: ("JUDA QIYIN", "#C23B3B"), 6: ("MS+ · OLIMPIADA", "#6B2FA3")}
TUR_KIND = {"Y-1": "YOPIQ TESTLAR (Y-1)", "Y-2": "MOSLASHTIRISH (Y-2)", "O": "OCHIQ JAVOBLI TOPSHIRIQLAR (O)"}


# ─────────────────────────── grafik (SVG) ───────────────────────────
def svg_grafik(r, w=560, h=320, rang="#2B2E83", urgu="#D99B1F", siyoh="#1C1F3A", tor="#DDE0EE", shrift=15):
    """r = {"tur":"grafik","x":"t, s","y":"v, m/s","x_max":6,"y_max":12,"qadam_x":1,"qadam_y":2,
            "x_min":0,"y_min":0,"chiziqlar":[{"nuqtalar":[[0,0],[2,10]],"nom":"1"}]}"""
    L, B, T, R = 64, 46, 18, 26
    x0, x1 = float(r.get("x_min", 0)), float(r["x_max"])
    y0, y1 = float(r.get("y_min", 0)), float(r["y_max"])
    sx = lambda x: L + (x - x0) / (x1 - x0) * (w - L - R)
    sy = lambda y: h - B - (y - y0) / (y1 - y0) * (h - B - T)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'font-family="Inter, sans-serif" font-size="{shrift}">']
    qx, qy = float(r.get("qadam_x", 1)), float(r.get("qadam_y", 1))
    def ticks(a, b, q):
        n, v = [], a
        while v <= b + 1e-9:
            n.append(round(v, 6)); v += q
        return n
    fmt = lambda v: (f"{v:g}").replace(".", ",")
    for v in ticks(x0, x1, qx):
        out.append(f'<line x1="{sx(v):.1f}" y1="{T}" x2="{sx(v):.1f}" y2="{h - B}" stroke="{tor}" stroke-width="1"/>')
        out.append(f'<text x="{sx(v):.1f}" y="{h - B + 22}" text-anchor="middle" fill="{siyoh}">{fmt(v)}</text>')
    for v in ticks(y0, y1, qy):
        out.append(f'<line x1="{L}" y1="{sy(v):.1f}" x2="{w - R}" y2="{sy(v):.1f}" stroke="{tor}" stroke-width="1"/>')
        out.append(f'<text x="{L - 10}" y="{sy(v) + 5:.1f}" text-anchor="end" fill="{siyoh}">{fmt(v)}</text>')
    # o'qlar
    out.append(f'<line x1="{L}" y1="{h - B}" x2="{w - 8}" y2="{h - B}" stroke="{siyoh}" stroke-width="2"/>'
               f'<path d="M{w - 8},{h - B} l-9,-5 v10 z" fill="{siyoh}"/>'
               f'<line x1="{L}" y1="{h - B}" x2="{L}" y2="6" stroke="{siyoh}" stroke-width="2"/>'
               f'<path d="M{L},6 l-5,9 h10 z" fill="{siyoh}"/>')
    out.append(f'<text x="{w - 10}" y="{h - B - 10}" text-anchor="end" font-weight="700" fill="{siyoh}">{E(r.get("x", ""))}</text>')
    out.append(f'<text x="{L + 10}" y="{T + 4}" font-weight="700" fill="{siyoh}">{E(r.get("y", ""))}</text>')
    ranglar = [rang, urgu, "#2E9E6B", "#C23B3B"]
    for i, c in enumerate(r.get("chiziqlar", [])):
        pts = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in c["nuqtalar"])
        k = ranglar[i % len(ranglar)]
        out.append(f'<polyline points="{pts}" fill="none" stroke="{k}" stroke-width="3.2" stroke-linejoin="round"/>')
        for x, y in c["nuqtalar"]:
            out.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3.6" fill="{k}"/>')
        if c.get("nom"):
            x, y = c["nuqtalar"][-1]
            out.append(f'<text x="{sx(x) - 6:.1f}" y="{sy(y) - 10:.1f}" text-anchor="end" font-weight="700" fill="{k}">{E(c["nom"])}</text>')
    out.append("</svg>")
    return "".join(out)


def jadval_html(r):
    th = "".join(f"<th>{E(str(x))}</th>" for x in r.get("ustunlar", []))
    tr = "".join("<tr>" + "".join(f"<td>{E(str(x))}</td>" for x in q) + "</tr>" for q in r.get("qatorlar", []))
    return f"<table class='jd'><tr>{th}</tr>{tr}</table>"


def rasm_html(t, f):
    r = t.get("rasm")
    if not r:
        return ""
    if r.get("tur") == "grafik":
        return f"<div class='rasm'>{svg_grafik(r, rang=f['asosiy'], urgu=f['urgu'])}</div>"
    if r.get("tur") == "jadval":
        return f"<div class='rasm'>{jadval_html(r)}</div>"
    if r.get("tur") == "chizma":
        try:
            svg = chizma.tozala_svg(r.get("svg", ""))
        except ValueError:
            return ""
        nom = f"<div class='rn'>{E(r['nom'])}</div>" if r.get("nom") else ""
        return f"<div class='rasm chizma'>{svg}{nom}</div>"
    return ""


# ─────────────────────────── PDF ───────────────────────────
def variantlar_html(t):
    if not all(t.get(h) for h in "ABCD"):
        return "<div class='var v1'><div><b>Javob:</b> ____________________</div></div>"
    v = [t[h] for h in "ABCD"]
    uzun = max(len(x) for x in v) > 34
    cls = "v1" if uzun else "v2"
    return f"<div class='var {cls}'>" + "".join(f"<div><b>{h})</b> {E(t[h])}</div>" for h in "ABCD") + "</div>"


def pdf_html(fan, bolim, mavzular, qism="ichki"):
    f = FAN[fan]
    jami = sum(len(m["testlar"]) for m in mavzular)
    css = font_css() + f"""
@page{{size:A4}}
*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,sans-serif;color:#1C1F3A;font-size:10.4pt;line-height:1.42}}
.muqova{{width:210mm;height:297mm;padding:34mm 22mm;background:{f['asosiy']};color:#fff;position:relative;overflow:hidden}}
.muqova .wm{{position:absolute;right:-60mm;top:40mm;opacity:.16}}
.brand{{letter-spacing:.42em;font-weight:800;font-size:15pt}}.brand i{{font-style:normal;color:{f['urgu']}}}
.chiz{{width:26mm;height:1.4mm;background:{f['urgu']};margin:7mm 0 16mm}}
.muqova h1{{font-size:64pt;line-height:1;margin:0 0 7mm;font-weight:900;letter-spacing:.02em}}
.muqova h2{{color:{f['urgu']};font-size:17pt;letter-spacing:.16em;line-height:1.35;margin:0 0 9mm;font-weight:800}}
.muqova .q{{letter-spacing:.32em;font-size:9pt;opacity:.85;margin-bottom:22mm}}
.muqova .m{{font-size:11pt}}.muqova .m b{{font-weight:800}}
.muqova .pas{{position:absolute;left:22mm;right:22mm;bottom:22mm;display:flex;gap:10mm;font-size:9.5pt;opacity:.9}}
.st{{display:flex;gap:6mm;margin:0 0 6mm}}.st div{{flex:1;border:1px solid #D9DCEB;border-radius:3mm;padding:4mm 5mm}}
.st b{{display:block;font-size:20pt;color:{f['asosiy']}}}.st span{{font-size:8pt;letter-spacing:.14em;color:#6A6F8E}}
.mavzu{{break-before:page;background:{f['asosiy']};color:#fff;border-radius:3mm;padding:5mm 6mm;margin:0 0 5mm;display:flex;gap:5mm;align-items:center}}
.mavzu.b1{{break-before:auto}}
.mavzu .n{{background:{f['urgu']};color:{f['toq']};font-weight:900;font-size:14pt;border-radius:2mm;padding:2mm 4mm}}
.mavzu small{{display:block;font-size:7.5pt;letter-spacing:.2em;opacity:.8}}.mavzu b{{font-size:14pt}}
.dar{{display:flex;align-items:center;gap:3mm;margin:6mm 0 3mm;font-weight:800;font-size:8.5pt;letter-spacing:.18em}}
.dar:after{{content:"";flex:1;height:1px;background:#D9DCEB}}
.dar i{{width:3mm;height:3mm;border-radius:50%;display:inline-block}}
.gr{{break-inside:avoid}}.t{{border:1px solid #E1E3EF;border-radius:2.5mm;padding:3.2mm 4mm 3.4mm;margin:0 0 3mm;break-inside:avoid}}
.t .h{{display:flex;align-items:center;gap:3mm;margin-bottom:1.6mm}}
.t .no{{background:{f['asosiy']};color:#fff;font-weight:800;border-radius:1.6mm;padding:.6mm 2.4mm;font-size:9pt}}
.t .tur{{font-size:7.5pt;letter-spacing:.14em;color:#7A7F9E;text-transform:uppercase}}
.t p{{margin:0 0 2mm;font-weight:600}}
.var{{display:grid;gap:1.2mm 6mm}}.v2{{grid-template-columns:1fr 1fr}}.v1{{grid-template-columns:1fr}}
.var b{{color:{f['asosiy']}}}
.rasm{{margin:1mm 0 2.4mm}}.rasm svg{{max-width:118mm;height:auto}}.chizma svg{{width:92mm;max-height:78mm}}.chizma text{{font-family:Inter,sans-serif}}.rn{{font-size:7.5pt;color:#7A7F9E;margin-top:.6mm}}
.jd{{border-collapse:collapse;font-size:9.5pt}}.jd th,.jd td{{border:1px solid #D9DCEB;padding:1.2mm 3mm}}.jd th{{background:{f['fon']}}}
.kalit{{break-before:page}}.kalit h3,.izoh h3{{font-size:13pt;letter-spacing:.14em;color:{f['asosiy']};margin:0 0 4mm}}
.kg{{display:grid;grid-template-columns:repeat(10,1fr);gap:1.2mm;margin:0 0 5mm}}
.kg div{{border:1px solid #E1E3EF;border-radius:1.4mm;text-align:center;padding:1mm 0;font-size:9pt}}
.kg b{{color:{f['asosiy']}}}.kt{{font-weight:800;font-size:9.5pt;margin:4mm 0 2mm}}
.izoh{{margin-top:6mm}}.iz{{font-size:9.2pt;margin:0 0 1.6mm;break-inside:avoid}}.iz b{{color:{f['asosiy']}}}
"""
    atom = (f"<svg class='wm' width='520' height='520' viewBox='0 0 520 520' fill='none' stroke='#fff' stroke-width='2'>"
            f"<ellipse cx='260' cy='260' rx='240' ry='90'/><ellipse cx='260' cy='260' rx='240' ry='90' transform='rotate(60 260 260)'/>"
            f"<ellipse cx='260' cy='260' rx='240' ry='90' transform='rotate(-60 260 260)'/><circle cx='260' cy='260' r='22' fill='#fff'/></svg>")
    bosh = f"<!doctype html><html lang='uz'><head><meta charset='utf-8'><style>{css}</style></head><body>"
    if qism == "muqova":
        return bosh + (f"<section class='muqova'>{atom}<div class='brand'>UZ<i>ZEHN</i></div><div class='chiz'></div>"
         f"<h1>{f['nom']}</h1><h2>MAVZULASHTIRILGAN TESTLAR<br>5 DARAJA · MILLIY SERTIFIKAT</h2>"
         f"<div class='q'>{E(bolim.upper())} · {len(mavzular)} MAVZU · {jami} TEST</div>"
         f"<div class='m'>Fan eksperti: <b>{E(f['ekspert'])}</b><br>{E(f['kanal'])}</div>"
         f"<div class='pas'><span>✈️ {E(f['kanal'])}</span><span>🤖 @uzzehn_bot</span><span>📣 @uzzehnmilliysertifikat</span></div></section></body></html>")
    h = [bosh]
    h.append(f"<div class='st'><div><b>{len(mavzular)}</b><span>MAVZU</span></div><div><b>{jami}</b><span>TEST</span></div>"
             f"<div><b>5</b><span>DARAJA</span></div><div><b>A–D</b><span>KALIT OXIRIDA</span></div></div>")
    kalit = []
    for mi, m in enumerate(mavzular, 1):
        h.append(f"<div class='mavzu{' b1' if mi == 1 else ''}'><span class='n'>{mi:02d}</span><div><small>{E(m['mavzu_kodi'].upper())} · "
                 f"{E(m.get('manba', ''))}</small><b>{E(m['mavzu'])}</b></div></div>")
        no, kl = 0, []
        if any("slot" in t for t in m["testlar"]):          # mock: slot tartibida, tur bo'yicha sarlavha
            oldingi = None
            for t in sorted(m["testlar"], key=lambda x: x.get("slot", 0)):
                no += 1
                kl.append((no, t))
                k = t.get("test_kind", "")
                sar = ""
                if k != oldingi:
                    sar = f"<div class='dar' style='color:{f['asosiy']}'><i style='background:{f['urgu']}'></i>{TUR_KIND.get(k, k)}</div>"
                    oldingi = k
                ball = f" · {t['ball']} ball" if t.get("ball") is not None else ""
                karta = (f"<div class='t'><div class='h'><span class='no'>{t.get('slot', no)}</span><span class='tur'>{E(k + ball)}</span></div>"
                         f"<p>{E(t['savol'])}</p>{rasm_html(t, f)}{variantlar_html(t)}</div>")
                h.append(f"<div class='gr'>{sar}{karta}</div>" if sar else karta)
            kalit.append((mi, m, kl))
            continue
        for d in range(1, 7):
            q = [t for t in m["testlar"] if t["daraja"] == d]
            if not q:
                continue
            nom, rang = DARAJA[d]
            sar = f"<div class='dar' style='color:{rang}'><i style='background:{rang}'></i>{nom}</div>"
            for j, t in enumerate(q):
                no += 1
                kl.append((no, t))
                karta = (f"<div class='t'><div class='h'><span class='no'>{no}</span><span class='tur'>{E(t.get('tur', ''))}</span></div>"
                         f"<p>{E(t['savol'])}</p>{rasm_html(t, f)}{variantlar_html(t)}</div>")
                h.append(f"<div class='gr'>{sar}{karta}</div>" if j == 0 else karta)
        kalit.append((mi, m, kl))
    h.append("<section class='kalit'><h3>KALITLAR</h3>")
    for mi, m, kl in kalit:
        h.append(f"<div class='kt'>{mi:02d}. {E(m['mavzu'])}</div><div class='kg'>" +
                 "".join(f"<div>{n} <b>{t['kalit']}</b></div>" for n, t in kl) + "</div>")
    h.append("</section><section class='izoh'><h3>IZOHLAR</h3>")
    for mi, m, kl in kalit:
        h.append(f"<div class='kt'>{mi:02d}. {E(m['mavzu'])}</div>" +
                 "".join(f"<div class='iz'><b>{n} — {t['kalit']}.</b> {E(t.get('izoh', ''))}</div>" for n, t in kl))
    h.append("</section></body></html>")
    return "".join(h)


def pdf_footer(fan):
    f = FAN[fan]
    return (f"<div style='width:100%;font-family:Inter,sans-serif;font-size:7.5px;color:#7A7F9E;padding:0 14mm;display:flex;"
            f"justify-content:space-between'><span><b style='color:{f['asosiy']}'>UZZEHN</b> | {f['nom'].title()} · @uzzehnmilliysertifikat</span>"
            f"<span><span class='pageNumber'></span> / <span class='totalPages'></span></span>"
            f"<span style='color:{f['asosiy']};font-weight:700'>{E(f['kanal'])} · @uzzehn_bot</span></div>")


# ─────────────────────────── kanal kartochkasi ───────────────────────────
def karta_html(fan, m, t):
    f = FAN[fan]
    nom, rang = DARAJA[t["daraja"]]
    v = "".join(f"<div class='o'><b>{h}</b><span>{E(t[h])}</span></div>" for h in "ABCD")
    tur = (t.get("rasm") or {}).get("tur")
    grafik = tur in ("grafik", "chizma")
    uz = len(t["savol"]) + sum(len(t[h]) for h in "ABCD") + (320 if grafik else 0)
    fs = 46 if uz < 220 else 40 if uz < 360 else 34 if uz < 520 else 30
    ikki = max(len(t[h]) for h in "ABCD") <= 22
    rs = ""
    if tur == "chizma":
        try:
            rs = "<div class='rs ch'>" + chizma.tozala_svg(t["rasm"].get("svg", "")) + "</div>"
        except ValueError:
            rs = ""
    elif grafik:
        rs = "<div class='rs'>" + svg_grafik(t["rasm"], w=900, h=330, rang=f["ochiq"], urgu=f["urgu"],
                                              siyoh="#E9ECF6", tor="rgba(255,255,255,.12)", shrift=20) + "</div>"
    css = font_css() + f"""
*{{box-sizing:border-box}}html,body{{margin:0}}
body{{width:1080px;height:1350px;background:{f['toq']};color:#fff;font-family:Inter,sans-serif;position:relative;overflow:hidden}}
.g{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:90px 90px}}
.w{{position:absolute;inset:0;padding:96px 84px 84px;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.br{{font-weight:800;font-size:40px;letter-spacing:.06em}}.br i{{font-style:normal;color:{f['ochiq']}}}
.bd{{background:{f['ochiq']};color:{f['toq']};font-weight:800;font-size:22px;letter-spacing:.14em;padding:12px 24px;border-radius:40px}}
.mid{{margin:auto 0}}.lb{{margin:0 0 14px;display:flex;gap:16px;align-items:center;font-size:24px;font-weight:700;letter-spacing:.12em}}
.lb span{{color:{f['ochiq']}}}.lb em{{font-style:normal;background:{rang};padding:6px 16px;border-radius:30px;font-size:20px}}
h1{{font-size:{fs}px;line-height:1.22;margin:0 0 26px;font-weight:700}}
.rs{{margin:0 0 22px}}.rs svg{{width:100%;height:auto}}.rs.ch{{background:#fff;border-radius:22px;padding:18px 22px;text-align:center}}.rs.ch svg{{max-height:380px}}.rs.ch text{{font-family:Inter,sans-serif}}
.os{{display:grid;gap:16px;grid-template-columns:{'1fr 1fr' if ikki else '1fr'}}}.o{{display:flex;gap:20px;align-items:center;border:2px solid rgba(255,255,255,.14);background:rgba(255,255,255,.04);border-radius:22px;padding:20px 26px;font-size:{fs - 8}px;font-weight:500}}
.o b{{color:{f['toq']};background:{f['ochiq']};min-width:52px;height:52px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:28px}}
.ft{{display:flex;justify-content:space-between;align-items:flex-end}}
.cta{{font-size:30px;font-weight:700}}.cta small{{display:block;font-size:22px;font-weight:500;opacity:.75;margin-top:6px}}
.h{{text-align:right;font-size:22px;line-height:1.5;opacity:.9}}
"""
    return (f"<!doctype html><html lang='uz'><head><meta charset='utf-8'><style>{css}</style></head><body><div class='g'></div>"
            f"<div class='w'><div class='top'><div class='br'>UZ<i>ZEHN</i></div><div class='bd'>{f['nom']} · TEST</div></div>"
            f"<div class='mid'><div class='lb'><span>{E(m['mavzu'])}</span><em>{nom}</em></div><h1>{E(t['savol'])}</h1>{rs}<div class='os'>{v}</div></div>"
            f"<div class='ft'><div class='cta'>Javobni izohda yozing 👇<small>Ko‘proq test — @uzzehn_bot</small></div>"
            f"<div class='h'>✈️ {E(f['kanal'])}<br>🤖 @uzzehn_bot</div></div></div></body></html>")


def rasm_png_html(fan, t):
    f = FAN[fan]
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{font_css()}html,body{{margin:0;background:#fff}}"
            f"body{{padding:18px;display:inline-block}}div>svg{{width:760px;height:auto}}"
            f"text{{font-family:Inter,sans-serif}}</style></head><body>"
            + (f"<div style='width:760px'>{chizma.tozala_svg(t['rasm'].get('svg', ''))}</div>"
               if (t.get("rasm") or {}).get("tur") == "chizma" else
               svg_grafik(t['rasm'], w=760, h=430, rang=f['asosiy'], urgu=f['urgu'], shrift=19))
            + "</body></html>")


# ─────────────────────────── ishga tushirish ───────────────────────────
def yukla(natija_fan):
    out = []
    for p in sorted(Path(natija_fan, "json").glob("*.json")):
        out.append(json.load(open(p, encoding="utf-8")))
    return out
