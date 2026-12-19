# -*- coding: utf-8 -*-
"""Pilot preview: savollarning telefon ekranidagi ko'rinishi (Playwright, 390×844).

Bu MAKET — Mini App'ning haqiqiy kodi emas. Maqsad: brend, savol matni,
rasm va variantlar alohida qatlam bo'lib qanday o'qilishini ko'rsatish
(savol rasmga qotirilmagan). Uch holat chiziladi: savol, javobdan keyin
(✅/❌ + qisqa izoh + «🤔 Tushuntirib bering»), dark mode; qo'shimcha
Telegram ko'rinishi — rasm alohida xabar, savol va variantlar matn/tugma.

    python tools/qbank/tarix_uzzehn_preview.py
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarix_uzzehn_pilot import CHIQ, MANBA, hammasi  # noqa: E402

TANLOV = {
    "TEXT_ONLY": ["H06_T026_Q001", "H06_T026_Q009", "H09_T007_Q012", "H09_T007_Q017", "H11_T002_Q007", "H11_T002_Q013"],
    "SOURCE_IMAGE": ["H06_T026_Q017", "H06_T026_Q018", "H09_T007_Q008", "H09_T007_Q011", "H11_T002_Q009", "H11_T002_Q005"],
    "MAP_TIMELINE": ["H06_T026_Q014", "H06_T026_Q020", "H11_T002_Q020"],
}
# Javobdan keyingi holat: (item, tanlangan harf — to'g'ri yoki xato)
JAVOBLI = [("H09_T007_Q008", None), ("H06_T026_Q009", "wrong"), ("H11_T002_Q020", None)]
QORONGI = ["H06_T026_Q014", "H09_T007_Q017"]

CSS = """
:root{--navy:#0B1F3A;--indigo:#2A2E7A;--bg:#F3F5F8;--card:#FFFFFF;--text:#141B2D;--muted:#6B7385;--line:#E3E7EE;
--ok:#1E8E5A;--okbg:#E8F6EF;--err:#C0392B;--errbg:#FBECEA;--gold:#C9A227;--chip:#EEF0F8}
[data-theme=dark]{--bg:#0A1322;--card:#111C2E;--text:#E8ECF4;--muted:#98A2B6;--line:#23324A;--chip:#1B2840;--okbg:#10301F;--errbg:#3A1714}
*{box-sizing:border-box}body{margin:0;background:var(--bg);font-family:Inter,"Segoe UI",system-ui,sans-serif;color:var(--text);-webkit-font-smoothing:antialiased}
.top{background:var(--navy);color:#fff;padding:14px 16px 12px;display:flex;justify-content:space-between;align-items:center}
.brand{font-weight:800;letter-spacing:.3px;font-size:15px}.brand i{display:block;width:22px;height:2px;background:var(--gold);margin-top:4px}
.meta{font-size:11px;font-weight:700;color:#C9D1E0;letter-spacing:.4px}
.prog{height:4px;background:var(--line)}.prog b{display:block;height:4px;background:var(--indigo)}
.wrap{padding:14px 14px 90px}.count{font-size:12px;color:var(--muted);margin:0 2px 8px;display:flex;justify-content:space-between}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px}
.img{position:relative;border-radius:12px;overflow:hidden;border:1px solid var(--line);margin-bottom:12px;background:#fff}
.img img{display:block;width:100%}.zoom{position:absolute;right:8px;bottom:8px;background:rgba(11,31,58,.82);color:#fff;font-size:11px;padding:4px 8px;border-radius:999px}
.q{font-size:16.5px;line-height:1.45;font-weight:600;white-space:pre-line;margin:2px 2px 12px}
.opt{display:flex;gap:10px;align-items:flex-start;border:1.5px solid var(--line);border-radius:12px;padding:11px 12px;margin-top:8px;font-size:15px;line-height:1.35;background:var(--card)}
.opt .l{flex:0 0 26px;height:26px;border-radius:8px;background:var(--chip);color:var(--indigo);font-weight:800;display:flex;align-items:center;justify-content:center;font-size:13px}
[data-theme=dark] .opt .l{color:#B9C0FF}
.opt.ok{border-color:var(--ok);background:var(--okbg)}.opt.ok .l{background:var(--ok);color:#fff}
.opt.err{border-color:var(--err);background:var(--errbg)}.opt.err .l{background:var(--err);color:#fff}
.fb{margin-top:12px;border-radius:12px;padding:12px;font-size:14px;line-height:1.45;border:1px solid var(--line)}
.fb b{display:block;margin-bottom:4px}.fb.ok{background:var(--okbg);border-color:var(--ok)}.fb.err{background:var(--errbg);border-color:var(--err)}
.ask{margin-top:10px;width:100%;border:1.5px solid var(--indigo);color:var(--indigo);background:transparent;border-radius:12px;padding:10px;font-size:14px;font-weight:700;font-family:inherit}
[data-theme=dark] .ask{color:#B9C0FF;border-color:#5A62C8}
.wrap{padding-bottom:14px}
/* fixed emas: to'liq sahifa skrinshotida fixed panel varaq o'rtasiga tushib, D variantini yopardi */
.nav{background:var(--card);border-top:1px solid var(--line);padding:10px 14px 12px;display:flex;gap:10px}
.nav button{flex:1;border-radius:12px;padding:11px;font-size:14px;font-weight:700;font-family:inherit;border:1.5px solid var(--line);background:var(--card);color:var(--text)}
.nav button.p{background:var(--indigo);border-color:var(--indigo);color:#fff}
.foot{text-align:center;font-size:11px;color:var(--muted);margin-top:12px}
/* Telegram */
.tg{background:#DCE6EE;min-height:844px;padding:10px 10px 20px;font-family:"Segoe UI",system-ui,sans-serif}
.tgh{background:#517DA2;color:#fff;margin:-10px -10px 10px;padding:12px 14px;font-weight:700;font-size:15px}
.tgh small{display:block;font-weight:400;opacity:.85;font-size:12px}
.bub{background:#fff;border-radius:12px;max-width:92%;padding:4px;margin:6px 0;box-shadow:0 1px 1px rgba(0,0,0,.08)}
.bub img{width:100%;display:block;border-radius:9px}.bub .t{padding:6px 8px 4px;font-size:14.5px;line-height:1.4;white-space:pre-line;color:#111}
.kb{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;max-width:92%;margin-top:4px}
.kb div{background:rgba(82,110,140,.55);color:#fff;text-align:center;border-radius:8px;padding:9px 0;font-size:14px;font-weight:600}
.kb .w{grid-column:span 4}
"""


def _item_map():
    return {it["id"]: it for it in hammasi()}


def _rasm_map():
    return {r["id"]: r for r in json.loads((CHIQ / "rasm_natija.json").read_text(encoding="utf-8"))}


def _raqam(it) -> int:
    return int(it["id"][-3:])


def mini_app(it, rasm, holat="savol", tema="light", tanlov=None) -> str:
    m = MANBA[it["sinf"]]
    img = ""
    if it.get("visual"):
        src = (Path(__file__).resolve().parents[2] / rasm[it["id"]]["asset_path"]).as_uri()
        img = f'<div class="img"><img src="{src}"><span class="zoom">⤢ kattalashtirish</span></div>'
    opts = []
    xato_harf = None
    if holat == "javob" and tanlov == "wrong":
        xato_harf = next(o["id"] for o in it["options"] if o["id"] != it["key"])
    for o in it["options"]:
        cls = ""
        if holat == "javob":
            if o["id"] == it["key"]:
                cls = " ok"
            elif o["id"] == xato_harf:
                cls = " err"
        opts.append(f'<div class="opt{cls}"><span class="l">{o["id"]}</span><span>{html.escape(o["text"])}</span></div>')
    fb = ""
    if holat == "javob":
        togri = xato_harf is None
        fb = (f'<div class="fb {"ok" if togri else "err"}"><b>{"✅ To‘g‘ri." if togri else "❌ Xato."}</b>'
              f'{html.escape(it["expl"])}</div><button class="ask">🤔 Tushuntirib bering</button>')
    n = _raqam(it)
    return f"""<!doctype html><html data-theme="{tema}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body>
<div class="top"><div class="brand">UZZEHN · TARIX<i></i></div><div class="meta">{m['yorliq']}</div></div>
<div class="prog"><b style="width:{n * 5}%"></b></div>
<div class="wrap"><div class="count"><span>Savol {n} / 20</span><span>{html.escape(it['d'])}</span></div>
<div class="card">{img}<div class="q">{html.escape(it['stem'])}</div>{''.join(opts)}{fb}</div>
<div class="foot">uzzehn.uz · @uzzehn_bot</div></div>
<div class="nav"><button>← Orqaga</button><button class="p">{'Keyingi →' if holat == 'javob' else 'Javob berish'}</button></div>
</body></html>"""


def telegram(it, rasm) -> str:
    m = MANBA[it["sinf"]]
    src = (Path(__file__).resolve().parents[2] / rasm[it["id"]]["asset_path"]).as_uri()
    variantlar = "\n".join(f'<b>{o["id"]})</b> {html.escape(o["text"])}' for o in it["options"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="tg">
<div class="tgh">UZZEHN · @uzzehn_bot<small>{m['yorliq']} · savol {_raqam(it)}/20</small></div>
<div class="bub"><img src="{src}"></div>
<div class="bub"><div class="t"><b>❓ {html.escape(it['stem'])}</b>\n\n{variantlar}\n\n⏱ Javobni tanlang 👇</div></div>
<div class="kb">{''.join(f'<div>{o["id"]}</div>' for o in it['options'])}<div class="w">🤔 Tushuntirib bering</div></div>
</div></body></html>"""


def main():
    from playwright.sync_api import sync_playwright            # noqa: PLC0415
    from PIL import Image                                      # noqa: PLC0415
    items, rasm = _item_map(), _rasm_map()
    papka = CHIQ / "previews"
    (papka / "html").mkdir(parents=True, exist_ok=True)
    ishlar = []
    for guruh, ids in TANLOV.items():
        for i in ids:
            ishlar.append((f"{guruh}__{i}", mini_app(items[i], rasm)))
    for i, t in JAVOBLI:
        ishlar.append((f"FEEDBACK__{i}", mini_app(items[i], rasm, holat="javob", tanlov=t)))
    for i in QORONGI:
        ishlar.append((f"DARK__{i}", mini_app(items[i], rasm, tema="dark")))
    for i in ("H09_T007_Q011", "H06_T026_Q014"):
        ishlar.append((f"TELEGRAM__{i}", telegram(items[i], rasm)))
    chiqdi = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        for nom, matn in ishlar:
            hf = papka / "html" / f"{nom}.html"
            hf.write_text(matn, encoding="utf-8")
            pg.goto(hf.as_uri())
            pg.wait_for_load_state("networkidle")
            png = papka / f"{nom}.png"
            pg.screenshot(path=str(png), full_page=True)
            chiqdi.append(png)
        b.close()
    # Kontakt varaqlari: guruh bo'yicha yonma-yon telefon ekranlari.
    for guruh in ("TEXT_ONLY", "SOURCE_IMAGE", "MAP_TIMELINE", "FEEDBACK", "DARK", "TELEGRAM"):
        fayllar = [f for f in chiqdi if f.name.startswith(guruh + "__")]
        rasmlar = [Image.open(f).convert("RGB") for f in fayllar]
        k = 0.5
        rasmlar = [r.resize((int(r.width * k), int(r.height * k))) for r in rasmlar]
        ustun = 3
        qator = (len(rasmlar) + ustun - 1) // ustun
        en = max(r.width for r in rasmlar)
        bal = [max(r.height for r in rasmlar[j * ustun:(j + 1) * ustun]) for j in range(qator)]
        varaq = Image.new("RGB", (ustun * en + (ustun + 1) * 24, sum(bal) + (qator + 1) * 24), (226, 230, 237))
        y = 24
        for j in range(qator):
            for c, r in enumerate(rasmlar[j * ustun:(j + 1) * ustun]):
                varaq.paste(r, (24 + c * (en + 24), y))
            y += bal[j] + 24
        varaq.save(papka / f"_varaq_{guruh}.png", optimize=True)
    for f in chiqdi:
        print(f.name)


if __name__ == "__main__":
    main()
