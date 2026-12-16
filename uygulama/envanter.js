'use strict';
const $=id=>document.getElementById(id);
const h=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num=value=>Number(value).toLocaleString('tr-TR',{maximumFractionDigits:3});
const lower=value=>String(value).toLocaleLowerCase('tr-TR').replaceAll('ı','i');
const match=(query,...parts)=>lower(parts.join(' ')).includes(lower(query.trim()));
const pages={map:'Atölye Haritası',overview:'Genel Bakış',materials:'Malzemeler',stock:'Stok Görünümü',ledger:'Giriş / Çıkış',tree:'Malzeme Ağacı',reports:'SQL Raporları'};
const labels={S1:'Kullanılabilir stok',S2:'Hesap ve birim',S3:'Takım üyeleri',S4:'Transferler',S5:'Kritik stok'};
const route=()=>location.hash.slice(1)||'map';
const pageName=()=>route()==='view'?'stock':Object.hasOwn(labels,route())?'reports':Object.hasOwn(pages,route())?route():'map';
let data,selected=null,zoom=1,pan=[0,0],version=0,refreshId=0,timer;
const dialog=$('modal');
async function request(url,options){
 const res=await fetch(url,options);
 const result=await res.json();
 if(!res.ok)throw Error(result.error||'İstek tamamlanamadı.');
 return result;
}
function announce(text){
 clearTimeout(timer);$('toast').textContent=text;$('toast').hidden=false;
 timer=setTimeout(()=>$('toast').hidden=true,4000);
}
function openModal(title,body){
 $('dialogName').textContent=title;$('content').innerHTML=body;
 if(!dialog.open)dialog.showModal();
}
function go(id){
 dialog.close();
 if(id===route())render();else location.hash=id;
}
function table(headers,rows){
 if(!rows.length)return '<p class="empty">Eşleşen kayıt yok.</p>';
 return '<div class="table-wrap"><table><thead><tr>'+headers.map(c=>'<th>'+h(c)+'</th>').join('')+'</tr></thead><tbody>'+
 rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
const itemLink=code=>'<button class="link" data-item="'+h(code)+'">'+h(data.catalog.get(code).name)+'</button>';
const badge=(txt,bad=false)=>'<span class="badge '+(bad?'critical':'good')+'">'+h(txt)+'</span>';
const sqlBox=sql=>'<details><summary>SQL sorgusunu göster</summary><pre id="sql">'+h(sql)+'</pre></details>';
const canMove=row=>data.stock.some(dest=>dest.code===row.code&&dest.id!==row.id);
const moveButton=row=>canMove(row)?'<button class="compact" data-transfer="'+row.id+'">Aktar</button>':'';
function decode(raw){
 const locations=raw.locations.map(([id,parent,code,name])=>({id,parent,code,name}));
 const places=new Map(locations.map(l=>[l.code,l.name]));
 const stock=raw.stock.map(([id,code,name,account,place,unit,qty,held,free])=>({
  id,code,name,account,place,location:places.get(place)||place,unit,qty:+qty,held:+held,free:+free
 }));
 const items=raw.items.map(([code,name,category,unit,min])=>{
  const slots=stock.filter(s=>s.code===code);
  const free=slots.reduce((a,b)=>a+Math.round(b.free*1000),0)/1000;
  return {code,name,category,unit,min:+min,slots,free,low:free<+min};
 });
 return {locations,stock,items,ledger:raw.ledger,catalog:new Map(items.map(i=>[i.code,i])),critical:items.filter(i=>i.low)};
}
function menu(){
 const counts={materials:data.items.length,stock:data.stock.length,ledger:data.ledger.length,reports:5};
 $('nav').innerHTML=Object.entries(pages).map(([id,label])=>'<button data-go="'+id+'" '+(id===pageName()?'aria-current="page"':'')+'>'+label+
  (counts[id]?'<span>'+counts[id]+'</span>':'')+'</button>').join('');
 $('alert').hidden=false;$('alert').textContent=data.critical.length+' kritik stok';
}
async function refresh(){
 const id=++refreshId;
 $('refresh').disabled=true;
 try{
  const next=decode(await request('/api/inventory'));
  if(id!==refreshId)return;
  data=next;
  $('connection').textContent='SQL Server bağlı';$('connection').classList.add('online');
  await render();
 }catch(e){
  if(id!==refreshId)return;
  $('error').textContent='Stoklar yüklenemedi. '+e.message;$('error').hidden=false;
  $('connection').textContent='Bağlantı yok';$('connection').classList.remove('online');
  $('view').replaceChildren();data=null;
 }finally{if(id===refreshId)$('refresh').disabled=false}
}
function drawMap(){
 const places=data.locations.filter(l=>l.parent!==null);
 const root=data.locations.find(l=>l.parent===null);
 const active=places.find(l=>l.id===selected);
 const stock=active?data.stock.filter(r=>r.place===active.code):data.stock;
 const pts=places.map((l,i)=>{
  const angle=-Math.PI/2+i*2*Math.PI/places.length;
  return {...l,x:50+Math.cos(angle)*36,y:50+Math.sin(angle)*33,slots:data.stock.filter(s=>s.place===l.code)};
 });
 const heading=active?.name||root?.name||'Atölye';
 const rows=stock.map(r=>`<button class="item" data-item="${h(r.code)}">
  <span><b>${h(r.name)}</b><p>${h(active?r.code:r.location)} · ${h(r.account)}</p></span>
  <span class="num"><b>${num(r.free)} ${h(r.unit)}</b><p>${num(r.qty)} toplam · ${num(r.held)} ayrılmış</p></span></button>`).join('');
 $('view').innerHTML=`<div class="panel mapbar between">
  <div class="toolbar"><button class="crumb" data-place="0">Atölye</button>${active?' / '+h(active.name):''}</div>
  <small>${places.length} konum · ${data.stock.length} stok kaydı</small>
  <div class="toolbar"><button aria-label="Uzaklaştır" data-zoom="-1">−</button><span id="zoom"></span><button aria-label="Yakınlaştır" data-zoom="1">+</button><button data-zoom="0">Sığdır</button></div>
 </div>
 <div class="grid"><section class="panel stage"><div class="world" id="world"><div id="orbit" class="orbit">
  <svg aria-hidden="true">${pts.map(l=>`<line x1="50%" y1="50%" x2="${l.x}%" y2="${l.y}%" stroke="var(--accent)" opacity=".58" stroke-width="2"/>`).join('')}</svg>
  <button data-place="0" class="node core" style="left:50%;top:50%"><b>${h(root?.name||'Atölye')}</b><small>${places.length} konum</small></button>
  ${pts.map(l=>`<button class="node ${l.id===selected?'active':''}" aria-pressed="${l.id===selected}" data-place="${l.id}" style="left:${l.x}%;top:${l.y}%"><b>${h(l.name)}</b><small>${new Set(l.slots.map(r=>r.code)).size} malzeme</small></button>`).join('')}
 </div></div><div class="hint">Stokları görmek için bir konum seçin.</div></section>
 <section class="panel details"><div class="between"><div><small>Konum stokları</small><h2>${h(heading)}</h2></div><button class="compact" data-go="stock">Tüm stoklar ↗</button></div>
 <div><small>Kullanılabilir miktar</small>${rows||'<p class="empty">Bu konum boş.</p>'}</div>
 <button class="primary" ${active&&!stock.some(canMove)?'disabled title="Aynı malzeme için başka bir stok kaydı yok."':''} data-transfer="${stock.find(canMove)?.id||''}">Stok transferi</button></section></div>`;
 const world=$('world');let drag;
 world.onpointerdown=e=>{
  if(e.target.closest('button')||zoom<=1)return;
  drag=[e.clientX-pan[0],e.clientY-pan[1]];world.setPointerCapture(e.pointerId);
 };
 world.onpointermove=e=>{if(drag){pan=[e.clientX-drag[0],e.clientY-drag[1]];transform()}};
 world.onlostpointercapture=()=>drag=null;
 transform();
}
function transform(){
 $('world').classList.toggle('zoomed',zoom>1);
 pan=pan.map((n,i)=>{const limit=Math.max(0,(zoom-1)*[$('world').clientWidth,$('world').clientHeight][i]/2);return Math.max(-limit,Math.min(n,limit))});
 $('orbit').style.transform=`translate(${pan[0]}px,${pan[1]}px) scale(${zoom})`;
 $('zoom').textContent=Math.round(100*zoom)+'%';
}
function overview(){
 const measures=[['Katalog kartı',data.items.length,'materials'],['Stok kaydı',data.stock.length,'stock'],['Kritik malzeme',data.critical.length,'S5']];
 return `<div class="stats">${measures.map(([label,n,key])=>`<button class="stat" data-go="${key}"><span>${label} ↗</span><strong>${n}</strong></button>`).join('')}</div>
 <div class="grid"><section class="panel"><div class="between"><h2>Konumlar</h2><button class="compact" data-go="map">Haritayı aç</button></div>
 ${data.locations.filter(l=>l.parent!==null).map(l=>{
  const count=data.stock.filter(r=>r.place===l.code).length;
  return `<button class="item" data-place="${l.id}"><span><b>${h(l.name)}</b><div class="rule"><i style="width:${100*count/Math.max(1,data.stock.length)}%"></i></div></span>${count} stok kaydı</button>`;
 }).join('')}</section>
 <section class="panel"><h2>Eksik malzemeler</h2>${data.critical.map(i=>`<button class="item" data-item="${h(i.code)}"><span>${h(i.name)}</span>${badge(num(i.min-i.free)+' '+i.unit+' eksik',true)}</button>`).join('')||'<p>Kritik stok yok.</p>'}</section></div>
 <section class="panel"><div class="between"><h2>Son hareketler</h2><button class="compact" data-go="ledger">Tümünü gör</button></div>${ledger(data.ledger.slice(0,4))}</section>`;
}
function ledger(entries){
 return table(['Belge','Tarih','Tür','Malzeme','Kaynak','Hedef','Miktar'],entries.map(([doc,date,type,code,name,from,to,qty,unit])=>
  [h(doc),new Date(date).toLocaleDateString('tr-TR'),type==='TRANSFER'?'Transfer':'Açılış',itemLink(code),h(from||'—'),h(to||'—'),num(qty)+' '+h(unit)]));
}
function balances(list){
 return table(['Malzeme','Hesap','Konum','Stok','Ayrılan','Kullanılabilir','İşlem'],list.map(r=>
  [itemLink(r.code),h(r.account),h(r.location),num(r.qty),num(r.held),'<b>'+num(r.free)+' '+h(r.unit)+'</b>',moveButton(r)]));
}
function listPage(section){
 const materials=section==='materials',isStock=section==='stock';
 const options=materials?['Tüm durumlar','Stokta','Kritik','Stok kaydı yok']:isStock?['Tüm konumlar',...new Set(data.stock.map(r=>r.location))]:['Tüm hareketler','Transfer','Açılış'];
 $('view').innerHTML=`<section class="panel"><div class="toolbar"><input type="search" aria-label="Listede ara" id="filter" placeholder="Ad veya kod ara…">
 <select aria-label="Filtrele" id="scope">${options.map(o=>'<option>'+h(o)+'</option>').join('')}</select>
 ${isStock?'<button data-go="view">SQL görünümü</button>':''}
 <button class="primary" data-transfer>＋ Stok transferi</button></div><div id="listing"></div></section>`;
 const update=()=>{
  const q=$('filter').value,index=$('scope').selectedIndex;
  let html;
  if(materials){
   const items=data.items.filter(i=>match(q,i.name,i.code,i.category)&&[true,i.free>0,i.low,!i.slots.length][index]);
   html=table(['Malzeme','Kod','Kategori','Alt eşik','Kullanılabilir','Durum'],items.map(i=>[itemLink(i.code),h(i.code),h(i.category),num(i.min),num(i.free)+' '+h(i.unit),i.low?badge('Kritik',true):i.slots.length?badge('Stokta'):'Stok kaydı yok']));
  }else if(isStock){
   html=balances(data.stock.filter(r=>match(q,r.name,r.code,r.location,r.account)&&(!index||r.location===options[index])));
  }else{
   html=ledger(data.ledger.filter(r=>match(q,...r)&&(!index||r[2]===(index===1?'TRANSFER':'OPENING_BALANCE'))));
  }
  $('listing').innerHTML=html;
 };
 $('filter').oninput=update;$('scope').onchange=update;update();
}
function item(code){
 const i=data.catalog.get(code);
 openModal(i.name,`<p>${h(code)} · ${h(i.category)}</p><h3 style="margin:20px 0 10px">Kullanılabilir stok</h3>
 <div class="between"><h2>${num(i.free)} ${h(i.unit)}</h2>${badge('Alt eşik '+num(i.min)+' '+i.unit,i.low)}</div>
 ${i.slots.map(r=>`<div class="item"><span><b>${h(r.location)}</b><p>${h(r.account)} · ${num(r.qty)} toplam · ${num(r.held)} ayrılmış</p></span><b>${num(r.free)} ${h(r.unit)}</b>${moveButton(r)}</div>`).join('')||'<p class="empty">Bu malzemenin stok kaydı yok.</p>'}
 ${i.low?'<p class="error">'+num(i.min-i.free)+' '+h(i.unit)+' eksik</p>':''}`);
}
function search(){
 openModal('Her yerde ara','<input id="query" type="search" placeholder="Malzeme, konum veya bölüm…" aria-label="Her yerde ara"><div id="matches"></div>');
 const q=$('query');
 const pool=[...Object.entries(pages).map(([id,title])=>['go',id,title,'Bölüm']),
 ...data.locations.map(l=>['place',l.id,l.name,l.code]),
 ...data.items.map(i=>['item',i.code,i.name,i.code]),...Object.entries(labels).map(([id,title])=>['go',id,title,id])];
 q.oninput=()=>{$('matches').innerHTML=pool.filter(([,id,title,tag])=>match(q.value,title,tag,id)).map(([action,id,title,tag])=>
  `<button class="item" data-${action}="${h(id)}"><span>${h(title)}</span><small>${h(tag)}</small></button>`).join('')||'<p>Eşleşme bulunamadı.</p>'};
 q.onkeydown=e=>{if(e.key==='Enter')$('matches').querySelector('button')?.click()};
 q.focus();q.oninput();
}
function transfer(id){
 const sources=data.stock.filter(canMove);
 if(!sources.length){openModal('Stok transferi','<p>Transfer için aynı malzemeye ait iki stok kaydı gerekiyor.</p>');return}
 openModal('Stok transferi',`<form id="transfer">
 <label>Kaynak stok kaydı<select id="source" required></select></label>
 <label>Hedef stok kaydı<select id="target" required></select></label>
 <div class="row"><label>Miktar<input id="quantity" type="number" min="0.001" step="0.001" required value="1"></label>
 <label>Belge numarası<input id="document" maxlength="60" required placeholder="SUNUM-TR-001"></label></div>
 <div id="summary" class="panel"></div><p role="alert" hidden class="error" id="message"></p>
 <button id="submit" class="primary">Transferi kaydet</button></form>`);
 const row=key=>sources.find(r=>r.id===Number($(key).value));
 const option=r=>new Option(r.name+' · '+r.location+' / '+r.account,r.id);
 $('source').replaceChildren(...sources.map(option));
 if(sources.some(r=>r.id===id))$('source').value=id;
 const preview=()=>{
  const from=row('source'),to=row('target'),amount=Number($('quantity').value);
  const valid=amount>0&&amount<=from.free&&(from.unit!=='adet'||Number.isInteger(amount));
  $('summary').innerHTML='<b>'+num(from.free)+' '+h(from.unit)+' kullanılabilir</b>'+
   (valid?`<p>${h(from.location)}  ${num(from.qty)} → ${num(from.qty-amount)}</p><p>${h(to.location)}  ${num(to.qty)} → ${num(to.qty+amount)}</p>`:'');
  $('message').hidden=true;
 };
 const choose=()=>{
  const from=row('source');
  $('target').replaceChildren(...sources.filter(r=>r.code===from.code&&r.id!==from.id).map(option));
  $('quantity').step=$('quantity').min=from.unit==='adet'?'1':'0.001';
  preview();
 };
 $('source').onchange=choose;$('target').onchange=preview;$('quantity').oninput=preview;choose();
 const form=$('transfer'),button=$('submit'),error=$('message');
 form.onsubmit=async event=>{
  event.preventDefault();if(button.disabled)return;
  const payload={source:row('source').id,target:row('target').id,quantity:$('quantity').value,document:$('document').value.trim()};
  if(!payload.document){error.textContent='Belge numarası girin.';error.hidden=false;return}
  button.disabled=true;
  try{
   await request('/api/transfer',{method:'POST',headers:{'Content-Type':'application/json','X-VTYS-Request':'1'},body:JSON.stringify(payload)});
   if(form.isConnected)dialog.close();
   announce('Transfer kaydedildi · '+payload.document);await refresh();
  }catch(e){error.textContent=e.message;error.hidden=false}
  finally{button.disabled=false}
 };
}
async function report(id,token){
 const tree=id==='tree',qid=Object.hasOwn(labels,id)?id:'S1';
 const view=id==='view';
 const r=await request(tree?'/api/tree':view?'/api/stock':'/api/report?id='+qid);
 if(token!==version)return;
 const result=r.results[0];
 const body=tree?table(['Düzey','Malzeme','Kod','Üst başına miktar'],result.rows.map(([depth,node,code,name,amount])=>
  [depth,'<div style="padding-left:'+Math.min(depth*24,180)+'px">'+(depth?'└　':'')+itemLink(code)+'</div>',h(code),num(amount)])):
  table(result.columns,result.rows.map(row=>row.map(h)));
 const tabs=Object.entries(labels).map(([key,label])=>`<button data-go="${key}" data-id="${key}" aria-pressed="${key===qid}">${key} · ${label}</button>`).join('');
 $('view').innerHTML=(tree?'':view?'<div class="tabs"><button data-go="stock">← Stok listesine dön</button></div>':'<div class="tabs" id="tabs">'+tabs+'</div>')+
  `<section class="panel" id="report" data-loaded="${tree||view?id:qid}"><div class="between"><h2>${tree?'Üst sistem ve bileşenler':h(r.title)}</h2>${badge(result.rows.length+' kayıt')}</div>
  <p>${tree?'Miktarlar, bir üst bileşen için gereken sayıyı gösterir.':view?'Her konumdaki toplam stoktan ayrılan miktar düşülür.':h(r.purpose)}</p>
  <div id="results">${body}</div>${sqlBox(r.sql)}</section>`;
}
async function render(){
 if(!data)return;
 const token=++version,section=pageName();menu();
 $('heading').textContent=pages[section];$('error').hidden=true;
 if(section==='map')drawMap();
 else if(section==='overview')$('view').innerHTML=overview();
 else if(route()!=='view'&&['materials','stock','ledger'].includes(section))listPage(section);
 else{
  $('view').innerHTML='<p>Sorgu çalışıyor…</p>';
  try{await report(route(),token)}
  catch(e){if(token===version){$('view').replaceChildren();$('error').textContent=e.message;$('error').hidden=false}}
 }
}
function theme(dark){
 document.documentElement.dataset.theme=dark?'dark':'light';
 $('theme').textContent=dark?'☀ Açık':'☾ Koyu';
 try{localStorage.setItem('env19.theme',dark?'dark':'light')}catch{}
}
$('theme').onclick=()=>theme(document.documentElement.dataset.theme!=='dark');
$('refresh').onclick=refresh;
document.addEventListener('click',event=>{
 const b=event.target.closest('button');
 if(!b)return;
 if(b.classList.contains('close')){dialog.close();return}
 if(!data)return;
 const d=b.dataset;
 if(d.go)go(d.go);
 else if(b.id==='search')search();
 else if(d.place){
  selected=Number(d.place)||null;
  const reveal=selected&&pageName()==='map'&&matchMedia('(max-width:740px)').matches;
  go('map');
  if(reveal)document.querySelector('.details').scrollIntoView({block:'nearest'});
 }
 else if(d.item)item(d.item);
 else if('transfer' in d)transfer(Number(d.transfer));
 else if(d.zoom){zoom=d.zoom==='0'?1:Math.max(.8,Math.min(1.8,zoom+Number(d.zoom)*.2));transform()}
});
window.addEventListener('hashchange',()=>{dialog.close();render();window.scrollTo(0,0)});
window.addEventListener('keydown',e=>{
 if(data&&!dialog.open&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();search()}
});
let dark=false;
try{dark=localStorage.getItem('env19.theme')==='dark'}catch{}
theme(dark);refresh();
