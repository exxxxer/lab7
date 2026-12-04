"""Небольшая страница для демонстрации очереди, polling и WebSocket."""

HTML = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>FastAPI Async Lab — демонстрация</title>
<style>body{font-family:Arial,sans-serif;max-width:850px;margin:40px auto;background:#f7f9fc;color:#17233a}
pre{white-space:pre-wrap;background:#101b2c;color:#bce6cf;padding:18px;border-radius:8px;max-height:450px;overflow:auto}
button{padding:10px 16px;margin-right:8px;cursor:pointer} input{padding:10px;width:220px}h1{font-size:23px}
small{color:#52657e}.card{background:white;border:1px solid #d5deed;border-radius:8px;padding:22px;margin-top:18px}
</style></head><body><h1>ЛР №7 — FastAPI: WebSocket и очередь задач</h1>
<p>Демонстрационная страница к Swagger UI <a href="/docs">/docs</a>.</p>
<div class="card"><label>Название задачи <input id="name" value="test"></label>
<button onclick="start()">Создать задачу и подключить WebSocket</button>
<button onclick="three()">Создать 3 задачи (проверка очереди)</button>
<p id="status">Статус: не запущена</p></div>
<div class="card"><b>Сообщения от API / WebSocket:</b><pre id="log">Здесь появятся ответы сервера</pre></div>
<script>
function log(m){let e=document.getElementById('log');if(e.textContent.startsWith('Здесь'))e.textContent='';
e.textContent += m+'\\n';e.scrollTop=e.scrollHeight}
async function create(name){let r=await fetch('/tasks/process',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name})});
if(!r.ok)throw Error(await r.text());return (await r.json()).task_id}
function watch(id){let ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/ws/task/'+id);
ws.onopen=()=>log('WebSocket подключён: '+id);ws.onmessage=e=>{let v=JSON.parse(e.data);log(id.slice(0,8)+' '+JSON.stringify(v));document.getElementById('status').textContent='Статус: '+v.status+(v.result?' | '+JSON.stringify(v.result):'')};
ws.onclose=()=>log('WebSocket закрыт: '+id);ws.onerror=()=>log('WebSocket ошибка: '+id)}
async function start(){try{let id=await create(document.getElementById('name').value);log('POST /tasks/process -> task_id='+id);watch(id)}catch(e){log('Ошибка: '+e.message)}}
async function three(){try{for(let i=1;i<=3;i++){let id=await create('queue-'+i);log('Задача '+i+' поставлена в очередь: '+id);watch(id)}}catch(e){log('Ошибка: '+e.message)}}
</script></body></html>"""
