# vis.py / chiz.py / tekshir.py / TEST_SPEC.md ga «chizma» (SVG sxema) turini qo'shadi (15.11.2026)
import shutil, sys, time
from pathlib import Path
D = Path("/opt/claude-navbat/manba/test")
TS = time.strftime("%Y%m%d_%H%M%S")

def alm(s, eski, yangi, nom):
    n = s.count(eski); assert n == 1, f"{nom}: {n} ta"; return s.replace(eski, yangi)

for f in ("vis.py", "chiz.py", "tekshir.py", "TEST_SPEC.md"):
    shutil.copy2(D / f, D / f"{f}.bak_chizma_{TS}")

v = (D / "vis.py").read_text(encoding="utf-8")
assert "chizma" not in v
v = alm(v, "from pathlib import Path\n", "from pathlib import Path\n\nimport chizma\n", "vis import")
v = alm(v, '''    if r.get("tur") == "jadval":
        return f"<div class='rasm'>{jadval_html(r)}</div>"
    return ""''', '''    if r.get("tur") == "jadval":
        return f"<div class='rasm'>{jadval_html(r)}</div>"
    if r.get("tur") == "chizma":
        try:
            svg = chizma.tozala_svg(r.get("svg", ""))
        except ValueError:
            return ""
        nom = f"<div class='rn'>{E(r['nom'])}</div>" if r.get("nom") else ""
        return f"<div class='rasm chizma'>{svg}{nom}</div>"
    return ""''', "rasm_html")
v = alm(v, ".rasm{{margin:1mm 0 2.4mm}}.rasm svg{{max-width:118mm;height:auto}}",
        ".rasm{{margin:1mm 0 2.4mm}}.rasm svg{{max-width:118mm;height:auto}}"
        ".chizma svg{{width:92mm;max-height:78mm}}.chizma text{{font-family:Inter,sans-serif}}"
        ".rn{{font-size:7.5pt;color:#7A7F9E;margin-top:.6mm}}", "pdf css")
v = alm(v, '''    grafik = (t.get("rasm") or {}).get("tur") == "grafik"''',
        '''    tur = (t.get("rasm") or {}).get("tur")
    grafik = tur in ("grafik", "chizma")''', "karta grafik")
v = alm(v, '''    if grafik:
        rs = "<div class='rs'>" + svg_grafik(''', '''    if tur == "chizma":
        try:
            rs = "<div class='rs ch'>" + chizma.tozala_svg(t["rasm"].get("svg", "")) + "</div>"
        except ValueError:
            rs = ""
    elif grafik:
        rs = "<div class='rs'>" + svg_grafik(''', "karta rs")
v = alm(v, ".rs{{margin:0 0 22px}}.rs svg{{width:100%;height:auto}}",
        ".rs{{margin:0 0 22px}}.rs svg{{width:100%;height:auto}}"
        ".rs.ch{{background:#fff;border-radius:22px;padding:18px 22px;text-align:center}}"
        ".rs.ch svg{{max-height:380px}}.rs.ch text{{font-family:Inter,sans-serif}}", "karta css")
v = alm(v, '''            f"{svg_grafik(t['rasm'], w=760, h=430, rang=f['asosiy'], urgu=f['urgu'], shrift=19)}</body></html>")''',
        '''            + (f"<div style='width:760px'>{chizma.tozala_svg(t['rasm'].get('svg', ''))}</div>"
               if (t.get("rasm") or {}).get("tur") == "chizma" else
               svg_grafik(t['rasm'], w=760, h=430, rang=f['asosiy'], urgu=f['urgu'], shrift=19))
            + "</body></html>")''', "rasm_png_html")
v = alm(v, '''            f"body{{padding:18px;display:inline-block}}</style></head><body>"''',
        '''            f"body{{padding:18px;display:inline-block}}div>svg{{width:760px;height:auto}}"
            f"text{{font-family:Inter,sans-serif}}</style></head><body>"''', "png css")
(D / "vis.py").write_text(v, encoding="utf-8")

c = (D / "chiz.py").read_text(encoding="utf-8")
c = alm(c, '''                    if (t.get("rasm") or {}).get("tur") == "grafik":''',
        '''                    if (t.get("rasm") or {}).get("tur") in ("grafik", "chizma"):''', "chiz rasm")
c = alm(c, '''pg.locator("svg").screenshot(''', '''pg.locator("svg").first.screenshot(''', "chiz locator")
(D / "chiz.py").write_text(c, encoding="utf-8")

t = (D / "tekshir.py").read_text(encoding="utf-8")
t = alm(t, "import math\n", "import math\nimport os\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nimport chizma\n", "tekshir import")
t = alm(t, '''            else:
                raise AssertionError("tur grafik yoki jadval bo'lsin")''', '''            elif r.get("tur") == "chizma":
                chizma.tozala_svg(r.get("svg", ""))
            else:
                raise AssertionError("tur grafik, jadval yoki chizma bo'lsin")''', "tekshir chizma")
(D / "tekshir.py").write_text(t, encoding="utf-8")

s = (D / "TEST_SPEC.md").read_text(encoding="utf-8")
s = alm(s, "\n## Qayta tekshiruv\n", '''
## Chizma — sxema va rasm (15.11.2026 dan)
- Masala sharti fizik qurilma yoki vaziyatni tasvirlasa (elektr zanjiri, qiya tekislik, blok va ip, prujina, richag,
  idish va porshen, linza/ko‘zgu va nur yo‘li, kondensator, magnit maydon va o‘tkazgich, kuchlar sxemasi, to‘lqin,
  energetik sathlar va h.k.), savolga `rasm` maydonida chizma ber:
  `{"tur":"chizma","nom":"1-rasm","svg":"<svg viewBox='0 0 480 250'>…</svg>"}`
- SVG ni o‘zing yoz. Ruxsat: svg (faqat ildiz), g, defs, marker, path, line, polyline, polygon, rect, circle, ellipse,
  text, tspan, title, desc, pattern, clipPath, use. Taqiq: script, image, foreignObject, style tegi, tashqi havola,
  on… atributlar, kirill harfi. viewBox majburiy; hajmi ≤ 40 000 belgi; kamida bitta yozuv bo‘lsin.
- Uslub: oq fon, chiziqlar #1C1F3A (qalinligi 2), urg‘u #2B2E83 yoki #D99B1F, shrift 14–16 (Inter); belgilar lotincha
  (R₁, ε, r, α, m, F, v₀). Elektr sxemasida darslikdagi shartli belgilar: rezistor — to‘g‘ri to‘rtburchak, manba —
  uzun va qisqa chiziq, ampermetr/voltmetr — doira ichida A/V, tugun — to‘ldirilgan nuqta.
- Chizmadagi har bir son va belgi savol matni, yechim va `tekshiruv` bilan mos bo‘lsin; chizma javobni oshkor qilmasin.
- «Rasmda», «chizmada», «sxemada» deyish faqat `rasm` maydoni bo‘lganda mumkin.
- Tekshirish: `python3 /opt/claude-navbat/manba/test/chizma.py <json...>` (tekshir.py ham chizmani tekshiradi).
  Namuna: `/opt/claude-navbat/manba/test/namuna_chizma.json`. Ko‘rish: `chiz.sh pdf …` va `chiz.sh rasm …`.

## Qayta tekshiruv
''', "spec")
(D / "TEST_SPEC.md").write_text(s, encoding="utf-8")
print("patch OK, zaxira:", TS)
