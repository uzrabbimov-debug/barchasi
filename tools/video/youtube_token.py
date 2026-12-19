# -*- coding: utf-8 -*-
"""YouTube uchun `refresh_token` oladi — bir marta, shu kompyuterda.

    python tools/video/youtube_token.py <CLIENT_ID> <CLIENT_SECRET>

Nima bo'ladi: brauzer ochiladi, Google hisobingizga kirasiz va
kanalga yuklash ruxsatini berasiz. Skript qaytgan kodni almashtirib
`refresh_token` ni chop etadi. O'shani `.env` ga qo'yasiz.

NEGA ALOHIDA SKRIPT. `refresh_token` faqat BIR MARTA, birinchi
roziligingizda beriladi va u brauzerni talab qiladi — serverda
bajarib bo'lmaydi. Shuning uchun u shu yerda olinadi va serverga
tayyor qiymat sifatida qo'yiladi.

QO'SHIMCHA KUTUBXONA KERAK EMAS: stdlib yetadi.

Muhim ikki qiymat so'rovda:
  · `access_type=offline` — busiz `refresh_token` umuman kelmaydi;
  · `prompt=consent`      — busiz Google ikkinchi marta faqat
                            `access_token` beradi va siz «token
                            kelmadi» deb o'ylab qolasiz.
"""
from __future__ import annotations

import http.server
import json
import socket
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser

RUXSAT = "https://www.googleapis.com/auth/youtube.upload"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"

_kod: dict = {}


class _Qabul(http.server.BaseHTTPRequestHandler):
    """Google qaytargan `code` ni ushlaydi."""

    def do_GET(self):  # noqa: N802
        sorov = urllib.parse.urlparse(self.path)
        maydon = urllib.parse.parse_qs(sorov.query)
        _kod["code"] = (maydon.get("code") or [""])[0]
        _kod["error"] = (maydon.get("error") or [""])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        xabar = ("Tayyor. Terminalga qayting."
                 if _kod["code"] else
                 "Ruxsat berilmadi: %s" % _kod["error"])
        self.wfile.write(("<h3>%s</h3>" % xabar).encode("utf-8"))

    def log_message(self, *a):  # jim
        pass


def _bosh_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    client_id, client_secret = argv[0], argv[1]

    port = _bosh_port()
    qaytish = "http://127.0.0.1:%d" % port

    server = http.server.HTTPServer(("127.0.0.1", port), _Qabul)
    threading.Thread(target=server.handle_request, daemon=True).start()

    manzil = AUTH_URL + "?" + urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": qaytish,
        "response_type": "code",
        "scope": RUXSAT,
        "access_type": "offline",
        "prompt": "consent",
    })
    print("Brauzer ochilmasa, shu manzilni o'zingiz oching:\n\n%s\n" % manzil)
    try:
        webbrowser.open(manzil)
    except Exception:
        pass

    print("Brauzerda ruxsat berilishini kutyapman…")
    for _ in range(600):
        if _kod:
            break
        threading.Event().wait(0.5)
    server.server_close()

    if not _kod.get("code"):
        print("Kod kelmadi: %s" % (_kod.get("error") or "vaqt tugadi"))
        return 1

    sorov = urllib.request.Request(
        TOKEN_URL,
        data=urllib.parse.urlencode({
            "code": _kod["code"],
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": qaytish,
            "grant_type": "authorization_code",
        }).encode(),
        method="POST")
    with urllib.request.urlopen(sorov) as javob:
        natija = json.loads(javob.read().decode("utf-8"))

    token = natija.get("refresh_token")
    if not token:
        print("`refresh_token` kelmadi. Sabab odatda bitta: bu hisobga "
              "ilgari ruxsat berilgan.\nGoogle hisobingizda "
              "https://myaccount.google.com/permissions dan ilovani "
              "o'chiring va qaytadan urinib ko'ring.")
        print(json.dumps(natija, ensure_ascii=False, indent=1))
        return 1

    print("\n" + "=" * 60)
    print("YOUTUBE_CLIENT_ID=%s" % client_id)
    print("YOUTUBE_CLIENT_SECRET=%s" % client_secret)
    print("YOUTUBE_REFRESH_TOKEN=%s" % token)
    print("=" * 60)
    print("\nShu uch qatorni serverdagi `.env` ga qo'ying.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
