PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QuizForge</title><style>
body{font-family:system-ui,sans-serif;max-width:680px;margin:22px auto;padding:0 14px;background:#f7f5f0;color:#201c16}
h1{margin:0 0 2px}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001}
input,select{padding:7px;border:1px solid #d6cec1;border-radius:7px;width:100%;box-sizing:border-box;margin:3px 0}
button{padding:8px 12px;border:0;border-radius:7px;background:#9a5b2c;color:#fff;cursor:pointer;margin:3px 3px 3px 0}
button.alt{background:#6b7a8f}small{color:#6d6257}#msg{color:#a3240f;min-height:1.2em}
.q{border-top:1px solid #eee6da;padding-top:8px;margin-top:8px}</style></head><body>
<h1>QuizForge</h1><small>Demo project, synthetic data. Build a quiz, take it, score it server-side.</small>
<div class="card"><b>New quiz</b><input id="title" placeholder="Quiz title">
<div id="qs"></div><button class="alt" id="addq">Add question</button><button id="mk">Create quiz</button></div>
<div id="msg"></div><div id="list"></div>
<script>
const msg=t=>document.getElementById('msg').textContent=t||'';
async function api(u,m,b){const r=await fetch(u,{method:m||'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});
const j=await r.json();if(!r.ok)throw new Error(j.error);return j}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function addQ(){const d=document.createElement('div');d.className='q';
d.innerHTML='<input class="p" placeholder="Question"><input class="c" placeholder="Choices, comma separated"><input class="a" type="number" min="0" placeholder="Correct choice number (0 = first)">';
document.getElementById('qs').appendChild(d)}
addQ();document.getElementById('addq').onclick=addQ;
document.getElementById('mk').onclick=async()=>{try{msg();
const questions=[...document.querySelectorAll('#qs .q')].filter(q=>q.querySelector('.p').value.trim()).map(q=>({
prompt:q.querySelector('.p').value,choices:q.querySelector('.c').value.split(','),answer_index:+q.querySelector('.a').value}));
await api('/api/quizzes','POST',{title:document.getElementById('title').value,questions});load()}catch(e){msg(e.message)}};
async function load(){const zs=await api('/api/quizzes');const l=document.getElementById('list');l.innerHTML='';
for(const z of zs){const d=document.createElement('div');d.className='card';
d.innerHTML='<b>'+esc(z.title)+'</b> <small>'+z.questions.length+' questions, '+z.attempts+' attempts, avg '+z.average_percent+'%</small>';
const box=document.createElement('div');box.innerHTML=z.questions.map((q,i)=>'<div class="q"><div>'+esc(q.prompt)+'</div>'+
q.choices.map((c,ci)=>'<label style="display:block"><input type="radio" name="q'+z.id+'_'+i+'" value="'+ci+'" style="width:auto"> '+esc(c)+'</label>').join('')+'</div>').join('');
const b=document.createElement('button');b.textContent='Submit answers';
b.onclick=async()=>{try{msg();const answers=z.questions.map((q,i)=>{const el=document.querySelector('input[name="q'+z.id+'_'+i+'"]:checked');return el?+el.value:-1});
const r=await api('/api/quizzes/'+z.id+'/attempts','POST',{answers});msg('Score: '+r.score+'/'+r.total+' ('+r.percent+'%)');load()}catch(e){msg(e.message)}};
const del=document.createElement('button');del.className='alt';del.textContent='Delete';
del.onclick=async()=>{try{await api('/api/quizzes/'+z.id,'DELETE');load()}catch(e){msg(e.message)}};
d.appendChild(box);d.appendChild(b);d.appendChild(del);l.appendChild(d)}}
load();</script></body></html>"""
