import json, base64, io, urllib.request
from pathlib import Path
env = dict(l.strip().split("=", 1) for l in open("/root/.env") if "=" in l and not l.lstrip().startswith("#"))
key = env["OPENAI_API_KEY"].strip().strip('"')
p = ("Premium horizontal banner illustration for an Uzbek national exam preparation platform. "
     "A focused Uzbek high-school student at a tidy desk in the evening, laptop open, notebooks and a phone, "
     "warm desk-lamp light on the face, calm confident mood. Deep navy blue background (#1E2A5A) with soft gold (#D99B1F) "
     "accents and subtle light rays, cinematic depth of field, high-end editorial 3D illustration style. "
     "Leave clean empty space on the right side. Absolutely no text, no letters, no numbers, no logos.")
req = urllib.request.Request("https://api.openai.com/v1/images/generations",
    json.dumps({"model": "gpt-image-2", "prompt": p, "size": "1536x1024", "quality": "medium", "n": 1}).encode(),
    {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
try:
    r = json.load(urllib.request.urlopen(req, timeout=170))
except urllib.error.HTTPError as ex:
    print("ERR", ex.code, ex.read().decode()[:300]); raise SystemExit
img = base64.b64decode(r["data"][0]["b64_json"])
from PIL import Image
Path("/root/uzzehn/data/banner").mkdir(parents=True, exist_ok=True)
im = Image.open(io.BytesIO(img)).convert("RGB"); im.save("/root/uzzehn/data/banner/tolov_eslatma.jpg", quality=88)
print("OK", im.size, r.get("usage"))
