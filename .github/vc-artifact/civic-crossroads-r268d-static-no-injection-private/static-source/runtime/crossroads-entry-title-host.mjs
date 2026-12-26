// Actual ordinary native title entry only; no save or routing shortcut.
export function installCrossroadsEntryTitle({enabled=false,saveNamespace="",expectedBackend="",parent=document.body,onVisible=()=>{},allowLegacy=true}={}){
 const protocol="vc-crossroads-entry-title/1";
 if(enabled!==true||saveNamespace!=="vc-three-v1"||window.ValleyCrownNewEngineSaveNamespace!==saveNamespace||!["webgpu","webgl2"].includes(expectedBackend)||!parent)throw Error("Explicit new-engine entry required");
 if(Object.hasOwn(window,"ValleyCrownEntryTitleBridge"))throw Error("Duplicate entry host");
 const allowed={primary:{TitleCompactV5:"open_maps"},map_selector:{CompactV5CivicProduct:"open_civic",CompactV5Back:"back"},civic_title:{OpenCrossroads:"open_crossroads",RegionalBackToMaps:"back"},busy:{},inactive:{}};
 const pos=n=>Number.isSafeInteger(n)&&n>=1&&n<=2147483647;
 const el=(tag,cls,t)=>{const a=document.createElement(tag);if(cls)a.className=cls;if(t!==undefined)a.textContent=t;return a;};
 const root=el("main","vct-root");root.hidden=true;root.dataset.actualNewEntry="true";root.setAttribute("aria-label","霧谷王旗 · 戰場入口");parent.append(root);
 let callback=null,lease=null,snapshot=null,pending=null,lastReply=null,id=0,visible=false,fallback=false,lastRender="";
 const requests=[],replies=[];
 function retain(list,item){list.push(structuredClone(item));if(list.length>64)list.shift();}
 function show(value){root.hidden=!value;if(visible!==value){visible=value;onVisible(value);}}
 function valid(s){
  if(!s||s.schema!==protocol||s.lease!==lease||!pos(s.generation)||!pos(s.sequence)||!Object.hasOwn(allowed,s.state)||s.active!==(s.state!=="inactive")||!s.labels||typeof s.labels!=="object"||!Array.isArray(s.rows)||s.rows.length>2)return false;
  const seen=new Set();for(const r of s.rows){
   if(!r||!Object.hasOwn(allowed[s.state],r.name)||allowed[s.state][r.name]!==r.action||seen.has(r.name)||typeof r.token!=="string"||!/^entry_button:\d+$/.test(r.token)||typeof r.label!=="string"||!r.label.trim()||r.label.length>120||typeof r.enabled!=="boolean"||!Array.isArray(r.rect)||r.rect.length!==4||!r.rect.every(Number.isFinite)||r.rect[2]<=0||r.rect[3]<=0)return false;seen.add(r.name);
  }
  return Object.values(s.labels).every(v=>typeof v==="string"&&v.length<=240);
 }
 function request(row){
  if(!callback||!snapshot?.active||pending||!snapshot.rows.some(r=>r.name===row.name&&r.token===row.token&&r.enabled))return;
  const q={schema:protocol,lease,generation:snapshot.generation,sequence:snapshot.sequence,request_id:++id,type:"entry_button",token:row.token};
  pending=q;retain(requests,q);lastRender="";render();callback(JSON.stringify(q));
 }
 function render(){
  const s=snapshot;if(!s?.active||fallback||(!s.rows.length&&s.state!=="busy")){show(false);lastRender="";return;}
  const key=JSON.stringify([s.generation,s.state,s.labels,s.rows,pending?.request_id,lastReply]);if(key===lastRender){show(true);return;}lastRender=key;
  const shell=el("div","vct-shell"),brand=el("section","vct-brand");
  const mark=el("div","vct-entry-medallion","VC");mark.setAttribute("aria-hidden","true");
  brand.append(mark,el("p","vct-eyebrow","VALLEY CROWN"),el("h1","","霧谷王旗"),el("p","vct-subtitle",s.labels.PocketSubtitle||"戰場入口"));
  if(s.labels.PocketTitle)brand.append(el("p","vct-mode",s.labels.PocketTitle));if(!allowLegacy)brand.append(el("p","vct-native-note","本測試版本只開放四人木材戰場。"));
  const main=el("section","vct-main"),heading=el("header","vct-heading");
  heading.append(el("span","vct-kicker","新引擎入口"),el("h2","",({primary:"進入戰場",map_selector:"選擇戰區",civic_title:"戰場入口",busy:"處理中"})[s.state]));main.append(heading);
  const list=el("div","vct-list");
  for(const row of s.rows){const b=el("button","vct-button "+(row.action==="back"?"vct-back":"vct-primary"));b.type="button";b.disabled=!row.enabled||!!pending;b.dataset.actualEntryAction=row.action;b.dataset.actualEntryToken=row.token;b.append(el("span","",row.label));b.addEventListener("click",()=>request(row));list.append(b);}
  if(s.state==="busy")list.append(el("div","vct-loading","等候遊戲確認"));main.append(list);
  const note=el("p","vct-native-note",s.labels.SelectorDescription||s.labels.TitleStatus||s.labels.PocketSlotStatus||"");if(note.textContent)main.append(note);
  if(s.state!=="busy"&&allowLegacy){
   const other=el("button","vct-button vct-back","其他原生選單（舊版路線）");other.type="button";other.addEventListener("click",()=>{fallback=true;show(false);});main.append(other);
  }
  const status=el("p","vct-status",pending?"正在確認遊戲指令…":lastReply&&!lastReply.accepted?"指令未執行，請按實際選項":"");status.setAttribute("aria-live","polite");main.append(status);shell.append(brand,main);root.replaceChildren(shell);show(true);
 }
 const host=Object.freeze({protocol,enabled:true,attach(cb,l){
  if(typeof cb!=="function"||typeof l!=="string"||!l.startsWith("entry:"))return;callback=cb;lease=l;snapshot=null;id=0;pending=null;fallback=false;lastReply=null;lastRender="";show(false);
 },receive(raw,l){
  if(l!==lease||typeof raw!=="string"||raw.length>32768)return;let q;try{q=JSON.parse(raw);}catch{return;}
  if(!q||q.schema!==protocol||q.lease!==lease||!["snapshot","reply"].includes(q.type))return;
  if(q.type==="reply"&&pos(q.request_id)&&typeof q.accepted==="boolean"&&typeof q.reason==="string"){retain(replies,{lease,request_id:q.request_id,accepted:q.accepted,reason:q.reason,generation:pending?.request_id===q.request_id?pending.generation:null,token:pending?.request_id===q.request_id?pending.token:null});if(pending?.request_id===q.request_id){pending=null;lastReply=q;lastRender="";}}
  const s=q.snapshot;if(!valid(s)||snapshot&&(s.sequence<=snapshot.sequence||s.generation<snapshot.generation))return;
  if(!snapshot||s.generation!==snapshot.generation){id=0;pending=null;fallback=false;}
  snapshot=s;render();
 },detach(l){if(l!==lease)return;callback=null;lease=null;snapshot=null;pending=null;show(false);}});
 Object.defineProperty(window,"ValleyCrownEntryTitleBridge",{value:host,writable:false,configurable:false});
 Object.defineProperty(window,"ValleyCrownEntryTitleStatus",{value:Object.freeze({read:()=>structuredClone({snapshot,visible,pending,expectedBackend,fallback,requests,replies})}),writable:false,configurable:false});
 return Object.freeze({root,read:()=>window.ValleyCrownEntryTitleStatus.read()});
}
