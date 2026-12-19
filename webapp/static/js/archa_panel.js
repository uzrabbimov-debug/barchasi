/* 🎄 Yangi yil archasi paneli — ma'lumot archa xizmatidan (server 2) olinadi, bot bazasiga tegmaydi */
(function(){
const BASE='https://archa.5-189-186-153.sslip.io';
const E={history:'📜',physics:'⚛️',geography:'🌍',math:'📐',biology:'🧬'};
const md=['🥇','🥈','🥉'];
const x=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function ism(){try{return (window.Telegram&&Telegram.WebApp.initDataUnsafe.user.first_name)||''}catch(e){return ''}}
function url(p){const n=ism();return BASE+p+(n?(p.includes('?')?'&':'?')+'nm='+encodeURIComponent(n):'')}
window.archaOch=function(){navigate('archa');archaYukla()};
window.archaKir=function(p,nom){const o=document.getElementById('ar-ovl');document.getElementById('ar-ovl-nom').textContent=nom||'🎄 Yangi yil archasi';
 document.getElementById('ar-ifr').src=url(p);o.classList.add('on');try{Telegram.WebApp.HapticFeedback.impactOccurred('light')}catch(e){}};
window.archaYop=function(){const o=document.getElementById('ar-ovl');o.classList.remove('on');document.getElementById('ar-ifr').src='about:blank';archaYukla()};
window.archaYukla=async function(){const el=document.getElementById('ar-ro');if(!el)return;
 if(!el.dataset.ok)el.innerHTML='<div class="ar-skel"></div><div class="ar-skel"></div>';
 try{const r=await fetch(BASE+'/api/panel',{cache:'no-store'});const P=await r.json();el.dataset.ok=1;
  el.innerHTML=P.archalar.map(a=>`<div class="ar-karta" style="--c:${a.rang}"><span class="ar-k-fon">🎄</span>
   <div class="ar-k-bosh"><div class="ar-k-ikon">${E[a.fan]||'🎄'}</div><div><div class="ar-k-nom">${x(a.title)}</div><div class="ar-k-son">${a.count?a.count+' kishi o‘ynadi':'10 ta savol · taxminan 2 daqiqa'}</div></div></div>
   ${a.top.length?`<div class="ar-top">${a.top.map((t,i)=>`<div class="ar-qator"><i>${md[i]}</i><span>${x(t.name)}</span><b>${t.score}/${t.total}</b></div>`).join('')}</div>`:`<div class="ar-bosh">Hali hech kim o‘ynamadi — archa tepasi bo‘sh turibdi.</div>`}
   <button class="ar-btn" onclick="archaKir('/a/${a.code}','${x(a.title)}')">Archaga kirish →</button></div>`).join('');
 }catch(e){el.innerHTML='<div class="ar-bosh">Archalar yuklanmadi. Internetni tekshirib, qayta urinib ko‘ring.</div><button class="ar-btn oq" onclick="archaYukla()">Qayta yuklash</button>'}};
})();

// Bot havolasi: t.me/uzzehn_bot?startapp=archa_<KOD> — to'g'ridan panelga va archaga
(function(){
 function boshla(){try{const sp=(window.Telegram&&Telegram.WebApp.initDataUnsafe&&Telegram.WebApp.initDataUnsafe.start_param)||'';
  if(sp&&sp.indexOf('archa')===0){const kod=(sp.split('_')[1]||'').replace(/[^A-Za-z0-9]/g,'').toUpperCase().slice(0,6);
   archaOch(); if(kod) setTimeout(()=>archaKir('/a/'+kod,'🎄 Yangi yil archasi'),350);}}catch(e){}}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(boshla,600));else setTimeout(boshla,600);
 // archa ichidan kelgan havolalarni Telegram o'zi ochadi
 window.addEventListener('message',function(e){try{if(!e.data||e.data.archa!=='och')return;const u=String(e.data.url||'');
  if(!/^https:\/\//.test(u))return; const tg=window.Telegram&&Telegram.WebApp;
  if(tg&&/^https:\/\/t\.me\//.test(u)&&tg.openTelegramLink)tg.openTelegramLink(u);else if(tg&&tg.openLink)tg.openLink(u);else window.open(u,'_blank')}catch(x){}});
})();
