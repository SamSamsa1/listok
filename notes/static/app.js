'use strict';
const $ = id => document.getElementById(id);
const token = localStorage.getItem('notesKey') ||
  Array.from(crypto.getRandomValues(new Uint8Array(16)), x => x.toString(16).padStart(2,'0')).join('');
localStorage.setItem('notesKey',token);
let category=null, pinned=false, page=1, revision=0, editing=null, categories=[];
async function request(path,method='GET',data){
  const headers={Authorization:'Bearer '+token};
  if(data) headers['Content-Type']='application/json';
  const res=await fetch('/api/'+path,{method,headers,body:JSON.stringify(data)});
  if(res.status===204) return;
  const json=await res.json();
  if(!res.ok) throw new Error(json.error || 'Ошибка '+res.status);
  return json;
}
function el(tag,text,cls=''){
  const node=document.createElement(tag);
  node.textContent=text;node.className=cls;return node;
}
function report(err){
  const alert=document.querySelector('dialog[open] [role=alert]');
  if(alert) alert.textContent=err.message;
  else {$('status').className='error';$('status').textContent=err.message;}
}
function select(cat=null,pin=false){
  category=cat;pinned=pin;page=1;$('query').value='';refresh();
}
function menu(){
  $('categories').replaceChildren();
  $('cat').replaceChildren(new Option('Без категории',''));
  $('all').classList.toggle('selected',!category&&!pinned);
  $('pins').classList.toggle('selected',pinned);
  for(const c of categories){
    const row=el('div','','catrow'), btn=el('button',c.name,category===c.id?'selected':'');
    btn.onclick=()=>select(c.id);
    const del=el('button','×','delete');del.setAttribute('aria-label','Удалить категорию '+c.name);
    del.onclick=async()=>{
      if(!confirm('Удалить категорию «'+c.name+'»?')) return;
      try{await request('categories/'+c.id,'DELETE');select();}catch(e){report(e);}
    };
    row.append(btn,del);$('categories').append(row);
    $('cat').add(new Option(c.name,c.id));
  }
}
function card(note){
  const btn=el('button','','card'), meta=el('div','','meta');
  meta.append(el('span',note.category||'Без категории'));
  if(note.pinned) meta.append(el('span','★ Закреплено'));
  const date=new Date(note.updated_at).toLocaleString('ru-RU',{dateStyle:'medium',timeStyle:'short'});
  btn.append(meta,el('strong',note.title),el('span',note.body,'excerpt'),el('span',date,'date'));
  btn.onclick=()=>edit(note);
  return btn;
}
async function refresh(){
  const rev=++revision, q=$('query').value.trim();
  const params=new URLSearchParams({page,per_page:6,q});
  if(category) params.set('category_id',category);
  if(pinned) params.set('pinned','true');
  try{
    const [cats,notes]=await Promise.all([request('categories'),request('notes?'+params)]);
    if(rev!==revision)return;
    if(page>1&&page>notes.pages){page=Math.max(notes.pages,1);return refresh();}
    categories=cats.items;menu();
    $('heading').textContent=pinned?'Закреплённые':categories.find(c=>c.id===category)?.name||'Все заметки';
    $('status').className='';$('status').textContent='Найдено записей: '+notes.total;
    $('items').replaceChildren(...notes.items.map(card));
    $('empty').hidden=!!notes.total;
    const filtered=!!(pinned||q||category);
    $('empty').querySelector('h2').textContent=filtered?'Ничего не найдено':'Здесь пока пусто';
    $('empty').querySelector('p').textContent=filtered?'Измените запрос или выберите другую категорию.':'Запишите идею или план на сегодня.';
    $('demo').hidden=filtered;
    $('pager').hidden=notes.pages<=1;$('current').textContent=page+' из '+notes.pages;
    $('prev').disabled=page===1;$('next').disabled=page>=notes.pages;
  }catch(e){if(rev===revision)report(e);}
}
function edit(note){
  editing=note?.id;
  $('editorTitle').textContent=editing?'Изменить заметку':'Новая заметка';
  $('title').value=note?.title||'';$('body').value=note?.body||'';
  $('cat').value=(note?note.category_id:category)||'';
  $('pin').checked=note?.pinned??pinned;
  $('remove').hidden=!editing;
  $('editor').querySelector('[role=alert]').textContent='';
  $('editor').showModal();
}
$('all').onclick=()=>select();$('pins').onclick=()=>select(null,true);
$('prev').onclick=()=>{page--;refresh();};$('next').onclick=()=>{page++;refresh();};
$('query').oninput=()=>{page=1;refresh();};
$('newNote').onclick=$('start').onclick=()=>edit();
$('newCat').onclick=()=>{
  $('name').value='';$('categoryDialog').querySelector('[role=alert]').textContent='';
  $('categoryDialog').showModal();
};
for(const btn of document.querySelectorAll('[data-close]')) btn.onclick=()=>btn.closest('dialog').close();
$('noteForm').onsubmit=async ev=>{
  ev.preventDefault();const button=ev.submitter;if(button)button.disabled=true;
  const data={title:$('title').value,body:$('body').value,pinned:$('pin').checked,category_id:Number($('cat').value)||null};
  try{
    await request(editing?'notes/'+editing:'notes',editing?'PATCH':'POST',data);
    $('editor').close();select(data.category_id);
  }catch(e){report(e);}finally{if(button)button.disabled=false;}
};
$('remove').onclick=async()=>{
  if(!confirm('Удалить заметку?'))return;
  try{await request('notes/'+editing,'DELETE');$('editor').close();refresh();}catch(e){report(e);}
};
$('categoryForm').onsubmit=async ev=>{
  ev.preventDefault();
  try{const c=await request('categories','POST',{name:$('name').value});$('categoryDialog').close();select(c.id);}
  catch(e){report(e);}
};
$('demo').onclick=async()=>{
  $('demo').disabled=true;
  try{
    for(const [name,title,body,pin] of [
      ['Практика','План защиты','Показать создание заметки, поиск по категории и проверку API в Postman.',true],
      ['Учёба','Формула для отчёта','Ускорение равно времени исходного алгоритма, делённому на время оптимизированного.',false],
      ['Практика','Что проверить в API','Пустой заголовок, повтор категории и запрос удалённой записи.',false],
      ['Идеи','Следующая версия','Добавить экспорт заметок в Markdown и сортировку по дате.',false]]){
      let c=categories.find(x=>x.name.toLowerCase()===name.toLowerCase());
      if(!c){c=await request('categories','POST',{name});categories.push(c);}
      await request('notes','POST',{title,body,pinned:pin,category_id:c.id});
    }
    await refresh();
  }catch(e){await refresh();report(e);}finally{$('demo').disabled=false;}
};
refresh();
