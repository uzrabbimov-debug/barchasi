/* Mock javob varaqasi — o'qish qulayligi (15.11.2026).
 *   • «Aa» tugmasi: shrift o'lchami (A− / A+) va rejim (Avto / Kun / Tun),
 *     tanlov telefonda eslab qolinadi;
 *   • savol rasmi to'liq ekranda: ikki barmoq bilan kattalashtirish,
 *     surish, ikki marta bosish va «yotqizib ko'rish» (90° burish);
 *   • rasm bo'laklari ketma-ket emas, birdaniga yuklanadi;
 *   • imtihon paytida ilova tasodifan yopilib ketmasin (Telegram so'raydi).
 * mock.js dan KEYIN ulanadi va uning funksiyalarini faqat o'rab oladi:
 * javob saqlash, taymer va yakunlash mantiqiga tegmaydi. */
(function () {
    'use strict';
    var tg = window.Telegram ? window.Telegram.WebApp : null;
    var KK = 'mock_k', KM = 'mock_mavzu';
    function ol(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
    function yoz(k, v) { try { localStorage.setItem(k, String(v)); } catch (e) { /* xotira yopiq — mayli */ } }
    function tgChaqir(nom) {
        try { if (tg && typeof tg[nom] === 'function') tg[nom](); } catch (e) { /* eski Telegram */ }
    }

    var k = parseFloat(ol(KK, '1')) || 1;
    var mavzu = ol(KM, 'avto');
    if (['avto', 'kun', 'tun'].indexOf(mavzu) < 0) mavzu = 'avto';

    function qollaK() {
        document.documentElement.style.setProperty('--k', String(k));
        var q = document.getElementById('ui-qiymat'); if (q) q.textContent = Math.round(k * 100) + '%';
    }
    function qollaM() {
        if (mavzu === 'avto') document.documentElement.removeAttribute('data-mavzu');
        else document.documentElement.setAttribute('data-mavzu', mavzu);
        document.querySelectorAll('.ui-segment button').forEach(function (b) {
            b.classList.toggle('faol', b.dataset.m === mavzu);
        });
    }
    qollaK(); qollaM();

    /* ---------- «Aa» tugmasi va sozlash varag'i ---------- */
    function varaqniOch() {
        if (document.getElementById('ui-varaq')) return;
        var orqa = document.createElement('div'); orqa.className = 'ui-orqa'; orqa.id = 'ui-orqa';
        var v = document.createElement('div'); v.className = 'ui-varaq'; v.id = 'ui-varaq';
        v.innerHTML = '<h3>Ko‘rinish</h3>'
            + '<div class="ui-satr"><span class="yorliq">Shrift</span>'
            + '<button type="button" class="ui-tugma" id="ui-kichik" aria-label="Kichraytirish">A−</button>'
            + '<span class="ui-qiymat" id="ui-qiymat"></span>'
            + '<button type="button" class="ui-tugma" id="ui-katta" aria-label="Kattalashtirish">A+</button></div>'
            + '<div class="ui-satr"><span class="yorliq">Rejim</span><div class="ui-segment">'
            + '<button type="button" data-m="avto">Avto</button><button type="button" data-m="kun">☀ Kun</button>'
            + '<button type="button" data-m="tun">☾ Tun</button></div></div>'
            + '<p class="ui-namuna">Savol rasmini kattalashtirish uchun uning ustiga bosing: ikki barmoq bilan '
            + 'yaqinlashtiring yoki «⟳» bilan yotqizib, telefonni yoniga buring.</p>'
            + '<button type="button" class="asosiy-tugma" id="ui-tayyor">Tayyor</button>';
        document.body.appendChild(orqa); document.body.appendChild(v);
        function yop() { orqa.remove(); v.remove(); }
        orqa.onclick = yop; document.getElementById('ui-tayyor').onclick = yop;
        document.getElementById('ui-kichik').onclick = function () {
            k = Math.max(0.9, Math.round((k - 0.1) * 10) / 10); yoz(KK, k); qollaK(); rasmlarniYangila();
        };
        document.getElementById('ui-katta').onclick = function () {
            k = Math.min(1.5, Math.round((k + 0.1) * 10) / 10); yoz(KK, k); qollaK(); rasmlarniYangila();
        };
        v.querySelectorAll('.ui-segment button').forEach(function (b) {
            b.onclick = function () { mavzu = b.dataset.m; yoz(KM, mavzu); qollaM(); };
        });
        qollaK(); qollaM();
    }
    (function aaTugma() {
        var t = document.getElementById('taymer');
        if (!t || document.getElementById('ui-aa')) return;
        var b = document.createElement('button');
        b.type = 'button'; b.id = 'ui-aa'; b.className = 'ui-aa'; b.textContent = 'Aa';
        b.setAttribute('aria-label', 'Shrift va rejim');
        b.onclick = varaqniOch;
        t.parentNode.insertBefore(b, t.nextSibling);
    })();

    /* ---------- Savol rasmini to'liq ekranda ko'rish ---------- */
    function burilgan(url) {
        return new Promise(function (res, rej) {
            var i = new Image();
            i.onload = function () {
                var c = document.createElement('canvas'); c.width = i.naturalHeight; c.height = i.naturalWidth;
                var g = c.getContext('2d'); g.translate(c.width, 0); g.rotate(Math.PI / 2); g.drawImage(i, 0, 0);
                c.toBlob(function (b) { b ? res(URL.createObjectURL(b)) : rej(new Error('burilmadi')); }, 'image/png');
            };
            i.onerror = rej; i.src = url;
        });
    }

    window.rasmniKattalashtir = function (asl) {
        var o = document.createElement('div'); o.className = 'zoom-oyna';
        var img = new Image(); img.alt = 'savol';
        var tug = document.createElement('div'); tug.className = 'zoom-tugmalar';
        tug.innerHTML = '<button type="button" class="zoom-bur" aria-label="Yotqizib ko‘rish">⟳</button>'
            + '<button type="button" class="zoom-yop" aria-label="Yopish">✕</button>';
        var iz = document.createElement('div'); iz.className = 'zoom-izoh';
        iz.innerHTML = '<span>Ikki barmoq — kattalashtirish · ikki marta bosish — yaqinlashtirish · ⟳ — yotqizish</span>';
        o.appendChild(img); o.appendChild(tug); o.appendChild(iz); document.body.appendChild(o);
        tgChaqir('disableVerticalSwipes');

        var s = 1, x = 0, y = 0, asos = 1, t = null, oxirgi = 0, burchak = 0, burUrl = null;
        function ap() { img.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')'; }
        function joyla() {
            // Tepada tugmalar, pastda izoh uchun joy qoldiriladi
            var W = o.clientWidth - 16, H = o.clientHeight - 128, w = img.naturalWidth || 1, h = img.naturalHeight || 1;
            asos = Math.min(W / w, H / h); s = asos; x = 8 + (W - w * s) / 2; y = 72 + (H - h * s) / 2; ap();
        }
        function zoom(ns, cx, cy) {
            ns = Math.min(asos * 6, Math.max(asos, ns));
            x = cx - (cx - x) * ns / s; y = cy - (cy - y) * ns / s; s = ns; ap();
        }
        function yop() {
            o.remove(); if (burUrl) URL.revokeObjectURL(burUrl);
            window.removeEventListener('resize', joyla);
        }
        img.onload = joyla; img.src = asl;
        window.addEventListener('resize', joyla);
        tug.querySelector('.zoom-yop').onclick = function (e) { e.stopPropagation(); yop(); };
        tug.querySelector('.zoom-bur').onclick = function (e) {
            e.stopPropagation();
            burchak = burchak ? 0 : 90;
            if (!burchak) { img.src = asl; return; }
            if (burUrl) { img.src = burUrl; return; }
            burilgan(asl).then(function (u) { burUrl = u; img.src = u; }).catch(function () { burchak = 0; });
        };
        o.addEventListener('touchstart', function (e) {
            if (e.touches.length === 2) {
                var a = e.touches[0], b = e.touches[1];
                t = { d: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), s: s };
            } else if (e.touches.length === 1) t = { px: e.touches[0].clientX, py: e.touches[0].clientY, x: x, y: y };
        }, { passive: true });
        o.addEventListener('touchmove', function (e) {
            if (!t) return; e.preventDefault();
            if (e.touches.length === 2 && t.d) {
                var a = e.touches[0], b = e.touches[1];
                var d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
                zoom(t.s * d / t.d, (a.clientX + b.clientX) / 2, (a.clientY + b.clientY) / 2);
            } else if (e.touches.length === 1 && t.px !== undefined) {
                x = t.x + (e.touches[0].clientX - t.px); y = t.y + (e.touches[0].clientY - t.py); ap();
            }
        }, { passive: false });
        o.addEventListener('touchend', function (e) {
            if (e.touches.length === 1) t = { px: e.touches[0].clientX, py: e.touches[0].clientY, x: x, y: y };
            else if (!e.touches.length) t = null;
        });
        o.addEventListener('click', function (e) {
            if (e.target.closest && e.target.closest('.zoom-tugmalar')) return;
            var n = Date.now();
            if (n - oxirgi < 320) { if (s > asos * 1.05) joyla(); else zoom(asos * 2.5, e.clientX, e.clientY); oxirgi = 0; }
            else oxirgi = n;
        });
        o.addEventListener('wheel', function (e) {
            e.preventDefault(); zoom(s * (e.deltaY < 0 ? 1.15 : 1 / 1.15), e.clientX, e.clientY);
        }, { passive: false });
    };

    /* ---------- Savol rasmlari: bo'laklar birdaniga, shrift bosqichiga mos ----------
     * Server savol matnini telefon eniga qayta teradi; `k` (A−/A+) ga qarab
     * matn yanada yirik teriladi. Bosqichlar serverdagi kesh bilan bir xil. */
    function darajaOl() { return k >= 1.35 ? 1.4 : (k >= 1.15 ? 1.2 : 1); }
    var keshK = {};
    function rasmK(slot, bolak, d) {
        var kal = slot + ':' + bolak + ':' + d;
        if (keshK[kal]) return keshK[kal];
        var url = '/api/mock/rasm/' + holat.attempt_id + '/' + slot + '?k=' + d + (bolak >= 0 ? '&bolak=' + bolak : '');
        keshK[kal] = fetch(url, { headers: {
            'X-Telegram-Init-Data': window.TgAuth ? TgAuth.initData() : (tg ? tg.initData : '') } })
            .then(function (r) { if (!r.ok) throw new Error('rasm yuklanmadi'); return r.blob(); })
            .then(function (b) { return URL.createObjectURL(b); });
        keshK[kal].catch(function () { delete keshK[kal]; });
        return keshK[kal];
    }
    if (typeof window.rasmniYukla === 'function' && typeof window.rasmBlobi === 'function') {
        window.rasmniYukla = async function (quti) {
            var slot = quti.dataset.slot;
            if (quti.dataset.holat) return;
            quti.dataset.holat = 'yuklanmoqda';
            var d = darajaOl();
            try {
                var bolaklar = [{ index: -1, share: 100 }];
                try {
                    var javob = await api('/api/mock/rasm/' + holat.attempt_id + '/' + slot + '/bolaklar?k=' + d);
                    if (javob.parts && javob.parts.length) bolaklar = javob.parts;
                } catch (e) { /* bo'laklar olinmasa — butun karta */ }
                var urllar = await Promise.all(bolaklar.map(function (b) { return rasmK(slot, b.index, d); }));
                quti.innerHTML = '';
                bolaklar.forEach(function (b, i) {
                    var im = document.createElement('img');
                    im.src = urllar[i]; im.alt = slot + '-savol'; im.decoding = 'async';
                    im.style.width = Math.max(8, Math.min(100, b.share || 100)) + '%';
                    im.onclick = function () { butunKarta(slot, urllar[i]); };
                    quti.appendChild(im);
                });
                quti.dataset.daraja = String(d);
                quti.dataset.holat = 'tayyor';
            } catch (e) {
                quti.dataset.holat = ''; quti.innerHTML = '';
                var qayta = document.createElement('button');
                qayta.className = 'rasm-qayta'; qayta.textContent = '↻ Savol rasmini yuklash';
                qayta.onclick = function () { window.rasmniYukla(quti); };
                quti.appendChild(qayta);
            }
        };
    }
    /* A−/A+ bosqichni o'zgartirsa — yuklangan savollar yangi o'lchamda qayta olinadi */
    var joriyD = darajaOl(), kutish = null;
    function rasmlarniYangila() {
        var d = darajaOl();
        if (d === joriyD) return;
        joriyD = d;
        clearTimeout(kutish);
        kutish = setTimeout(function () {
            document.querySelectorAll('.savol-rasm').forEach(function (q) {
                if (q.dataset.holat === 'tayyor' && q.dataset.daraja !== String(d)) {
                    q.dataset.holat = ''; window.rasmniYukla(q);
                }
            });
        }, 350);
    }

    /* Bosilganda — butun karta (bo'laklanmagan) to'liq ekranda;
     * olinmasa, bosilgan bo'lakning o'zi. */
    function butunKarta(slot, zaxira) {
        rasmBlobi(slot, -1).then(window.rasmniKattalashtir)
            .catch(function () { window.rasmniKattalashtir(zaxira); });
    }

    /* Bir martalik maslahat: savol rasmini kattalashtirish mumkinligi */
    (function maslahat() {
        var v = document.getElementById('varaqa');
        if (!v || ol('mock_maslahat', '1') === '0') return;
        var m = document.createElement('div'); m.className = 'ui-maslahat';
        m.innerHTML = '<span>💡 Savol rasmiga bosing — to‘liq ekranda kattalashadi. «Aa» — shrift va tungi rejim.</span>'
            + '<button type="button" aria-label="Yopish">✕</button>';
        m.querySelector('button').onclick = function () { m.remove(); yoz('mock_maslahat', '0'); };
        v.parentNode.insertBefore(m, v);
    })();

    /* ---------- Imtihon paytida tasodifiy yopilishdan himoya ---------- */
    if (typeof window.varaqaniOch === 'function') {
        var aslOch = window.varaqaniOch;
        window.varaqaniOch = function () {
            tgChaqir('enableClosingConfirmation');
            tgChaqir('disableVerticalSwipes');
            return aslOch.apply(this, arguments);
        };
    }
    // Varaqa bu fayl yuklanguncha ochilib ulgurgan bo'lsa (tez internet)
    (function () {
        var v = document.getElementById('ekran-varaqa');
        if (v && !v.classList.contains('yashirin')) {
            tgChaqir('enableClosingConfirmation');
            tgChaqir('disableVerticalSwipes');
        }
    })();
    if (typeof window.natijaniKorsat === 'function') {
        var aslNat = window.natijaniKorsat;
        window.natijaniKorsat = function () {
            tgChaqir('disableClosingConfirmation');
            tgChaqir('enableVerticalSwipes');
            return aslNat.apply(this, arguments);
        };
    }
})();
