'use strict';
const $=s=>document.getElementById(s), all=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icons={
menu:'M3 6h18M3 12h18M3 18h18',search:'M20.5 20.5l-5-5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0Z',
spark:'M10 4l1.3 5.1a3 3 0 0 0 2.1 2.1L18 12.5l-4.6 1.3a3 3 0 0 0-2.1 2.1L10 21l-1.4-5.1a3 3 0 0 0-2.1-2.1L2 12.5l4.5-1.3a3 3 0 0 0 2.1-2.1L10 4Zm8-2v6m-3-3h6m-1 11v4m-2-2h4',
help:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM9 9a3 3 0 1 1 5 2.2c-1.2.9-2 1.3-2 2.8m0 3h.01',
folder:'M3 5a1 1 0 0 1 1-1h5l2.5 3H20a1.5 1.5 0 0 1 1.5 1.5v10A1.5 1.5 0 0 1 20 20H4a1.5 1.5 0 0 1-1.5-1.5V5ZM3 10h18',
plus:'M2 5a1 1 0 0 1 1-1h6l2.5 3H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2ZM12 10.5v6m-3-3h6',
disk:'M3 14 5.5 5h13L21 14M4 13h16a1.5 1.5 0 0 1 1.5 1.5v4A1.5 1.5 0 0 1 20 20H4a1.5 1.5 0 0 1-1.5-1.5v-4A1.5 1.5 0 0 1 4 13ZM6 16.5h.1m3.4 0h.1',
wave:'M2 10v4m4-8v12m4-15v18m4-14v10m4-12v14m4-9v4',
grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
heart:'M20.4 5.6c-2.1-2.2-5.6-2.2-7.7 0l-.7.7-.7-.7a5.5 5.5 0 0 0-7.7 7.8l.7.7L12 21l7.7-6.9.7-.7a5.5 5.5 0 0 0 0-7.8Z',
clock:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 6v6l4 2',
walk:'M16 4a1.8 1.8 0 1 1-3.6 0A1.8 1.8 0 0 1 16 4ZM5 13l1.5-4L11 7l3 1 2 4 3 1M11.5 7.5 10 14l5 3v5M10 14l-2 5-4 2',
mic:'M9 5a3 3 0 0 1 6 0v7a3 3 0 1 1-6 0ZM5 10v2a7 7 0 0 0 14 0v-2m-7 9v3',
pulse:'M2 12h5l3-9 4 18 3-9h5',
swords:'m3 3 4 1 12 12-3 3L4 7 3 3Zm12 17 5-5m-2 3 3 3M14 9l5-5 2-1-1 4-4 4M9 14l-4 4m-1-3 5 5m-3-2-3 3',
screen:'M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Zm8 14v3m-4 0h8M8 9l2 2-2 2m5 0h3',
smile:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM8 14q4 6 8 0M8.5 9h.01m7 0h.01',
rocket:'M8 13Q11 3 21 3q0 10-10 13Zm-1-1-4-1 3-4h5m2 10 1 4 4-3v-6M7 17q-3 0-4 4 4-1 4-4ZM17 8.5a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0Z',
mountain:'M2 20 10 4l5.5 10 2.5-5 5 11H2Zm5-9 3 2 2-3 3 2',
paw:'M8 20c-4 0-4-4-1-6l3-3a3 3 0 0 1 4 0l3 3c3 2 3 6-1 6-2 0-3-1-4-1s-2 1-4 1ZM6 9a2 2.5 0 1 1-4 0 2 2.5 0 0 1 4 0ZM11 5a2 2.5 0 1 1-4 0 2 2.5 0 0 1 4 0ZM17 5a2 2.5 0 1 1-4 0 2 2.5 0 0 1 4 0ZM22 9a2 2.5 0 1 1-4 0 2 2.5 0 0 1 4 0Z',
music:'M9 18a3 2.5 0 1 1-6 0 3 2.5 0 0 1 6 0Zm0 0V5l11-2v13m0 0a3 2.5 0 1 1-6 0 3 2.5 0 0 1 6 0ZM9 9l11-2',
sort:'M3 6h12M3 11h9m-9 5h5M17 9v12m-4-4 4 4 4-4',
filter:'M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0Zm6 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z',
down:'m6 9 6 6 6-6',right:'m9 5 7 7-7 7',left:'m15 5-7 7 7 7',x:'m6 6 12 12M6 18 18 6',
play:'M7 4.9a1 1 0 0 1 1.5-.87l11 7.1a1 1 0 0 1 0 1.74l-11 7.1a1 1 0 0 1-1.5-.87Z',pause:'M6 5h4v14H6zM14 5h4v14h-4z',
download:'M12 3v12m-5-5 5 5 5-5M3 15v4a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-4',
back:'M4 5h2v14H4zM19 5 8 12l11 7z',forward:'M18 5h2v14h-2zM5 5l11 7-11 7z',
loop:'m15 2 4 4-4 4M4 13v-3a4 4 0 0 1 4-4h11m-10 8-4 4 4 4m11-11v3a4 4 0 0 1-4 4H5',
volume:'M3 9h4l5-4v14l-5-4H3ZM16 8a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14',
mute:'M3 9h4l5-4v14l-5-4H3Zm13 0 6 6m0-6-6 6',
copy:'M9 9h12v12H9zM15 6V3H3v12h3',check:'m5 12 4 4L20 5',
refresh:'M3 4v6h6m12 10v-6h-6M3 10a9 9 0 0 1 17-2M21 14a9 9 0 0 1-17 2'
};
function ic(k,n=18,filled=false){const f=filled||['play','pause','back','forward'].includes(k);return '<svg width="'+n+'" height="'+n+'" viewBox="0 0 24 24" aria-hidden="true" fill="'+(f?'currentColor':'none')+'" stroke="currentColor" stroke-width="'+(f?1:1.75)+'" stroke-linecap="round" stroke-linejoin="round"><path d="'+icons[k]+'"/></svg>'}
all('[data-i]').forEach(e=>e.outerHTML=ic(e.dataset.i,e.dataset.s||18));
const fmt=n=>n.toLocaleString('en-US'),clock=n=>!Number.isFinite(n)?'--:--':String(Math.floor(n/60)).padStart(2,'0')+':'+String(Math.floor(n%60)).padStart(2,'0');
const lengthText=n=>n>0&&n<10?n.toFixed(n<1?2:1)+' s':clock(n);
function select(id,entries,value,icon=''){
 const label=entries.find(([k])=>String(k)===String(value))?.[1]||entries[0][1];
 return '<label class="sel '+(String(value)!==String(entries[0][0])?'changed':'')+'">'+(icon?ic(icon,15):'')+'<span>'+esc(label)+'</span>'+ic('down',13)+'<select id="'+id+'" aria-label="'+esc(entries[0][1])+'">'+entries.map(([k,v])=>'<option value="'+esc(k)+'" '+(String(k)===String(value)?'selected':'')+'>'+esc(v)+'</option>').join('')+'</select></label>'
}
let current=null,version=0,noticeTimer,playing=false;
const audio=new Audio();audio.preload='metadata';audio.volume=.72;
function toast(s){clearTimeout(noticeTimer);$('toast').textContent=s;$('toast').hidden=false;noticeTimer=setTimeout(()=>$('toast').hidden=true,3500)}
function dialog(title,body){$('modalTitle').textContent=title;$('modalBody').innerHTML=body;if(!$('modal').open)$('modal').showModal()}
function closeModal(){$('modal').close()}
$('close').onclick=closeModal;$('modal').onclick=e=>{if(e.target===$('modal')){const b=e.target.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)closeModal()}};
function heart(x){return ic('heart',18,stars.has(x.id))}
function mini(act,title,icon,extra=''){return '<button data-act="'+act+'" class="mini '+extra+'" aria-label="'+title+'" title="'+title+'">'+icon+'</button>'}
function paint(x,canvas,progress=0){
 if(!canvas||!canvas.offsetWidth)return;
 const w=canvas.offsetWidth,h=canvas.offsetHeight,ratio=Math.max(1,window.devicePixelRatio||1);
 canvas.width=w*ratio;canvas.height=h*ratio;
 const c=canvas.getContext('2d');c.scale(ratio,ratio);
 if(!x.wave){c.fillStyle='#888b95';c.font='12px sans-serif';c.textAlign='center';c.fillText('点击试听',w/2,h/2+4);return}
 const raw=atob(x.wave),count=Math.min(144,Math.floor(w/3)),step=w/count;
 for(let i=0;i<count;i++){
  let p=0;
  for(let j=Math.floor(i*144/count);j<Math.floor((i+1)*144/count);j++)p=Math.max(p,(raw.charCodeAt(j>>1)>>(j%2?0:4))&15);
  const a=Math.max(2,Math.round((h-2)*p/15));
  c.fillStyle=i/count<progress?'#ff854d':x===current?'#a99b94':'#818792';
  c.fillRect(i*step,(h-a)/2,Math.max(1.3,step-1.26),a);
 }
}
const progress=()=>Number.isFinite(audio.duration)&&audio.duration>0?audio.currentTime/audio.duration:0;
function drawAll(){const cvs=all('.wavebox canvas');visible.forEach((x,i)=>paint(x,cvs[i],x===current?progress():0))}
function updateButtons(){
 $('big').innerHTML=ic(playing?'pause':'play',19);$('big').setAttribute('aria-label',playing?'暂停':'播放');
 $('back').disabled=$('forward').disabled=!items.length;$('big').disabled=!items.length&&!current;
 $('starNow').hidden=!current;$('saveNow').disabled=!current;
 if(current){
  $('now').textContent=current.label;$('now').title=current.name;$('desc').textContent='试听 · '+current.group+' · '+current.ext;$('starNow').innerHTML=heart(current);$('starNow').classList.toggle('saved',stars.has(current.id));
  $('starNow').title=stars.has(current.id)?'取消收藏':'收藏';$('starNow').setAttribute('aria-label',$('starNow').title);
 }
 all('.row').forEach((row,i)=>{const on=visible[i]===current;
  if(on||row.classList.contains('current')){row.classList.toggle('current',on);row.querySelector('.pl').innerHTML=ic(on&&playing?'pause':'play',16)}
 })
}
function timing(){
 const p=progress();$('at').textContent=clock(audio.currentTime||0);$('end').textContent=lengthText(Number.isFinite(audio.duration)?audio.duration:current?.seconds||0);
 $('seek').value=Math.floor(p*1000);$('seek').style.setProperty('--fill',p*100+'%');
 if(current)paint(current,document.querySelector('[data-id="'+current.id+'"] canvas'),p)
}
function markRecent(x){
 historyKeys=[x.id,...historyKeys.filter(k=>k!==x.id)].slice(0,200);put('recent',historyKeys);nav()
}
$('back').onclick=()=>step(-1);$('forward').onclick=()=>step(1);$('big').onclick=()=>play(current||visible[0]);
$('starNow').onclick=()=>current&&toggleStar(current);
$('saveNow').onclick=()=>current&&download(current);
$('repeat').onclick=()=>{audio.loop=!audio.loop;if(audio.loop&&autoplay){autoplay=false;run()}$('repeat').classList.toggle('on',audio.loop);$('repeat').setAttribute('aria-pressed',audio.loop);toast(audio.loop?'已开启单条循环':'已关闭单条循环')};
$('seek').oninput=e=>{if(Number.isFinite(audio.duration)){audio.currentTime=audio.duration*e.target.value/1000;timing()}};
function setVolume(n){audio.volume=n/100;$('volume').value=n;$('volume').style.setProperty('--fill',n+'%');$('mute').innerHTML=ic(n>0?'volume':'mute',19);$('mute').title=n>0?'静音':'取消静音';$('mute').setAttribute('aria-label',$('mute').title)}
let lastVol=72;$('volume').oninput=e=>setVolume(+e.target.value);$('mute').onclick=()=>{if(+ $('volume').value>0){lastVol=+$('volume').value;setVolume(0)}else setVolume(lastVol)};
setVolume(72);
function renderRows(){
 $('empty').hidden=!!visible.length;
 $('head').hidden=!visible.length;
 if(!visible.length){
  const hint=view===-1&&!query?'点爱心，把可用音效放在一起。':view===-2&&!query?'还没有试听记录。':'试试更短的词，或让助手为此项目补选素材。';
  $('empty').innerHTML=ic('search',28)+'<strong>这里暂时没有音效</strong><p>'+hint+'</p><button class="link" id="resetView">查看本项目</button>';
  $('resetView').onclick=()=>home(0)
 }
 $('rows').innerHTML=visible.map(x=>{
  const on=x===current,isPlay=on&&playing,f=stars.has(x.id);
  return '<article class="grid row'+(on?' current':'')+'" data-id="'+x.id+'"><button class="pl" data-act="play" aria-label="试听 '+esc(x.name)+'" title="试听 / 暂停">'+ic(isPlay?'pause':'play',16)+'</button><button data-act="info" class="track" title="'+esc(x.path)+'"><span class="song ell">'+(x.featured?'<b>精选</b>':'')+esc(x.label)+'</span><span class="meta"><span class="badge b'+types.indexOf(x.kind)+'">'+esc(x.kind)+'</span><span class="ell">'+esc(x.tag)+'</span></span></button><button class="wavebox" data-act="seek" title="点击波形从此处试听" aria-label="选择试听起点"><canvas></canvas></button><span class="time" title="'+(isFinite(x.duration)?x.duration+' 秒':'播放后读取')+'">'+lengthText(x.duration)+'</span><span class="ext">'+esc(x.ext)+'</span><div class="actions">'+mini('star',f?'取消收藏':'收藏',heart(x),f?'saved':'')+mini('info','定位原文件',ic('folder',18))+mini('download','下载原文件',ic('download',18))+'</div></article>'
 }).join('');
 drawAll();updateButtons()
}

// A page contains only its own picks. Linking a folder cannot add new results.
const project=JSON.parse($('project').textContent), rootName='秋拾短片音效库';
const db=project.items,types=['音效','短配乐','环境音','低频','氛围音'];
const fold=s=>s.normalize('NFKC').toLowerCase().replace(/[\s\p{P}\p{S}]/gu,'');
const unique=a=>[...new Set(a)];
for(const x of db){
 x.name=x.path.split('/').pop(); x.ext=x.name.split('.').pop().toUpperCase();
 x.tag=unique([x.group,...x.tags,x.scene]).join(' · ');
 x.terms=unique([x.label,x.name,x.group,x.scene,x.kind,...x.tags].map(fold)).filter(Boolean)
}
const groups=unique(db.map(x=>x.group)),scenes=unique(db.map(x=>x.scene)),kinds=unique(db.map(x=>x.kind));
const byId=new Map(db.map(x=>[x.id,x])), prefix='qiushi.project.'+project.key+'.';
function get(k){try{return JSON.parse(localStorage.getItem(prefix+k)||'[]').filter(id=>byId.has(id))}catch{return []}}
function put(k,v){try{localStorage.setItem(prefix+k,JSON.stringify(v))}catch{toast('当前浏览器仅在本次打开时保留记录')}}
const stars=new Set(get('stars'));
let historyKeys=get('recent'),view=0,query='',scene='',kind='',expanded=false,autoplay=false,items=[],visible=[];
const groupIcon={'低频':'pulse','音效':'wave','环境音':'mountain','氛围音':'mic','短配乐':'music'};
function nav(){
 const block=(i,label,icon,n)=>'<button class="nav '+(view===i?'active':'')+'" data-view="'+i+'" title="'+esc(label)+'">'+ic(icon)+'<span class="ell">'+esc(label)+'</span><span class="num">'+n+'</span></button>';
 $('nav').innerHTML=block(0,'本次项目','grid',db.length)+block(-1,'我的收藏','heart',stars.size)+block(-2,'最近试听','clock',historyKeys.length);
 $('cats').innerHTML=groups.map((s,i)=>{const part=db.filter(x=>x.group===s);return block(i+1,s,groupIcon[part[0].kind],part.length)}).join('')
}
function matchScore(x,q){
 if(!q)return 1;
 let score=0;
 for(const t of x.terms){
  if(t===q)score+=120;
  else if(t.includes(q))score+=60;
  else if(t.length>1&&q.includes(t))score+=Math.min(50,t.length*7);
  else if(q.length>=3&&t.length>=2){
   for(let i=0;i+1<q.length;i++)if(t.includes(q.slice(i,i+2)))score+=3
  }
 }
 return score
}
function run(){
 nav();
 const scoped=view===-2?historyKeys.map(id=>byId.get(id)):view===-1?db.filter(x=>stars.has(x.id)):view>0?db.filter(x=>x.group===groups[view-1]):db;
 const q=fold(query);
 const ranked=scoped.filter(x=>(!scene||x.scene===scene)&&(!kind||x.kind===kind)).map(x=>[x,matchScore(x,q)]).filter(a=>a[1]>0);
 if(q)ranked.sort((a,b)=>b[1]-a[1]||Number(b[0].featured)-Number(a[0].featured));
 const matches=ranked.map(a=>a[0]), feature=matches.filter(x=>x.featured);
 const canFold=view>=0&&!q&&!scene&&!kind&&feature.length>0&&matches.length>feature.length;
 items=visible=canFold&&!expanded?feature:matches;
 $('allPicks').hidden=!canFold;
 $('allPicks').textContent=expanded?'收起备选':'展开另外 '+(matches.length-feature.length)+' 条备选';
 $('title').textContent=view===-1?'我的收藏':view===-2?'最近试听':view>0?groups[view-1]:q?'项目搜索':'本次项目';
 $('total').textContent=visible.length+(visible.length!==matches.length?' / '+matches.length:'')+' 条';
 $('clear').hidden=!query;
 const options=(id,list,label,val)=>list.length>1?select(id,[['',label],...list.map(v=>[v,v])],val):'';
 const chip=(id,on,label,icon)=>'<button class="sel '+(on?'changed':'')+'" id="'+id+'" aria-pressed="'+on+'">'+ic(icon,15)+esc(label)+'</button>';
 $('selectors').innerHTML=options('scene',scenes,'全部段落',scene)+options('kind',kinds,'全部类型',kind)+
  (canFold?chip('more',expanded,expanded?'收起备选':'更多备选','plus'):'')+chip('auto',autoplay,'连续试听','play')+
  (stars.size?chip('batch',true,'导出收藏 '+stars.size,'download'):'');
 if($('scene'))$('scene').onchange=e=>{scene=e.target.value;run()};
 if($('kind'))$('kind').onchange=e=>{kind=e.target.value;run()};
 if($('more'))$('more').onclick=()=>{expanded=!expanded;run()};
 $('auto').onclick=()=>{autoplay=!autoplay;if(autoplay&&audio.loop)$('repeat').click();run();if(autoplay&&!playing&&items.length)play(items.includes(current)?current:items[0])};
 if($('batch'))$('batch').onclick=()=>take(db.filter(x=>stars.has(x.id)),true);
 $('idea').hidden=false;
 $('idea').textContent=q?'按本项目的选音标签与名称匹配，搜索包含备选。':view===-1?'导出收藏会打包本项目全部已收藏的原文件。':'点波形试听片段，点名称查看原路径。按 ↑ ↓ 切换，F 收藏，D 下载原件。';
 renderRows()
}
function home(v=0,q=''){
 view=v;query=q;kind=scene='';expanded=false;$('q').value=q;run();$('main').scrollTop=0;document.body.classList.remove('menu')
}
$('brand').onclick=()=>home();
$('sideInner').onclick=e=>{const n=e.target.closest('[data-view]');if(n)home(+n.dataset.view)};
$('mobile').onclick=() => document.body.classList.add('menu');
$('veil').onclick=() => document.body.classList.remove('menu');
$('form').onsubmit=e=>{e.preventDefault();query=$('q').value.trim();run();$('q').blur()};
$('q').oninput=e=>{query=e.target.value.trim();run()};
$('clear').onclick=()=>{query=$('q').value='';run();$('q').focus()};
$('allPicks').onclick=()=>{expanded=!expanded;run();if(!expanded)$('pane').scrollIntoView()};
$('projectTitle').textContent=project.title;document.title=project.title+' · 秋拾音效助手skill';
$('catCount').textContent=groups.length;
$('examples').innerHTML='<span>快速找</span>'+groups.slice(0,5).map((g,i)=>'<button data-g="'+(i+1)+'">'+esc(g)+'</button>').join('');
$('examples').onclick=e=>{if(e.target.dataset.g)home(+e.target.dataset.g)};
function toggleStar(x){
 if(!x)return;
 if(stars.has(x.id))stars.delete(x.id);else stars.add(x.id);
 put('stars',[...stars]);run()
}
async function play(x,pos){
 if(!x)return;
 if(x===current&&!audio.paused&&pos===undefined){audio.pause();return}
 const ticket=++version;
 if(x!==current){
  audio.pause();current=x;audio.src='data:audio/mpeg;base64,'+x.preview;
  $('seek').disabled=false;drawAll()
 }
 audio.onloadedmetadata=null;
 if(pos!==undefined){
  const seek=()=>{if(ticket===version&&Number.isFinite(audio.duration))audio.currentTime=audio.duration*Math.max(0,Math.min(.995,pos))};
  if(audio.readyState>=1)seek();else audio.onloadedmetadata=seek
 }
 try{await audio.play();if(version===ticket)markRecent(x)}
 catch(e){if(version===ticket&&e.name!=='AbortError')toast('试听无法播放，可关联音效库取原件。')}
}
function step(n,auto=false){
 if(!items.length)return;
 let i=items.indexOf(current);
 if(auto&&(i<0||i===items.length-1))return;
 i=i<0?(n===1?0:items.length-1):(i+n+items.length)%items.length;
 play(items[i],0);document.querySelector('[data-id="'+items[i].id+'"]')?.scrollIntoView({block:'nearest'})
}
audio.onplay=()=>{playing=true;updateButtons()};
audio.onpause=()=>{playing=false;updateButtons()};
audio.onended=()=>{if(autoplay)step(1,true)};
audio.ontimeupdate=audio.ondurationchange=timing;
$('rows').onclick=e=>{
 const btn=e.target.closest('[data-act]');if(!btn)return;
 const x=byId.get(btn.closest('.row').dataset.id);
 switch(btn.dataset.act){
  case 'play':play(x);break;
  case 'seek':{const r=btn.getBoundingClientRect();play(x,e.detail?(e.clientX-r.left)/r.width:0);break}
  case 'star':toggleStar(x);break;
  case 'download':download(x);break;
  case 'info':showInfo(x);break
 }
};
window.addEventListener('keydown',e=>{
 if($('modal').open||e.metaKey||e.ctrlKey||e.altKey||e.isComposing)return;
 if(e.key==='Escape'){document.body.classList.remove('menu');$('q').blur();return}
 if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;
 const k=e.key.toLowerCase();
 if(k===' '){if(e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible'))return;play(current||items[0])}
 else if(k==='arrowup'||k==='arrowdown')step(k==='arrowup'?-1:1);
 else if(k==='arrowleft'||k==='arrowright'){if(current&&isFinite(audio.duration))audio.currentTime=Math.min(audio.duration,Math.max(0,audio.currentTime+(k==='arrowleft'?-2:2)))}
 else if(k==='f'&&!e.repeat)toggleStar(current);
 else if(k==='d'&&current&&!e.repeat)download(current);
 else if(k==='l'&&!e.repeat)$('repeat').click();
 else if(k==='/')$('q').focus();else return;
 e.preventDefault()
});
let resizeTimer;window.onresize=()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(drawAll,90)};

// Files remain on the user's machine. Only exact project paths and sizes qualify.
let local=new Map(),pending=null,busy=false;
const legacyName='11-AI短片音效库', markerName='qiushi-library.json';
const aliases=new Set([rootName,legacyName]);
const relative=f=>(f.webkitRelativePath||'').normalize('NFC');
async function markersFor(files){
 const markers=new Map();
 for(const f of files){
  const path=relative(f);
  if(!path.endsWith('/'+markerName))continue;
  const key=path.slice(0,-markerName.length-1);
  if(markers.has(key))throw Error('发现重复的识别文件，请只选一份音效库。');
  let ok=false;
  try{
   const m=f.size<=32768?JSON.parse((await f.text()).replace(/^\uFEFF/,'')):null;
   ok=!!m&&m.schema===1&&m.library_id==='qiushi.shortfilm.sfx'&&Array.isArray(m.folders)
       &&m.folders.length===11&&Number.isInteger(m.audio_count)&&m.audio_count>0
       &&/^[a-f0-9]{64}$/.test(m.catalog_sha256)
       &&(!project.library?.catalog||m.catalog_sha256===project.library.catalog)
       &&(!project.library?.version||project.library.version==='无标记'||m.version===project.library.version);
  }catch{}
  markers.set(key,ok)
 }
 return markers
}
function associate(files,markers=new Map()){
 const want=new Map(db.map(x=>[x.path.normalize('NFC'),x])),found=new Map(),clashes=new Set(),bases=new Set();
 for(const f of files){
  const parts=relative(f).split('/');
  if(parts.some(p=>!p||p==='.'||p==='..'||p.startsWith('.')))continue;
  for(let pos=parts.length-2;pos>=0;pos--){
   const base=parts.slice(0,pos+1).join('/');
   if(!aliases.has(parts[pos])&&!markers.has(base))continue;
   const x=want.get(parts.slice(pos+1).join('/'));
   if(!x)continue;
   if(markers.get(base)===false)throw Error('识别文件或版本不符，请重新选择生成项目时用的音效库。');
   bases.add(base);
   if(bases.size>1)throw Error('选中了多份音效库，请直接选择其中一份。');
   if(x.size!==f.size)continue;
   if(found.has(x.id))clashes.add(x.id);
   found.set(x.id,f);
   break
  }
 }
 for(const k of clashes)found.delete(k);
 return found
}
$('packSummary').textContent='全项目 '+db.length+' 条原件 · '+(db.reduce((sum,x)=>sum+x.size,0)/1048576).toFixed(1)+' MB';
$('packAll').onclick=()=>take(db,'project');
function state(){
 const n=local.size;
 $('packHint').textContent=n===db.length?'已全部关联 · ZIP 原格式':n?'已关联 '+n+'/'+db.length+' 条，请重新关联':'首次下载需选择本地音效库';
 $('status').classList.toggle('linked',n===db.length);
 $('status').innerHTML=ic('disk',21)+'<div><span class="dot"></span>秋拾短片音效库<small>'+(n?'匹配 '+n+' / '+db.length+' 条原件':'点击关联 · 下载原件')+'</small></div>';
 $('connect').innerHTML=ic('folder',16)+(n?'重新关联 '+n+'/'+db.length:'关联音效库')
}
function connect(request=null){
 pending=request;$('picker').value='';$('picker').click()
}
$('status').onclick=$('connect').onclick=()=>connect();
let pickRevision=0;
$('picker').onchange=async e=>{
 const seq=++pickRevision,files=Array.from(e.target.files),task=pending;pending=null;e.target.value='';
 try{
  const markers=await markersFor(files);
  if(seq!==pickRevision)return;
  const found=associate(files,markers);
  if(!found.size){toast('未匹配原件，请选已解压的「秋拾短片音效库」目录。');return}
  local=found;state();
  if(task)take(task.list,task.batch);else toast('已匹配 '+found.size+' / '+db.length+' 条项目原件')
 }catch(err){toast(err.message||'无法读取音效库，请检查目录。')}
};
function showInfo(x){
 const path=local.has(x.id)?relative(local.get(x.id)):x.path;
 dialog('定位原文件','<p><strong>'+esc(x.name)+'</strong></p><p>'+esc(x.kind)+' · 原件 '+x.duration+' 秒 · '+(x.size/1048576).toFixed(2)+' MB</p><p>试听从原件第 '+x.offset+' 秒开始，长度约 '+x.seconds+' 秒。</p><div class="path" id="location">'+esc(path)+'</div><p>'+esc(unique([x.scene,x.group,...x.tags]).join(' · '))+'</p><div class="buttons"><button class="secondary" id="copyName">复制文件名</button><button class="secondary" id="copyPath">复制路径</button><button class="primary" id="give">取原件</button></div><div class="infobox" id="copyResult"></div>');
 const copy=async s=>{
  let ok=false;
  try{await navigator.clipboard.writeText(s);ok=true}catch{
   const t=document.createElement('textarea');t.value=s;$('modalBody').append(t);t.select();
   try{ok=document.execCommand('copy')}catch{}t.remove()
  }
  $('copyResult').textContent=ok?'已复制。':'请选中上方文字手动复制。'
 };
 $('copyName').onclick=()=>copy(x.name);$('copyPath').onclick=()=>copy(path);$('give').onclick=()=>{closeModal();download(x)}
}
const table=Uint32Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=n&1?0xedb88320^(n>>>1):n>>>1;return n>>>0});
async function checksum(file){
 let c=0xffffffff;
 for(let i=0;i<file.size;i+=4*1024*1024){
  const chunk=new Uint8Array(await file.slice(i,i+4*1024*1024).arrayBuffer());
  for(let j=0;j<chunk.length;j++)c=table[(c^chunk[j])&255]^(c>>>8)
 }
 return (c^0xffffffff)>>>0
}
function save(blob,name){
 const a=document.createElement('a');a.download=name;a.href=URL.createObjectURL(blob);
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000)
}
// UTF-8 ZIP, stored originals. Use the original folder hierarchy for duplicate names.
function archive(pairs){
 const enc=new TextEncoder(),body=[],central=[];
 const u16=n=>[n&255,n>>>8&255],u32=n=>[...u16(n),...u16(n>>>16)];
 let offset=0,size=0;
 for(const [x,file] of pairs){
  const name=enc.encode(x.path),common=[...u16(20),...u16(2048),0,0,0,0,33,0,...u32(x.crc),...u32(file.size),...u32(file.size),...u16(name.length),0,0];
  const header=Uint8Array.from([...u32(0x04034b50),...common,...name]);
  const directory=Uint8Array.from([...u32(0x02014b50),...u16(20),...common,0,0,0,0,0,0,0,0,0,0,...u32(offset),...name]);
  body.push(header,file);central.push(directory);offset+=header.length+file.size;size+=directory.length
 }
 const end=Uint8Array.from([...u32(0x06054b50),0,0,0,0,...u16(pairs.length),...u16(pairs.length),...u32(size),...u32(offset),0,0]);
 return new Blob([...body,...central,end],{type:'application/zip'})
}
async function take(list,batch){
 if(busy||!list.length)return;
 if(!local.size){toast('请选择本地「秋拾短片音效库」以取用原件');connect({list,batch});return}
 const missed=list.filter(x=>!local.has(x.id));
 if(missed.length){
  dialog('有 '+missed.length+' 条原件未匹配','<p>请重新选择生成项目时用的音效库。已取消本次下载。</p><div class="path">'+esc(missed.map(x=>x.path).join('\n'))+'</div><button id="relink" class="primary">重新关联</button>');
  $('relink').onclick=()=>{closeModal();connect({list,batch})};return
 }
 if(batch&&list.reduce((n,x)=>n+x.size,0)>1500*1024*1024){toast('所选原件超过 1.5 GB，请分批取用或单独下载。');return}
 busy=true;$('progress').hidden=false;$('packAll').disabled=true;
 let count=0;
 try{
  const pairs=list.map(x=>[x,local.get(x.id)]);
  for(const [x,file] of pairs){
   if(batch==='project')$('packHint').textContent='正在校验 '+(++count)+' / '+pairs.length+' 条';
   if(await checksum(file)!==x.crc){local.delete(x.id);state();throw Error(x.name+' 内容不同，已停止下载。请重新关联。')}
  }
  if(batch){save(archive(pairs),project.title+(batch==='project'?'_全部音效.zip':'_收藏原件.zip'));toast('已发起下载 · '+pairs.length+' 条原件')}else save(pairs[0][1],list[0].name)
 }catch(e){toast(e.message||'读取原件失败，请重新关联。')}
 finally{busy=false;$('progress').hidden=true;$('packAll').disabled=false;state()}
}
function download(x){return take([x],false)}
$('guide').onclick=()=>dialog('项目音效库','<p><strong>先听，再取用</strong><br>点击播放或波形试听最长 12 秒的压缩片段。底部「全部打包下载」包含全项目原件，不受搜索和分类限制。只要部分音效时可点收藏后导出。</p><p><strong>关联本地素材</strong><br>选择已解压的「秋拾短片音效库」或其上级目录。旧版「11-AI短片音效库」也能使用。自定义名称请保留库内的 qiushi-library.json。如果有多个版本，请直接选一个库。关联前显示库内相对路径，关联后可复制实际所选路径。取用时核对原件内容，文件不会上传。</p><p><strong>按情节找声音</strong><br>AI 生成项目时已完成选音。页面离线搜索项目内的名称、场景、动作和情绪标签。需要新场景时，可让助手在这个项目上补选。</p><p><strong>收藏与操作</strong><br>收藏和历史保存在当前浏览器，移动页面或更换浏览器可能无法沿用。↑ ↓ 切换，← → 快进或后退 2 秒，空格暂停，L 循环，F 收藏，D 下载，/ 搜索。</p>');
state();run();
