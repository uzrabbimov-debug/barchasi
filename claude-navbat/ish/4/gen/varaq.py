# PNG chizmalarni ko‘rib chiqish uchun varaqqa yig‘ish: varaq.py <rasm papka> <prefiks> <chiqish.png> [ustun]
import sys
from pathlib import Path
from PIL import Image, ImageDraw
d, pre, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
ust = int(sys.argv[4]) if len(sys.argv) > 4 else 4
fs = sorted(d.glob(pre + "*.png"))
W = 420
ims = []
for f in fs:
    im = Image.open(f).convert("RGB"); r = W / im.width
    ims.append((f.stem, im.resize((W, int(im.height * r)))))
H = max(i.height for _, i in ims) + 22
qator = (len(ims) + ust - 1) // ust
v = Image.new("RGB", (W * ust, H * qator), "white"); dr = ImageDraw.Draw(v)
for k, (n, im) in enumerate(ims):
    x, y = (k % ust) * W, (k // ust) * H
    v.paste(im, (x, y + 20)); dr.text((x + 4, y + 4), n, fill="red"); dr.rectangle([x, y, x + W - 1, y + H - 1], outline="#ccc")
v.save(out); print(out, v.size)
