import {logical,ground,current,minimapRows,boundedMinimapPan,pickCommands,ownsCommand,createHexMinimap} from "./console-contract-count.mjs";
import {selectedCurrent,observedCostStatus} from "./premium-console-presentation.mjs";
import {actualPrice} from "./verified-command-portraits.mjs";
const NS="http://www.w3.org/2000/svg";
// New purpose-drawn wheat, stacked logs and ore icons; no fabricated source
// photos, external requests or changes to authoritative resource ids.
const RESOURCE_ART=Object.freeze({
 food:{body:"M11 21 11 5M11 12C5 12 4 7 5 5c4 1 6 3 6 7M11 10c6 0 8-5 7-7-4 1-7 3-7 7M11 18c-6 0-8-4-7-6 4 1 6 3 7 6M11 16c6 0 8-4 7-6-4 1-7 3-7 6",fill:false},
 wood:{body:"M4 7 16 3l5 3-12 5-5-2zM3 13l12-4 6 4-12 5-6-2zM3 19l12-4 5 3-12 4z",fill:true},
 iron:{body:"M3 14 7 6l7-2 7 7-3 9-10 1zM7 6l5 6 9-1M12 12l-4 9",fill:true}
});
function resourceGlyph(k){const x=RESOURCE_ART[k],svg=document.createElementNS(NS,"svg");svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("aria-hidden","true");svg.classList.add("vc-count-resource-glyph","vc-count-"+k);const p=document.createElementNS(NS,"path");p.setAttribute("d",x.body);p.setAttribute("fill",x.fill?"currentColor":"none");p.setAttribute("stroke","currentColor");p.setAttribute("stroke-width",x.fill?"1.1":"2");p.setAttribute("stroke-linecap","round");p.setAttribute("stroke-linejoin","round");svg.append(p);return svg;}

const icons={
 food:"M5 19C5 12 12 5 19 3M12 11c-1-4 2-6 5-7M11 13c4 0 7-2 8-6M8 16c-2-3-1-6 1-8M8 17c4 1 8-2 10-4",
 wood:"M3 7 15 3l6 5-12 5-6-6Zm0 0v8l6 6 12-5V8M9 13v8M6 11v3",
 iron:"M4 16 8 5l10-2 3 9-6 8-11-4Zm4-11 7 15M18 3l-3 17",
 build:"M3 11 12 3l9 8M6 9v12h12V9M10 21v-7h4v7",
 train:"M12 3v3M8 19v-5h8v5M4 21h16M7 9l5-4 5 4v4H7z",
 attack:"M4 20 19 5M12 5h7v7M6 13l5 5M3 21l3-3",
 cancel:"M5 5 19 19M19 5 5 19",
 research:"M9 4h6M11 4v6L5 19c-1 2 15 2 14 0l-6-9V4M9 14h6",
 rally:"M5 21V4l13 3-4 5H5",
 command:"M5 5h14v14H5zM9 9h6M9 12h6M9 15h4"
};
const svg=name=>{const s=document.createElementNS(NS,"svg");s.setAttribute("viewBox","0 0 24 24");s.setAttribute("aria-hidden","true");const p=document.createElementNS(NS,"path");p.setAttribute("d",icons[name]||icons.command);s.append(p);return s;};
const make=(tag,cl,txt)=>{const e=document.createElement(tag);if(cl)e.className=cl;if(txt!==undefined)e.textContent=txt;return e;};
const button=(label,cl)=>{const b=make("button",cl,label);b.type="button";return b;};
const actorNames={worker:"村民",spear:"長矛兵",bow:"弓箭手",horse:"騎兵",armor:"重甲兵",ram:"攻城槌",guardian:"護盾兵"};
const siteNames={house:"民居",barracks:"兵營",stable:"馬廄",market:"市場",warehouse:"貨倉",range:"射箭場"};
function cmdIcon(c){const a=c.action.toLowerCase(),s=c.label;
 if(/cancel|取消/.test(a+" "+s))return "cancel";
 if(/rally|集結/.test(a+" "+s))return "rally";
 if(/build|建造|建築|房屋|兵營|馬廄/.test(a+" "+s))return "build";
 if(/hire|train|生產|招募|訓練/.test(a+" "+s))return "train";
 if(/attack|攻擊/.test(a+" "+s))return "attack";
 if(/tech|research|升級|研究/.test(a+" "+s))return "research";
 return "command";
}
function exactCountNativeFieldDeck(all){
 if(!Array.isArray(all))return null;const closes=all.filter(c=>c.method==="presentation_control"&&c.action==="deck_close");if(closes.length!==1)return null;const close=closes[0],commands=all.filter(c=>c!==close);
 if(!Array.isArray(commands)||!close||close.method!=="presentation_control"||close.action!=="deck_close"||typeof close.token!=="string"||close.display_cost!=null)return null;
 const cats=commands.filter(c=>c.method==="set_deck_category"),nav=commands.filter(c=>c.method==="presentation_control"&&["deck_next","deck_prev"].includes(c.action)),actions=commands.filter(c=>c.method==="command"||c.method==="grand_slot");
 if(cats.length!==3||new Set(cats.map(c=>c.action)).size!==3||!cats.every(c=>["build","train","economy"].includes(c.action)&&c.display_cost==null)||nav.length>2||new Set(nav.map(c=>c.action)).size!==nav.length||nav.some(c=>c.display_cost!=null)||actions.length>4||cats.length+nav.length+actions.length!==commands.length)return null;
 const rows=[...cats,close,...nav,...actions];if(rows.some(c=>typeof c.token!=="string"||!c.token||typeof c.label!=="string"||!c.label.trim())||new Set(rows.map(c=>c.token)).size!==rows.length)return null;
 return {cats,close,nav,actions};
}

/** Parent supplies the actual scene and actual R180 client. Never write model,
 * invent commands, route saves or establish new native authority here.
 * Native fallback callback MUST be a real, separate reviewed host UI surface.
 * It displays old canvas only while bridge inactive/paused/menu, until new
 * authoritative lifecycle bridge exists. No public-ready claim. */
export function mountBattleConsole({parent,client,canvas=make("canvas","vc-world"),onNativeMenu,onHold=()=>{},onGesture=()=>{},expectedBackend="webgpu",compactCountConsole=true,verifiedPortraits=null,privateLayoutReview=false}){
 if(!parent||!client||typeof onNativeMenu!=="function")throw Error("Actual authority menu host required");
 const host=make("section","vc-battle");host.setAttribute("aria-label","霧谷王旗 · 戰場指揮介面");canvas.className="vc-world";host.append(canvas);
 const top=make("header","vc-top"),resources=make("div","vc-resources"),vals=[],resourceSlots=[];
 for(const [k,name] of [["food","糧食"],["wood","木材"],["iron","鐵礦"]]){
  const box=make("div","vc-resource"),title=make("small",null,name),v=make("strong",null,"—"),original=svg(k),compact=resourceGlyph(k);box.append(original,title,v);resources.append(box);vals.push(v);resourceSlots.push({box,original,compact});
 }
 const phase=make("div","vc-phase"),age=make("strong",null,"—"),timer=make("small",null,"—");phase.append(age,timer);
 const lifetop=make("div","vc-lifetop");top.append(resources,phase,make("div","vc-top-spacer"),lifetop);host.append(top);
 const msg=make("div","vc-message"),box=make("div","vc-box");box.hidden=true;host.append(msg,box);
 const bottom=make("div","vc-bottom"),mapbox=make("section","vc-map"),map=make("canvas");map.width=map.height=256;map.tabIndex=0;map.setAttribute("role","img");map.setAttribute("aria-label","已探索地圖；點擊可移向指定方向");mapbox.append(map,make("div","vc-minimap-caption","戰術地圖 · 點按移動"));
 const inspect=make("section","vc-inspector"),it=make("h2",null,"選取"),inm=make("strong",null,"未有選取"),detail=make("div","vc-detail");inspect.append(it,inm,detail);
 const portraitSlot=make("div","vc-count-dossier-portrait"),inspectText=make("div","vc-count-dossier-text");portraitSlot.hidden=true;
 const deck=make("section","vc-deck"),cmds=make("div","vc-cmds"),pages=make("div","vc-pages"),prev=button("‹"),next=button("›"),cap=make("div","vc-deck-caption"),captext=make("span",null,"指揮"),pageText=make("span");prev.setAttribute("aria-label","上一頁指令");next.setAttribute("aria-label","下一頁指令");pages.append(prev,next);cap.append(captext,pageText);deck.append(cmds,pages,cap);bottom.append(mapbox,inspect,deck);host.append(bottom);
 const lifeModal=make("section","vc-life-modal"),lifeCard=make("div","vc-life-card"),lifeTitle=make("h2"),lifeDetail=make("p"),lifeButtons=make("div","vc-life-buttons"),lifeMap=make("canvas","vc-life-map");lifeMap.width=lifeMap.height=256;lifeModal.hidden=true;lifeMap.hidden=true;const legend=make('div','vc-map-legend');legend.hidden=true;legend.setAttribute('aria-label','地圖圖例');for(const [label,shade] of [['現時可見','#394c35'],['已探索','#212e20'],['未探索','#101816'],['鏡頭範圍','#f4e3a5']]){const r=make('div','vc-map-legend-row'),sw=make('span','vc-map-swatch');if(label==='鏡頭範圍')sw.style.borderColor=shade;else sw.style.background=shade;r.append(sw,make('span',null,label));legend.append(r);}lifeCard.append(lifeTitle,lifeDetail,lifeMap,legend,lifeButtons);lifeModal.append(lifeCard);host.append(lifeModal);
 const holding=make("div","vc-hold"),holdTitle=make("strong",null,"3D 戰場載入中"),holdMsg=make("p",null,"載入新戰場引擎與實際遊戲資料。"),returnBtn=button("返回原始遊戲（研究模式）");holding.append(holdTitle,holdMsg,returnBtn);host.append(holding);parent.append(host);
 let compact=false,portraitKey=null,snapshot=null,result=null,page=0,commands=[],cols=4,key="",cache="",paintKey="",lifeKey="",closed=false,gestureSession=null,multi=false,pinch=null;const active=new Map();
 function setLayoutVariant(next){
  if(typeof next!=="boolean")throw Error("Exact count layout variant");
  if(next===compact)return;
  compact=next;host.classList.toggle("vc-count-console-v2",compact);key="";portraitKey=null;
  for(const {box,original,compact:mark} of resourceSlots)box.replaceChild(compact?mark:original,compact?original:mark);
  if(compact){inspectText.append(it,inm,detail);inspect.append(portraitSlot,inspectText);portraitSlot.hidden=true;}
  else{portraitSlot.replaceChildren();portraitSlot.remove();inspectText.remove();inspect.append(it,inm,detail);deck.style.removeProperty("--vc-count-deck-width");host.classList.remove("vc-count-one-command");}
  if(snapshot?.active)sync(snapshot,result);
 }
 setLayoutVariant(compactCountConsole);
 const listeners=[];function listen(e,type,fn,options){e.addEventListener(type,fn,options);listeners.push(()=>e.removeEventListener(type,fn,options));}
 function resetGesture(){active.clear();gestureSession=null;multi=false;pinch=null;box.hidden=true;}
 function fail(err){msg.textContent=String(err);onHold(String(err));}
 function renderReady(){
  if(!snapshot?.active||result?.actual_backend!==expectedBackend||result.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||result.missing?.length!==0||result.session!==snapshot.session||result.sequence!==snapshot.sequence)return false;
  const r=canvas.getBoundingClientRect(),[, ,w,h]=snapshot.view.logical_rect;
  return r.width>0&&r.height>0&&Math.abs(r.width/r.height-w/h)<.035;
 }
 function available(){return renderReady()&&snapshot.input_allowed&&snapshot.hud.lifecycle_state==="battle"&&Array.isArray(snapshot.hud.world_input_exclusions)&&typeof client.worldTap==="function"&&typeof client.worldBox==="function";}
 function run(f){try{f();}catch(e){fail(e);}}
 const nativeControls=new WeakMap();let nativeTouch=null,compatTouch=null;
 function nativeControlContext(b){
  if(closed||host.hidden||!b.isConnected||!host.contains(b)||b.hidden||b.disabled||!renderReady())return null;
  const now=client.snapshot,shown=snapshot;if(!now?.active||!shown?.active||now.session!==shown.session)return null;
  const life=!!b.dataset.actualLifecycleAction,action=life?b.dataset.actualLifecycleAction:b.dataset.actualAction,token=b.dataset.actualToken;
  const r=b.getBoundingClientRect(),rect=[r.x,r.y,r.width,r.height];if(!action||!token||!rect.every(Number.isFinite)||r.width<44||r.height<44||(!life&&!available()))return null;
  function signature(s){const h=s.hud;if(!life&&(!s.input_allowed||h.lifecycle_state!=="battle"))return null;
   const rows=(life?h.lifecycle_commands:h.commands)?.filter(x=>x.token===token&&x.action===action&&x.label===b.getAttribute("aria-label"));
   if(rows?.length!==1)return null;const row=rows[0];if(!Array.isArray(row.rect)||row.rect.length!==4||!row.rect.every(Number.isFinite))return null;
   if(life)return JSON.stringify([s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect]);
   // These exact native presentation-only actions open/close/page an existing deck.
   // Their native token owns selection/pending/category/page/rect; unrelated
   // bank and ordinary current-fog changes across a costless presentation touch
   // cannot authorize any paid or world action. Require live/rendered coherence
   // of BOTH at each event; never accept stale displayed authority.
   const presentationOnly=row.display_cost==null&&((row.method==="presentation_control"&&["deck_open","deck_close","deck_next","deck_prev"].includes(action))||(row.method==="set_deck_category"&&["build","train","economy"].includes(action)));
   // Six-player ordinary exploration can advance during a real costless
   // touch. Cross-endpoint explored is not action authority for exactly these
   // menu commands. At each endpoint require the same actual current model,
   // current native/displayed sequence and both complete fog arrays + bank.
   if(presentationOnly&&(now.sequence!==shown.sequence||typeof now.native_viewport_recovery?.actual_model_identity!=="string"||now.native_viewport_recovery.actual_model_identity!==shown.native_viewport_recovery?.actual_model_identity||JSON.stringify(now.hud.bank)!==JSON.stringify(shown.hud.bank)||typeof now.terrain?.current_b64!=="string"||typeof now.terrain?.explored_b64!=="string"||now.terrain.current_b64!==shown.terrain?.current_b64||now.terrain.explored_b64!==shown.terrain?.explored_b64))return null;
   const context=[s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect,row.display_cost??null,h.selected,h.pending,h.facility,presentationOnly?null:h.bank,h.deck_category??null,s.view,presentationOnly?null:s.terrain?.current_b64,presentationOnly?null:s.terrain?.explored_b64];
   if(presentationOnly)context.push(s.native_viewport_recovery.actual_model_identity);
   return JSON.stringify(context);
  }
  const a=signature(now),d=signature(shown);return a!==null&&a===d?a:null;
 }
 function nativeButtonAt(e){return e.composedPath().find(x=>nativeControls.has(x)&&host.contains(x))??null;}
 function nativeTouchInside(b,e){const hit=document.elementFromPoint(e.clientX,e.clientY);return !!hit&&(hit===b||b.contains(hit));}
 function touchGeneratedClick(e){return e.pointerType==="touch"||e.sourceCapabilities?.firesTouchEvents===true;}
 function bindNativeButton(b,f){nativeControls.set(b,f);b.addEventListener("click",e=>{if(!e.isTrusted||touchGeneratedClick(e))return;f();});}
 function cancelNativeTouch(){if(nativeTouch)nativeTouch.valid=false;}
 listen(document,"pointerdown",e=>{
  if(!e.isTrusted)return;
  compatTouch=null;
  if(e.pointerType!=="touch"){cancelNativeTouch();return;}
  if(nativeTouch&&nativeTouch.id!==e.pointerId){cancelNativeTouch();if(!e.isPrimary)return;nativeTouch=null;}
  if(!e.isPrimary)return;
  const b=nativeButtonAt(e),context=b?nativeControlContext(b):null;
  nativeTouch=b?{b,id:e.pointerId,x:e.clientX,y:e.clientY,context,valid:!!context&&nativeTouchInside(b,e)}:null;
 },true);
 listen(document,"pointermove",e=>{
  const q=nativeTouch;if(!q||!e.isTrusted||q.id!==e.pointerId)return;
  if(Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||nativeControlContext(q.b)!==q.context)q.valid=false;
 },true);
 listen(document,"pointercancel",e=>{if(nativeTouch?.id===e.pointerId)cancelNativeTouch();},true);
 listen(document,"pointerup",e=>{
  const q=nativeTouch;if(!q||q.id!==e.pointerId||e.pointerType!=="touch"||!e.isTrusted)return;
  nativeTouch=null;
  compatTouch={id:q.id,x:e.clientX,y:e.clientY,b:q.b};
  if(!q.valid||!e.isPrimary||Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||!nativeTouchInside(q.b,e)||nativeControlContext(q.b)!==q.context)return;
  nativeControls.get(q.b)?.();
 },true);
 listen(document,"click",e=>{
  const q=compatTouch;if(!q||!e.isTrusted||e.detail===0||Math.hypot(e.clientX-q.x,e.clientY-q.y)>2)return;
  const exactPointer=e.pointerType==="touch"&&e.pointerId===q.id;
  const exactTouchFallback=e.sourceCapabilities?.firesTouchEvents===true&&(e.pointerId==null||e.pointerId===q.id);
  if(!exactPointer&&!exactTouchFallback)return;
  compatTouch=null;e.preventDefault();e.stopImmediatePropagation();
 },true);
 function openNative(){resetGesture();onNativeMenu({session:snapshot?.session??null,reason:"actual-native-lifecycle"});}
 listen(returnBtn,"click",openNative);
 const lifeNames={battle:"戰場",paused:"暫停",confirm:"確認操作",saving:"儲存中",match_menu:"對局選單",map:"戰術地圖",debrief:"戰局結果",orientation:"畫面方向",inactive:"未有對局"};
 function lifeButtonsNow(s){
  const rows=s.hud.lifecycle_commands??[],state=s.hud.lifecycle_state,k=JSON.stringify([s.session,state,rows.map(c=>[c.token,c.action,c.label]),renderReady()]);
  lifeTitle.textContent=lifeNames[state]||"遊戲狀態";lifeDetail.textContent=s.hud.lifecycle_label||"";lifeMap.hidden=state!=="map";legend.hidden=state!=="map";lifeCard.classList.toggle('vc-map-large',state==='map');
  lifeModal.hidden=state==="battle"||!renderReady();if(k===lifeKey)return;lifeKey=k;lifetop.replaceChildren();lifeButtons.replaceChildren();
  for(const c of rows){
   if(!c.label?.trim())continue;
   const b=button(c.label,"vc-life-action");b.dataset.actualLifecycleAction=c.action;b.dataset.actualLifecycleToken=c.token;b.dataset.actualToken=c.token;b.setAttribute("aria-label",c.label);const sid=s.session;
   bindNativeButton(b,()=>run(()=>{const now=client.snapshot;if(!now?.active||now.session!==sid||!now.hud.lifecycle_commands?.some(x=>x.token===c.token)||typeof client.lifecycle!=="function")throw Error("實際選單指令已失效");resetGesture();const rid=client.lifecycle(c.token);onGesture({type:"lifecycle",request_id:rid,token:c.token,action:c.action});}));
   b.disabled=!renderReady();(state==="battle"?lifetop:lifeButtons).append(b);
  }
 }
 function buttons(force=false){
  deck.hidden=commands.length===0;
  if(!commands.length){page=0;cmds.replaceChildren();pages.hidden=true;key="";host.classList.remove("vc-count-one-command","vc-count-native-rails");deck.classList.remove("vc-count-native-rails","vc-count-rails-stacked","vc-count-rails-compact-split");return;}
  let n,field=null,stacked=false,groupWidth=0,navWidth=0,actionWidth=0,actionCard=0,navCols=0,compactSplit=false;
  if(compact){
   const narrow=host.clientWidth<=660,card=narrow?64:76,gap=4,edge=10,pager=96;
   const mapW=Math.ceil(mapbox.getBoundingClientRect().width),insW=host.classList.contains("vc-no-selection")?0:Math.ceil(inspect.getBoundingClientRect().width),layoutGap=12;
   const budget=Math.max(44,bottom.clientWidth-mapW-insW-layoutGap);
   const exact=exactCountNativeFieldDeck(commands);
   if(exact){
    const reserve=host.classList.contains("vc-no-selection")?0:Math.max(insW,parseFloat(getComputedStyle(host).getPropertyValue("--count-inspect"))||0);
    const groupBudget=Math.max(44,Math.min(budget,bottom.clientWidth-mapW-reserve-layoutGap)),navN=exact.cats.length+1+exact.nav.length,acts=exact.actions.length;
    actionCard=narrow?64:76;navCols=navN;navWidth=navN*44+(navN-1)*3;actionWidth=acts?acts*actionCard+(acts-1)*4:96;
    const horizontal=edge+navWidth+actionWidth+9,vertical=edge+Math.max(navWidth,actionWidth);
    if(groupBudget>=vertical){field=exact;stacked=groupBudget<horizontal;groupWidth=stacked?vertical:horizontal;
     // Small mobile only: actual 568 native page measured 44px row above two
     // paid cards, leaving blank rail area and 134px deck height. Put the same
     // native category/nav tokens in at most 2 rows beside the exact paid cards.
     // If they do not fit with intact card widths, preserve prior stacked layout.
     if(narrow&&stacked){const nc=Math.ceil(navN/2),nw=nc*44+(nc-1)*3,side=edge+nw+actionWidth+9;if(groupBudget>=side){navCols=nc;navWidth=nw;groupWidth=side;stacked=false;compactSplit=true;}}
    }
   }
   const fit=space=>Math.max(1,Math.min(6,Math.floor((space-edge+gap)/(card+gap))));
   const single=commands.length===1&&commands[0].method==="presentation_control"&&commands[0].action==="deck_open";
   const bareFit=fit(budget),needsPager=!single&&commands.length>bareFit;n=single?1:Math.min(commands.length,fit(budget-(needsPager?pager:0)));
   const width=field?groupWidth:single?Math.min(budget,narrow?94:110):Math.min(budget,edge+n*card+(n-1)*gap+(commands.length>n?pager:0));
   deck.style.setProperty("--vc-count-deck-width",Math.max(44,width)+"px");host.classList.toggle("vc-count-one-command",single);
  }else{
   const cs=getComputedStyle(deck),gap=parseFloat(cs.columnGap)||0,pad=(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0),width=Math.max(44,deck.clientWidth-pad);
   const wide=Math.max(1,Math.min(6,Math.floor((width+4)/52)));n=commands.length<=wide?wide:Math.max(1,Math.min(6,Math.floor((width-44-gap+4)/52)));
  }
  const grouped=!!field;host.classList.toggle("vc-count-native-rails",grouped);deck.classList.toggle("vc-count-native-rails",grouped);deck.classList.toggle("vc-count-rails-stacked",grouped&&stacked);deck.classList.toggle("vc-count-rails-compact-split",grouped&&compactSplit);
  if(grouped){deck.style.setProperty("--count-native-nav-width",navWidth+"px");deck.style.setProperty("--count-native-action-width",actionWidth+"px");deck.style.setProperty("--count-native-action-card",actionCard+"px");deck.style.setProperty("--count-native-actions",Math.max(1,field.actions.length));deck.style.setProperty("--count-native-nav",navCols);}
  else for(const name of ["--count-native-nav-width","--count-native-action-width","--count-native-action-card","--count-native-actions","--count-native-nav"])deck.style.removeProperty(name);
  if(n!==cols){cols=n;force=true;}
  cmds.style.setProperty("--deck-cols",cols);
  const limit=grouped?1:Math.max(1,Math.ceil(commands.length/cols));page=Math.max(0,Math.min(page,limit-1));
  const nk=JSON.stringify([snapshot?.session,page,cols,grouped,stacked,compactSplit,groupWidth,snapshot?.hud.deck_category??null,commands.map(c=>[c.token,c.action,c.label,...(compact?[c.method,c.display_cost??null,observedCostStatus(c,snapshot.hud.bank,actualPrice)?.map(x=>x.short)??null]:[])]),available(),compact]);if(nk===key&&(!force||grouped))return;key=nk;
  pages.hidden=limit<=1;deck.hidden=commands.length===0;deck.classList.toggle("vc-with-pages",limit>1);
  const frag=document.createDocumentFragment(),navRail=grouped?make("div","vc-count-native-nav"):null,actionRail=grouped?make("div","vc-count-native-actions"):null;
  if(grouped){frag.append(navRail,actionRail);}
  const list=grouped?[...field.cats,field.close,...field.nav,...field.actions]:commands.slice(page*cols,(page+1)*cols);
  for(const cmd of list){
   const b=button(undefined,"vc-cmd"),s=make("span","vc-label",cmd.label),portrait=compact?verifiedPortraits?.element(cmd,snapshot.hud):null;b.append(portrait??svg(cmdIcon(cmd)),s);
   if(compact){const price=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);if(price){const cost=make("span","vc-count-price");for(let i=0;i<3;i++)if(price[i].amount){const chip=make("span","vc-count-cost");chip.classList.toggle("vc-count-short",price[i].short);chip.append(resourceGlyph(["food","wood","iron"][i]),document.createTextNode(String(price[i].amount)+(price[i].short?"!":"")));chip.title=["糧食","木材","鐵礦"][i]+(price[i].short?"不足":"")+" "+price[i].amount;cost.append(chip);}b.append(cost);}}
   b.title=cmd.label;b.setAttribute("aria-label",cmd.label);b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;b.disabled=!available();const sid=snapshot.session;
   bindNativeButton(b,()=>run(()=>{if(!available()||!ownsCommand(client.snapshot,sid,cmd.token))throw Error("指令已失效，請重新選取");const rid=client.command(cmd.token);onGesture({type:"command",request_id:rid,token:cmd.token,action:cmd.action});}));
   if(grouped){const menu=cmd.method==="presentation_control"||cmd.method==="set_deck_category";b.classList.add(menu?"vc-count-native-menu":"vc-count-native-paid-card");if(cmd.method==="set_deck_category"&&typeof snapshot.hud.deck_category==="string"){const current=snapshot.hud.deck_category===cmd.action;b.classList.toggle("vc-count-native-category-current",current);b.setAttribute("aria-pressed",String(current));}(menu?navRail:actionRail).append(b);}else frag.append(b);
  }
  if(grouped&&!field.actions.length)actionRail.append(make("div","vc-count-native-empty","本頁沒有可用指令"));cmds.replaceChildren(frag);prev.disabled=page===0;next.disabled=page+1>=limit;pageText.textContent=grouped?"":(page+1)+"/"+limit;captext.textContent=compact?"指揮選項":commands.length?"實際情境指令":"未有可用指令";
 }
 listen(prev,"click",()=>{page--;buttons(true);});listen(next,"click",()=>{page++;buttons(true);});
 const resize=new ResizeObserver(()=>{buttons(true);});resize.observe(cmds);resize.observe(bottom);
 function drawMap(s){
  const t=s.terrain,c=map.getContext("2d",{alpha:false}),r=t.radius,size=map.width;
  const fogKey=[s.session,t.hex,t.width,t.known_terrain_b64,t.explored_b64,t.current_b64].join("|");
  if(paintKey!==fogKey||!drawMap.terrain){
   const mm=make("canvas");mm.width=mm.height=t.hex?size:t.width;const x=mm.getContext("2d"),data=x.createImageData(mm.width,mm.height);
   if(t.hex){const hex=createHexMinimap(t,size);drawMap.hex=hex;data.data.set(hex.data);}else{drawMap.hex=null;for(let i=0;i<t.known.length;i++){let rgb=[16,24,22];if(t.explored[i]&&[1,2,3].includes(t.known[i]))rgb=t.current[i]?[[57,76,53],[55,99,118],[123,116,88]][t.known[i]-1]:[[33,46,32],[32,54,66],[64,59,47]][t.known[i]-1];data.data.set([...rgb,255],i*4);}}
   x.putImageData(data,0,0);drawMap.terrain=mm;paintKey=fogKey;
  }
  c.imageSmoothingEnabled=false;c.drawImage(drawMap.terrain,0,0,size,size);
  const coord=([x,z])=>t.hex?drawMap.hex.cellToPixel([x,z]):[(x+r+.5)*size/t.width,(z+r+.5)*size/t.width];
  const ownTeam=s.actors.find(a=>a.seat===s.seat)?.team??s.keeps.find(a=>a.id===s.seat)?.team;
  for(const a of minimapRows(s)){const [x,y]=coord(a.cell);c.fillStyle=a.kind==="stock"?"#c1b681":a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":a.team===ownTeam?"#a3c6a1":"#d88978";const w=a.kind==="keep"?5:a.kind==="site"?3:2;c.fillRect(x-w/2,y-w/2,w,w);}
  const [vx,vy,vw,vh]=s.view.logical_rect,points=[[vx,vy],[vx+vw,vy],[vx+vw,vy+vh],[vx,vy+vh]].map(q=>ground(s.view,q));
  if(points.every(Boolean)){c.strokeStyle="#f4e3a5";c.lineWidth=1.4;c.beginPath();points.forEach((p,i)=>{const xy=t.hex?drawMap.hex.worldToPixel(p[0],p[2]):coord([p[0]/t.cell_m,p[2]/t.cell_m]);if(i)c.lineTo(...xy);else c.moveTo(...xy);});c.closePath();c.stroke();}
 }
 listen(map,"pointerup",e=>run(()=>{if(!available())return;const r=map.getBoundingClientRect(),t=snapshot.terrain,x=(e.clientX-r.left)/r.width,z=(e.clientY-r.top)/r.height;
  if(x<0||x>=1||z<0||z>=1)return;const cell=t.hex?drawMap.hex?.pixelToCell(x*map.width,z*map.height):[Math.floor(x*t.width)-t.radius,Math.floor(z*t.width)-t.radius];if(!cell||!current(t,cell)||!client.snapshot?.input_allowed||client.snapshot.session!==snapshot.session||!sameVisibleCamera()||client.snapshot.terrain.hex!==t.hex||client.snapshot.terrain.radius!==t.radius||client.snapshot.terrain.width!==t.width||!current(client.snapshot.terrain,cell))return;const p=boundedMinimapPan(snapshot.view,t,cell);const rid=client.camera(p,1);onGesture({type:"minimap-pan-bounded",request_id:rid,pan:p});}));
 function sameGesture(){
  const now=client.snapshot;
  return available()&&now?.active&&now.input_allowed&&now.session===gestureSession&&now.view.logical_rect.every((v,i)=>Math.abs(v-snapshot.view.logical_rect[i])<1e-4);
 }
 function sameVisibleCamera(){
  const v=client.snapshot.view,q=snapshot.view;
  return v.keep_aspect===q.keep_aspect&&v.logical_rect.length===q.logical_rect.length&&v.logical_rect.every((n,i)=>Math.abs(n-q.logical_rect[i])<1e-5)&&Math.abs(v.orthographic_size-q.orthographic_size)<1e-5&&v.position.every((n,i)=>Math.abs(n-q.position[i])<1e-4)&&v.basis.every((row,i)=>row.every((n,j)=>Math.abs(n-q.basis[i][j])<1e-5));
 }
 function blockedWorld(p){
  // Actual currently visible native command regions can consume push_input.
  // Never let a Three world gesture accidentally activate such a button.
  // Additional exact exclusion telemetry required for complete parity.
  const h=client.snapshot.hud,rects=[...h.commands.map(c=>c.rect),...(Array.isArray(h.world_input_exclusions)?h.world_input_exclusions:[])];
  return rects.some(r=>r.length===4&&p[0]>=r[0]&&p[0]<r[0]+r[2]&&p[1]>=r[1]&&p[1]<r[1]+r[3]);
 }
 function point(e){return logical(client.snapshot.view,canvas.getBoundingClientRect(),e.clientX,e.clientY);}
 function drawBox(a,b){const r=host.getBoundingClientRect();box.hidden=false;box.style.left=Math.min(a[0],b[0])-r.left+"px";box.style.top=Math.min(a[1],b[1])-r.top+"px";box.style.width=Math.abs(a[0]-b[0])+"px";box.style.height=Math.abs(a[1]-b[1])+"px";}
 listen(canvas,"pointerdown",e=>run(()=>{if(!available())return;if(active.size===0)gestureSession=client.snapshot.session;if(!sameGesture()){resetGesture();return;}canvas.setPointerCapture(e.pointerId);active.set(e.pointerId,{a:point(e),p:point(e),css:[e.clientX,e.clientY]});if(active.size>=2){multi=true;pinch=null;box.hidden=true;}}));
 listen(canvas,"pointermove",e=>run(()=>{const q=active.get(e.pointerId);if(!q)return;if(!sameGesture()){resetGesture();return;}q.p=point(e);
  if(active.size===1&&!multi){if(Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9&&!client.snapshot.hud.pending)drawBox(q.css,[e.clientX,e.clientY]);return;}
  if(active.size!==2)return;const [a,b]=[...active.values()].map(q=>q.p),center=[(a[0]+b[0])/2,(a[1]+b[1])/2],d=Math.hypot(a[0]-b[0],a[1]-b[1]);
  if(pinch&&pinch.d>1&&d>1){const pan=pinch.c.map((n,i)=>n-center[i]),zoom=Math.max(.5,Math.min(2,pinch.d/d));if(Math.hypot(...pan)>=1||Math.abs(zoom-1)>=.015){const rid=client.camera(pan,zoom);onGesture({type:"pinch-pan",request_id:rid,pan,zoom});pinch={c:center,d};}}else pinch={c:center,d};}));
 listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!q)return;const valid=sameGesture(),p=valid?point(e):null;active.delete(e.pointerId);box.hidden=true;
  if(valid&&!multi&&sameVisibleCamera()){const dragged=Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9;if(blockedWorld(p)||blockedWorld(q.a)){fail("此處為原生指令保留區；請使用指令卡。");}else if(dragged){if(!client.snapshot.hud.pending){const rid=client.worldBox(q.a,p);onGesture({type:"box",request_id:rid,a:q.a,b:p});}}else{const rid=client.worldTap(p);onGesture({type:"tap",request_id:rid,at:p});}}
  pinch=null;if(!active.size)resetGesture();}));
 listen(canvas,"pointercancel",resetGesture);listen(canvas,"lostpointercapture",e=>{if(active.has(e.pointerId))resetGesture();});
 function sync(s,r){
  if(closed)return;snapshot=s;result=r;if(nativeTouch&&nativeControlContext(nativeTouch.b)!==nativeTouch.context)cancelNativeTouch();
  if(!s?.active){host.hidden=true;resetGesture();return;}
  host.hidden=false;host.classList.toggle("vc-partial-hold",result?.actual_backend===expectedBackend&&result.status.startsWith("HOLD_"));holding.hidden=renderReady()&&Array.isArray(s.hud.lifecycle_commands)&&Array.isArray(s.hud.world_input_exclusions);if(!holding.hidden){holdTitle.textContent="3D 戰場仍未完整可玩";holdMsg.textContent=r?.missing?.length?"缺少經核實的可見場景資產："+r.missing.length+" 項。":"尚未證實完整即時畫面或實際遊戲狀態。";resetGesture();}
  vals.forEach((v,i)=>v.textContent=String(s.hud.bank[i]));age.textContent="時代 "+s.hud.age;timer.textContent="戰況 "+s.tick;msg.textContent=s.hud.status||"";
  const selected=s.actors.filter(a=>a.seat===s.seat&&a.selected&&s.hud.selected.includes(a.id)),site=s.sites.find(a=>a.id===s.hud.facility&&a.owner===s.seat&&a.selected);
  const kinds=new Map();for(const a of selected)kinds.set(a.kind,(kinds.get(a.kind)||0)+1);
  inm.textContent=selected.length?selected.length===1?(actorNames[selected[0].kind]||selected[0].kind):selected.length+" 個單位":site?(siteNames[site.kind]||site.kind):"未有選取";
  detail.textContent=selected.length===1?[Number.isFinite(selected[0].hp)?"生命 "+selected[0].hp:"",selected[0].mode||"",selected[0].has_cargo?"載貨 "+selected[0].cargo_amount:""].filter(Boolean).join(" · "):selected.length?[...kinds].map(([k,n])=>(actorNames[k]||k)+" ×"+n).join(" · "):site?site.done?"已完成":"建造中":"點按選取／拖曳框選\n雙指移動／縮放地圖";
  if(compact){const v=selectedCurrent(s);inm.textContent=v.title;detail.textContent=v.detail;const k=JSON.stringify([s.session,v.portraitKey]);if(k!==portraitKey){portraitKey=k;portraitSlot.replaceChildren();const image=v.portraitKey?verifiedPortraits?.selectionElement(v.portraitKey):null;if(image)portraitSlot.append(image);portraitSlot.hidden=!image;}}
  host.classList.toggle("vc-no-selection",selected.length===0&&!site);
  host.classList.toggle("vc-targeting",!!s.hud.pending);
  inspect.classList.toggle("vc-empty-inspector",selected.length===0&&!site);
  const c=pickCommands(s),selectionKey=JSON.stringify([s.session,s.hud.selected,s.hud.facility,s.hud.pending,c.map(x=>x.action)]);
  if(selectionKey!==cache){page=0;cache=selectionKey;}commands=c;host.classList.toggle("vc-no-commands",commands.length===0);buttons();drawMap(s);lifeButtonsNow(s);if(s.hud.lifecycle_state==="map"){const l=lifeMap.getContext("2d",{alpha:false});l.imageSmoothingEnabled=false;l.drawImage(map,0,0,256,256);}if(s.hud.lifecycle_state!=="battle")resetGesture();
 }
 return {host,canvas,sync,reviewLayout(next){if(!privateLayoutReview||!snapshot?.active||snapshot.hud.lifecycle_state!=="paused"||!snapshot.paused||!client.snapshot?.paused||client.snapshot.session!==snapshot.session||client.snapshot.tick!==snapshot.tick||!renderReady()||active.size||nativeTouch)throw Error("Actual frozen native UI review only");setLayoutVariant(next);return true;},reply(p){if(p?.accepted===false)msg.textContent="未能送達："+p.reason;},hide(){host.hidden=true;resetGesture();},dispose(){closed=true;resize.disconnect();resetGesture();listeners.forEach(f=>f());host.remove();}};
}
