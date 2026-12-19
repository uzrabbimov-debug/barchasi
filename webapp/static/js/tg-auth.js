/* Telegram Mini App autentifikatsiyasi — ishonchli initData olish.
 *
 * Muammo. `Telegram.WebApp.initData` har doim ham to'lmaydi:
 *   • Telegram ma'lumotni URL fragmentida (`#tgWebAppData=...`) uzatadi.
 *     Sahifa yo'naltirilsa (http→https, `/` → `/index.html`, nginx
 *     redirect) fragment YO'QOLADI — SDK bo'sh qoladi.
 *   • Sahifa yangilanganda ham fragment ketadi.
 *   • Telegram Web (web.telegram.org) da SDK kechroq yuklanishi mumkin.
 *
 * Natijada server 401 qaytaradi, foydalanuvchi esa «Dev rejimi» va
 * hamma joyda nol ko'radi — nima bo'lganini tushunmaydi.
 *
 * Yechim: uch manbadan izlaymiz va topilganini sessiyada saqlaymiz.
 */
(function (global) {
    'use strict';

    var tg = global.Telegram ? global.Telegram.WebApp : null;
    var SAQLASH = 'tg_init_data';
    var BELGI_SAQLASH = 'uzzehn_belgi';

    /* Bot yasagan zaxira belgi: `?t=...`.
     * Telegram imzosi kelmagan holatda (iOS'da kuzatildi) kirish shu
     * belgi bilan tasdiqlanadi. Bir marta olinib, sessiyada saqlanadi
     * — sahifa yangilansa ham yo'qolmaydi. */
    function belgi() {
        var t = '';
        try {
            t = new URLSearchParams(global.location.search).get('t') || '';
        } catch (e) { t = ''; }
        if (t) {
            try { global.sessionStorage.setItem(BELGI_SAQLASH, t); } catch (e) {}
            return t;
        }
        try {
            return global.sessionStorage.getItem(BELGI_SAQLASH) || '';
        } catch (e) {
            return '';
        }
    }

    function hashdanOl() {
        try {
            var h = global.location.hash || '';
            if (h.charAt(0) === '#') h = h.slice(1);
            return new URLSearchParams(h).get('tgWebAppData') || '';
        } catch (e) {
            return '';
        }
    }

    function sorovdanOl() {
        // Ba'zi mijozlar (va yo'naltirishdan keyin) ma'lumotni `?` da
        // uzatadi — `#` emas. Ikkalasini ham qaraymiz.
        try {
            return new URLSearchParams(global.location.search)
                .get('tgWebAppData') || '';
        } catch (e) {
            return '';
        }
    }

    function saqlangan() {
        try {
            return global.sessionStorage.getItem(SAQLASH) || '';
        } catch (e) {
            return '';                 // shaxsiy rejimda saqlash yopiq bo'lishi mumkin
        }
    }

    function saqla(qiymat) {
        try {
            global.sessionStorage.setItem(SAQLASH, qiymat);
        } catch (e) { /* saqlab bo'lmasa ham ishlashda davom etamiz */ }
    }

    function initData() {
        // `tg` sahifa yuklanishida bo'sh bo'lishi mumkin — SDK keyinroq
        // ulanadi. Shuning uchun har chaqiruvda qaytadan qaraymiz.
        var jonli = (global.Telegram && global.Telegram.WebApp) || tg;
        var d = (jonli && jonli.initData) || '';
        if (!d) d = hashdanOl();
        if (!d) d = sorovdanOl();
        if (!d) d = saqlangan();
        if (d) saqla(d);
        return d;
    }

    /** Foydalanuvchi ko'radigan xato matni — texnik atamasiz, o'zbekcha. */
    function xatoMatni(xato) {
        var kod = xato && xato.status;
        if (kod === 401) {
            return 'Sizni tanib bo\'lmadi. Mini App\'ni botdagi tugma orqali oching ' +
                   '— brauzerdan to\'g\'ridan-to\'g\'ri ochilganda ishlamaydi.';
        }
        if (kod === 403) return 'Bu bo\'lim premium foydalanuvchilar uchun.';
        if (kod === 404) return 'Ma\'lumot topilmadi.';
        if (kod === 409) return 'Bu urinish allaqachon yakunlangan.';
        if (kod === 410) return 'Vaqt tugadi.';
        if (kod === 428) return 'Avval botda ism va telefon raqamingizni kiriting.';
        if (kod >= 500) return 'Serverda vaqtinchalik nosozlik. Birozdan keyin urinib ko\'ring.';
        if (!kod) return 'Internet aloqasi uzildi. Qayta urinib ko\'ring.';
        return 'Xatolik yuz berdi. Qayta urinib ko\'ring.';
    }

    /** initData yo'q bo'lsa — nima qilish kerakligini tushuntiruvchi ekran. */
    function ogohlantirish(idish, qaytaUrin) {
        if (!idish) return;
        idish.innerHTML =
            '<div style="padding:24px;text-align:center">' +
            '<div style="font-size:40px">🔐</div>' +
            '<h2 style="margin:12px 0 6px;font-size:19px">Sizni tanib bo\'lmadi</h2>' +
            '<p style="color:#8a9099;font-size:14px;margin:0 0 18px">' +
            'Bu sahifani <b>botdagi tugma</b> orqali oching. Brauzerning manzil ' +
            'qatoridan ochilganda Telegram sizni tanitmaydi.</p>' +
            '<button id="tg-auth-qayta" style="padding:12px 20px;border:none;' +
            'border-radius:10px;background:#2f7fe0;color:#fff;font-size:15px;' +
            'cursor:pointer">🔄 Qayta urinish</button></div>';
        var tugma = document.getElementById('tg-auth-qayta');
        if (tugma && qaytaUrin) tugma.onclick = qaytaUrin;
    }

    global.TgAuth = {
        belgi: belgi,
        initData: initData,
        bormi: function () { return !!initData(); },
        xatoMatni: xatoMatni,
        ogohlantirish: ogohlantirish,
    };
})(window);
