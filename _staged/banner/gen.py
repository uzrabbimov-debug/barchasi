import json, base64, io, urllib.request, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
env = dict(l.strip().split("=", 1) for l in open("/root/.env") if "=" in l and not l.lstrip().startswith("#"))
KEY = env["OPENAI_API_KEY"].strip().strip('"')
OUT = Path("/root/uzzehn/data/banner/sotuv/asos"); OUT.mkdir(parents=True, exist_ok=True)
COMMON = ("Square premium advertising illustration, high-end editorial 3D style, cinematic lighting, shallow depth of field. "
          "Main subject placed in the RIGHT half of the frame; the LEFT 45% is calm, dark and empty for headline text. "
          "Absolutely no text, no letters, no numbers, no logos, no watermarks.")
P = {
 "tarix": "A focused Uzbek teenage student studying history at a desk, an open old manuscript and a laptop, a softly glowing silhouette of Samarkand Registan domes in the background, deep warm brown (#26150A) atmosphere with ochre gold (#D9962E) light.",
 "fizika": "A focused Uzbek teenage student at a desk solving physics problems on a laptop, glowing light beams through a prism and a floating atom model, deep navy (#0C112F) atmosphere with sky-blue (#38BDF8) light accents.",
 "geografiya": "A focused Uzbek teenage student at a desk with a softly glowing globe and layered topographic map relief floating nearby, deep forest green (#0B2A1F) atmosphere with turquoise (#2DD4BF) light accents.",
 "onatili": "A focused Uzbek teenage student reading a thick book at a desk, a stack of classic books and floating blank paper pages with abstract ornamental patterns (no writing), deep plum-burgundy atmosphere with warm gold light.",
 "umumiy": "A confident Uzbek teenage student with a laptop at a desk, surrounded by softly glowing floating icons of a globe, an atom, an ancient scroll and an open book, deep navy (#1E2A5A) atmosphere with soft gold (#D99B1F) light.",
}
def gen(k):
    if (OUT / f"{k}.jpg").exists(): return k, "bor"
    body = {"model": "gpt-image-2", "prompt": P[k] + " " + COMMON, "size": "1024x1024", "quality": "medium", "n": 1}
    req = urllib.request.Request("https://api.openai.com/v1/images/generations", json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=170))
    except urllib.error.HTTPError as ex:
        return k, "ERR " + ex.read().decode()[:200]
    Image.open(io.BytesIO(base64.b64decode(r["data"][0]["b64_json"]))).convert("RGB").save(OUT / f"{k}.jpg", quality=92)
    return k, "OK"
with ThreadPoolExecutor(5) as ex:
    for k, s in ex.map(gen, [a for a in (sys.argv[1:] or P)]): print(k, s)
