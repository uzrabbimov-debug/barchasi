# -*- coding: utf-8 -*-
"""Test savollaridagi sxema/chizma (SVG) uchun tekshiruv va tozalash (15.11.2026).

`rasm` maydoni: {"tur": "chizma", "svg": "<svg viewBox='0 0 480 260' ...>...</svg>", "nom": "1-rasm"}
SVG ni test tuzuvchi (agent) o'zi chizadi; bu modul faqat xavfsiz elementlarni o'tkazadi:
skript, tashqi havola, rasm (image), foreignObject, hodisa atributlari taqiqlanadi.
"""
import re
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
MAX_UZUN = 40_000
RUXSAT = {"svg", "g", "defs", "marker", "path", "line", "polyline", "polygon", "rect", "circle",
          "ellipse", "text", "tspan", "title", "desc", "pattern", "clipPath", "use"}
_URL = re.compile(r"url\(\s*([^)]*)\)", re.I)


def _nom(tag: str) -> str:
    return tag.split("}", 1)[1] if tag.startswith("{") else tag


def tozala_svg(svg: str) -> str:
    """Xavfsiz SVG matnini qaytaradi yoki ValueError ko'taradi (sababi bilan)."""
    if not isinstance(svg, str) or not svg.strip():
        raise ValueError("svg bo'sh")
    s = svg.strip()
    if len(s) > MAX_UZUN:
        raise ValueError(f"svg juda katta ({len(s)} > {MAX_UZUN} belgi)")
    if re.search(r"<!(DOCTYPE|ENTITY)|<\?xml-stylesheet", s, re.I):
        raise ValueError("DOCTYPE/ENTITY taqiqlangan")
    if not re.match(r"<svg[\s>]", s):
        raise ValueError("svg <svg ...> bilan boshlansin")
    if "xmlns=" not in s.split(">", 1)[0]:
        s = s.replace("<svg", f'<svg xmlns="{SVG_NS}"', 1)
    try:
        ildiz = ET.fromstring(s)
    except ET.ParseError as e:
        raise ValueError(f"svg XML xato: {e}")
    if _nom(ildiz.tag) != "svg":
        raise ValueError("ildiz element svg emas")
    if not ildiz.get("viewBox"):
        raise ValueError("svg da viewBox yo'q")
    try:
        vb = [float(x) for x in re.split(r"[\s,]+", ildiz.get("viewBox").strip())]
        assert len(vb) == 4 and vb[2] > 0 and vb[3] > 0
    except Exception:
        raise ValueError("viewBox noto'g'ri (masalan '0 0 480 260')")
    matn_bor = False
    for el in ildiz.iter():
        n = _nom(el.tag)
        if n not in RUXSAT or (n == "svg" and el is not ildiz):
            raise ValueError(f"<{n}> elementi ruxsat etilmagan")
        if n in ("text", "tspan") and (el.text or "").strip():
            matn_bor = True
            if re.search(r"[А-Яа-яЁёЎўҚқҒғҲҳ]", el.text):
                raise ValueError("chizma yozuvida kirill harfi bor")
        for k, v in list(el.attrib.items()):
            a = _nom(k).lower()
            if a.startswith("on"):
                raise ValueError(f"{a} atributi taqiqlangan")
            if a == "href":
                if not v.startswith("#"):
                    raise ValueError("faqat ichki havola (#id) mumkin")
            for u in _URL.findall(v):
                if not u.strip(" '\"").startswith("#"):
                    raise ValueError("url() faqat ichki (#id) bo'lsin")
            if re.search(r"javascript:|expression\(|@import", v, re.I):
                raise ValueError("xavfli qiymat")
    if not matn_bor:
        raise ValueError("chizmada hech bo'lmasa bitta yozuv (kattalik belgisi) bo'lsin")
    ET.register_namespace("", SVG_NS)
    return ET.tostring(ildiz, encoding="unicode")


def tekshir_fayl(yol: str) -> list[str]:
    """JSON (mavzu yoki bo'lim) dagi barcha chizmalarni tekshiradi; xatolar ro'yxati."""
    import json
    d = json.load(open(yol, encoding="utf-8"))
    X = []
    for n, t in enumerate(d.get("testlar") or [], 1):
        r = t.get("rasm") or {}
        if r.get("tur") == "chizma":
            try:
                tozala_svg(r.get("svg", ""))
            except ValueError as e:
                X.append(f"#{n}: chizma xato ({e})")
    return X


if __name__ == "__main__":
    import sys
    xato = [f"{p}: {x}" for p in sys.argv[1:] for x in tekshir_fayl(p)]
    print("OK" if not xato else "XATOLAR:\n" + "\n".join(xato[:80]))
    sys.exit(1 if xato else 0)
