const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const defaults={functions:[{expression:'y = x^2',visible:true,color:'#3468f5',linestyle:'-',linewidth:2,label:''}],guides:[],points:[],annotations:[],fills:[],settings:{title:'',xlabel:'x',ylabel:'y',xmin:-10,xmax:10,ymin:-10,ymax:10,auto_x:false,auto_y:false,grid:true,minor_grid:true,grid_linestyle:':',legend:true,legend_location:'best',textbook_axes:false,equal_aspect:false,background:'#ffffff',title_size:16,label_size:12,tick_size:10,width:8,height:5}};
let project=structuredClone(defaults), timer;

function functionCard(value={expression:'y = sin(x)',visible:true,color:'#e05252',linestyle:'-',linewidth:2,label:''}){
  const node=$('#functionTemplate').content.firstElementChild.cloneNode(true);
  node.querySelector('.visible').checked=value.visible; node.querySelector('.expression').value=value.expression.replace(/^\s*y\s*=\s*/, '');
  for(const k of ['color','linestyle','linewidth','label']) node.querySelector('.'+k).value=value[k];
  node.querySelector('.delete').onclick=()=>{node.remove();changed()}; return node;
}
function extraCard(type,data={}){
  const names={horizontal:'水平線',vertical:'垂直線',point:'点',annotation:'注釈',xfill:'X領域',yfill:'Y領域'};
  const node=document.createElement('article'); node.className='extra-card'; node.dataset.type=type;
  const two=['point','annotation','xfill','yfill'].includes(type);
  node.innerHTML=`<header><span>${names[type]}</span><button class="delete">×</button></header><div class="extra-fields"><label>${type==='point'||type==='annotation'?'X':'値 1'}<input class="v1" type="number" step="any" value="${data.v1??0}"></label>${two?`<label>${type==='point'||type==='annotation'?'Y':'値 2'}<input class="v2" type="number" step="any" value="${data.v2??1}"></label>`:''}<label>${type==='annotation'?'説明文':'色'}${type==='annotation'?`<input class="text" value="${data.text??'注釈'}">`:`<input class="extra-color" type="color" value="${data.color??'#e05252'}">`}</label><label>ラベル<input class="extra-label" value="${data.label??''}"></label></div>`;
  node.querySelector('.delete').onclick=()=>{node.remove();changed()}; return node;
}
function collect(){
  project.functions=$$('.function-card').map(n=>{const raw=n.querySelector('.expression').value.trim();return {expression:raw.includes('=')?raw:'y = '+raw,visible:n.querySelector('.visible').checked,color:n.querySelector('.color').value,linestyle:n.querySelector('.linestyle').value,linewidth:+n.querySelector('.linewidth').value,label:n.querySelector('.label').value}});
  project.guides=[];project.points=[];project.annotations=[];project.fills=[];
  $$('.extra-card').forEach(n=>{const type=n.dataset.type,v1=+n.querySelector('.v1').value,v2=+(n.querySelector('.v2')?.value??0),label=n.querySelector('.extra-label').value,color=n.querySelector('.extra-color')?.value;
    if(type==='horizontal'||type==='vertical')project.guides.push({orientation:type,value:v1,color,linestyle:'--',linewidth:1.2,label});
    if(type==='point')project.points.push({x:v1,y:v2,color,size:45,marker:'o',label});
    if(type==='annotation')project.annotations.push({text:n.querySelector('.text').value,x:v1,y:v2,arrow:true});
    if(type==='xfill'||type==='yfill')project.fills.push({axis:type[0],minimum:v1,maximum:v2,color,alpha:.25,label});
  });
  const map={title:'title',xlabel:'xlabel',ylabel:'ylabel',xmin:'xmin',xmax:'xmax',ymin:'ymin',ymax:'ymax',titleSize:'title_size',labelSize:'label_size',tickSize:'tick_size',background:'background',legendLocation:'legend_location'};
  Object.entries(map).forEach(([id,key])=>project.settings[key]=['xmin','xmax','ymin','ymax','titleSize','labelSize','tickSize'].includes(id)?+$('#'+id).value:$('#'+id).value);
  Object.entries({autoX:'auto_x',autoY:'auto_y',equalAspect:'equal_aspect',textbookAxes:'textbook_axes',grid:'grid',minorGrid:'minor_grid',legend:'legend'}).forEach(([id,key])=>project.settings[key]=$('#'+id).checked); return project;
}
function load(data){project=data;$('#functionList').innerHTML='';(data.functions||[]).forEach(v=>$('#functionList').append(functionCard(v)));$('#extraList').innerHTML='';
  (data.guides||[]).forEach(v=>$('#extraList').append(extraCard(v.orientation,{v1:v.value,color:v.color,label:v.label})));
  (data.points||[]).forEach(v=>$('#extraList').append(extraCard('point',{v1:v.x,v2:v.y,color:v.color,label:v.label})));
  (data.annotations||[]).forEach(v=>$('#extraList').append(extraCard('annotation',{v1:v.x,v2:v.y,text:v.text})));
  (data.fills||[]).forEach(v=>$('#extraList').append(extraCard(v.axis+'fill',{v1:v.minimum,v2:v.maximum,color:v.color,label:v.label})));
  const s={...defaults.settings,...data.settings}; const map={title:'title',xlabel:'xlabel',ylabel:'ylabel',xmin:'xmin',xmax:'xmax',ymin:'ymin',ymax:'ymax',titleSize:'title_size',labelSize:'label_size',tickSize:'tick_size',background:'background',legendLocation:'legend_location'};Object.entries(map).forEach(([id,key])=>$('#'+id).value=s[key]);Object.entries({autoX:'auto_x',autoY:'auto_y',equalAspect:'equal_aspect',textbookAxes:'textbook_axes',grid:'grid',minorGrid:'minor_grid',legend:'legend'}).forEach(([id,key])=>$('#'+id).checked=s[key]);
}
async function render(){collect();$('#loading').classList.remove('hidden');setStatus('描画しています…');try{const r=await fetch('/api/render',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({project})});const d=await r.json();if(!r.ok)throw Error(d.error);$('#plot').innerHTML=d.svg;$('#empty').classList.add('hidden');setStatus(d.errors.length?d.errors.join(' / '):'更新しました',!!d.errors.length)}catch(e){setStatus(e.message,true)}finally{$('#loading').classList.add('hidden')}}
function changed(){if($('#autoUpdate').checked){clearTimeout(timer);timer=setTimeout(render,450)}}function setStatus(t,error=false){$('#status').textContent=t;$('#status').classList.toggle('error',error)}
$$('.tab').forEach(b=>b.onclick=()=>{$$('.tab,.tab-page').forEach(x=>x.classList.remove('active'));b.classList.add('active');$('#'+b.dataset.tab).classList.add('active')});
$('#addFunction').onclick=()=>{$('#functionList').append(functionCard());changed()};$$('[data-add]').forEach(b=>b.onclick=()=>{$('#extraList').append(extraCard(b.dataset.add));changed()});$('#renderButton').onclick=$('#renderTop').onclick=render;
document.body.addEventListener('input',e=>{if(e.target.closest('.panel'))changed()});
$$('[data-preset]').forEach(b=>b.onclick=()=>{$$('[data-preset]').forEach(x=>x.classList.remove('selected'));b.classList.add('selected');const p=b.dataset.preset;if(p==='technical')Object.assign(project.settings,{background:'#ffffff',grid:true,minor_grid:true,textbook_axes:false});if(p==='math')Object.assign(project.settings,{grid:true,textbook_axes:true,equal_aspect:true});if(p==='mono'){$$('.function-card .color').forEach(x=>x.value='#222222');project.settings.background='#ffffff'}if(p==='standard')Object.assign(project.settings,defaults.settings);load(project);changed()});
$('#saveProject').onclick=()=>{collect();download(new Blob([JSON.stringify(project,null,2)],{type:'application/json'}),'formula-project.json')};$('#openProject').onclick=()=>$('#projectFile').click();$('#projectFile').onchange=async e=>{try{load(JSON.parse(await e.target.files[0].text()));render()}catch{setStatus('プロジェクトを読み込めませんでした',true)}};
$$('[data-export]').forEach(b=>b.onclick=async()=>{collect();const type=b.dataset.export;setStatus(type.toUpperCase()+'を作成中…');const r=await fetch('/api/export/'+type,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({project,paper:$('#paper').value,dpi:+$('#dpi').value})});if(!r.ok){const d=await r.json();return setStatus(d.error,true)}download(await r.blob(),'formula-plot.'+type);setStatus('保存しました')});
function download(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
load(project);render();
