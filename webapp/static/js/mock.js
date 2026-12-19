/* Mock javob varaqasi.
 *
 * Uchta qoida kodda ham saqlanadi:
 *   1. Hech qanday javob oldindan tanlanmagan — bo'sh qator bo'sh ko'rinadi.
 *   2. Har bosish darhol serverga yoziladi; telefon o'chsa ham javob joyida.
 *   3. Taymer serverdan keladi — sahifani yangilash vaqtni qaytarmaydi.
 */

const tg = window.Telegram ? window.Telegram.WebApp : null;
if (tg) { tg.ready(); tg.expand(); }

const API = '';
let holat = null;          // serverdan kelgan varaqa holati
let javoblar = {};         // "slot:part" -> {value, flagged}
let qolganSekund = null;
let taymerId = null;
let ochilganVaqt = 0;      // klaviatura ochilgan payt (savol vaqtini o'lchash)

const $ = (id) => document.getElementById(id);
const kalit = (slot, part) => `${slot}:${part || ''}`;

async function api(yol, sozlama = {}) {
    const javob = await fetch(API + yol, {
        ...sozlama,
        headers: {
            'Content-Type': 'application/json',
            'X-Telegram-Init-Data': window.TgAuth ? TgAuth.initData() : (tg ? tg.initData : ''),
            ...(sozlama.headers || {}),
        },
    });
    if (!javob.ok) {
        const xato = await javob.json().catch(() => ({}));
        const e = new Error(xato.detail || '');
        e.status = javob.status;
        // Server matni texnik bo'lishi mumkin — o'zbekcha tushunarli matnga
        // almashtiramiz (server o'zbekcha aniq sabab bergan bo'lsa, o'sha qoladi).
        if (!xato.detail || /init data|Missing|Invalid/i.test(xato.detail)) {
            e.message = window.TgAuth ? TgAuth.xatoMatni(e) : 'Xatolik yuz berdi.';
        }
        throw e;
    }
    return javob.json();
}

function tebrat(turi = 'light') {
    if (tg && tg.HapticFeedback) tg.HapticFeedback.impactOccurred(turi);
}

function vaqtMatn(sekund) {
    const s = Math.max(0, sekund | 0);
    const soat = Math.floor(s / 3600);
    const daqiqa = Math.floor((s % 3600) / 60);
    const soniya = s % 60;
    return soat > 0
        ? `${soat}:${String(daqiqa).padStart(2, '0')}:${String(soniya).padStart(2, '0')}`
        : `${daqiqa}:${String(soniya).padStart(2, '0')}`;
}

/* ==================== Kod ekrani ==================== */

$('kod-btn').onclick = ochish;
$('kod-input').addEventListener('keydown', (e) => { if (e.key === 'Enter') ochish(); });

async function ochish() {
    const kod = $('kod-input').value.trim();
    if (!kod) return;
    $('kod-btn').disabled = true;
    $('kod-xato').textContent = '';
    try {
        const malumot = await api('/api/mock/open', {
            method: 'POST',
            body: JSON.stringify({ code: kod }),
        });
        varaqaniOch(malumot);
    } catch (e) {
        // 428 — ism yoki telefon yo'q. Botga qaytarish o'rniga shu yerda
        // so'raymiz: havola bilan kelgan o'quvchi oqimdan chiqib ketmasin.
        if (e.status === 428) { profilniOch(kod); return; }
        $('kod-xato').textContent = e.message;
    } finally {
        $('kod-btn').disabled = false;
    }
}

/* ==================== Ism va telefon ==================== */

let kutayotganKod = null;

async function profilniOch(kod) {
    kutayotganKod = kod;
    $('ekran-kod').classList.add('yashirin');
    $('ekran-profil').classList.remove('yashirin');

    // Telegramdagi ism — qo'lda yozish shart bo'lmasin
    const u = tg && tg.initDataUnsafe ? tg.initDataUnsafe.user : null;
    if (u && !$('profil-ism').value) {
        $('profil-ism').value = [u.first_name, u.last_name].filter(Boolean).join(' ');
    }
    try {
        const p = await api('/api/mock/profile');
        if (p.name) $('profil-ism').value = p.name;
        if (p.phone) $('profil-tel').value = p.phone;
    } catch (e) { /* profil o'qilmasa ham qo'lda kiritish ishlaydi */ }

    // Telegram raqamni o'zi bera oladigan versiyalarda tugma chiqadi
    if (tg && typeof tg.requestContact === 'function') {
        const tugma = $('profil-kontakt');
        tugma.classList.remove('yashirin');
        tugma.onclick = () => tg.requestContact((ok, natija) => {
            if (!ok) return;
            const tel = natija && natija.responseUnsafe && natija.responseUnsafe.contact
                ? natija.responseUnsafe.contact.phone_number : null;
            if (tel) { $('profil-tel').value = tel; profilniSaqla(); }
        });
    }
}

async function profilniSaqla() {
    const ism = $('profil-ism').value.trim();
    const tel = $('profil-tel').value.trim();
    $('profil-xato').textContent = '';
    if (ism.length < 2) { $('profil-xato').textContent = "Ismni to'liqroq yozing."; return; }
    if (!tel) { $('profil-xato').textContent = 'Telefon raqamingizni yozing.'; return; }

    $('profil-btn').disabled = true;
    try {
        await api('/api/mock/profile', {
            method: 'POST',
            body: JSON.stringify({ name: ism, phone: tel }),
        });
        $('ekran-profil').classList.add('yashirin');
        $('ekran-kod').classList.remove('yashirin');
        $('kod-input').value = kutayotganKod || $('kod-input').value;
        await ochish();
    } catch (e) {
        $('profil-xato').textContent = e.message || 'Saqlanmadi.';
    } finally {
        $('profil-btn').disabled = false;
    }
}

$('profil-btn').onclick = profilniSaqla;
$('profil-tel').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') profilniSaqla();
});

// Havoladagi kod — qo'lda yozish shart emas. Ikki manba bor:
//   /mock?code=275                     — bot ichidagi tugma
//   t.me/<bot>/<app>?startapp=mock275  — to'g'ridan-to'g'ri Mini App havolasi
function havoladagiKod() {
    const qidiruv = new URLSearchParams(location.search).get('code');
    if (qidiruv) return qidiruv;
    const boshlash = tg && tg.initDataUnsafe ? tg.initDataUnsafe.start_param : '';
    if (boshlash && /^mock/i.test(boshlash)) return boshlash.slice(4);
    return null;
}

const urlKod = havoladagiKod();
if (urlKod) {
    $('kod-input').value = urlKod;
    ochish();
}

/* ==================== Varaqa ==================== */

function varaqaniOch(malumot) {
    holat = malumot;
    javoblar = {};
    (malumot.answers || []).forEach((j) => {
        javoblar[kalit(j.slot, j.part)] = { value: j.value, flagged: j.flagged };
    });

    $('ekran-kod').classList.add('yashirin');
    $('ekran-varaqa').classList.remove('yashirin');

    $('mock-nomi').textContent = malumot.mock.name;
    $('fan-nomi').textContent = malumot.mock.subject || '';

    qolganSekund = malumot.remaining_seconds;
    taymerniBoshla();
    varaqaniChiz();
}

function pozitsiyalar() {
    const royxat = [];
    holat.rows.forEach((q) => q.parts.forEach((p) => royxat.push({ q, p })));
    return royxat;
}

/* ==================== Savol rasmlari ==================== */
/* Rasm `<img src>` bilan olinmaydi: u sarlavha yubora olmaydi, savol esa
 * faqat urinish egasiga ko'rsatilishi kerak. Shuning uchun `fetch` bilan
 * blob olinadi. Barchasi birdan emas — ekranga yaqinlashgani yuklanadi:
 * 45 ta rasm bir vaqtda internetni ham, telefonni ham bo'g'ib qo'yadi. */

const rasmKesh = new Map();
let rasmKuzatuvchi = null;

async function rasmBlobi(slot, bolak) {
    const kalitNomi = `${slot}:${bolak}`;
    if (rasmKesh.has(kalitNomi)) return rasmKesh.get(kalitNomi);

    const manzil = `${API}/api/mock/rasm/${holat.attempt_id}/${slot}`
        + (bolak >= 0 ? `?bolak=${bolak}` : '');
    const javob = await fetch(manzil, {
        headers: {
            'X-Telegram-Init-Data':
                window.TgAuth ? TgAuth.initData() : (tg ? tg.initData : ''),
        },
    });
    if (!javob.ok) throw new Error('rasm yuklanmadi');
    const url = URL.createObjectURL(await javob.blob());
    rasmKesh.set(kalitNomi, url);
    return url;
}

async function rasmniYukla(quti) {
    const slot = quti.dataset.slot;
    if (quti.dataset.holat) return;
    quti.dataset.holat = 'yuklanmoqda';

    try {
        // Karta bo'laklari: matn qatorlari va chizma alohida rasm bo'ladi,
        // shunda tor matn bo'lagi ekran eniga cho'zilib kattalashadi.
        let bolaklar = [{ index: -1, share: 100 }];
        try {
            const javob = await api(
                `/api/mock/rasm/${holat.attempt_id}/${slot}/bolaklar`);
            if (javob.parts && javob.parts.length) bolaklar = javob.parts;
        } catch (e) { /* bo'laklar olinmasa — butun karta */ }

        quti.innerHTML = '';
        for (const b of bolaklar) {
            const url = await rasmBlobi(slot, b.index);
            const img = document.createElement('img');
            img.src = url;
            img.alt = `${slot}-savol`;
            img.style.width = `${Math.max(8, Math.min(100, b.share || 100))}%`;
            img.onclick = () => rasmniKattalashtir(url);
            quti.appendChild(img);
        }
        quti.dataset.holat = 'tayyor';
    } catch (e) {
        quti.dataset.holat = '';
        quti.innerHTML = '';
        const qayta = document.createElement('button');
        qayta.className = 'rasm-qayta';
        qayta.textContent = '↻ Savol rasmini yuklash';
        qayta.onclick = () => rasmniYukla(quti);
        quti.appendChild(qayta);
    }
}

function rasmKuzatuvchiniOl() {
    if (rasmKuzatuvchi) return rasmKuzatuvchi;
    rasmKuzatuvchi = new IntersectionObserver((yozuvlar) => {
        yozuvlar.forEach((y) => {
            if (y.isIntersecting) {
                rasmKuzatuvchi.unobserve(y.target);
                rasmniYukla(y.target);
            }
        });
    }, { rootMargin: '600px 0px' });
    return rasmKuzatuvchi;
}

function rasmQutisi(q) {
    const quti = document.createElement('div');
    quti.className = 'savol-rasm';
    quti.dataset.slot = q.slot;
    quti.innerHTML = '<div class="rasm-kutish">savol yuklanmoqda…</div>';
    rasmKuzatuvchiniOl().observe(quti);
    return quti;
}

function rasmniKattalashtir(url) {
    const oyna = document.createElement('div');
    oyna.className = 'rasm-katta';
    const img = document.createElement('img');
    img.src = url;
    oyna.appendChild(img);
    oyna.onclick = () => oyna.remove();
    document.body.appendChild(oyna);
}

function varaqaniChiz() {
    const idish = $('varaqa');
    idish.innerHTML = '';
    let oxirgiTur = null;

    holat.rows.forEach((q) => {
        if (q.kind !== oxirgiTur) {
            oxirgiTur = q.kind;
            const sarlavha = document.createElement('div');
            sarlavha.className = 'bolim-sarlavha';
            sarlavha.textContent = {
                'Y-1': 'Yopiq test topshiriqlari',
                'Y-2': 'Moslashtirish topshiriqlari',
                'O': 'Ochiq topshiriqlar',
            }[q.kind] || 'Topshiriqlar';
            idish.appendChild(sarlavha);
        }
        if (q.has_image) idish.appendChild(rasmQutisi(q));
        q.parts.forEach((p) => idish.appendChild(qatorYasa(q, p)));
    });

    hisobniYangila();
}

function qatorYasa(q, p) {
    const k = kalit(q.slot, p.part);
    const joriy = javoblar[k] || {};
    const qator = document.createElement('div');
    qator.className = 'qator';
    qator.dataset.kalit = k;
    if (joriy.value) qator.classList.add('toldirilgan');
    if (joriy.flagged) qator.classList.add('belgilangan');

    const raqam = document.createElement('div');
    raqam.className = 'raqam';
    raqam.textContent = `${q.slot}${p.part ? p.part : ''}.`;
    qator.appendChild(raqam);

    if (q.input === 'choice') {
        const quti = document.createElement('div');
        quti.className = 'variantlar';
        q.options.forEach((v) => {
            const tugma = document.createElement('button');
            tugma.className = 'variant' + (joriy.value === v ? ' tanlangan' : '');
            tugma.textContent = v;
            tugma.onclick = () => variantBos(q, p, v);
            quti.appendChild(tugma);
        });
        qator.appendChild(quti);
    } else {
        const maydon = document.createElement('div');
        maydon.className = 'ochiq-maydon ' + (joriy.value ? 'toldirilgan' : 'bosh');
        maydon.textContent = joriy.value || 'javob yozish…';
        maydon.onclick = () => klaviaturaOch(q, p);
        qator.appendChild(maydon);
    }

    const bayroq = document.createElement('button');
    bayroq.className = 'bayroq' + (joriy.flagged ? ' faol' : '');
    bayroq.textContent = '🚩';
    bayroq.onclick = (e) => { e.stopPropagation(); bayroqBos(q, p); };
    qator.appendChild(bayroq);

    return qator;
}

function qatorniYangila(q, p) {
    const k = kalit(q.slot, p.part);
    const eski = document.querySelector(`[data-kalit="${k}"]`);
    if (eski) eski.replaceWith(qatorYasa(q, p));
    hisobniYangila();
}

function hisobniYangila() {
    const jami = pozitsiyalar().length;
    const toldirilgan = Object.values(javoblar).filter((j) => j.value).length;
    $('hisob').textContent = `${toldirilgan}/${jami} belgilandi`;
    $('progress-chiziq').style.width = `${(toldirilgan / jami) * 100}%`;
}

/* ==================== Javob saqlash ==================== */

async function javobYubor(q, p, qiymat, bayroq) {
    const k = kalit(q.slot, p.part);
    const oldingi = javoblar[k] || {};
    javoblar[k] = {
        value: qiymat === undefined ? oldingi.value : qiymat,
        flagged: bayroq === undefined ? oldingi.flagged : bayroq,
    };
    qatorniYangila(q, p);

    try {
        const j = await api('/api/mock/answer', {
            method: 'POST',
            body: JSON.stringify({
                attempt_id: holat.attempt_id,
                slot: q.slot,
                part: p.part,
                value: javoblar[k].value || null,
                flagged: javoblar[k].flagged === undefined ? null : !!javoblar[k].flagged,
                seconds: ochilganVaqt ? Math.round((Date.now() - ochilganVaqt) / 1000) : 0,
            }),
        });
        if (j.remaining_seconds !== null && j.remaining_seconds !== undefined) {
            qolganSekund = j.remaining_seconds;   // server bilan sinxron
        }
    } catch (e) {
        // Saqlanmagan javobni yolg'on ko'rsatmaymiz — eski holatga qaytaramiz
        javoblar[k] = oldingi;
        qatorniYangila(q, p);
        if (String(e.message).includes('Vaqt tugadi')) return yakunla(true);
        alert('Javob saqlanmadi: ' + e.message);
    }
    ochilganVaqt = 0;
}

function variantBos(q, p, v) {
    tebrat();
    const k = kalit(q.slot, p.part);
    const joriy = (javoblar[k] || {}).value;
    // Tanlangan variantni qayta bosish — javobni o'chiradi (javobsiz holat)
    javobYubor(q, p, joriy === v ? null : v);
}

function bayroqBos(q, p) {
    tebrat('soft');
    const k = kalit(q.slot, p.part);
    javobYubor(q, p, undefined, !(javoblar[k] || {}).flagged);
}

/* ==================== Klaviatura ==================== */

let klavSavol = null;
let klavQism = null;
let matnRejimi = false;

// To'liq matematik klaviatura. Foydalanuvchi so'ragan barcha amallar bor;
// «⌨️ matn» tugmasi telefonning oddiy klaviaturasiga o'tkazadi — tarix
// kabi fanlarda javob so'z bilan yoziladi.
const KLAV_MATH = [
    ['7', '8', '9', '/', '√', '(', ')'],
    ['4', '5', '6', '*', '^', '≤', '≥'],
    ['1', '2', '3', '-', 'π', 'e', '∞'],
    ['0', '.', ';', '+', '±', 'x', 'y'],
    ['sin', 'cos', 'tan', 'cot', 'n', 'a', 'b'],
    ['arcsin', 'arccos', 'arctan', 'arcctg'],
    ['ln', 'log', 'log□', 'exp', '³√', 'ⁿ√', '²'],
];

// Tarix yordamchisi. Bu klaviatura telefonnikini ALMASHTIRMAYDI — javob
// so'z bilan yoziladi, harflar oddiy klaviaturadan keladi. Bu yerda faqat
// telefonda yozish qiyin bo'lgan uchta narsa turadi:
//
//   `oʻ` `gʻ` `ʼ` — o'zbek tutuq belgisi. Telefonda u to'rt xil chiqadi
//                   (' ʻ ʼ ‘) va o'quvchi qaysinisini bosishini bilmaydi;
//   I II III …    — «Otton I», «Muhammad Rahimxon II» kabi javoblar;
//   -yil -asr     — sana javoblarining doimiy oxiri.
//
// Baholashga ta'sir qilmaydi: `normallash` apostrofni baribir tashlaydi.
// Bu — yozishni yengillashtirish, to'g'ri javobni o'zgartirish emas.
const KLAV_TARIX = [
    ['oʻ', 'gʻ', 'ʼ', 'I', 'II', 'III', 'IV', 'V'],
    ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
    ['-yil', '-asr', 'X', 'XI', 'XII', 'XIX', 'XX'],
];

const KIRITISH = {
    '√': 'sqrt()', '³√': 'root3()', 'ⁿ√': 'rootn()', '²': '^2',
    'sin': 'sin()', 'cos': 'cos()', 'tan': 'tan()', 'cot': 'cot()',
    'arcsin': 'arcsin()', 'arccos': 'arccos()', 'arctan': 'arctan()',
    'arcctg': 'arcctg()', 'ln': 'ln()', 'log': 'log()',
    'log□': 'log_()', 'exp': 'exp()',
};

function klaviaturaOch(q, p) {
    klavSavol = q;
    klavQism = p;
    matnRejimi = (q.input === 'text');
    ochilganVaqt = Date.now();

    $('klav-savol').textContent = `${q.slot}${p.part ? p.part : ''}-topshiriq · ${p.ball} ball`;
    $('klav-maydon').value = (javoblar[kalit(q.slot, p.part)] || {}).value || '';
    $('klaviatura').classList.remove('yashirin');
    rejimniQoll();
    klavTugmalarniChiz();
}

function tarixmi() {
    return !!(holat && holat.mock && holat.mock.keyboard === 'tarix');
}

function rejimniQoll() {
    const maydon = $('klav-maydon');
    // Tarixda yordamchi qator matn rejimida HAM ko'rinadi: u telefon
    // klaviaturasini almashtirmaydi, unga qo'shimcha bo'lib turadi.
    // Matematikada esa tugmalar va matn — bir-birini almashtiruvchi ikki
    // rejim, chunki formulani telefon klaviaturasida yozib bo'lmaydi.
    const tarix = tarixmi();
    $('klav-matn').classList.toggle('faol', matnRejimi);
    // Tarixda «⌨️ matn» tugmasining ma'nosi yo'q — matn yagona rejim.
    $('klav-matn').classList.toggle('yashirin', tarix);
    $('klav-tugmalar').classList.toggle('yashirin', matnRejimi && !tarix);
    maydon.readOnly = !matnRejimi;
    if (matnRejimi) maydon.focus();
}

$('klav-matn').onclick = () => { matnRejimi = !matnRejimi; rejimniQoll(); };
$('klav-yopish').onclick = klaviaturaYop;
$('klav-tayyor').onclick = () => {
    const qiymat = $('klav-maydon').value.trim();
    javobYubor(klavSavol, klavQism, qiymat || null);
    klaviaturaYop();
};

function klaviaturaYop() {
    $('klaviatura').classList.add('yashirin');
    klavSavol = null;
}

function klavTugmalarniChiz() {
    const idish = $('klav-tugmalar');
    idish.innerHTML = '';
    const tartib = tarixmi() ? KLAV_TARIX : KLAV_MATH;
    tartib.forEach((qator) => {
        const q = document.createElement('div');
        q.className = 'klav-qator';
        qator.forEach((belgi) => {
            const tugma = document.createElement('button');
            tugma.className = 'klav-tugma' + (belgi.length > 3 ? ' keng' : '');
            tugma.textContent = belgi;
            tugma.onclick = () => kirit(KIRITISH[belgi] || belgi);
            q.appendChild(tugma);
        });
        idish.appendChild(q);
    });

    const oxirgi = document.createElement('div');
    oxirgi.className = 'klav-qator';
    [['⌫', ochir], ['Tozalash', () => { $('klav-maydon').value = ''; }]].forEach(([belgi, ish]) => {
        const tugma = document.createElement('button');
        tugma.className = 'klav-tugma amal keng';
        tugma.textContent = belgi;
        tugma.onclick = ish;
        oxirgi.appendChild(tugma);
    });
    idish.appendChild(oxirgi);
}

// Kiritish KURSOR o'rniga bo'ladi, matn oxiriga emas. Tarixda maydon
// tahrirlanadi: o'quvchi «Mirzo Ulugbek» deb yozib, so'ng `g` dan keyin
// turib `gʻ` ni bosishi mumkin. Oxiriga qo'shilsa javob buziladi.
function _joy(maydon) {
    const b = maydon.selectionStart;
    const o = maydon.selectionEnd;
    return (b === null || b === undefined) ? [maydon.value.length, maydon.value.length]
                                           : [b, o];
}

function _qoy(maydon, matn, kursor) {
    const [b, o] = _joy(maydon);
    maydon.value = maydon.value.slice(0, b) + matn + maydon.value.slice(o);
    const joy = b + (kursor === undefined ? matn.length : kursor);
    try { maydon.setSelectionRange(joy, joy); } catch (e) { /* readOnly maydon */ }
}

function kirit(matn) {
    tebrat('soft');
    const maydon = $('klav-maydon');
    // Qavsli funksiyalarda kursor qavs ichida qoladi
    if (matn.endsWith('()')) {
        _qoy(maydon, matn, matn.length - 1);
    } else {
        _qoy(maydon, matn);
    }
}

function ochir() {
    tebrat('soft');
    const maydon = $('klav-maydon');
    const [b, o] = _joy(maydon);
    if (o > b) {                       // belgilangan qismni o'chiramiz
        maydon.value = maydon.value.slice(0, b) + maydon.value.slice(o);
        try { maydon.setSelectionRange(b, b); } catch (e) { /* readOnly */ }
    } else if (b > 0) {
        maydon.value = maydon.value.slice(0, b - 1) + maydon.value.slice(b);
        try { maydon.setSelectionRange(b - 1, b - 1); } catch (e) { /* readOnly */ }
    }
}

/* ==================== Taymer ==================== */

function taymerniBoshla() {
    if (taymerId) clearInterval(taymerId);
    if (qolganSekund === null || qolganSekund === undefined) {
        $('taymer').textContent = '⏱ cheklanmagan';
        return;
    }
    const chiz = () => {
        $('taymer').textContent = '⏱ ' + vaqtMatn(qolganSekund);
        $('taymer').classList.toggle('ogohlantirish', qolganSekund <= 300);
        if (qolganSekund <= 0) {
            clearInterval(taymerId);
            yakunla(true);
        }
        qolganSekund--;
    };
    chiz();
    taymerId = setInterval(chiz, 1000);
}

/* ==================== Yakunlash ==================== */

$('yakun-btn').onclick = korikKorsat;
$('korik-bekor').onclick = () => $('korik').classList.add('yashirin');
$('korik-tasdiq').onclick = () => { $('korik').classList.add('yashirin'); yakunla(false); };

function korikKorsat() {
    const jami = pozitsiyalar();
    const bosh = jami.filter(({ q, p }) => !(javoblar[kalit(q.slot, p.part)] || {}).value);
    const belgili = jami.filter(({ q, p }) => (javoblar[kalit(q.slot, p.part)] || {}).flagged);

    let matn = `<p>✍️ Javob berilgan: <b>${jami.length - bosh.length}</b>/${jami.length}</p>`;
    if (bosh.length) {
        const nomlar = bosh.map(({ q, p }) => `${q.slot}${p.part}`).join(', ');
        matn += `<p class="ogoh">⬜ Bo'sh: ${bosh.length} ta</p><p>${nomlar}</p>`;
        matn += `<p style="font-size:13px;color:var(--xira)">Bo'sh pozitsiya 0 ball beradi,
                 lekin natijada «noto'g'ri» emas, «javobsiz» deb ko'rsatiladi.</p>`;
    } else {
        matn += `<p>Hamma pozitsiya to'ldirilgan.</p>`;
    }
    if (belgili.length) {
        matn += `<p>🚩 Belgilangan: ${belgili.map(({ q, p }) => `${q.slot}${p.part}`).join(', ')}</p>`;
    }

    $('korik-matn').innerHTML = matn;
    $('korik').classList.remove('yashirin');
}

async function yakunla(vaqtTugadi) {
    if (taymerId) clearInterval(taymerId);
    try {
        const natija = await api('/api/mock/finish', {
            method: 'POST',
            body: JSON.stringify({ attempt_id: holat.attempt_id }),
        });
        natijaniKorsat(natija, vaqtTugadi);
    } catch (e) {
        alert('Yakunlashda xatolik: ' + e.message);
    }
}

/* ==================== Natija ==================== */

function natijaniKorsat(n, vaqtTugadi) {
    $('ekran-varaqa').classList.add('yashirin');
    $('klaviatura').classList.add('yashirin');
    $('ekran-natija').classList.remove('yashirin');

    let html = '';
    if (vaqtTugadi || n.timed_out) {
        html += `<p class="xato">⏰ Vaqt tugadi — test avtomatik yakunlandi.</p>`;
    }
    if (n.pending) {
        html += `<div class="ball-quti">
            <div class="ball-katta" style="font-size:26px">✅ Javoblaringiz qabul qilindi</div>
            <div class="ball-izoh">Javob berilgan: ${n.answered} ta · javobsiz: ${n.blank} ta · ${vaqtMatn(n.seconds)}</div>
        </div>
        <p style="text-align:center;line-height:1.5">📊 Natija <b>Rasch modeli</b> bo'yicha barcha qatnashchilar
        topshirib bo'lgach hisoblanadi va kanalda e'lon qilinadi. T-ball, daraja va shaxsiy
        tahlilingiz o'sha payt botda ochiladi.</p>`;
        $('natija-tana').innerHTML = html;
        return;
    }

    // Xom ball — MS strukturasining og'irligi; sertifikat esa T-ballda
    // beriladi (T = 50 + 10·(θ−μ)/σ). Ikkalasi ham ko'rsatiladi, chunki
    // o'quvchi «45 tadan 31 tasi to'g'ri» bilan «B+» orasidagi bog'liqni
    // ko'rmasa, natijaga ishonmaydi.
    html += `<div class="ball-quti">
        <div class="ball-katta">${n.t_ball ?? '—'} <span style="font-size:20px;color:var(--xira)">T-ball</span></div>
        <div class="ball-daraja">Sertifikat darajasi: ${n.level}</div>
        <div class="ball-izoh">Xom ball ${n.ball} / ${n.max_ball} · ${n.percent}% · ${vaqtMatn(n.seconds)}</div>
    </div>`;

    if (n.next_level) {
        html += `<p class="ball-izoh" style="text-align:center;margin:-8px 0 16px">
            <b>${n.next_level.name}</b> darajasiga <b>${n.next_level.t_needed}</b> T-ball yetmadi</p>`;
    }

    if (n.otm) {
        html += `<div class="otm-quti">
            <div class="otm-sarlavha">🎯 Shu daraja bilan OTM balli</div>
            <div class="otm-qator"><span>1-fan (maks 93)</span><b>${n.otm['1-fan']}</b></div>
            <div class="otm-qator"><span>2-fan (maks 63)</span><b>${n.otm['2-fan']}</b></div>
        </div>`;
    }

    if (n.t_estimated) {
        html += `<p class="ball-izoh" style="margin:-6px 0 16px">
            T-ball guruh natijalaridan hisoblanadi. Hozircha
            <b>${n.t_group}</b> ta yakunlangan urinish bor — guruh
            to'lgach baho rasmiy shkalada qayta hisoblanadi.</p>`;
    }

    html += `<div class="sanoq">
        <div><b style="color:var(--togri)">${n.correct}</b><span>to'g'ri</span></div>
        <div><b style="color:var(--xato)">${n.wrong}</b><span>noto'g'ri</span></div>
        <div><b>${n.blank}</b><span>javobsiz</span></div>
    </div>`;

    if (n.rank) {
        html += `<p style="text-align:center;margin-bottom:18px">🏆 Reytingdagi o'rningiz:
                 <b>${n.rank.orin}</b> / ${n.rank.jami}</p>`;
    }

    html += `<div class="natija-bolim"><h3>Javoblar xaritasi</h3><div class="xarita">`;
    n.map.forEach((x) => {
        const belgi = x.holat === 'togri' ? '✓' : (x.holat === 'xato' ? '✕' : '·');
        html += `<span class="${x.holat}">${x.belgi}${belgi}</span>`;
    });
    html += `</div></div>`;

    if (n.full_analysis) {
        if (n.sections && n.sections.length) {
            html += `<div class="natija-bolim"><h3>Bo'limlar bo'yicha</h3>`;
            n.sections.forEach((b) => {
                html += `<div class="chiziqli">
                    <div class="chiziqli-sarlavha"><span>${b.nom}</span><span>${b.foiz}%</span></div>
                    <div class="chiziqli-fon"><i style="width:${b.foiz}%"></i></div>
                    <div class="chiziqli-izoh">${b.olingan}/${b.maksimal} ball ·
                        yo'qotilgan: ${b.yoqotilgan} · ✅${b.togri} ❌${b.xato} ⬜${b.bosh}</div>
                </div>`;
            });
            html += `</div>`;
        }

        if (n.reasons && n.reasons.length) {
            html += `<div class="natija-bolim"><h3>Xato sababi</h3>`;
            n.reasons.forEach((s) => {
                html += `<div class="sabab"><b>${s.sabab} — ${s.savollar.length} ta</b>
                    <p>${s.savollar.slice(0, 15).join(', ')}</p>
                    <p>${s.izoh}</p></div>`;
            });
            html += `</div>`;
        }

        if (n.time && n.time.measured) {
            html += `<div class="natija-bolim"><h3>Vaqt</h3>
                <p>Bir pozitsiyaga o'rtacha: <b>${vaqtMatn(n.time.average)}</b></p>`;
            if (n.time.longest.length) {
                html += `<p>Eng ko'p vaqt: ` +
                    n.time.longest.map((u) => `${u.belgi} (${vaqtMatn(u.sekund)})`).join(', ') + `</p>`;
            }
            if (n.time.rushed.length) {
                html += `<p>⚡️ Shoshilib xato qilingan: ${n.time.rushed.join(', ')}</p>`;
            }
            if (n.time.ran_out.length) {
                html += `<p>⏳ Vaqt yetmagan: ${n.time.ran_out.join(', ')}</p>`;
            }
            html += `</div>`;
        }
    } else {
        html += `<div class="natija-bolim"><div class="qulf">
            🔒 To'liq tahlil premium ichida: bo'lim kesimi, vaqt tahlili,
            xato sababi va shaxsiy tayyorgarlik rejasi.</div></div>`;
    }

    if (n.top && n.top.length) {
        html += `<div class="natija-bolim"><h3>Reyting</h3><table class="reyting">`;
        n.top.forEach((q) => {
            const meniki = n.rank && q.orin === n.rank.orin ? ' class="meniki"' : '';
            const medal = { 1: '🥇', 2: '🥈', 3: '🥉' }[q.orin] || q.orin + '.';
            html += `<tr${meniki}><td class="raqam">${medal}</td>
                     <td>${q.ism}</td><td class="ball">${q.ball}</td></tr>`;
        });
        html += `</table></div>`;
    }

    $('natija-tana').innerHTML = html;
    window.scrollTo(0, 0);
    if (tg && tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('success');
}
