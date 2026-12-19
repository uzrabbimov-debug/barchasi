# Mock imtihon ekrani (Mini App)

Bitta qobiq — beshala fan uchun. Fan bo'yicha faqat SAVOL CHIZUVCHI
va JAVOB KIRITGICH o'zgaradi; sarlavha, taymer, navigator, pastki
tugmalar va yakunlash hammasida bir xil.

## Fayllar

| fayl | vazifasi |
|---|---|
| `main.js` | kirish nuqtasi: kod → ism/telefon → imtihon → natija |
| `shell.js` | ExamShell: savoldan savolga o'tish, autosave, pauza, yakunlash |
| `savol.js` | savol matni, rasm va rasmni kattalashtirish |
| `javob.js` | variant kartalari, ochiq javob maydoni, bandlar (a/b) |
| `klaviatura.js` | fan klaviaturalari (konfiguratsiya + bitta chizuvchi) |
| `navigator.js` | savollar navigatori va taymer |
| `natija.js` | mock tugagandan keyingi ekran (kalit FAQAT shu yerda) |
| `api.js` | server bilan aloqa, sarlavha, vaqt formati |

## Qaysi klaviatura chiqadi

Qaror SERVERDA (`bot/services/mock/javob_turi.py`) qabul qilinadi va
`row.keyboard` maydonida keladi. Mijoz kodi fan nomiga qarab hech
narsa hal qilmaydi — aks holda ikki joyda ikki xil qoida paydo
bo'lardi.

    fan + answer_type → klaviatura

Masalan: `physics + numeric_with_unit` → fizika paneli;
`physics + single_choice` → klaviatura yo'q; `history + year` →
raqam + rim raqamlari.

## Qurilmada qo'lda tekshirish (spetsifikatsiya 23-band)

Avtomatik testlar tuzilmani tekshiradi, lekin klaviatura va
o'lchamlarni faqat haqiqiy qurilmada ko'rish mumkin. Har chiqarishdan
oldin:

**Desktop Chrome**
- [ ] savol maydoni keng, panel o'ngda, taymer ko'rinib turadi
- [ ] navigator raqamini bosganda o'sha savolga o'tadi
- [ ] rasm bosilganda to'liq ekranda ochiladi

**Android Chrome (Telegram ichida)**
- [ ] navigator ☰ tugmasi bilan ochiladi va savolni yopmaydi
- [ ] formulali klaviaturada tizim klaviaturasi CHIQMAYDI
- [ ] klaviatura ochilganda javob maydoni ko'rinib turadi
- [ ] kasr (`a/b`) va daraja (`x²`) tugmalari to'g'ri joyga yozadi

**iPhone Safari (Telegram ichida)**
- [ ] maydonga fokusda sahifa «sakramaydi» (zoom yo'q)
- [ ] pastki tugmalar Home chizig'i ostida qolmaydi
- [ ] uzun savolda sahifa gorizontal siljimaydi

Har uchtasida: javob yozib, ilovani yopib qayta oching — javob va
qolgan vaqt joyida bo'lishi kerak.
