let DAYS=[],cur=0,mode='parent';
const $=s=>document.querySelector(s);
const todayStr=new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Kolkata'});
fetch('data/days.json').then(r=>r.json()).then(d=>{DAYS=d.days;let i=DAYS.findIndex(x=>x.date===todayStr);cur=i>=0?i:DAYS.length-1;renderNav();render();}).catch(()=>{$('#app').innerHTML='<p class="loading">Could not load plan. Check connection and refresh.</p>'});
$('#modeParent').onclick=()=>setMode('parent');$('#modeNanny').onclick=()=>setMode('nanny');
function setMode(m){mode=m;$('#modeParent').classList.toggle('on',m==='parent');$('#modeNanny').classList.toggle('on',m==='nanny');render();}
function renderNav(){$('#days').innerHTML=DAYS.map((d,i)=>`<button data-i="${i}" class="${i===cur?'on':''} ${d.date===todayStr?'today':''}">${d.icon} Day ${d.day}<br><small>${d.date.slice(5)}</small></button>`).join('');document.querySelectorAll('#days button').forEach(b=>b.onclick=()=>{cur=+b.dataset.i;renderNav();render();window.scrollTo(0,0)});}
function speak(text){try{let u=new SpeechSynthesisUtterance(text);u.lang='gu-IN';let v=speechSynthesis.getVoices().find(v=>v.lang&&v.lang.startsWith('gu'));if(v)u.voice=v;speechSynthesis.cancel();speechSynthesis.speak(u);}catch(e){}}
let timers={};
function timer(id,min,btn){clearInterval(timers[id]);let s=min*60;btn.textContent='⏱ '+min+':00';timers[id]=setInterval(()=>{s--;if(s<=0){clearInterval(timers[id]);btn.textContent='✅ થઈ ગયું';speak('થઈ ગયું');return;}btn.textContent='⏱ '+Math.floor(s/60)+':'+String(s%60).padStart(2,'0');},1000);}
function render(){const d=DAYS[cur];const key='dcl-'+d.day;const saved=JSON.parse(localStorage.getItem(key)||'{}');
 const mats=d.materials.map(m=>`<div class="mat"><div class="ic">${m[0]}</div>${m[1]}</div>`).join('');
 const pdf=`pdf/day${d.day}-nanny-gujarati.pdf`,png=`img/day${d.day}-nanny-sheet.png`;
 let body='';
 if(mode==='parent'){
  body=`<div class="hero"><div class="big">${d.icon}</div><h2>Day ${d.day}: ${d.title}</h2><div class="date">${d.date}${d.date===todayStr?' · Today':''}</div><p><b>Goal:</b> ${d.goal}</p></div>
  <h3>🧺 Gather first</h3><div class="materials">${mats}</div>
  ${d.parent.map((s,i)=>`<div class="card"><h3>${i+1}. ${s.t} <span class="min">${s.min} min</span></h3><p class="say">🗣️ Say: “${s.say}”</p><p>${s.do}</p><label class="check"><input type="checkbox" data-k="p${i}" ${saved['p'+i]?'checked':''}> Done</label></div>`).join('')}
  <div class="card safety"><h3>⚠️ Safety</h3><p>${d.safety}</p></div>
  <div class="card success"><h3>✅ What success looks like</h3><p>${d.success}</p></div>`;
 }else{
  body=`<div class="hero"><div class="big">${d.icon}</div><h2>દિવસ ${d.day}: ${d.title_gu}</h2><div class="date">${d.date} · સવારે કરો</div></div>
  <h3>🧺 પહેલાં આ લો</h3><div class="materials">${mats}</div>
  ${(d.nanny_blocks||[]).map((b,bi)=>`<div class="card"><h3>${b.icon} ${bi+1}. ${b.title_gu} <span class="min">${b.min} મિનિટ</span></h3><div class="actions"><button class="timer" onclick="timer('t${bi}',${b.min},this)">⏱ ${b.min} મિનિટ</button></div>${b.items.map((s,i)=>`<div class="step" style="display:flex;gap:12px;margin:14px 0"><div class="num">${i+1}</div><div class="ic">${s.icon}</div><div style="flex:1"><div class="gu">${s.label_gu}</div><p>${s.do_gu}</p><p class="say">🗣️ “${s.say_gu}”</p><div class="actions"><button onclick="speak('${s.say_gu.replace(/'/g,'')}')">🔊 સાંભળો</button></div><label class="check"><input type="checkbox" data-k="n${bi}-${i}" ${saved['n'+bi+'-'+i]?'checked':''}> થઈ ગયું</label></div></div>`).join('')}<p><b>➜ પછી:</b> ${b.transition_gu}</p></div>`).join('')}
  <div class="card dont"><h3>❌ ન કરો</h3><p style="font-size:19px">${d.dont_gu}</p></div>
  <div class="card safety"><h3>⚠️ ધ્યાન રાખો</h3><p style="font-size:19px">${d.safety_gu}</p></div>`;
 }
 $('#app').innerHTML=body+`<div class="actions"><a href="${pdf}" target="_blank" rel="noopener">📄 PDF ખોલો / Open PDF</a><a class="alt" href="${png}" target="_blank" rel="noopener">🖼️ ફોટો શીટ / Photo sheet</a></div><img class="sheet" src="${png}" alt="Gujarati nanny sheet Day ${d.day}" loading="lazy">`;
 document.querySelectorAll('input[type=checkbox]').forEach(c=>c.onchange=()=>{saved[c.dataset.k]=c.checked;localStorage.setItem(key,JSON.stringify(saved));});
}
