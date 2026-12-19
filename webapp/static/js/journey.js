/* O'rganish oqimi — botdagi tartibning aynan o'zi.
 *
 * Mantiq serverda: `/api/j/*` yo'llari `bot/services/oquv/adaptiv` va
 * `namuna` xizmatlarini chaqiradi. Bu fayl faqat ko'rsatadi — qoida
 * ikki joyda takrorlanmasin.
 *
 * Tartib:
 *   mavzu (video/nazariya) → 30 talik o'lchov testi
 *   5 ta «Bilmadim» → qism-mavzu: namunalar → test → 80% → keyingi qism
 */

const J = {
    mavzu: null,
    qismlar: [],
    qism_id: null,
    savollar: [],
    indeks: 0,
    togri: 0,
    bilmadim: 0,
    ketma_ket_xato: 0,
    combo: 0,
    turi: 'olchov',
    bilmadim_bor: true,
    yechim_bor: false,
    javob_berildi: false,
    // Nazariya shu mavzu uchun avtomatik ochilganmi. Bir marta
    // ochiladi: har «Mavzuga qaytish» bosilganda qayta ochilaversa,
    // o'quvchi testga o'ta olmay qoladi.
    nazariya_korsatildi: false,
    // v2: natija ekrani uchun — shu sessiyada yig'ilgan Zehan Coin
    // (serverdan kelgan `zehncoin` yig'indisi) va xato javoblar.
    tanga: 0,
    xatolar: [],
};

// To'g'ri javobga xilma-xil maqtov — har safar bir xil «To'g'ri» zerikarli,
// jonli maqtov o'quvchini yana bir savolga undaydi.
const J_MAQTOV = ['Zo‘r! 🔥', 'Aniq! 🎯', 'Barakalla! 👏',
    'Olov! 🔥', 'Ajoyib! ✨', 'Qoyil! 💪', 'Mana bu boshqa gap! 🚀',
    'Zo‘r ketyapsiz! ⭐', 'Topdingiz! 🎯', 'Zabardast! 💥'];
function jMaqtovTanla() { return J_MAQTOV[Math.floor(Math.random() * J_MAQTOV.length)]; }
function jComboMatn(n) {
    if (n >= 10) return ' · 🔥🔥🔥 COMBO x' + n;
    if (n >= 5) return ' · 🔥🔥 COMBO x' + n;
    if (n >= 3) return ' · 🔥 COMBO x' + n;
    return '';
}

const jSkelet = (tur) => (window.v2 ? v2.skelet(tur) : '<div class="loading">Yuklanmoqda…</div>');

const JROOT = () => document.getElementById('journey-root');

/* Rasm belgisi — serverdan olinadi va shu yerda saqlanadi.
 *
 * Havoladagi `?t=` ikki holatda yo'q edi: ilova BotFather menyu
 * tugmasidan ochilganda va belgi muddati o'tganda. O'shanda bet SONI
 * ko'rinardi (u `initData` bilan ishlaydi), rasm esa 401 olib singan
 * kvadratga aylanardi. Endi belgi kerak bo'lganda `/api/j/belgi` dan
 * so'raladi. */
let J_BELGI = '';

function jBelgiXom() {
    return (window.TgAuth && TgAuth.belgi) ? TgAuth.belgi() : '';
}

/* Belgini tayyorlaydi. Rasm chizishdan OLDIN kutiladi. */
async function jBelgiTayyorla(majburiy = false) {
    if (J_BELGI && !majburiy) return J_BELGI;
    if (!majburiy) {
        const havoladan = jBelgiXom();
        if (havoladan) {
            J_BELGI = havoladan;
            return J_BELGI;
        }
    }
    try {
        const r = await api('/api/j/belgi');
        J_BELGI = r.belgi || '';
    } catch (e) {
        J_BELGI = jBelgiXom();     // hech bo'lmasa eskisi bilan urinamiz
    }
    return J_BELGI;
}

/* Rasm manzili — belgi bilan.
 * `<img src>` ni brauzer o'zi yuklaydi va bizning kirish
 * sarlavhalarimizni qo'sha olmaydi. Shuning uchun belgi manzilga
 * qo'shiladi. */
function jRasm(yol) {
    const b = J_BELGI || jBelgiXom();
    return b ? `${yol}?t=${encodeURIComponent(b)}` : yol;
}

/* Rasm yuklanmasa: belgi eskirgan bo'lishi mumkin — bir marta
 * yangilab, qayta urinamiz. Ikkinchi marta ham bo'lmasa sababi
 * boshqa: o'shanda yozuv ko'rsatiladi, singan kvadrat emas. */
async function jRasmXato(img) {
    if (img.dataset.qayta === '1') {
        img.replaceWith(Object.assign(document.createElement('div'), {
            className: 'card',
            textContent: 'Rasm yuklanmadi. Ilovani qayta oching '
                       + 'yoki botda /start bosing.',
        }));
        return;
    }
    img.dataset.qayta = '1';
    const yangi = await jBelgiTayyorla(true);
    const asos = img.src.split('?')[0];
    img.src = yangi ? `${asos}?t=${encodeURIComponent(yangi)}` : asos;
}
window.jRasmXato = jRasmXato;

/* Premium taklifi — bepul o'quvchi nazariya/yechimga urinsa. */
function jPremium(nima) {
    const admin = (window.SOZLAMA && SOZLAMA.admin) || 'uzzehnadmin1';
    jHtml(`
        <div class="card">
            <h3>💎 ${jEsc(nima)} — kurs a'zolariga</h3>
        <p>Bepul: kuniga <b>${(window.SOZLAMA && SOZLAMA.kunlik_bepul) || '—'} ta test</b>.</p>
            <p>Kursda: video darslar, nazariya, har savolning yechimi,
               shaxsiy tahlil va cheksiz test.</p>
        </div>
        <button class="btn btn-primary btn-full" onclick="jOlchov()">✍️ Bepul testni boshlash</button>
        <a class="btn btn-ghost btn-full" href="https://t.me/${jEsc(admin)}"
           target="_blank">📞 Kursga yozilish</a>
        <button class="btn btn-ghost btn-full" onclick="journeyStart()">
            ⬅️ Orqaga</button>
    `);
}

function jEsc(s) {
    return String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// Yechim/izoh matnida **qalin** markdown va qator uzilishini HTML ga aylantiradi.
// Server ba'zi testlarda **so'z** shaklida yuboradi; xom yulduzcha ko'rinmasin.
function jMd(s) {
    return jEsc(s)
        .replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>')
        .replace(/\n/g, '<br>');
}

function jHtml(html) {
    const root = JROOT();
    if (!root) return;
    root.innerHTML = html;
    renderMath(root);
}

// ===== 1. Mavzu ekrani =====
async function journeyStart() {
    navigate('journey');
    jHtml(jSkelet('karta'));
    try {
        const h = await api('/api/j/holat');
        if (h.tugadi) {
            jHtml('<div class="card"><h3>🏆 Bu fandagi mavzular tugadi</h3>'
                + '<p>Mock test bilan o‘zingizni sinab ko‘ring.</p></div>');
            return;
        }
        // Mavzu ALMASHGANDA nazariya yana bir marta ko'rsatiladi;
        // o'sha mavzuga qaytilganda esa qayta ochilmaydi (aks holda
        // «Mavzuga qaytish» tugmasi halqaga aylanadi).
        if (!J.mavzu || !h.mavzu || J.mavzu.id !== h.mavzu.id) {
            J.nazariya_korsatildi = false;
        }
        J.mavzu = h.mavzu;
        J.qismlar = h.qismlar || [];
        // Chegara BACKENDDAN keladi. Ilgari u JS da 80 deb qotib
        // yozilgan edi va botdagi sozlama o'zgarsa mini app eski
        // qiymatda qolardi — bir xil sessiya ikki xil baholanardi.
        J.chegara = h.chegara || 80;
        renderMavzu(h);
    } catch (e) {
        if (e.status === 401) return jTashxisKorsat(e.message);
        jHtml(`<div class="card"><p>${jEsc(e.message)}</p></div>`);
    }
}

// Videoni BOT chatiga so'raydi, so'ng mini appni yopadi.
// Tartib muhim: yopilgan sahifadan so'rov chiqmaydi.
async function jVideoSora(qismId) {
    try {
        await api('/api/j/video-sora', {
            method: 'POST',
            body: JSON.stringify({
                topic_id: J.mavzu && J.mavzu.id,
                qism_id: qismId || null,
            }),
        });
    } catch (e) {
        // Yopmaymiz: yopilsa o'quvchi nima bo'lganini bilmay qoladi
        jHtml(`<div class="card"><p>Video yuborilmadi: ${jEsc(e.message)}</p>
               <button class="btn btn-ghost btn-full" onclick="journeyStart()">
                 ⬅️ Orqaga</button></div>`);
        return;
    }
    const t = window.Telegram && window.Telegram.WebApp;
    if (t && t.close) t.close();
}

function renderMavzu(h) {
    const nazariyali = J.qismlar.filter(q => q.nazariya_bor);

    // NAZARIYA O'ZI OCHILADI (talab, 02.09.2026).
    //
    // Botda mavzu ochilishi bilan nazariya rasmi darrov chiqadi
    // (`_mavzu_darsini_yubor`), mini ilovada esa tugma bosilishini
    // kutardi — ko'pchilik uni bosmasdan to'g'ridan testga o'tardi
    // va yordamsiz qolardi. Endi ikkala muhitda tartib bir xil:
    // avval nazariya, keyin test. Ushlab TURMAYDI — nazariya
    // ekranida «Testni boshlash» tugmasi ham turadi.
    // 01.12.2026: bepul o'quvchiga nazariya o'zi ochilmaydi — u premium va birinchi
    // ekran to'lov devori bo'lib qolardi. Bepulga darrov mavzu kartasi va test.
    if (nazariyali.length && !J.nazariya_korsatildi && h.premium !== false) {
        J.nazariya_korsatildi = true;
        jNazariya(nazariyali[0].id);
        return;
    }

    // O'quv yo'li bitta kartada: nazariya → video → test → natija.
    // Tugmalar o'sha-o'sha funksiyalarni chaqiradi (jNazariya, jVideoSora,
    // jOlchov) — faqat ko'rinish yangilandi.
    const qismJami = J.qismlar.length;
    const qismOk = J.qismlar.filter(q => q.ozlashtirilgan).length;
    const videoIzoh = h.video_bor
        ? (h.premium === false ? 'Kurs a’zolariga — video bot chatiga yuboriladi'
                               : 'Video bot chatiga yuboriladi')
        : (nazariyali.length ? 'Video hali joylanmagan — hozircha nazariya bilan o‘rganamiz'
                             : 'Bu mavzuga video hali joylanmagan');
    jHtml(`
        <div class="v2-mavzu">
            <div class="v2-mavzu-belgi">${jEsc(h.mavzu.belgi || '📚')} Joriy mavzu</div>
            <div class="v2-mavzu-nom">${jEsc(h.mavzu.nom)}</div>
            ${qismJami ? `<div class="v2-chiplar" style="justify-content:flex-start">
                <span class="v2-chip">📘 ${qismOk}/${qismJami} qism o‘zlashtirilgan</span></div>` : ''}
            <ul class="v2-qadamlar">
                <li class="v2-qadam ${nazariyali.length ? '' : 'yoq'}"><i>📖</i>
                    <div class="v2-qadam-matn"><b>Nazariya</b><small>${nazariyali.length
                        ? 'Avval qoidani o‘qib oling' : 'Bu mavzuga nazariya hali joylanmagan'}</small></div>
                    ${nazariyali.length ? `<button onclick="jNazariya(${nazariyali[0].id})">Ochish</button>` : ''}</li>
                <li class="v2-qadam ${h.video_bor ? '' : 'yoq'}"><i>🎬</i>
                    <div class="v2-qadam-matn"><b>Video dars</b><small>${videoIzoh}</small></div>
                    ${h.video_bor ? '<button onclick="jVideoSora(null)">Ko‘rish</button>' : ''}</li>
                <li class="v2-qadam asosiy"><i>✍️</i>
                    <div class="v2-qadam-matn"><b>Test</b><small>O‘tish chegarasi — ${h.chegara}%</small></div></li>
                <li class="v2-qadam"><i>🏁</i>
                    <div class="v2-qadam-matn"><b>Natija</b><small>Xatolar tahlili va keyingi qadam</small></div></li>
            </ul>
        </div>
        <button class="btn btn-primary btn-full" onclick="jOlchov()">✍️ Testni boshlash</button>
    `);
}

// ===== 2. Nazariya betlari =====
async function jNazariya(qismId, bet = 1) {
    jHtml(jSkelet('karta'));
    let info;
    try {
        info = await api(`/api/j/nazariya/${qismId}`);
    } catch (e) {
        if (e.status === 403) return jPremium('Nazariya darslari');
        if (e.status === 401) return jTashxisKorsat(e.message);
        throw e;
    }
    if (!info.betlar) {
        jHtml('<div class="card">Bu qism bo‘yicha nazariya topilmadi.</div>');
        return;
    }
    // Rasm belgisi tayyor bo'lmasa `<img>` 401 oladi va singan
    // kvadrat chiqadi — shuning uchun chizishdan OLDIN kutamiz.
    await jBelgiTayyorla();
    const oldingi = bet > 1
        ? `<button class="btn btn-ghost" onclick="jNazariya(${qismId}, ${bet - 1})">⬅️ Oldingi</button>`
        : '';
    const keyingi = bet < info.betlar
        ? `<button class="btn btn-ghost" onclick="jNazariya(${qismId}, ${bet + 1})">Keyingi ➡️</button>`
        : '';
    jHtml(`
        <div class="j-rasm-oram" id="j-rasm-oram">
            <img class="j-rasm" onerror="jRasmXato(this)"
                 src="${jRasm(`/api/j/rasm/nazariya/${qismId}/${bet}`)}"
                 alt="nazariya">
        </div>
        <button class="j-katta" onclick="jKattalashtir()">
            🔍 Rasmni kattalashtirish</button>
        <div class="j-bet">${bet}/${info.betlar}-bet</div>
        <div class="j-nav">${oldingi}${keyingi}</div>
        <button class="btn btn-primary btn-full" onclick="jOlchov()">
            ✍️ Testni boshlash</button>
        <button class="btn btn-ghost btn-full" onclick="journeyStart()">
            ⬅️ Mavzuga qaytish</button>
    `);
}

/* Nazariya betini kattalashtirish.
 *
 * A4 beti telefon ekraniga siqilganda formulalar mayda bo'lib
 * qoladi. Bu tugma rasmni asl balandligida ko'rsatadi va uni
 * yon tomonga surib o'qish mumkin bo'ladi. Ikki barmoq bilan
 * kattalashtirishga qaraganda ishonchli: Telegram ichidagi
 * brauzer ba'zi qurilmalarda uni bloklaydi. */
function jKattalashtir() {
    const oram = document.getElementById('j-rasm-oram');
    if (!oram) return;
    oram.classList.toggle('kattalashtirilgan');
    if (window.haptic) haptic('light');
}

// ===== 3. O'lchov testi =====
async function jOlchov() {
    jHtml(jSkelet('savol'));
    try {
        const r = await api('/api/j/olchov', {
            method: 'POST',
            body: JSON.stringify({ topic_id: J.mavzu.id }),
        });
        jSessiyaBoshla(r, 'olchov', null);
    } catch (e) {
        if (e.status === 401) return jTashxisKorsat(e.message);
        if (e.status === 403) return jPremium('Cheksiz testlar');
        jHtml(`<div class="card"><p>${jEsc(e.message)}</p>
               <button class="btn btn-ghost btn-full" onclick="journeyStart()">Orqaga</button></div>`);
    }
}

// ===== 4. Qism sessiyasi: namunalar → test =====
async function jQism(qismId) {
    jHtml(jSkelet('savol'));
    try {
        const r = await api('/api/j/qism', {
            method: 'POST',
            body: JSON.stringify({ topic_id: J.mavzu.id, qism_id: qismId }),
        });
        if (r.namunalar && r.namunalar.length) {
            jNamuna(r, 0, qismId);
        } else {
            jBirgaBoshla(r, qismId);
        }
    } catch (e) {
        if (e.status === 401) return jTashxisKorsat(e.message);
        jHtml(`<div class="card"><p>${jEsc(e.message)}</p>
               <button class="btn btn-ghost btn-full" onclick="journeyStart()">Orqaga</button></div>`);
    }
}

function jNamuna(r, i, qismId) {
    const n = r.namunalar[i];
    const oxirgi = i >= r.namunalar.length - 1;
    window._jSessiya = r;
    const tugma = oxirgi
        ? `<button class="btn btn-primary btn-full" onclick="jBirgaBoshla(window._jSessiya, ${qismId})">
             🤝 Endi birga ishlaymiz</button>`
        : `<button class="btn btn-primary btn-full" onclick="jNamuna(window._jSessiya, ${i + 1}, ${qismId})">
             Keyingi namuna ➡️</button>`;
    jHtml(`
        <div class="test-topic">📐 <b>${i + 1}. ${jEsc(n.nom)}</b>
            <span class="hint">${i + 1}/${r.namunalar.length}</span></div>
        <img class="j-rasm" onerror="jRasmXato(this)"
             src="${jRasm(`/api/j/rasm/namuna/${n.usul_id}/1`)}"
             alt="namuna">
        ${tugma}
    `);
}

// ===== 4b. «Birga ishlaymiz» — gradual release ning o'rta bosqichi =====
// Yechim OLDIN ko'rsatiladi, javobni o'quvchi bosadi, lekin ball
// hisoblanmaydi. Botdagi `_bosqich_birga` bilan bir xil qoida.

function jBirgaBoshla(r, qismId) {
    window._jSessiya = r;
    if (!r.birga || !r.birga.length) return jSessiyaBoshla(r, 'qism', qismId);
    jBirga(r, 0, qismId);
}

function jBirga(r, i, qismId) {
    window._jSessiya = r;
    const s = r.birga[i];
    const variantlar = (s.variantlar || []).map(o => `
        <button class="btn btn-ghost btn-full"
                onclick="jBirgaJavob(${i}, '${o.id}', ${qismId})">
          <b>${o.id})</b> ${jEsc(o.matn || o.text || '')}</button>`).join('');
    jHtml(`
        <div class="test-topic">🤝 <b>Birga ishlaymiz</b>
            <span class="hint">${i + 1}/${r.birga.length}</span></div>
        <div class="card"><i>Yechimni oldin ko‘rsataman. Siz javobni
            belgilaysiz — bu ball emas, mashq.</i></div>
        ${s.yechim ? `<div class="card">💡 ${jMd(s.yechim)}</div>` : ''}
        <div class="card">${s.rasm
            ? `<img src="${s.rasm}" alt="Savol" style="max-width:100%;border-radius:8px">`
            : jEsc(s.matn)}</div>
        ${variantlar}
    `);
}

async function jBirgaJavob(i, tanlov, qismId) {
    const r = window._jSessiya;
    const s = r.birga[i];
    try {
        await api('/api/j/javob', {
            method: 'POST',
            body: JSON.stringify({ test_id: s.id, tanlov: tanlov,
                                   soniya: 0, birga: true }),
        });
    } catch (e) {
        // Yozilmasa ham oqim to'xtamasin: bu mashq, o'lchov emas
    }
    if (i + 1 < r.birga.length) return jBirga(r, i + 1, qismId);
    jSessiyaBoshla(r, 'qism', qismId);
}

// ===== 5. Savollar =====
function jSessiyaBoshla(r, turi, qismId) {
    J.combo = 0;
    J.savollar = r.savollar || [];
    J.turi = turi;
    J.qism_id = qismId;
    J.indeks = 0;
    J.togri = 0;
    J.bilmadim = 0;
    J.ketma_ket_xato = 0;
    J.bilmadim_bor = !!r.bilmadim_bor;
    J.yechim_bor = !!r.yechim_bor;
    J.tanga = 0;
    J.xatolar = [];
    jSavol();
}

function jSavol() {
    if (J.indeks >= J.savollar.length) return jYakun();
    const s = J.savollar[J.indeks];
    J.javob_berildi = false;

    // `option-btn` — mock ekrani ishlatadigan AYNAN o'sha komponent.
    // Ilgari bu yerda uslublanmagan `option` klassi turardi va
    // qorong'i ilovada brauzerning oq sukut tugmalari chiqardi
    // (skrinshot, 03.09.2026).
    const variantlar = (s.variantlar || []).map(o => `
        <button class="option-btn" onclick="jJavob('${jEsc(o.id)}')"
                id="j-opt-${jEsc(o.id)}">
            <span class="option-letter">${jEsc(o.id)}</span>
            <span class="option-text math">${jEsc(o.text)}</span>
        </button>`).join('');

    // O'quvchi qayerda turganini bilsin: to'plam nechta savoldan
    // iborat va nechtasi qoldi. Ilgari bu ko'rinmasdi — sessiya
    // qachon tugashi noma'lum edi.
    const joriy = J.indeks + 1;
    const jami = J.savollar.length;
    const foiz = Math.round(joriy * 100 / jami);

    const yordam = J.turi === 'takror' ? '' : (J.bilmadim_bor
        ? `<button class="btn btn-ghost btn-full" onclick="jBilmadim()">🤷 Bilmadim</button>`
        : (J.yechim_bor
            ? `<button class="btn btn-ghost btn-full" onclick="jYechim()">💡 Yechim</button>`
            : ''));

    jHtml(`
        <div class="j-sarlavha">
            <span class="test-topic">${jEsc(J.mavzu.belgi || '📚')}
                  <b>${jEsc(J.mavzu.nom)}</b></span>
            <span class="j-hisob">${joriy}/${jami}</span>
        </div>
        <div class="test-progress-bar">
            <div class="test-progress-fill" style="width:${foiz}%"></div>
        </div>
        ${(s.illyustratsiya && !s.rasm) ? `<div class="j-illyustratsiya">
            <img src="${jEsc(s.illyustratsiya)}" alt="Savolga oid rasm"
                 style="display:block;width:100%;height:auto;border-radius:10px;margin:8px 0 10px"></div>` : ''}
        <div class="test-question math" style="white-space:pre-line">${s.rasm
            ? `<img src="${s.rasm}" alt="Savol" style="max-width:100%;border-radius:8px">`
            : jEsc(s.matn)}</div>
        <div class="test-options" id="j-variantlar">${variantlar}</div>
        ${J.turi === 'takror' ? '<div class="hint">🔁 Takror: javoblarni ko‘rgansiz, shuning uchun Zehan Coin hisoblanmaydi.</div>' : ''}
        ${yordam}
        <div id="j-feedback"></div>
    `);
    if (window.v2) v2.stagger(document.getElementById('j-variantlar'));
}

async function jJavob(tanlov) {
    if (J.javob_berildi) return;
    J.javob_berildi = true;
    const s = J.savollar[J.indeks];
    let r;
    try {
        // Takrorda javob «yechim ko'rilgan» deb yuboriladi (`birga: true`):
        // o'quvchi to'g'ri javobni natija ekranida ko'rgan. Server bunday
        // javobni yozadi, lekin Zehan Coin bermaydi — botdagi qoida shu.
        r = await api('/api/j/javob', {
            method: 'POST',
            body: JSON.stringify({ test_id: s.id, tanlov: tanlov, soniya: 0,
                                   birga: J.turi === 'takror' }),
        });
    } catch (e) {
        // Ilgari bu yerda ushlagich yo'q edi: tarmoq uzilsa `javob_berildi`
        // true bo'lib qolar va variantlar boshqa bosilmasdi.
        J.javob_berildi = false;
        if (e.status === 401) return jTashxisKorsat(e.message);
        toast('Javob yuborilmadi: ' + e.message, 'error');
        return;
    }

    if (r.togri) {
        J.togri += 1;
        J.combo = (J.combo || 0) + 1;
        J.ketma_ket_xato = 0;
        haptic('success');
    } else {
        J.ketma_ket_xato += 1;
        J.combo = 0;
        haptic('error');
    }

    // Javob VARIANTNING O'ZIDA belgilansin.
    //
    // Ilgari natija faqat pastdagi qutida yozilardi va o'quvchi
    // «men qaysi javobni bosgan edim?» degan savolga ekranga qarab
    // javob topa olmasdi. Endi tanlagani va to'g'risi kartada
    // ko'rinadi, qolganlari so'nadi — bosish ham to'xtaydi.
    (s.variantlar || []).forEach(o => {
        const el = document.getElementById(`j-opt-${o.id}`);
        if (!el) return;
        if (o.id === r.togri_id) {
            el.classList.add('correct');
        } else if (o.id === tanlov) {
            el.classList.add('incorrect');
        } else {
            el.classList.add('disabled');
        }
    });

    const togriMatn = (s.variantlar.find(o => o.id === r.togri_id) || {}).text || '';
    // Takrorda server tanga bermaydi (`birga`); ekranda ham ko'rsatilmaydi.
    const tangaSoni = J.turi === 'takror' ? 0 : Number(r.zehncoin || 0);
    J.tanga += tangaSoni;
    if (!r.togri) {
        const sizniki = (s.variantlar.find(o => o.id === tanlov) || {}).text || '';
        J.xatolar.push({ savol: s.matn || '', rasmli: !!s.rasm, sizniki: tanlov, sizniki_matn: sizniki,
                         togri: r.togri_id, togri_matn: togriMatn, obj: s });
    }
    const tanga = tangaSoni ? `<span class="v2-fb-tanga">+${tangaSoni} Zehan Coin</span>` : '';
    // Xato javobda yechim darrov ko'rsatiladi — botdagi qoida (journey.py,
    // 04.09.2026). Server `izoh` ni faqat xato javobda yuboradi.
    const _maqtov = r.togri ? jMaqtovTanla() : '';
    const _combo = r.togri ? jComboMatn(J.combo || 0) : '';
    const izoh = r.togri
        ? `<div class="feedback-header ok"><div class="v2-fb-sar"><span>${_maqtov}${_combo}</span>${tanga}</div></div>`
        : `<div class="feedback-header bad"><div class="v2-fb-sar"><span>❌ Noto‘g‘ri</span>${tanga}</div>
             <div class="v2-fb-tana">To‘g‘ri javob: <b>${jEsc(r.togri_id)}) ${jEsc(togriMatn)}</b></div>
             ${r.izoh ? `<div class="v2-izoh math">💡 <b>Yechim</b><br>${jMd(r.izoh)}</div>` : ''}</div>`;

    // Ketma-ket 5 ta xato — darsga qaytaramiz (botdagi qoida). Takrorda emas.
    // Darhol nishon tabrigi — test paytida (Rivojim'ni kutmaymiz).
    if (r.yangi_nishonlar && r.yangi_nishonlar.length) {
        const _nb = r.yangi_nishonlar[0];
        const _nxp = _nb.xp ? ' · +' + _nb.xp + ' Zehan Coin' : '';
        setTimeout(function () {
            toast('🏅 Yangi nishon: ' + (_nb.icon || '🏅') + ' ' + _nb.nom + _nxp, 'success');
            if (window.haptic) haptic('success');
        }, 700);
    }
    if (J.ketma_ket_xato >= 5 && J.turi !== 'takror') {
        J.ketma_ket_xato = 0;
        const qism = J.qism_id || (J.qismlar[0] && J.qismlar[0].id);
        document.getElementById('j-feedback').innerHTML = `
            ${izoh}
            <div class="card">📌 <b>Ketma-ket 5 ta xato.</b><br>
                Nazariyani qayta ko‘ring, keyin davom etamiz.</div>
            ${qism ? `<button class="btn btn-primary btn-full" onclick="jNazariya(${qism})">
                        📖 Nazariyani qayta o‘qish</button>` : ''}
            <button class="btn btn-ghost btn-full" onclick="jKeyingi()">Davom etish ➡️</button>`;
        renderMath(document.getElementById('j-feedback'));
        return;
    }

    document.getElementById('j-feedback').innerHTML = `
        ${izoh}
        <button class="btn btn-primary btn-full" onclick="jKeyingi()">
            ${J.indeks >= J.savollar.length - 1 ? '🏁 Natijani ko‘rish' : 'Keyingi savol ➡️'}</button>`;
    renderMath(document.getElementById('j-feedback'));
}

async function jBilmadim() {
    if (J.javob_berildi) return;
    J.javob_berildi = true;
    const s = J.savollar[J.indeks];
    try {
        await api('/api/j/bilmadim', {
            method: 'POST', body: JSON.stringify({ test_id: s.id }),
        });
    } catch (e) {
        J.javob_berildi = false;
        toast('Yuborilmadi: ' + e.message, 'error');
        return;
    }
    J.bilmadim += 1;

    // Chegara to'plam hajmiga moslashadi — botdagi qoida
    const chegara = Math.min(5, Math.max(2, J.savollar.length));
    if (J.bilmadim >= chegara) return jQismlarga();

    J.indeks += 1;
    jSavol();
}

async function jYechim() {
    const s = J.savollar[J.indeks];
    try {
        const r = await api(`/api/j/yechim/${s.id}`);
        document.getElementById('j-feedback').innerHTML =
            `<div class="card math">💡 <b>Yechim</b><br>${jMd(r.matn)}</div>`;
        renderMath(document.getElementById('j-feedback'));
    } catch (e) {
        if (e.status === 403) return jPremium('Toliq yechimlar');
        toast('Yechim yozilmagan', 'error');
    }
}

function jKeyingi() {
    J.indeks += 1;
    jSavol();
}

// ===== 6. Qism-mavzularga o'tish =====
function jQismlarga() {
    const royxat = J.qismlar.filter(q => !q.ozlashtirilgan);
    if (!royxat.length) return jYakun();
    const birinchi = royxat[0];
    jHtml(`
        <div class="card">📌 <b>${jEsc(J.mavzu.nom)}</b> — mavzu bilinmadi.<br>
            Endi qismlarga bo‘lib, bir boshidan o‘rganamiz.</div>
        <div class="test-topic">📘 <b>1-qism: ${birinchi.video_bor ? '🎬 ' : ''}${jEsc(birinchi.nom)}</b>
            <span class="hint">Jami ${royxat.length} ta qism</span></div>
        ${birinchi.nazariya_bor
            ? `<button class="btn btn-ghost btn-full" onclick="jNazariya(${birinchi.id})">
                 📖 Nazariya</button>` : ''}
        <button class="btn btn-primary btn-full" onclick="jQism(${birinchi.id})">
            ✅ Shu qismdan boshlash</button>
    `);
}

// ===== 7. Yakun =====
/* «Xatolarni takrorlash» — natija ekranidagi xato savollar qayta beriladi.
 * Javoblar `birga: true` bilan yuboriladi: Zehan Coin berilmaydi va
 * mavzu o'zlashtirilishiga ta'sir qilmaydi (o'quvchi javobni ko'rgan). */
function jTakror() {
    const savollar = (J.xatolar || []).map(x => x.obj).filter(Boolean);
    if (!savollar.length) return;
    J.oldingi_turi = J.turi === 'takror' ? J.oldingi_turi : J.turi;
    J.savollar = savollar;
    J.turi = 'takror';
    J.indeks = 0;
    J.togri = 0;
    J.ketma_ket_xato = 0;
    J.tanga = 0;
    J.xatolar = [];
    if (window.haptic) haptic('medium');
    jSavol();
}
window.jTakror = jTakror;

function jYakun() {
    const jami = J.savollar.length || 1;
    const foiz = Math.round(J.togri * 100 / jami);
    const otdi = foiz >= (J.chegara || 80);

    if (J.turi === 'takror') {
        jHtml(`
            <div class="v2-natija">
                ${window.v2 ? v2.halqa(foiz, { izoh: 'takrorda to‘g‘ri' }) : `<div class="result-score">${foiz}%</div>`}
                <h3>Takror yakunlandi</h3>
                <p>${J.togri}/${jami} savolga endi to‘g‘ri javob berdingiz.
                   Takror natijasi mavzu bahosiga qo‘shilmaydi.</p>
            </div>
            ${J.xatolar.length ? `<button class="btn btn-gold btn-full" onclick="jTakror()">
                🔁 Qolgan ${J.xatolar.length} ta xatoni yana ishlash</button>` : ''}
            <button class="btn btn-primary btn-full" onclick="journeyStart()">🚀 Mavzuga qaytish</button>
        `);
        if (window.v2) v2.jonlantir(JROOT());
        return;
    }

    let tugmalar = '';
    if (J.turi === 'qism') {
        const qolgan = J.qismlar.filter(
            q => !q.ozlashtirilgan && q.id !== J.qism_id);
        tugmalar = otdi && qolgan.length
            ? `<button class="btn btn-primary btn-full" onclick="jQism(${qolgan[0].id})">
                 ➡️ Keyingi qism: ${qolgan[0].video_bor ? '🎬 ' : ''}${jEsc(qolgan[0].nom)}</button>`
            : `<button class="btn btn-primary btn-full" onclick="jQism(${J.qism_id})">
                 🔁 Shu qismni qayta ishlash</button>`;
    } else {
        tugmalar = otdi
            ? `<button class="btn btn-primary btn-full" onclick="journeyStart()">
                 ➡️ Keyingi mavzu</button>`
            : `<button class="btn btn-primary btn-full" onclick="jQismlarga()">
                 📚 Qismlarga bo‘lib o‘rganish</button>`;
    }

    const natija = window.natijaHtml
        ? natijaHtml({ togri: J.togri, jami, tanga: J.tanga, chegara: J.chegara || 80,
                       streak: (typeof currentUser !== 'undefined' && currentUser) ? currentUser.streak : 0, xatolar: J.xatolar })
        : `<div class="result-card"><div class="result-score">${J.togri}/${jami}</div>
           <div class="result-accuracy">${foiz}%</div></div>`;
    const takror = J.xatolar.length
        ? `<button class="btn btn-gold btn-full" onclick="jTakror()">🔁 Xatolarni takrorlash (${J.xatolar.length} ta)</button>`
        : '';
    jHtml(`
        ${natija}
        ${tugmalar}
        ${takror}
        <button class="btn btn-ghost btn-full" onclick="journeyStart()">⬅️ Mavzuga qaytish</button>
        ${takror ? '<div class="hint">Takrorda Zehan Coin berilmaydi — to‘g‘ri javoblarni allaqachon ko‘rgansiz.</div>' : ''}
    `);
    if (window.v2) v2.jonlantir(JROOT());
    if (window.haptic) haptic(otdi ? 'success' : 'light');
    if (window.natijaZaif) natijaZaif('natija-zaif');
}

/* ===== Tashxis =====
 * «Missing init data» chiqqanda sababini topish uchun: Telegram
 * ma'lumotni sahifa manzilining `#` qismida uzatadi. Agar sayt
 * yo'naltirsa (masalan www ga yoki http→https), o'sha qism yo'qoladi
 * va imzo yetib kelmaydi. Quyidagi ma'lumot shuni ko'rsatadi.
 */
function jTashxis() {
    const t = window.Telegram && window.Telegram.WebApp;
    const hash = window.location.hash || '';
    const id = (window.TgAuth ? TgAuth.initData() : (t && t.initData) || '');
    return {
        sdk: t ? 'bor' : 'YOQ',
        platform: t ? t.platform : '—',
        versiya: t ? t.version : '—',
        initData_uzunlik: id ? id.length : 0,
        hashda_tgWebAppData: hash.indexOf('tgWebAppData') >= 0 ? 'bor' : 'yoq',
        manzil: window.location.href.split('#')[0],
    };
}

function jTashxisKorsat(xabar) {
    const d = jTashxis();
    const qatorlar = Object.keys(d)
        .map(k => `<div><b>${k}:</b> ${jEsc(d[k])}</div>`).join('');
    jHtml(`
        <div class="card"><b>⚠️ ${jEsc(xabar)}</b></div>
        <div class="card" style="font-size:13px;line-height:1.8">${qatorlar}</div>
        <button class="btn btn-primary btn-full" onclick="journeyStart()">🔄 Qayta urinish</button>
        <div class="hint">Shu oynani rasmga olib yuboring — sababi shu yerda.</div>
    `);
}
