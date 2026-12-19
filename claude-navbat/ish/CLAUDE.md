# Claude navbati — umumiy qoidalar (har bir vazifaga amal qiladi)

Sen UZZEHN jamoasining 2-serverida (5.189.186.153) ishlayapsan. Vazifani egasi Telegram bot yoki sayt orqali bergan.
Javoblar, hisobot va fayllar — adabiy, tabiiy o‘zbek tilida (lotin; o‘ g‘ — ‘ belgisi, tutuq — ’).

## Ish joyi
- Faqat shu vazifa papkasida ishla (joriy papka). Natija fayllari — `natija/` ichida.
- `/opt/claude-navbat/manba/` — faqat O‘QISH uchun manbalar (kitoblar, mavzu ro‘yxatlari, vositalar).
- Bot bazasining nusxasi: `/var/lib/docker/volumes/uzzehn-manager_uzzehn_snapshot/_data/current.db` — faqat o‘qish
  (`sqlite3` URI `?mode=ro`). Hech qachon yozma.
- Python paketlari kerak bo‘lsa — vazifa papkasida venv yarat (`python3 -m venv .venv`); tizimga o‘rnatma.

## Qat’iy taqiqlar
- Servislar, docker, nginx, systemd, cron, firewall’ga tegma; hech narsani qayta ishga tushirma.
- `/opt` dagi boshqa loyihalar (uzzehn-site, uzzehn-manager, usmonazim, muzey, tg-mcp, dograh, oss-apps) — tegilmaydi.
- Vazifa papkasidan tashqarida fayl o‘chirma yoki o‘zgartirma.
- Hech kimga xabar yuborma, hech narsani e’lon qilma, git push qilma.
- Parol, token, karta raqami, shaxsiy ma’lumotlarni faylga yoki hisobotga yozma.
- Vazifa prod tizimni o‘zgartirishni talab qilsa — bajarma: rejani `natija/REJA.md` ga yoz va TUGADI ga shuni ayt.

## Uzun ish
- Bitta ishga tushishda hammasini qilishga urinma: bo‘lak-bo‘lak ishla, har bo‘lakdan keyin `HOLAT.md` va
  `progress.json` (`{"foiz": 0-100, "izoh": "..."}`) ni yangila. Seni qayta ishga tushirishadi — HOLAT.md dan davom etasan.
- `TUGADI` faylini faqat vazifa to‘liq bajarilganda yarat.

## Ko‘nikmalar va vositalar (10.11.2026)
- O‘zbekcha matnda doim `uzbek-til-mutaxassisi`; test/mockda `test-tuzish-mutaxassisi`, `mock-tuzuvchi`;
  fanga qarab `fizika-fan-doktori` yoki `tarix-fan-doktori` ko‘nikmasini yukla. Excel/PDF/Word uchun `xlsx`, `pdf`, `docx`.
- Istisno: `bash /opt/claude-navbat/manba/test/chiz.sh ...` — PDF/rasm/kartochka chizish uchun ruxsat
  (o‘zi tarmoqsiz konteynerda ishlaydi). Boshqa docker buyruqlari taqiqlangan.
