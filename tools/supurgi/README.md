# Supurgi — botni har tomondan bosib chiqadi

Telegramga chiqmaydi, **jonli bazaga tegmaydi** (nusxa ustida ishlaydi).
Dispatcher esa haqiqiy — `bot/main.py` dagi `qur_dispatcher()`, ya'ni
router tartibi ham, middleware ham jonlisi bilan bir xil.

## Nima uchun

Birlik testlari funksiyalarni alohida chaqiradi. Foydalanuvchi esa
TUGMA bosadi va ekrandan ekranga o'tadi. Nuqsonlarning ko'pi aynan
o'sha o'tishda: tugma bor, bosilganda bot jim qoladi; yoki admin
tugmasi begonaga ham ochiladi. Bunday xato importda ham, birlik
testida ham ko'rinmaydi.

## Ishga tushirish

```bash
# To'liq supurish (12 rol, ~2 daqiqa)
SUPURGI_QADAM=700 SUPURGI_YANGI=1 python tools/supurgi/supurgi.py

# Bitta shubhali qadamni yakka takrorlash
PYTHONPATH=tools/supurgi python tools/supurgi/tekshir.py \
    premium_matematika cb:jrn:topic:170

# Huquq auditi: admin tugmasini begona bossa nima bo'ladi
PYTHONPATH=tools/supurgi python tools/supurgi/huquq.py
```

| O'zgaruvchi | Ma'nosi |
|---|---|
| `SUPURGI_QADAM` | Rol boshiga eng ko'p qadam (standart 260) |
| `SUPURGI_YANGI` | Bazani jonlisidan qayta nusxalash |
| `SUPURGI_ISH` | Ish papkasi (standart `E:/soxb/_tmp/supurgi`) |

Hisobot: `<SUPURGI_ISH>/hisobot.json` — har rol bo'yicha bosilgan
tugmalar, jim qolgan qadamlar, boshi berk ekranlar va yiqilishlar.

## Rollar

O'quvchi va premium (matematika/fizika/tarix), bosh admin, admin,
video admin (fizika/tarix), mutaxassis, ota-ona.

## Nimani o'lchaydi

- **xato** — handler yiqilgan (global ushlagich yutgani uchun ekranda ko'rinmaydi);
- **jim** — bot umuman javob bermagan;
- **berk** — matn bor, tugma yo'q (FSM so'rovlari tabiiy, qolgani shubhali);
- **huquq teshigi** — admin `callback_data` si begonaga ochilib ketgan.

## Yodda tuting

`huquq.py` va `isbot_fan.py` bazaga YOZADI (nusxaga). `isbot_fan.py`
o'zgartirgan nomni oxirida qaytaradi.
