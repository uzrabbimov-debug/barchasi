# -*- coding: utf-8 -*-
"""Qisqa video dars dvigateli — API'siz, faqat PIL + ffmpeg.

Har bir shablon — 6 ta bosqich (har biri ~8 s). Bosqich: sarlavha
kartochkasi, chizma (animatsiya), izoh kartochkasi. Chizma `draw(cv, t)`
funksiyasi bilan beriladi: `cv` — dunyo koordinatalaridagi kanvas,
`t` — bosqich boshidan o'tgan soniya.

Natija: 720x1280, 24 fps, H.264 MP4 (ovozsiz) — Telegram, Reels, Shorts uchun.
"""
from __future__ import annotations

import math
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Callable, Optional

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 24
SS = 2  # chizma qatlami uchun supersampling

# ---------------------------------------------------------------- ranglar
BG = (6, 10, 18)
CARD = (13, 21, 36)
CARD_BR = (32, 44, 66)
WHITE = (232, 238, 247)
GREY = (138, 151, 173)
DIM = (86, 98, 118)
GOLD = (242, 193, 78)
TEAL = (52, 216, 196)
VIOLET = (150, 120, 230)
RED = (248, 113, 113)
BLUE = (96, 165, 250)
GREEN = (74, 222, 128)
AXIS = (98, 110, 132)

_FD = [
    "/usr/share/fonts/truetype/dejavu/",
    os.path.join(os.path.dirname(__file__), "fonts") + "/",
]
_fc: dict = {}


def font(size: int, bold: bool = False, mono: bool = False):
    name = ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf") if mono else (
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    k = (name, size)
    if k not in _fc:
        for d in _FD:
            if os.path.exists(d + name):
                _fc[k] = ImageFont.truetype(d + name, size)
                break
        else:
            _fc[k] = ImageFont.load_default()
    return _fc[k]


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def seg(t: float, a: float, b: float) -> float:
    """t ning [a, b] oralig'idagi 0..1 progressi (ease bilan)."""
    if b <= a:
        return 1.0 if t >= a else 0.0
    return ease((t - a) / (b - a))


def mix(c1, c2, k):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))


# ------------------------------------------------------------ boy matn
# "v_0", "v_{0x}", "x^2", "t^{2}" — pastki/yuqori indekslar.
_TOK = re.compile(r"(_\{[^}]*\}|\^\{[^}]*\}|_[^\s{]|\^[^\s{])")


def _parts(txt: str):
    out = []
    pos = 0
    for m in _TOK.finditer(txt):
        if m.start() > pos:
            out.append((txt[pos:m.start()], 0))
        s = m.group(0)
        kind = -1 if s[0] == "_" else 1
        body = s[2:-1] if s[1] == "{" else s[1:]
        out.append((body, kind))
        pos = m.end()
    if pos < len(txt):
        out.append((txt[pos:], 0))
    return out


def rich_width(txt, size, bold=False):
    w = 0
    for s, k in _parts(txt):
        f = font(size if k == 0 else int(size * 0.68), bold)
        w += f.getlength(s)
    return w


def rich_text(d: ImageDraw.ImageDraw, xy, txt, size, color, bold=False, anchor="mm", alpha=255):
    """Indeksli matn. anchor: 'mm' (markaz), 'lm' (chap-o'rta), 'rm'."""
    x, y = xy
    w = rich_width(txt, size, bold)
    if anchor[0] == "m":
        x -= w / 2
    elif anchor[0] == "r":
        x -= w
    col = tuple(color[:3]) + (alpha,)
    for s, k in _parts(txt):
        sz = size if k == 0 else int(size * 0.68)
        f = font(sz, bold)
        dy = 0 if k == 0 else (size * 0.28 if k == -1 else -size * 0.36)
        d.text((x, y + dy), s, font=f, fill=col, anchor="lm")
        x += f.getlength(s)


# ------------------------------------------------------------ kanvas
class Canvas:
    """Chizma maydoni: dunyo koordinatalari → piksel (2x supersampling)."""

    def __init__(self, box, view, keep_aspect=True):
        self.box = box  # (x0, y0, x1, y1) kadrda
        bw, bh = box[2] - box[0], box[3] - box[1]
        self.img = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        xmin, xmax, ymin, ymax = view
        sx = bw / (xmax - xmin)
        sy = bh / (ymax - ymin)
        if keep_aspect:
            s = min(sx, sy)
            sx = sy = s
        self.sx, self.sy = sx * SS, sy * SS
        cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
        self.ox = bw * SS / 2 - cx * self.sx
        self.oy = bh * SS / 2 + cy * self.sy

    def P(self, x, y):
        return (self.ox + x * self.sx, self.oy - y * self.sy)

    def px(self, v):  # dunyo uzunligi → piksel (x bo'yicha)
        return v * self.sx

    # --- primitivlar
    def line(self, a, b, color, w=3, prog=1.0, dash=False, alpha=255):
        if prog <= 0:
            return
        x1, y1 = a
        x2, y2 = b
        x2, y2 = x1 + (x2 - x1) * prog, y1 + (y2 - y1) * prog
        self.polyline([(x1, y1), (x2, y2)], color, w, 1.0, dash, alpha)

    def polyline(self, pts, color, w=3, prog=1.0, dash=False, alpha=255):
        if prog <= 0 or len(pts) < 2:
            return
        P = [self.P(*p) for p in pts]
        L = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]
        tot = sum(L) * prog
        out = [P[0]]
        for i, l in enumerate(L):
            if tot <= 0:
                break
            if l <= tot:
                out.append(P[i + 1])
                tot -= l
            else:
                k = tot / l
                out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * k, P[i][1] + (P[i + 1][1] - P[i][1]) * k))
                tot = 0
        col = tuple(color[:3]) + (alpha,)
        ww = int(w * SS)
        if not dash:
            self.d.line(out, fill=col, width=ww, joint="curve")
            r = ww / 2
            for q in (out[0], out[-1]):
                self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
        else:
            on, off = 9 * SS, 7 * SS
            for i in range(len(out) - 1):
                a, b = out[i], out[i + 1]
                l = math.dist(a, b)
                if l == 0:
                    continue
                s = 0.0
                while s < l:
                    e = min(l, s + on)
                    p1 = (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)
                    p2 = (a[0] + (b[0] - a[0]) * e / l, a[1] + (b[1] - a[1]) * e / l)
                    self.d.line([p1, p2], fill=col, width=ww)
                    s += on + off

    def curve(self, f: Callable[[float], float], x0, x1, color, w=3, prog=1.0, n=160, dash=False,
              ylim=None, alpha=255):
        pts = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = f(x)
            if ylim and not (ylim[0] <= y <= ylim[1]):
                if len(pts) >= 2:
                    self.polyline(pts, color, w, 1.0, dash, alpha)
                pts = []
                continue
            pts.append((x, y))
        # progress: kesib chizamiz
        if pts:
            k = max(2, int(len(pts) * prog)) if prog > 0 else 0
            if k:
                self.polyline(pts[:k], color, w, 1.0, dash, alpha)

    def param(self, fx, fy, t0, t1, color, w=3, prog=1.0, n=160, dash=False, alpha=255):
        pts = [(fx(t0 + (t1 - t0) * i / n), fy(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
        self.polyline(pts, color, w, prog, dash, alpha)

    def arrow(self, a, b, color, w=3, prog=1.0, head=14, alpha=255):
        if prog <= 0:
            return
        bx, by = a[0] + (b[0] - a[0]) * prog, a[1] + (b[1] - a[1]) * prog
        self.line(a, (bx, by), color, w, alpha=alpha)
        A, B = self.P(*a), self.P(bx, by)
        ang = math.atan2(B[1] - A[1], B[0] - A[0])
        hs = head * SS
        p1 = (B[0] - hs * math.cos(ang - 0.42), B[1] - hs * math.sin(ang - 0.42))
        p2 = (B[0] - hs * math.cos(ang + 0.42), B[1] - hs * math.sin(ang + 0.42))
        self.d.polygon([B, p1, p2], fill=tuple(color[:3]) + (alpha,))

    def dot(self, p, color, r=6, alpha=255):
        x, y = self.P(*p)
        rr = r * SS
        self.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tuple(color[:3]) + (alpha,))

    def ring(self, p, color, r=7, w=2, alpha=255):
        x, y = self.P(*p)
        rr = r * SS
        self.d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=tuple(color[:3]) + (alpha,), width=w * SS)

    def text(self, p, txt, color=WHITE, size=18, bold=False, anchor="mm", dx=0, dy=0, alpha=255):
        x, y = self.P(*p)
        rich_text(self.d, (x + dx * SS, y + dy * SS), txt, size * SS, color, bold, anchor, alpha)

    def poly(self, pts, fill, alpha=60):
        self.d.polygon([self.P(*q) for q in pts], fill=tuple(fill[:3]) + (alpha,))

    def rect(self, a, b, fill=None, outline=None, alpha=60, w=2):
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        box = [min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)]
        self.d.rectangle(box, fill=(tuple(fill[:3]) + (alpha,)) if fill else None,
                         outline=(tuple(outline[:3]) + (255,)) if outline else None, width=w * SS)

    # --- koordinata tekisligi
    def axes(self, xr, yr, xlabel="x", ylabel="y", ticks=True, grid=True, step=(1, 1), alpha=255,
             tick_labels=True):
        (x0, x1), (y0, y1) = xr, yr
        if grid:
            sx, sy = step
            k = math.ceil(x0 / sx)
            while k * sx <= x1:
                self.line((k * sx, y0), (k * sx, y1), (30, 40, 58), 1, alpha=alpha)
                k += 1
            k = math.ceil(y0 / sy)
            while k * sy <= y1:
                self.line((x0, k * sy), (x1, k * sy), (30, 40, 58), 1, alpha=alpha)
                k += 1
        ax_y = 0 if y0 <= 0 <= y1 else y0
        ax_x = 0 if x0 <= 0 <= x1 else x0
        self.arrow((x0, ax_y), (x1, ax_y), AXIS, 2, head=11, alpha=alpha)
        self.arrow((ax_x, y0), (ax_x, y1), AXIS, 2, head=11, alpha=alpha)
        self.text((x1, ax_y), xlabel, GREY, 17, dx=-8, dy=18, alpha=alpha)
        self.text((ax_x, y1), ylabel, GREY, 17, dx=16, dy=6, alpha=alpha)
        if ticks and tick_labels:
            sx, sy = step
            k = math.ceil(x0 / sx)
            while k * sx < x1 - sx * 0.5:
                v = k * sx
                if abs(v) > 1e-9:
                    self.text((v, ax_y), _num(v), DIM, 13, dy=14, alpha=alpha)
                k += 1
            k = math.ceil(y0 / sy)
            while k * sy < y1 - sy * 0.5:
                v = k * sy
                if abs(v) > 1e-9:
                    self.text((ax_x, v), _num(v), DIM, 13, dx=-14, alpha=alpha)
                k += 1
            self.text((ax_x, ax_y), "0", DIM, 13, dx=-10, dy=12, alpha=alpha)


def _num(v):
    s = ("%g" % round(v, 2)).replace(".", ",")
    return s.replace("-", "−")


# ------------------------------------------------------------ shablon
@dataclass
class Bosqich:
    sarlavha: str            # "Buyum cheksiz uzoqda"
    izoh: str                # "Parallel nurlar fokusda yig'iladi"  (teal)
    xossa: str               # "Haqiqiy • teskari • juda kichik"    (oq)
    eslatma: tuple           # (1-qator, 2-qator)
    draw: Callable           # draw(cv, t)
    view: tuple = None       # bosqichga xos ko'rinish (bo'lmasa shablonniki)
    dur: float = 8.0


@dataclass
class Shablon:
    kod: str
    fan: str                 # "FIZIKA" / "MATEMATIKA"
    bolim: str               # "OPTIKA / NURLAR YO'LI"
    nom: str                 # "YIG'UVCHI LINZA"
    tavsif: str              # "Buyumning joylashuvi va tasvir hosil bo'lishi"
    pastki: str              # chizma ostidagi kichik izoh
    view: tuple
    bosqichlar: list = field(default_factory=list)
    keep_aspect: bool = True
    base: Optional[Callable] = None   # har bosqichda chiziladigan fon (o'q, linza)


DIAG = (24, 360, 696, 920)


def _card(d, box, fill=CARD, br=CARD_BR, r=18):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=br, width=2)


def _frame(sh: Shablon, si: int, t: float, trans: float) -> Image.Image:
    b = sh.bosqichlar[si]
    n = len(sh.bosqichlar)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im, "RGBA")
    # sarlavha
    d.text((W / 2, 52), sh.bolim, font=font(15, True), fill=TEAL, anchor="mm")
    ts = 38
    while ts > 24 and font(ts, True).getlength(sh.nom) > W - 72:
        ts -= 1
    d.text((W / 2, 98), sh.nom, font=font(ts, True), fill=WHITE, anchor="mm")
    d.text((W / 2, 140), sh.tavsif, font=font(18), fill=GREY, anchor="mm")
    # bosqich kartochkasi
    _card(d, (36, 182, W - 36, 330))
    a = int(255 * trans)
    hs = 25
    while hs > 18 and rich_width(f"{si + 1}/{n}    {b.sarlavha}", hs, True) > W - 100:
        hs -= 1
    rich_text(d, (W / 2, 222), f"{si + 1}/{n}    {b.sarlavha}", hs, GOLD, True, alpha=a)
    rich_text(d, (W / 2, 262), b.izoh, 21, TEAL, alpha=a)
    rich_text(d, (W / 2, 298), b.xossa, 19, WHITE, alpha=a)
    # chizma
    cv = Canvas(DIAG, b.view or sh.view, sh.keep_aspect)
    if sh.base:
        sh.base(cv, t)
    b.draw(cv, t)
    lay = cv.img.resize((DIAG[2] - DIAG[0], DIAG[3] - DIAG[1]), Image.LANCZOS)
    if trans < 1:
        al = lay.getchannel("A").point(lambda v: int(v * trans))
        lay.putalpha(al)
    im.paste(lay, (DIAG[0], DIAG[1]), lay)
    # eslatma kartochkasi
    _card(d, (36, 950, W - 36, 1100))
    na = int(255 * trans * seg(t, 0.6, 1.4))
    l1, l2 = b.eslatma
    rich_text(d, (W / 2, 993), l1, 20, WHITE, alpha=na)
    rich_text(d, (W / 2, 1031), l2, 20, WHITE, alpha=na)
    rich_text(d, (W / 2, 1071), sh.pastki, 15, DIM)
    # progress
    gap, x0, x1 = 10, 36, W - 36
    bw = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        bx = x0 + i * (bw + gap)
        d.rounded_rectangle((bx, 1156, bx + bw, 1162), radius=3, fill=(30, 42, 60))
        k = 1.0 if i < si else (min(1.0, t / b.dur) if i == si else 0.0)
        if k > 0:
            d.rounded_rectangle((bx, 1156, bx + max(6, bw * k), 1162), radius=3, fill=TEAL)
    d.text((W / 2, 1222), f"{sh.fan}  •  QISQA VIDEO DARS", font=font(14, True), fill=DIM, anchor="mm")
    return im


def render(sh: Shablon, out_path: str, on_progress: Optional[Callable[[float], None]] = None) -> str:
    """Shablonni MP4 ga chiqaradi. ffmpeg'ga xom kadrlar quvur orqali beriladi."""
    total = sum(b.dur for b in sh.bosqichlar)
    nf = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    starts = []
    acc = 0.0
    for b in sh.bosqichlar:
        starts.append(acc)
        acc += b.dur
    try:
        for fi in range(nf):
            t = fi / FPS
            si = max(i for i, s in enumerate(starts) if s <= t + 1e-9)
            lt = t - starts[si]
            b = sh.bosqichlar[si]
            trans = 1.0
            if lt < 0.35 and si > 0:
                trans = lt / 0.35
            elif lt > b.dur - 0.25 and si < len(sh.bosqichlar) - 1:
                trans = max(0.0, (b.dur - lt) / 0.25)
            p.stdin.write(_frame(sh, si, lt, trans).tobytes())
            if on_progress and fi % 48 == 0:
                on_progress(fi / nf)
    finally:
        p.stdin.close()
        p.wait()
    if p.returncode != 0:
        raise RuntimeError("ffmpeg xatosi")
    return out_path


def preview(sh: Shablon, si: int, t: float) -> Image.Image:
    return _frame(sh, si, t, 1.0)
