/* Natija ekrani.
 *
 * Mock TUGAGANDAN keyingi yagona joy, bu yerda kalit ochiladi
 * (25-band: imtihon davomida «to'g'ri/noto'g'ri» ko'rsatilmaydi).
 *
 * Xom ball va T-ball ikkalasi ham chiqadi: o'quvchi «45 tadan 31 tasi
 * to'g'ri» bilan «B+» orasidagi bog'liqni ko'rmasa, natijaga ishonmaydi.
 */
import { el, tg, vaqtMatn } from './api.js';

export function natijaniKorsat(n, vaqtTugadi) {
    let html = '';
    if (vaqtTugadi || n.timed_out) {
        html += '<p class="xato">⏰ Vaqt tugadi — test avtomatik yakunlandi.</p>';
    }

    html += `<div class="ball-quti">
        <div class="ball-katta">${n.t_ball ?? '—'} <span class="ball-birlik">T-ball</span></div>
        <div class="ball-daraja">Sertifikat darajasi: ${n.level}</div>
        <div class="ball-izoh">Xom ball ${n.ball} / ${n.max_ball} · ${n.percent}% · ${vaqtMatn(n.seconds)}</div>
    </div>`;

    if (n.next_level) {
        html += `<p class="ball-izoh markaz"><b>${n.next_level.name}</b> darajasiga
            <b>${n.next_level.t_needed}</b> T-ball yetmadi</p>`;
    }

    if (n.otm) {
        html += `<div class="otm-quti">
            <div class="otm-sarlavha">🎯 Shu daraja bilan OTM balli</div>
            <div class="otm-qator"><span>1-fan (maks 93)</span><b>${n.otm['1-fan']}</b></div>
            <div class="otm-qator"><span>2-fan (maks 63)</span><b>${n.otm['2-fan']}</b></div>
        </div>`;
    }

    if (n.t_estimated) {
        html += `<p class="ball-izoh">T-ball guruh natijalaridan hisoblanadi.
            Hozircha <b>${n.t_group}</b> ta yakunlangan urinish bor — guruh
            to‘lgach baho rasmiy shkalada qayta hisoblanadi.</p>`;
    }

    html += `<div class="sanoq">
        <div><b class="togri">${n.correct}</b><span>to‘g‘ri</span></div>
        <div><b class="xato">${n.wrong}</b><span>noto‘g‘ri</span></div>
        <div><b>${n.blank}</b><span>javobsiz</span></div>
    </div>`;

    if (n.rank) {
        html += `<p class="markaz">🏆 Reytingdagi o‘rningiz:
            <b>${n.rank.orin}</b> / ${n.rank.jami}</p>`;
    }

    html += '<div class="natija-bolim"><h3>Javoblar xaritasi</h3><div class="xarita">';
    (n.map || []).forEach((x) => {
        const belgi = x.holat === 'togri' ? '✓' : (x.holat === 'xato' ? '✕' : '·');
        html += `<span class="${x.holat}">${x.belgi}${belgi}</span>`;
    });
    html += '</div></div>';

    if (n.full_analysis) {
        if (n.sections && n.sections.length) {
            html += '<div class="natija-bolim"><h3>Bo‘limlar bo‘yicha</h3>';
            n.sections.forEach((b) => {
                html += `<div class="chiziqli">
                    <div class="chiziqli-sarlavha"><span>${b.nom}</span><span>${b.foiz}%</span></div>
                    <div class="chiziqli-fon"><i style="width:${b.foiz}%"></i></div>
                    <div class="chiziqli-izoh">${b.olingan}/${b.maksimal} ball ·
                        yo‘qotilgan: ${b.yoqotilgan} · ✅${b.togri} ❌${b.xato} ⬜${b.bosh}</div>
                </div>`;
            });
            html += '</div>';
        }

        if (n.reasons && n.reasons.length) {
            html += '<div class="natija-bolim"><h3>Xato sababi</h3>';
            n.reasons.forEach((s) => {
                html += `<div class="sabab"><b>${s.sabab} — ${s.savollar.length} ta</b>
                    <p>${s.savollar.slice(0, 15).join(', ')}</p>
                    <p>${s.izoh}</p></div>`;
            });
            html += '</div>';
        }

        if (n.time && n.time.measured) {
            html += `<div class="natija-bolim"><h3>Vaqt</h3>
                <p>Bir pozitsiyaga o‘rtacha: <b>${vaqtMatn(n.time.average)}</b></p>`;
            if (n.time.longest.length) {
                html += '<p>Eng ko‘p vaqt: ' + n.time.longest
                    .map((u) => `${u.belgi} (${vaqtMatn(u.sekund)})`).join(', ') + '</p>';
            }
            if (n.time.rushed.length) {
                html += `<p>⚡️ Shoshilib xato qilingan: ${n.time.rushed.join(', ')}</p>`;
            }
            if (n.time.ran_out.length) {
                html += `<p>⏳ Vaqt yetmagan: ${n.time.ran_out.join(', ')}</p>`;
            }
            html += '</div>';
        }
    } else {
        html += `<div class="natija-bolim"><div class="qulf">
            🔒 To‘liq tahlil premium ichida: bo‘lim kesimi, vaqt tahlili,
            xato sababi va shaxsiy tayyorgarlik rejasi.</div></div>`;
    }

    if (n.top && n.top.length) {
        html += '<div class="natija-bolim"><h3>Reyting</h3><table class="reyting">';
        n.top.forEach((q) => {
            const meniki = n.rank && q.orin === n.rank.orin ? ' class="meniki"' : '';
            const medal = { 1: '🥇', 2: '🥈', 3: '🥉' }[q.orin] || q.orin + '.';
            html += `<tr${meniki}><td class="raqam">${medal}</td>
                     <td>${q.ism}</td><td class="ball">${q.ball}</td></tr>`;
        });
        html += '</table></div>';
    }

    el('natija-tana').innerHTML = html;
    window.scrollTo(0, 0);
    if (tg && tg.HapticFeedback) tg.HapticFeedback.notificationOccurred('success');
}
