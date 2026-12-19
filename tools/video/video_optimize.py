# -*- coding: utf-8 -*-
"""Video darsni Telegram uchun tayyorlaydi: kichik hajm, yaxshi sifat, tez ochilish.

Muammo. Telefonda yozilgan 10 daqiqalik dars 300-600 MB bo'ladi. O'quvchi
uni ko'rish uchun butunlay yuklab olishga majbur — bu uning trafigi va vaqti.

Uch sabab bor va uchalasi ham hal qilinadi:

1. **moov atom fayl oxirida.** Video ijro etish uchun kerakli "sarlavha"
   (moov atom) odatda faylning OXIRIGA yoziladi. Shu sababli pleyer uni
   topguncha butun faylni yuklashi kerak. `-movflags +faststart` uni
   boshiga ko'chiradi — ijro deyarli darrov boshlanadi.

2. **Ortiqcha o'lcham va bitreyt.** 1080p telefon yozuvi doskadagi yozuvni
   ko'rsatish uchun keragidan ikki barobar katta. 720p da matn baribir
   o'qiladi, hajm esa yarmiga tushadi.

3. **Ovoz stereo va yuqori bitreyt.** Gapiruvchi odam uchun 128-192 kbps
   stereo isrof: 64 kbps mono yetarli va farqi sezilmaydi.

Natija: odatda **8-15 barobar kichik** fayl, sifat sezilarli tushmaydi.

Ishlatish:
    python tools/video/video_optimize.py dars.mp4
    python tools/video/video_optimize.py dars.mp4 --sifat yuqori
    python tools/video/video_optimize.py papka/ --hammasi
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

# Telegram bot orqali yuborish chegarasi
TELEGRAM_CHEGARA_MB = 50

# Sifat sozlamalari.
#   crf  — kichik son = yaxshi sifat + katta hajm (18 juda yaxshi, 30 past)
#   eni  — video kengligi (balandligi nisbatga qarab hisoblanadi)
#   ovoz — audio bitreyt (kbps), gapiruvchi odam uchun mono
SOZLAMALAR = {
    "tejamkor": {"crf": 30, "eni": 640,  "ovoz": 48, "izoh": "eng kichik hajm"},
    "odatiy":   {"crf": 27, "eni": 1280, "ovoz": 64, "izoh": "tavsiya etiladi"},
    "yuqori":   {"crf": 23, "eni": 1280, "ovoz": 96, "izoh": "doskada mayda yozuv bo'lsa"},
}


def ffmpeg_yoli() -> str:
    yol = shutil.which("ffmpeg")
    if not yol:
        sys.exit("ffmpeg topilmadi. O'rnating yoki PATH ga qo'shing.")
    return yol


def malumot(fayl: Path) -> dict:
    """Video haqida: davomiyligi, o'lchami, kodek, bitreyt."""
    p = subprocess.run(
        [shutil.which("ffprobe"), "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(fayl)],
        capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        return {}
    d = json.loads(p.stdout or "{}")

    video = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    audio = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = d.get("format", {})

    return {
        "davomiylik": float(fmt.get("duration", 0) or 0),
        "hajm_mb": int(fmt.get("size", 0) or 0) / 1024 / 1024,
        "eni": int(video.get("width", 0) or 0),
        "boyi": int(video.get("height", 0) or 0),
        "kodek": video.get("codec_name", "?"),
        "fps": _fps(video.get("r_frame_rate", "0/1")),
        "ovoz_kanal": int(audio.get("channels", 0) or 0),
    }


def _fps(nisbat: str) -> float:
    try:
        a, b = nisbat.split("/")
        return round(int(a) / int(b), 1) if int(b) else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def siqish(kirish: Path, chiqish: Path, sozlama: dict) -> bool:
    """Videoni Telegram uchun qayta kodlaydi."""
    # Kenglik toq son bo'lsa H.264 xato beradi — 2 ga karrali qilamiz.
    filtr = f"scale='min({sozlama['eni']},iw)':-2"

    buyruq = [
        ffmpeg_yoli(), "-y", "-i", str(kirish),
        "-c:v", "libx264",
        "-preset", "slow",          # sekinroq kodlaydi, lekin hajm kichikroq
        "-crf", str(sozlama["crf"]),
        "-profile:v", "high", "-level", "4.0",
        "-pix_fmt", "yuv420p",      # eski qurilmalarda ham ochiladi
        "-vf", filtr,
        "-c:a", "aac", "-b:a", f"{sozlama['ovoz']}k", "-ac", "1",  # mono
        "-movflags", "+faststart",  # ENG MUHIMI: moov atom boshga
        str(chiqish),
    ]
    p = subprocess.run(buyruq, capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        oxirgi = [q for q in (p.stderr or "").splitlines() if q.strip()][-3:]
        print("   XATO:", " | ".join(oxirgi))
        return False
    return True


def bitta(fayl: Path, sozlama: dict, nom: str) -> None:
    oldin = malumot(fayl)
    if not oldin:
        print(f"❌ {fayl.name}: o'qib bo'lmadi")
        return

    chiqish = fayl.with_name(f"{fayl.stem}-telegram.mp4")
    print(f"\n📹 {fayl.name}")
    print(f"   oldin : {oldin['hajm_mb']:.1f} MB · {oldin['eni']}x{oldin['boyi']} · "
          f"{oldin['kodek']} · {oldin['fps']} fps · "
          f"{int(oldin['davomiylik'] // 60)}:{int(oldin['davomiylik'] % 60):02d}")
    print(f"   sifat : {nom} ({sozlama['izoh']})")
    print("   siqilmoqda...", end=" ", flush=True)

    if not siqish(fayl, chiqish, sozlama):
        return

    keyin = malumot(chiqish)
    nisbat = oldin["hajm_mb"] / keyin["hajm_mb"] if keyin["hajm_mb"] else 0
    print("tayyor")
    print(f"   keyin : {keyin['hajm_mb']:.1f} MB · {keyin['eni']}x{keyin['boyi']} · "
          f"mono ovoz")
    print(f"   natija: {nisbat:.1f}x kichik  →  {chiqish.name}")

    if keyin["hajm_mb"] > TELEGRAM_CHEGARA_MB:
        print(f"   ⚠️  {TELEGRAM_CHEGARA_MB} MB dan katta — bot orqali yuborilmaydi.")
        print(f"       '--sifat tejamkor' bilan qayta urinib ko'ring yoki videoni bo'lib yuboring.")


def main() -> int:
    p = argparse.ArgumentParser(description="Video darsni Telegram uchun tayyorlaydi")
    p.add_argument("manba", help="video fayl yoki papka")
    p.add_argument("--sifat", default="odatiy", choices=list(SOZLAMALAR),
                   help="tejamkor / odatiy / yuqori")
    p.add_argument("--hammasi", action="store_true", help="papkadagi barcha videolar")
    a = p.parse_args()

    manba = Path(a.manba)
    if not manba.exists():
        sys.exit(f"topilmadi: {manba}")

    sozlama = SOZLAMALAR[a.sifat]

    if manba.is_dir():
        fayllar = [f for f in sorted(manba.iterdir())
                   if f.suffix.lower() in (".mp4", ".mov", ".mkv", ".avi", ".webm")
                   and "-telegram" not in f.stem]
        if not a.hammasi:
            print(f"{len(fayllar)} ta video topildi. Hammasini siqish uchun --hammasi qo'shing.")
            for f in fayllar[:10]:
                m = malumot(f)
                print(f"  {m.get('hajm_mb', 0):>7.1f} MB  {f.name}")
            return 0
        for f in fayllar:
            bitta(f, sozlama, a.sifat)
    else:
        bitta(manba, sozlama, a.sifat)
    return 0


if __name__ == "__main__":
    sys.exit(main())
