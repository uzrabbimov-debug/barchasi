#!/usr/bin/env python3
"""Test vizuallari:
  chiz.py pdf   <natija/fan> [--mavzular fzi_001,fzi_002]   → natija/fan/pdf/<bolim>.pdf
  chiz.py rasm  <natija/fan>                               → natija/fan/rasm/<kod>-<n>.png (grafikli savollar)
  chiz.py karta <natija/fan/json/kod.json> <n> [<n>...]   → natija/fan/karta/<kod>-<n>.png (kanal uchun, kalitsiz)
"""
import collections
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

import vis


def fan_nomi(d: Path) -> str:
    return "tarix" if "tarix" in str(d).lower() else "fizika"


def html_fayl(s: str) -> str:
    f = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    f.write(s)
    f.close()
    return f.name


def main():
    cmd, d = sys.argv[1], Path(sys.argv[2])
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        if cmd == "pdf":
            fan = fan_nomi(d)
            mv = vis.yukla(d)
            if "--mavzular" in sys.argv:
                tanlov = set(sys.argv[sys.argv.index("--mavzular") + 1].split(","))
                mv = [m for m in mv if m["mavzu_kodi"] in tanlov]
            gr = collections.OrderedDict()
            for m in mv:
                gr.setdefault(m.get("bolim") or "Boshqa", []).append(m)
            (d / "pdf").mkdir(exist_ok=True)
            for bolim, ms in gr.items():
                nom = "".join(ch if ch.isalnum() else "_" for ch in bolim)[:60]
                out = d / "pdf" / f"UZZEHN_{fan}_{nom}.pdf"
                tmp = [str(out) + ".muqova", str(out) + ".ichki"]
                pg = br.new_page()
                pg.goto("file://" + html_fayl(vis.pdf_html(fan, bolim, ms, "muqova")))
                pg.wait_for_timeout(300)
                pg.pdf(path=tmp[0], format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
                pg.goto("file://" + html_fayl(vis.pdf_html(fan, bolim, ms)))
                pg.wait_for_timeout(300)
                pg.pdf(path=tmp[1], format="A4", print_background=True, display_header_footer=True,
                       header_template="<div></div>", footer_template=vis.pdf_footer(fan),
                       margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"})
                pg.close()
                if shutil.which("pdfunite"):
                    subprocess.run(["pdfunite", *tmp, str(out)], check=True)
                    for x in tmp:
                        Path(x).unlink()
                    print("✓", out)
                else:   # konteynerda pdfunite yo'q — chiz.sh xostda birlashtiradi
                    print("qism", tmp[0], tmp[1])
        elif cmd == "rasm":
            fan = fan_nomi(d)
            (d / "rasm").mkdir(exist_ok=True)
            pg = br.new_page(device_scale_factor=2)
            for m in vis.yukla(d):
                for n, t in enumerate(m["testlar"], 1):
                    if (t.get("rasm") or {}).get("tur") in ("grafik", "chizma"):
                        pg.goto("file://" + html_fayl(vis.rasm_png_html(fan, t)))
                        pg.locator("svg").first.screenshot(path=str(d / "rasm" / f"{m['mavzu_kodi']}-{n:03d}.png"))
                        print("✓", m["mavzu_kodi"], n)
        elif cmd == "karta":
            import json
            m = json.load(open(d, encoding="utf-8"))
            fan = fan_nomi(d)
            out = d.parent.parent / "karta"
            out.mkdir(exist_ok=True)
            pg = br.new_page(viewport={"width": 1080, "height": 1350})
            for n in map(int, sys.argv[3:]):
                t = m["testlar"][n - 1]
                pg.goto("file://" + html_fayl(vis.karta_html(fan, m, t)))
                pg.wait_for_timeout(200)
                p = out / f"{m['mavzu_kodi']}-{n:03d}.png"
                pg.screenshot(path=str(p))
                print("✓", p)
        br.close()


if __name__ == "__main__":
    main()
