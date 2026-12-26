/** Opt-in new-engine title: current actual native controls only.
 * No save reads/writes, no direct gameplay commands, no guessed maps.
 * Install before exact official native loader; namespace must be vc-three-v1.
 */
const PROTOCOL="vc-crossroads-title/1",NS="vc-three-v1",STATES=new Set(["inactive","crossroads_title","new_variant","continue_variant","busy","orientation","unsupported_native_modal"]);
const positive=n=>Number.isSafeInteger(n)&&n>=1&&n<=2147483647;
const actions=new Set(["new","continue","back","new_variant","continue_variant","cancel"]),supported=s=>["crossroads_title","new_variant","continue_variant","busy"].includes(s);
function el(tag,cls,text){const x=document.createElement(tag);if(cls)x.className=cls;if(text!==undefined)x.textContent=text;return x;}
function glyph(name){const ns="http://www.w3.org/2000/svg",s=document.createElementNS(ns,"svg");s.setAttribute("viewBox","0 0 32 32");s.setAttribute("aria-hidden","true");s.classList.add("vct-glyph");const p=document.createElementNS(ns,"path");p.setAttribute("fill","none");p.setAttribute("stroke","currentColor");p.setAttribute("stroke-width","1.6");p.setAttribute("stroke-linecap","round");p.setAttribute("stroke-linejoin","round");
const paths={crest:"M16 2 28 7v11c0 5-5 9-12 12C9 27 4 23 4 18V7z M9 20V11h3v3h2v-6h4v6h2v-3h3v9z M14 20v-4h4v4",new:"M16 5v22M5 16h22",continue:"M12 8 23 16 12 24z",back:"M20 8 12 16l8 8M12 16h14",count:"M6 10h5v5H6zM21 10h5v5h-5zM6 20h5v5H6zM21 20h5v5h-5zM16 5v22",standard:"M4 26h24M7 26v-8l6-6 6 6v8M19 26v-5l7-7v12M13 7v5",timber:"M8 27V8m0 2 5 6H3zm0 8 7 7H1zm14 9V4m0 3 6 6H16zm0 8 8 10H14z",slot:"M7 5h18v22H7zM11 5v9h10V5M11 23h10"};p.setAttribute("d",paths[name]||paths.count);s.append(p);return s;}
function valid(s){
 if(!s||s.schema!==PROTOCOL||typeof s.lease!=="string"||!s.lease.startsWith("title:")||!positive(s.generation)||!positive(s.sequence)||typeof s.active!=="boolean"||!STATES.has(s.state)||s.active!==(s.state!=="inactive")||!Array.isArray(s.rows)||s.rows.length>10||!Array.isArray(s.viewport)||s.viewport.length!==2||!s.viewport.every(Number.isFinite)||!s.labels||typeof s.labels!=="object"||!Number.isInteger(s.picker_count)||![0,2,4,6].includes(s.picker_count))return false;
 const names=new Set(),tokens=new Set();
 for(const r of s.rows){if(!r||typeof r.token!=="string"||!/^title_button:\d+$/.test(r.token)||tokens.has(r.token)||typeof r.name!=="string"||names.has(r.name)||!actions.has(r.action)||typeof r.label!=="string"||r.label.length>120||!r.label.trim()||typeof r.enabled!=="boolean"||![0,2,4,6].includes(r.count)||![0,1,2,3].includes(r.lineage)||!Array.isArray(r.rect)||r.rect.length!==4||!r.rect.every(Number.isFinite)||r.rect[2]<=0||r.rect[3]<=0)return false;
 tokens.add(r.token);names.add(r.name);
 if(s.state==="crossroads_title"){
  if(r.action==="back"){if(r.name!=="RegionalBackToMaps"||r.count!==0||r.lineage!==0)return false;}
  else if(!["new","continue"].includes(r.action)||!r.count||r.lineage!==0||r.name!==(r.action==="new"?"NewPockets":"ContinuePockets")+r.count)return false;
 }else if(s.state==="new_variant"||s.state==="continue_variant"){
  if(r.count!==s.picker_count||!r.count)return false;
  if(r.action==="cancel"){if(r.name!=="CrossroadsCancelPicker"||r.lineage!==0)return false;}
  else if(s.state==="new_variant"){if(r.action!=="new_variant"||![2,3].includes(r.lineage)||r.name!==(r.lineage===2?"CrossroadsNewStandard":"CrossroadsNewTimber"))return false;}
  else if(r.action!=="continue_variant"||![1,2,3].includes(r.lineage)||r.name!=="CrossroadsContinueVersion"+r.lineage)return false;
 }else return false;
 }
 return Object.values(s.labels).every(v=>typeof v==="string"&&v.length<=240);
}
export function installCrossroadsTitle({enabled=false,saveNamespace="",expectedBackend="",parent=document.body,onVisible=()=>{},onEvidence=()=>{},qualifiedTimber4Only=false}={}){
 if(enabled!==true||saveNamespace!==NS||window.ValleyCrownNewEngineSaveNamespace!==NS||!["webgpu","webgl2"].includes(expectedBackend)||!parent)throw Error("Exact explicit new-engine title namespace/host required");
 if(Object.hasOwn(window,"ValleyCrownTitleBridge"))throw Error("Duplicate title bridge host");
 let transport=null,lease=null,snapshot=null,nextId=0,pending=null,visible=false,lastRender="",lastReply=null;
 const requests=[],replies=[];const retain=(a,v)=>{a.push(structuredClone(v));if(a.length>64)a.shift();};
 const root=el("main","vct-root");root.hidden=true;root.setAttribute("aria-label","霧谷王旗");root.dataset.actualNewTitle="true";parent.append(root);
 const setVisible=value=>{root.hidden=!value;if(visible!==value){visible=value;onVisible(value);}};
 const routeQualified=r=>!qualifiedTimber4Only||["back","cancel"].includes(r.action)||r.count===4&&(["new","continue"].includes(r.action)||r.lineage===3&&["new_variant","continue_variant"].includes(r.action));
 const request=row=>{
  const s=snapshot,r=s?.rows.find(x=>x.token===row.token&&x.name===row.name&&x.enabled);
  if(!transport||!s?.active||pending||!r||!routeQualified(r)||!supported(s.state))return;
  const req={schema:PROTOCOL,lease,generation:s.generation,sequence:s.sequence,request_id:++nextId,type:"title_button",token:r.token};
  retain(requests,req);pending={request_id:req.request_id,generation:req.generation,token:req.token};lastRender="";render();onEvidence({kind:"actual-title-ui-request",request:req});
  try{transport(JSON.stringify(req));}catch(e){onEvidence({kind:"actual-title-transport-error",error:String(e)});}
 };
 function actionButton(row,style,icon){
  const b=el("button","vct-button "+style);b.type="button";b.dataset.actualTitleAction=row.action;b.dataset.actualTitleToken=row.token;b.dataset.actualTitleCount=String(row.count);b.dataset.actualTitleLineage=String(row.lineage);b.setAttribute("aria-label",row.label);b.disabled=!row.enabled||!!pending||!routeQualified(row);if(!routeQualified(row)){b.title="本測試版本暫未開放";b.setAttribute("aria-label",row.label+"（未開放）");}b.append(glyph(icon),el("span","",row.label));b.addEventListener("click",()=>request(row));return b;
 }
 function render(){
  const s=snapshot;if(!s?.active||!supported(s.state)){setVisible(false);lastRender="";return;}
  // Claimed menu without actual visible named rows never replaces native.
  if(s.state!=="busy"&&!s.rows.length){setVisible(false);lastRender="";return;}
  const key=JSON.stringify([s.generation,s.state,s.labels,s.rows,pending?.request_id??null]);if(key===lastRender){setVisible(true);return;}lastRender=key;
  const shell=el("div","vct-shell"),brand=el("section","vct-brand");brand.append(glyph("crest"),el("p","vct-eyebrow","VALLEY CROWN"),el("h1","",s.labels.PocketTitle||"霧谷王旗"),el("p","vct-subtitle",s.labels.PocketSubtitle||"實時戰略"));
  const mode=s.labels.PocketMode;if(mode)brand.append(el("p","vct-mode",mode));
  const note=s.labels.PocketSlotStatus;if(note)brand.append(el("p","vct-native-note",note));if(qualifiedTimber4Only)brand.append(el("p","vct-native-note","本測試版本僅四人木材戰場；其他地圖及存檔未開放。"));
  const main=el("section","vct-main"),heading=el("header","vct-heading");
  if(s.state==="crossroads_title"){
   heading.append(el("span","vct-kicker","戰場選擇"),el("h2","","開始戰局"));
   const list=el("div","vct-list");
   const counts=[...new Set(s.rows.filter(r=>r.count&&["new","continue"].includes(r.action)).map(r=>r.count))].sort((a,b)=>a-b);
   for(const n of counts){
    const rows=s.rows.filter(r=>r.count===n),newRow=rows.find(r=>r.action==="new"),cont=rows.find(r=>r.action==="continue"),data=newRow||cont;
    const card=el("article","vct-card"),info=el("div","vct-card-info");info.append(glyph("count"));const text=el("div","");text.append(el("strong","",data.mode_label||String(n)+" 人"));if(data.count_label)text.append(el("small","",data.count_label));info.append(text);card.append(info);
    const controls=el("div","vct-card-actions");if(newRow)controls.append(actionButton(newRow,"vct-primary","new"));if(cont)controls.append(actionButton(cont,"vct-secondary","continue"));card.append(controls);list.append(card);
   }
   main.append(heading,list);const back=s.rows.find(r=>r.action==="back");if(back){const footer=el("footer","vct-footer");footer.append(actionButton(back,"vct-back","back"));main.append(footer);}
  }else if(s.state==="new_variant"||s.state==="continue_variant"){
   const isNew=s.state==="new_variant";heading.append(el("span","vct-kicker",String(s.picker_count)+" 人戰場"),el("h2","",isNew?(s.labels.NewVariantHeading||"選擇戰場"):(s.labels.SavePickerHeading||"選擇存檔")));
   const list=el("div","vct-list vct-picker-list");
   for(const row of s.rows.filter(r=>r.action!=="cancel")){
    const card=el("article","vct-card vct-picker-card"),info=el("div","vct-card-info");info.append(glyph(isNew?(row.lineage===3?"timber":"standard"):"slot"));const text=el("div","");text.append(el("strong","",row.label));
    const details=isNew?(row.lineage===2?s.labels.StandardVariantDetail:s.labels.TimberVariantDetail):null;if(details)text.append(el("small","",details));
    info.append(text);card.append(info,actionButton(row,row.enabled?"vct-primary":"vct-secondary",isNew?"new":"continue"));list.append(card);
   }
   main.append(heading,list);const cancel=s.rows.find(r=>r.action==="cancel");if(cancel){const footer=el("footer","vct-footer");footer.append(actionButton(cancel,"vct-back","back"));main.append(footer);}
  }else{
   heading.append(el("span","vct-kicker","戰局載入"),el("h2","","處理中"));main.append(heading,el("div","vct-loading","等候遊戲確認"));
  }
  const status=el("div","vct-status",pending?"正在確認遊戲指令…":lastReply&&!lastReply.accepted?"指令未執行，請按實際可用選項":"");status.setAttribute("aria-live","polite");main.append(status);
  shell.append(brand,main);root.replaceChildren(shell);setVisible(true);
 }
 function apply(s){
  if(!valid(s)||s.lease!==lease||snapshot&&(s.sequence<=snapshot.sequence||s.generation<snapshot.generation))return false;
  if(!snapshot||s.generation!==snapshot.generation){nextId=0;pending=null;}
  snapshot=s;render();return true;
 }
 const host=Object.freeze({protocol:PROTOCOL,enabled:true,attach(cb,id){
  if(typeof cb!=="function"||typeof id!=="string"||!id.startsWith("title:"))return;
  transport=cb;lease=id;snapshot=null;pending=null;nextId=0;lastRender="";lastReply=null;setVisible(false);
 },receive(raw,id){
  if(id!==lease||typeof raw!=="string"||raw.length>32768)return;
  let q;try{q=JSON.parse(raw);}catch{return;}
  if(!q||q.schema!==PROTOCOL||q.lease!==lease||!["snapshot","reply"].includes(q.type))return;
  if(q.type==="reply"){
   if(!positive(q.request_id)||typeof q.accepted!=="boolean"||typeof q.reason!=="string")return;
   const requestMatch=pending?.request_id===q.request_id?pending:null;if(requestMatch){pending=null;lastRender="";lastReply={accepted:q.accepted,reason:q.reason};}
   retain(replies,{lease,request_id:q.request_id,accepted:q.accepted,reason:q.reason,generation:requestMatch?.generation??null,token:requestMatch?.token??null});onEvidence({kind:"actual-title-native-reply",request_id:q.request_id,accepted:q.accepted,reason:q.reason});
  }
  const applied=apply(q.snapshot);if(!applied&&q.type==="reply")render();
 },detach(id){if(id!==lease)return;transport=null;lease=null;snapshot=null;pending=null;lastRender="";setVisible(false);}});
 Object.defineProperty(window,"ValleyCrownTitleBridge",{value:host,writable:false,configurable:false});
 // Sole read-only observation for private raw browser QA, no command hooks.
 Object.defineProperty(window,"ValleyCrownTitleStatus",{value:Object.freeze({read:()=>structuredClone({snapshot,visible,pending,lastReply,expectedBackend,requests,replies})}),writable:false,configurable:false});
 return Object.freeze({root,read:()=>window.ValleyCrownTitleStatus.read()});
}
