"""Archa rasmlari: OG (1200x630) va story (1080x1920). Pillow."""
import io, os, random, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
NAVY = (12, 17, 47); GOLD = (217, 150, 46); GREEN = (34, 120, 72); GREEN2 = (24, 92, 56)

@lru_cache(None)
def F(name, size): return ImageFont.truetype(os.path.join(S, name), size)

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def fon(w, h, seed=7):
    im = Image.new("RGB", (w, h), NAVY)
    g = Image.new("L", (w, h), 0); d = ImageDraw.Draw(g)
    d.ellipse((-w * 0.2, h * 0.35, w * 1.2, h * 1.3), fill=120); g = g.filter(ImageFilter.GaussianBlur(min(w, h) // 5))
    im = Image.composite(Image.new("RGB", (w, h), (28, 44, 96)), im, g)
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(int(w * h / 9000)):
        x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(1, 3.2)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255))
    return im

def daraxt(im, cx, top, H, names, aks):
    d = ImageDraw.Draw(im, "RGBA"); W = H * 0.72
    qavat = 5
    for i in range(qavat):
        t = top + H * 0.08 + i * H * 0.17; b = t + H * 0.30; hw = W * (0.22 + i * 0.16) / 2
        d.polygon([(cx, t), (cx - hw, b), (cx + hw, b)], fill=GREEN if i % 2 == 0 else GREEN2)
        for k in range(9):
            xx = cx - hw * 0.85 + k * hw * 0.85 * 2 / 8; yy = b - H * 0.02 - abs(k - 4) * H * 0.006
            d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=(255, 214, 120, 230))
    base = top + H * 0.08 + (qavat - 1) * H * 0.17 + H * 0.30
    d.rectangle((cx - W * 0.07, base, cx + W * 0.07, base + H * 0.09), fill=(150, 40, 40))
    R = H * 0.055; pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = R if k % 2 == 0 else R * 0.45
        pts.append((cx + rr * math.cos(a), top + R * 0.9 + rr * math.sin(a)))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((cx - R * 2.4, top + R * 0.9 - R * 2.4, cx + R * 2.4, top + R * 0.9 + R * 2.4), fill=(255, 210, 90, 90))
    im.paste(Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(R))).convert("RGB"))
    d = ImageDraw.Draw(im, "RGBA"); d.polygon(pts, fill=(255, 205, 70))
    cols = [(214, 58, 58), (217, 150, 46), (59, 130, 246), (16, 185, 129), (168, 85, 247), (236, 72, 153), (245, 158, 11)]
    fs = F("InterDisplay-Bold.otf", max(14, int(H * 0.028)))
    for i, n in enumerate(names[:7]):
        y = top + H * (0.20 + i * 0.105); off = (0 if i == 0 else (1 if i % 2 else -1) * H * 0.07 * min(1, 0.4 + i * 0.12))
        x = cx + off; r = H * 0.042
        d.ellipse((x - r, y - r, x + r, y + r), fill=cols[i % len(cols)], outline=(255, 255, 255, 160), width=2)
        nm = n if len(n) <= 9 else n[:8] + "…"
        d.text((x, y), nm, font=fs, fill="white", anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 120))
    return base + H * 0.09

def png(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=True); return b.getvalue()

def og(title, rey, aks):
    w, h = 1200, 630; im = fon(w, h); d = ImageDraw.Draw(im)
    daraxt(im, 900, 30, 500, [r["name"] for r in rey], hexrgb(aks)); d = ImageDraw.Draw(im)
    d.text((70, 70), "UZZEHN · Yangi yil archasi", font=F("Inter-SemiBold.otf", 30), fill=GOLD)
    t = title if len(title) <= 22 else title[:21] + "…"
    d.text((70, 140), t, font=F("InterDisplay-Black.otf", 62), fill="white")
    d.text((70, 240), "Meni yengib ko‘r!", font=F("InterDisplay-Bold.otf", 48), fill=hexrgb(aks))
    d.text((70, 320), "10 ta savol · eng ko‘p to‘g‘ri javob —", font=F("Inter-Medium.otf", 30), fill=(220, 228, 240))
    d.text((70, 360), "archa tepasida", font=F("Inter-Medium.otf", 30), fill=(220, 228, 240))
    if rey:
        d.text((70, 450), f"Hozir tepada: {rey[0]['name']} — {rey[0]['score']}/{rey[0]['total']}", font=F("InterDisplay-Bold.otf", 34), fill=GOLD)
    return png(im)

def story(title, rey, fan, aks, url):
    w, h = 1080, 1920; im = fon(w, h, 11); d = ImageDraw.Draw(im)
    A = hexrgb(aks)
    d.text((w // 2, 230), "UZZEHN · YANGI YIL ARCHASI", font=F("Inter-SemiBold.otf", 34), fill=GOLD, anchor="mm")
    t = title if len(title) <= 20 else title[:19] + "…"
    d.rounded_rectangle((120, 290, w - 120, 400), radius=30, fill=(200, 40, 50))
    d.text((w // 2, 345), t, font=F("InterDisplay-Black.otf", 56), fill="white", anchor="mm")
    d.text((w // 2, 450), f"{fan} bo‘yicha 10 ta savol", font=F("Inter-Medium.otf", 36), fill=(220, 228, 240), anchor="mm")
    bottom = daraxt(im, w // 2, 500, 720, [r["name"] for r in rey], A); d = ImageDraw.Draw(im)
    y = bottom + 40
    medal = ["1.", "2.", "3.", "4.", "5."]
    for i, r in enumerate(rey[:3]):
        d.rounded_rectangle((120, y, w - 120, y + 66), radius=20, fill=(255, 255, 255, 235))
        d.text((160, y + 33), f"{medal[i]}  {r['name']}", font=F("InterDisplay-Bold.otf", 34), fill=NAVY, anchor="lm")
        d.text((w - 160, y + 33), f"{r['score']}/{r['total']}", font=F("InterDisplay-Bold.otf", 34), fill=(22, 120, 70), anchor="rm")
        y += 78
    d.text((w // 2, h - 250), "Meni yengib ko‘r!", font=F("InterDisplay-Black.otf", 72), fill=A, anchor="mm")
    d.text((w // 2, h - 150), url, font=F("Inter-SemiBold.otf", 36), fill="white", anchor="mm")
    return png(im)
