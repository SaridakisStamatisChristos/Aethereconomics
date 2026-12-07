"use strict";
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const clone=x=>JSON.parse(JSON.stringify(x));
const pretty=x=>JSON.stringify(x,null,2);
const fmt=x=>x===null||x===undefined?"Undefined":typeof x==="number"?Number.isInteger(x)&&Math.abs(x)<1e7?String(x):Number(x.toPrecision(7)).toString():String(x);
const title=x=>x.replaceAll("_"," ").replace(/\b\w/g,x=>x.toUpperCase());
const groups={
 diagnostic_sum:"Diagnostics",linear_market:"Microeconomics",cobb_douglas:"Microeconomics",firm_market:"Microeconomics",
 normal_form_game:"Strategic interaction",national_accounts:"Macroeconomics",leontief:"Macroeconomics",solow:"Macroeconomics",
 is_lm:"Macroeconomics",linear_dynamics:"Macroeconomics",ricardian_trade:"Trade",small_open_tariff:"Trade",
 linear_regression:"Econometrics",difference_in_differences:"Econometrics",randomized_means:"Econometrics",
 price_indices:"Economic measurement",economic_series:"Economic measurement",weighted_inequality:"Economic measurement",
 forecast_evaluation:"Forecasting"
};
let token="",catalog=[],examples=[],project=null,model=null,fields={},baseline=null,active=null,pollGeneration=0;
let savedRevisions={},mappedColumns=[],currentFile=null;
function message(text,error=false){$("message").textContent=text;$("message").classList.toggle("error",error)}
function guard(fn){return async(...args)=>{try{await fn(...args)}catch(e){message(e.message||String(e),true)}}}
async function api(path,body){
 const opts=body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Aether-Token":token},body:JSON.stringify(body)};
 const response=await fetch(path,opts);
 const data=await response.json();
 if(!response.ok)throw new Error(data.error||"HTTP "+response.status);
 return data;
}
// JSON editor rejects duplicate keys, nonfinite values, and excessive nesting before serialization.
function parseStrict(raw){
 if(raw.length>16000000)throw new Error("JSON editor size limit");
 let i=0;
 const ws=()=>{while(i<raw.length&&/\s/.test(raw[i]))i++};
 function string(){
  const start=i++;let escaped=false;
  while(i<raw.length){const c=raw[i++];if(escaped){escaped=false;continue}if(c==="\\"){escaped=true;continue}if(c==='"')return JSON.parse(raw.slice(start,i))}
  throw new Error("Unterminated JSON string");
 }
 function value(depth){
  if(depth>64)throw new Error("JSON nesting limit");ws();const c=raw[i];
  if(c==='"')return string();
  if(c==="{"){i++;ws();const obj=Object.create(null);if(raw[i]==="}"){i++;return obj}
   while(true){ws();if(raw[i]!=='"')throw new Error("Expected JSON object key");const k=string();if(Object.hasOwn(obj,k))throw new Error("Duplicate JSON key: "+k);
    ws();if(raw[i++]!==":")throw new Error("Expected ':'");obj[k]=value(depth+1);ws();const sep=raw[i++];if(sep==="}")return obj;if(sep!==",")throw new Error("Expected ',' or '}'")}
  }
  if(c==="["){i++;ws();const a=[];if(raw[i]==="]"){i++;return a}while(true){a.push(value(depth+1));ws();const sep=raw[i++];if(sep==="]")return a;if(sep!==",")throw new Error("Expected ',' or ']'")}}
  for(const [lit,v] of [["true",true],["false",false],["null",null]]){if(raw.startsWith(lit,i)){i+=lit.length;return v}}
  const m=raw.slice(i).match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);
  if(!m)throw new Error("Invalid JSON value");i+=m[0].length;const n=Number(m[0]);if(!Number.isFinite(n))throw new Error("Nonfinite JSON number");return n;
 }
 const result=value(0);ws();if(i!==raw.length)throw new Error("Trailing JSON text");return result;
}
function options(select,items,placeholder){
 const old=select.value;select.replaceChildren();
 if(placeholder!==undefined){const o=el("option",placeholder);o.value="";select.append(o)}
 for(const item of items){const [v,t]=Array.isArray(item)?item:[item,item];const o=el("option",t);o.value=v;select.append(o)}
 if([...select.options].some(o=>o.value===old))select.value=old;
}
function renderModels(){
 const q=$("model-search").value.toLowerCase();const root=$("model-list");root.replaceChildren();let g="";
 for(const m of catalog){if(!(m.id+" "+m.description+" "+(groups[m.id]||"")).toLowerCase().includes(q))continue;
  const group=groups[m.id]||"Other";if(group!==g){root.append(el("div",group,"model-group"));g=group}
  const b=el("button",title(m.id),"model-button"+(model?.id===m.id?" active":""));b.type="button";b.setAttribute("aria-pressed",String(model?.id===m.id));b.onclick=guard(()=>loadModel(m.id));root.append(b);
 }
}
function schemaShape(s){return s.anyOf?.find(x=>x.type!=="null")||s}
function nullable(s){return s.anyOf?.some(x=>x.type==="null")||s.type==="null"}
function fieldInput(name,schema,v,required){
 const shape=schemaShape(schema);const label=el("label");label.append(el("span",title(name)+(required?" *":"")));
 const bound=project.bindings?.[name];let input;let mode;
 if(shape.enum){input=el("select");options(input,shape.enum,nullable(schema)?"Not specified":undefined);input.value=v===undefined||v===null?"":String(v);mode="enum"}
 else if(shape.type==="boolean"){input=el("input");input.type="checkbox";input.checked=v===true;mode="boolean"}
 else if(["number","integer"].includes(shape.type)){input=el("input");input.type="number";input.step=shape.type==="integer"?"1":"any";if(shape.minimum!==undefined)input.min=shape.minimum;if(shape.maximum!==undefined)input.max=shape.maximum;
  input.value=v===undefined||v===null?"":String(v);mode=shape.type}
 else if(shape.type==="string"){input=el("input");input.type="text";input.value=v??"";mode="string"}
 else{input=el("textarea");input.rows=Array.isArray(v)&&v.length>12?6:3;input.spellcheck=false;input.value=v===undefined||v===null?"":pretty(v);mode="json";label.classList.add("span2")}
 input.id="param-"+name;input.disabled=!!bound;input.setAttribute("aria-required",String(required&&!bound));label.append(input);
 if(bound)label.append(el("span","Bound to "+bound.dataset+" · "+bound.columns.join(", "),"muted small"));
 else if(shape.exclusiveMinimum!==undefined||shape.exclusiveMaximum!==undefined||shape.minimum!==undefined||shape.maximum!==undefined){
  const hints=[];if(shape.minimum!==undefined)hints.push("≥ "+shape.minimum);if(shape.exclusiveMinimum!==undefined)hints.push("> "+shape.exclusiveMinimum);if(shape.maximum!==undefined)hints.push("≤ "+shape.maximum);if(shape.exclusiveMaximum!==undefined)hints.push("< "+shape.exclusiveMaximum);label.append(el("span",hints.join(" · "),"muted small"));
 }
 fields[name]={input,mode,required,schema};return label;
}
function updateParameters(){
 const root=$("parameters");root.replaceChildren();fields={};
 const props=model.parameters.properties||{},req=model.parameters.required||[];
 for(const [k,s] of Object.entries(props)){
  const v=Object.hasOwn(project.parameters,k)?project.parameters[k]:s.default;
  root.append(fieldInput(k,s,v,req.includes(k)));
 }
}
function collect(){
 if(!project||!model)throw new Error("Select a model first");
 const p=clone(project);p.title=$("project-title").value||"Untitled experiment";p.parameters={};
 for(const [name,f] of Object.entries(fields)){
  if(p.bindings?.[name])continue;
  const {input,mode,required,schema}=f;
  if(mode==="boolean"){p.parameters[name]=input.checked;continue}
  if(input.value===""){
   if(nullable(schema)){p.parameters[name]=null;continue}
   if(required)throw new Error("Required parameter: "+title(name));
   continue;
  }
  if(mode==="number"||mode==="integer"){
   const n=Number(input.value);if(!Number.isFinite(n)||mode==="integer"&&!Number.isSafeInteger(n))throw new Error("Invalid numeric parameter "+name);
   p.parameters[name]=n;
  }else if(mode==="json")p.parameters[name]=parseStrict(input.value);
  else p.parameters[name]=input.value;
 }
 p.settings={seed:Number($("seed").value),tolerance:Number($("tolerance").value),max_iterations:Number($("iterations").value)};
 if(!Number.isSafeInteger(p.settings.seed)||!Number.isSafeInteger(p.settings.max_iterations)||!Number.isFinite(p.settings.tolerance))throw new Error("Invalid solver settings");
 p.units=parseStrict($("units").value);p.time=parseStrict($("time-axis").value);
 return p;
}
function renderMetrics(){
 const units=Object.keys(model.units||{});
 options($("compare-metric"),units.map(x=>[x,title(x)]),"No scalar delta");
 options($("sweep-metric"),units.map(x=>[x,title(x)]),"Select metric");
 const numeric=Object.entries(model.parameters.properties||{}).filter(([k,s])=>["number","integer"].includes(schemaShape(s).type)&&!project.bindings?.[k]).map(([k])=>[k,title(k)]);
 options($("sweep-parameter"),numeric,"Select parameter");
}
function loadProject(p){
 project=clone(p);project.datasets=project.datasets||{};project.bindings=project.bindings||{};
 model=catalog.find(m=>m.id===project.model_id);if(!model)throw new Error("Unavailable model "+project.model_id);
 $("model-title").textContent=title(model.id);$("model-description").textContent=model.description;$("evidence-type").textContent=model.evidence_type.replaceAll("_"," ");
 $("project-title").value=project.title||title(model.id);
 const s=project.settings||{seed:0,tolerance:1e-9,max_iterations:10000};
 $("seed").value=s.seed;$("tolerance").value=s.tolerance;$("iterations").value=s.max_iterations;
 $("units").value=pretty(project.units||{});$("time-axis").value=pretty(project.time||{frequency:"none",labels:[]});
 updateParameters();renderModels();renderMetrics();renderData();renderBindings();
}
function loadModel(id){
 const m=catalog.find(m=>m.id===id);if(!m)throw new Error("Unknown model");
 const datasets=project?.datasets||{};
 loadProject({schema_version:1,model_id:id,title:title(id),parameters:clone(m.example),datasets,bindings:{}});
 $("project-name").value="";$("revision").textContent="Unsaved experiment";message("Model loaded. Edit the parameters and run locally.");
}
async function refreshSaved(){options($("saved-projects"),await api("/api/projects"),"Select saved experiment")}
async function refreshJobs(){
 const rows=await api("/api/jobs");const root=$("job-list");root.replaceChildren();
 for(const r of rows.slice(0,12)){const b=el("button",r.kind+" · "+r.status+" · "+r.id.slice(0,8),"ghost");b.onclick=guard(async()=>{const record=await api("/api/jobs/"+r.id);renderJob(record);if(["queued","running","cancelling"].includes(record.status))watch(r.id)});root.append(b)}
}
function saveName(){const name=$("project-name").value;if(!/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(name))throw new Error("Use a safe experiment name (letters, digits, hyphens, underscores).");return name}
function delimiter(){return $("csv-delimiter").value==="tab"?"\t":$("csv-delimiter").value}
function headerFields(text,sep){
 const out=[];let cell="",quoted=false;const s=text.replace(/^\uFEFF/,"");
 for(let i=0;i<s.length;i++){const c=s[i];if(c==='"'){if(quoted&&s[i+1]==='"'){cell+='"';i++}else quoted=!quoted}
  else if(!quoted&&c===sep){out.push(cell);cell=""}
  else if(!quoted&&(c==="\n"||c==="\r")){out.push(cell);return out}
  else cell+=c;
 }
 if(quoted)throw new Error("CSV header contains an unclosed quote");out.push(cell);return out;
}
function mappingTable(headers){
 mappedColumns=[];const table=el("table"),thead=el("thead"),tr=el("tr");
 for(const t of ["Source column","Output name","Type","Date format","Unit (optional JSON)"])tr.append(el("th",t));thead.append(tr);table.append(thead);
 const body=el("tbody");
 for(const name of headers){const row=el("tr");row.append(el("td",name));
  const n=el("input");n.value=name;n.setAttribute("aria-label","Output name for "+name);
  const k=el("select");options(k,["text","number","integer","date"]);k.setAttribute("aria-label","Type for "+name);
  const d=el("select");options(d,["%Y-%m-%d","%d/%m/%Y","%m/%d/%Y"]);d.disabled=true;d.setAttribute("aria-label","Date format for "+name);
  const u=el("input");u.placeholder="{}";u.setAttribute("aria-label","Unit for "+name);
  const sync=()=>{d.disabled=k.value!=="date";options($("time-column"),mappedColumns.filter(x=>x.kind.value==="date").map(x=>x.name.value),"None")};
  k.onchange=sync;n.onchange=sync;
  for(const x of [n,k,d,u]){const td=el("td");td.append(x);row.append(td)}
  mappedColumns.push({source:name,name:n,kind:k,date:d,unit:u});body.append(row);
 }
 table.append(body);$("column-map").replaceChildren(table);options($("time-column"),[],"None");
}
function encodeBytes(bytes){let s="";for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(s)}
function tableData(headers,rows){
 const t=el("table"),h=el("thead"),r=el("tr");headers.forEach(x=>r.append(el("th",x)));h.append(r);t.append(h);const b=el("tbody");
 for(const row of rows){const tr=el("tr");row.forEach(x=>tr.append(el("td",fmt(x))));b.append(tr)}t.append(b);const wrap=el("div",undefined,"table-wrap");wrap.append(t);return wrap;
}
function renderData(){
 const root=$("dataset-preview");root.replaceChildren();const data=project?.datasets||{};
 for(const [name,d] of Object.entries(data)){const box=el("details",undefined,"fold");box.open=Object.keys(data).length===1;
  box.append(el("summary",name+" · "+(Object.values(d.columns)[0]?.length||0)+" rows"));
  box.append(el("p","Source: "+d.source+" · "+d.license,"muted small"));if(d.raw_sha256)box.append(el("p","Raw SHA-256: "+d.raw_sha256,"mono muted small"));
  const keys=Object.keys(d.columns);const n=Math.min(10,Object.values(d.columns)[0]?.length||0);
  box.append(tableData(keys,Array.from({length:n},(_,i)=>keys.map(k=>d.columns[k][i]))));
  box.append(el("p",keys.map(k=>k+": "+d.columns[k].filter(v=>v===null).length+" missing").join(" · "),"muted small"));root.append(box);
 }
 options($("bind-dataset"),Object.keys(data),"Select dataset");
 options($("bind-parameter"),Object.entries(model?.parameters.properties||{}).filter(([k,s])=>["array"].includes(schemaShape(s).type)).map(([k])=>[k,title(k)]),"Select parameter");
 updateBindingColumns();
}
function updateBindingColumns(){
 const d=project?.datasets?.[$("bind-dataset").value];options($("bind-columns"),Object.keys(d?.columns||{}));
}
function renderBindings(){
 const root=$("bindings");root.replaceChildren();
 for(const [key,b] of Object.entries(project?.bindings||{})){const row=el("div",undefined,"binding-row");row.append(el("span",key+" ← "+b.dataset+" ["+b.columns.join(", ")+"]"));
  const remove=el("button","Remove","ghost");remove.onclick=guard(()=>{project=collect();delete project.bindings[key];if(Object.hasOwn(model.example,key))project.parameters[key]=clone(model.example[key]);updateParameters();renderBindings();renderMetrics()});row.append(remove);root.append(row)}
}
const PALETTE=["#5cdbc5","#8eb8ff","#ffc779","#de9aff","#f28d91","#b4d880"];
const NS="http://www.w3.org/2000/svg";
function sv(tag,attrs={},text){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text!==undefined)n.textContent=text;return n}
function legend(root,ss){const l=el("div",undefined,"legend");ss.forEach((s,i)=>{const item=el("span",undefined,"legend-item"),sym=sv("svg",{viewBox:"0 0 14 14","aria-hidden":"true"});sym.append(sv("rect",{x:1,y:3,width:12,height:8,rx:2,fill:PALETTE[i%PALETTE.length]}));item.append(sym,el("span",s.name));l.append(item)});root.append(l)}
function bounds(values,zero=false){
 const finite=values.filter(x=>typeof x==="number"&&Number.isFinite(x));if(zero)finite.push(0);
 if(!finite.length)return [0,1];
 let lo=finite.reduce((a,b)=>Math.min(a,b)),hi=finite.reduce((a,b)=>Math.max(a,b));
 if(lo===hi){const pad=Math.max(1,Math.abs(lo)*.08);lo-=pad;hi+=pad}
 if(!Number.isFinite(lo)||!Number.isFinite(hi))return [-Number.MAX_VALUE,Number.MAX_VALUE];
 return [lo,hi];
}
function fraction(v,a,b){const scale=Math.max(1,Math.abs(a),Math.abs(b));return (v/scale-a/scale)/(b/scale-a/scale)}
function tick(a,b,t){return a*(1-t)+b*t}
function chart(c){
 const card=el("article",undefined,"chart-card");card.append(el("h4",c.title));
 if(c.kind==="heatmap"){
  const n=c.matrix.length,m=c.matrix[0]?.length||0,all=c.matrix.flat(),[lo,hi]=bounds(all);
  const W=720,H=Math.max(280,Math.min(620,n*25+100)),L=95,T=65,R=20,B=35;
  const svg=sv("svg",{viewBox:"0 0 "+W+" "+H,role:"img","aria-label":c.title});
  svg.append(sv("title",{},c.title));const cw=(W-L-R)/Math.max(1,m),ch=(H-T-B)/Math.max(1,n);
  const stepX=Math.max(1,Math.ceil(m/12)),stepY=Math.max(1,Math.ceil(n/16));
  for(let i=0;i<n;i++){if(i%stepY===0)svg.append(sv("text",{x:L-6,y:T+(i+.65)*ch,"text-anchor":"end"},c.row_labels[i]));
   for(let j=0;j<m;j++){const v=c.matrix[i][j],f=fraction(v,lo,hi);const rect=sv("rect",{x:L+j*cw,y:T+i*ch,width:Math.max(0,cw-1),height:Math.max(0,ch-1),fill:"hsl("+(215-45*f)+" 55% "+(22+40*f)+"%)"});
    rect.append(sv("title",{},c.row_labels[i]+" / "+c.column_labels[j]+": "+fmt(v)));svg.append(rect);
    if(n<=8&&m<=8)svg.append(sv("text",{x:L+(j+.5)*cw,y:T+(i+.6)*ch,"text-anchor":"middle"},fmt(v)));
   }}
  for(let j=0;j<m;j+=stepX)svg.append(sv("text",{x:L+(j+.5)*cw,y:T-9,"text-anchor":"middle"},c.column_labels[j]));
  svg.append(sv("text",{x:L,y:H-10}, "Min "+fmt(lo)+" · Max "+fmt(hi)));card.append(svg);return card;
 }
 const controls=el("div",undefined,"chart-controls"),host=el("div");card.append(controls,host);
 const allx=c.series.flatMap(s=>s.x),full=bounds(allx,c.kind==="bar"&&allx.length===1),ss=c.series;
 let domain=full.slice();
 if(c.kind==="bar"){domain=[-.5,Math.max(.5,...allx.filter(x=>typeof x==="number").map(x=>x+.5))]}
 function draw(){
  host.replaceChildren();const W=720,H=365,L=72,R=24,T=21,B=70,wp=W-L-R,hp=H-T-B;
  const pts=ss.flatMap(s=>s.y.filter((v,i)=>typeof s.x[i]==="number"&&s.x[i]>=domain[0]&&s.x[i]<=domain[1]));
  for(const s of ss)if(s.lower&&s.upper){pts.push(...s.lower,...s.upper)}
  const [lo,hi]=bounds(pts,c.kind==="bar"),[xmin,xmax]=domain;
  const X=x=>L+fraction(x,xmin,xmax)*wp,Y=y=>T+(1-fraction(y,lo,hi))*hp;
  const svg=sv("svg",{viewBox:"0 0 "+W+" "+H,role:"img","aria-label":c.title+"; "+c.x_label+" by "+c.y_label});
  svg.append(sv("title",{},c.title),sv("rect",{x:L,y:T,width:wp,height:hp,class:"plot-bg"}));
  for(let i=0;i<=5;i++){const y=T+hp*i/5;svg.append(sv("line",{x1:L,y1:y,x2:W-R,y2:y,class:"gridline"}),sv("text",{x:L-8,y:y+4,"text-anchor":"end"},fmt(tick(hi,lo,i/5))))}
  const labels=c.tick_labels;let xticks=[];
  if(labels&&labels.length<=15)xticks=labels.map((v,i)=>[i,v]).filter(([x])=>x>=xmin&&x<=xmax);
  else for(let i=0;i<=5;i++){const x=tick(xmin,xmax,i/5);const idx=Math.round(x);xticks.push([x,labels&&idx>=0&&idx<labels.length?labels[idx]:fmt(x)])}
  for(const [x,t] of xticks){if(!Number.isFinite(X(x)))continue;svg.append(sv("line",{x1:X(x),y1:T,x2:X(x),y2:T+hp,class:"gridline"}),sv("text",{x:X(x),y:T+hp+18,"text-anchor":"middle"},String(t).slice(0,20)))}
  svg.append(sv("line",{x1:L,y1:T,x2:L,y2:T+hp,class:"axis"}),sv("line",{x1:L,y1:T+hp,x2:W-R,y2:T+hp,class:"axis"}));
  const good=(x,y)=>typeof x==="number"&&Number.isFinite(x)&&typeof y==="number"&&Number.isFinite(y)&&x>=xmin&&x<=xmax;
  let sampled=false;
  ss.forEach((s,k)=>{
   const color=PALETTE[k%PALETTE.length],n=s.x.length,stride=Math.max(1,Math.ceil(n/2500));if(stride>1)sampled=true;
   if(s.lower&&s.upper&&stride===1){let top=[],bottom=[];
    const flush=()=>{if(top.length>1)svg.append(sv("polygon",{points:[...top,...bottom.reverse()].join(" "),fill:color,"fill-opacity":.18}));top=[];bottom=[]};
    for(let i=0;i<n;i++){if(good(s.x[i],s.lower[i])&&good(s.x[i],s.upper[i])){top.push(X(s.x[i])+","+Y(s.upper[i]));bottom.push(X(s.x[i])+","+Y(s.lower[i]))}else flush()}flush();
   }
   if(c.kind==="line"&&!s.marker&&stride===1){let segment=[];const flush=()=>{if(segment.length>1)svg.append(sv("polyline",{points:segment.join(" "),stroke:color,"stroke-width":2,fill:"none"}));segment=[]};
    for(let i=0;i<n;i++){if(good(s.x[i],s.y[i]))segment.push(X(s.x[i])+","+Y(s.y[i]));else flush()}flush();}
   for(let i=0;i<n;i+=stride){const x=s.x[i],y=s.y[i];if(!good(x,y))continue;let point;
    if(c.kind==="bar"){const width=Math.max(1,wp/Math.max(1,xmax-xmin)*.72/ss.length),dx=(k-(ss.length-1)/2)*width;point=sv("rect",{x:X(x)+dx-width*.45,y:Math.min(Y(y),Y(0)),width:width*.9,height:Math.max(1,Math.abs(Y(y)-Y(0))),fill:color,rx:2})}
    else point=sv("circle",{cx:X(x),cy:Y(y),r:s.marker?5:c.kind==="scatter"||stride>1?2.8:1.8,fill:color});
    point.append(sv("title",{},s.name+" · "+(labels?.[x]??fmt(x))+" · "+fmt(y)));svg.append(point);
   }
  });
  svg.append(sv("text",{x:L+wp/2,y:H-15,"text-anchor":"middle",class:"chart-label"},c.x_label),sv("text",{x:16,y:T+hp/2,transform:"rotate(-90 16 "+(T+hp/2)+")","text-anchor":"middle",class:"chart-label"},c.y_label));
  host.append(svg);if(sampled)host.append(el("p","Large series: display is a labelled scatter subsample of exact stored points; full numerical data remain available.","muted small"));
 }
 if(c.kind!=="bar"){for(const [label,action] of [["Zoom x +",()=>{const a=tick(domain[0],domain[1],.2),b=tick(domain[0],domain[1],.8);if(a<b)domain=[a,b]}],["Pan left",()=>{const width=domain[1]-domain[0];if(Number.isFinite(width)){const a=Math.max(full[0],domain[0]-width*.3);domain=[a,Math.min(full[1],a+width)]}}],["Pan right",()=>{const width=domain[1]-domain[0];if(Number.isFinite(width)){const b=Math.min(full[1],domain[1]+width*.3);domain=[Math.max(full[0],b-width),b]}}],["Reset",()=>{domain=full.slice()}]]){const b=el("button",label,"ghost");b.onclick=()=>{action();draw()};controls.append(b)}}
 draw();legend(card,ss);return card;
}
function resultBlock(item,label){
 const r=item.result,root=el("section",undefined,"result-block"),head=el("div",undefined,"result-head");
 head.append(el("h3",label||title(r.model_id)),el("span",r.status+" · "+r.evidence_type,"pill"));root.append(head);
 root.append(el("p","Run SHA-256: "+item.sha256,"mono muted small"));
 const download=el("a","Download result JSON");download.href="/api/runs/"+item.sha256;download.download=item.sha256+".json";root.append(download);
 const bundle=el("a","Download research ZIP");bundle.href="/api/export/"+item.sha256;bundle.download=item.sha256+".zip";const exportLine=el("p");exportLine.append(bundle);root.append(exportLine);
 const warn=el("div",undefined,"warning-list");for(const w of r.warnings||[])warn.append(el("p",w));if(warn.childNodes.length)root.append(warn);
 const metrics=el("div",undefined,"metric-grid");
 for(const [k,v] of Object.entries(r.values||{})){if(typeof v!=="number"&&typeof v!=="boolean"&&typeof v!=="string"&&v!==null)continue;const m=el("div",undefined,"metric");m.append(el("span",title(k)),el("strong",fmt(v)));const u=r.units?.[k];if(u)m.append(el("span",[u.quantity,u.scale,u.currency,u.price_base,u.frequency!=="none"?u.frequency:null,u.stock_flow!=="not_applicable"?u.stock_flow:null].filter(Boolean).join(" · ")));metrics.append(m)}
 if(metrics.childNodes.length)root.append(metrics);
 const figures=el("div",undefined,"chart-grid");for(const c of item.charts||[])figures.append(chart(c));root.append(figures);
 const details=el("details",undefined,"fold");details.append(el("summary","Complete numerical artifact and provenance"),el("pre",pretty(r)));root.append(details);
 return root;
}
function renderJob(record){
 $("job-status").textContent=record.kind+" · "+record.status+" · "+record.id+(record.completed_cells?" · "+record.completed_cells+" cells":"")+(record.message?" · "+record.message:"");
 $("cancel").disabled=!["queued","running","cancelling"].includes(record.status);
 if(!record.output)return;
 const root=$("results");root.replaceChildren();const o=record.output;
 if(record.kind==="run")root.append(resultBlock(o));
 else if(record.kind==="compare"){
  if(o.comparison_error)root.append(el("p",o.comparison_error,"warning-list"));
  if(o.comparison)root.append(tableData(["Metric","Baseline","Alternative","Delta","Statuses"],[[o.comparison.metric,o.comparison.baseline,o.comparison.alternative,o.comparison.delta,o.comparison.statuses.join(", ")]]));
  root.append(el("p",o.note,"muted small"));const grid=el("div",undefined,"comparison-grid");grid.append(resultBlock(o.baseline,"Baseline"),resultBlock(o.alternative,"Alternative"));root.append(grid);
 }else{
  if(o.chart)root.append(chart(o.chart));root.append(el("p",o.cells.length+" of "+o.requested_cells+" cells evaluated. Undefined and failed cells are retained.","muted small"));
  root.append(tableData(["Parameter","Status","Run hash","Warnings"],o.cells.map(c=>[fmt(c.parameter_value),c.result.status,c.sha256,c.result.warnings.join(" · ")])));
  const d=el("details",undefined,"fold");d.append(el("summary","Full sweep evidence"),el("pre",pretty(o.cells)));root.append(d);
 }
}
async function watch(id){
 active=id;const generation=++pollGeneration;
 while(generation===pollGeneration){const r=await api("/api/jobs/"+id);if(generation!==pollGeneration)return;renderJob(r);
  if(!["queued","running","cancelling"].includes(r.status)){active=null;await refreshJobs();message("Job "+r.status+(r.message?": "+r.message:"")+".",r.status==="failed");return}
  await new Promise(resolve=>setTimeout(resolve,300));
 }
}
async function submit(request){const r=await api("/api/run",request);message("Submitted local job "+r.id.slice(0,8)+".");await watch(r.id)}
async function initialize(){
 token=(await api("/api/session")).token;catalog=await api("/api/models");examples=await api("/api/examples");
 options($("gallery"),examples.map(e=>[e.id,e.title]));
 loadModel("linear_market");await refreshSaved();await refreshJobs();
 $("model-search").oninput=renderModels;
 $("load-example").onclick=guard(()=>{const e=examples.find(x=>x.id===$("gallery").value);if(!e)throw new Error("Choose an example");loadProject(e.project);$("guide").textContent=e.guide;$("project-name").value="";$("revision").textContent="Unsaved example";message(e.guide)});
 $("validate").onclick=guard(async()=>{project=collect();const r=await api("/api/validate",project);message("Valid experiment · input SHA-256 "+r.sha256)});
 $("run").onclick=guard(async()=>{project=collect();await submit({kind:"run",project})});
 $("save-project").onclick=guard(async()=>{project=collect();const name=saveName();const r=await api("/api/projects/"+name,{project,expected:savedRevisions[name]??null});savedRevisions[name]=r.revision;$("revision").textContent=r.revision;await refreshSaved();message("Saved atomic revision "+r.revision)});
 $("load-saved").onclick=guard(async()=>{const name=$("saved-projects").value;if(!name)throw new Error("Choose a saved experiment");const r=await api("/api/projects/"+name);savedRevisions[name]=r.revision;loadProject(r.project);$("project-name").value=name;$("revision").textContent=r.revision;message("Loaded saved experiment.")});
 $("refresh-jobs").onclick=guard(refreshJobs);
 $("read-headers").onclick=guard(async()=>{const f=$("csv-file").files[0];if(!f||f.size>10000000)throw new Error("Choose a UTF-8 CSV up to 10 MB");currentFile=f;const bytes=new Uint8Array(await f.arrayBuffer());const text=new TextDecoder("utf-8",{fatal:true}).decode(bytes);const headers=headerFields(text,delimiter());if(!headers.length||headers.length>200||headers.some(x=>!x)||new Set(headers).size!==headers.length)throw new Error("Missing or duplicate CSV headers");mappingTable(headers);message("Headers loaded. Set each column type explicitly.")});
 $("import-data").onclick=guard(async()=>{if(!currentFile||currentFile!==$("csv-file").files[0]||!mappedColumns.length)throw new Error("Read the selected file headers first");project=collect();const name=$("dataset-name").value;if(!/^[A-Za-z0-9_-]{1,64}$/.test(name))throw new Error("Invalid dataset name");
  if(project.datasets[name])throw new Error("Dataset name already exists; choose a new immutable dataset name");
  const cols=mappedColumns.map(c=>{const out={source:c.source,name:c.name.value,kind:c.kind.value};if(c.kind.value==="date")out.date_format=c.date.value;if(c.unit.value.trim())out.unit=parseStrict(c.unit.value);return out});
  const schema={columns:cols,delimiter:delimiter(),decimal:$("csv-decimal").value,missing_tokens:parseStrict($("missing-tokens").value),time_column:$("time-column").value||null,frequency:$("data-frequency").value,source:$("dataset-source").value,license:$("dataset-license").value};
  const r=await api("/api/dataset",{csv_base64:encodeBytes(new Uint8Array(await currentFile.arrayBuffer())),schema});project.datasets[name]=r.dataset;renderData();message("Imported "+r.preview.rows+" rows; raw bytes hashed and preserved.")});
 $("bind-dataset").onchange=updateBindingColumns;
 $("add-binding").onclick=guard(()=>{project=collect();const parameter=$("bind-parameter").value,dataset=$("bind-dataset").value,columns=[...$("bind-columns").selectedOptions].map(o=>o.value),orientation=$("bind-orientation").value;
  if(!parameter||!dataset||!columns.length||orientation==="vector"&&columns.length!==1)throw new Error("Choose a parameter, dataset and compatible columns");project.bindings[parameter]={dataset,columns,orientation};delete project.parameters[parameter];updateParameters();renderBindings();renderMetrics();message("Dataset binding applied.")});
 $("pin-baseline").onclick=guard(()=>{project=collect();baseline=clone(project);$("baseline-label").textContent=baseline.title+" · "+baseline.model_id;message("Baseline pinned as an independent project snapshot.")});
 $("compare").onclick=guard(async()=>{if(!baseline)throw new Error("Pin a baseline first");project=collect();await submit({kind:"compare",project:baseline,alternative:project,metric:$("compare-metric").value||null})});
 $("sweep").onclick=guard(async()=>{project=collect();const parameter=$("sweep-parameter").value,metric=$("sweep-metric").value;if(!parameter||!metric)throw new Error("Choose a scalar parameter and result metric");await submit({kind:"sweep",project,parameter,metric,grid:parseStrict($("sweep-grid").value)})});
 $("cancel").onclick=guard(async()=>{if(!active)return;const r=await api("/api/jobs/"+active+"/cancel",{});renderJob(r);message(r.message||"Cancellation recorded.")});
 $("health").textContent="· connected";
}
guard(initialize)();
