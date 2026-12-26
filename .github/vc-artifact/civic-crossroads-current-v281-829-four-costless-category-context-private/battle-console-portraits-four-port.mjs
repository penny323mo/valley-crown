import {logical,ground,current,minimapRows,boundedMinimapPan,pickCommands,ownsCommand} from "./console-contract.mjs";
import {mountAuthoritativePlacementPreview} from "./authoritative-placement-preview.mjs";
import {selectedCurrent,exactCurrentCommand,observedCostStatus} from "./premium-console-presentation.mjs";
import {actualPrice} from "./verified-command-portraits.mjs";
const NS="http://www.w3.org/2000/svg";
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
/** Parent supplies the actual scene and actual R180 client. Never write model,
 * invent commands, route saves or establish new native authority here.
 * Native fallback callback MUST be a real, separate reviewed host UI surface.
 * It displays old canvas only while bridge inactive/paused/menu, until new
 * authoritative lifecycle bridge exists. No public-ready claim. */
export function mountBattleConsole({parent,client,canvas=make("canvas","vc-world"),onNativeMenu,onHold=()=>{},onGesture=()=>{},expectedBackend="webgpu",verifiedPortraits=null,premiumCurrent=false,placementPreview=false}){
 if(!parent||!client||typeof onNativeMenu!=="function"||premiumCurrent!==true||expectedBackend!=="webgpu")throw Error("Actual explicit premium WebGPU authority menu host required");
 const host=make("section","vc-battle");if(verifiedPortraits){if(typeof verifiedPortraits.element!=="function"||!verifiedPortraits.manifestSha256)throw Error("actual portrait source required");host.classList.add("vc-actual-portraits","vc-premium-current");}host.setAttribute("aria-label","霧谷王旗 · 戰場指揮介面");canvas.className="vc-world";host.append(canvas);
 const top=make("header","vc-top"),resources=make("div","vc-resources"),vals=[];
 for(const [k,name] of [["food","糧食"],["wood","木材"],["iron","鐵礦"]]){
  const box=make("div","vc-resource"),title=make("small",null,name),v=make("strong",null,"—");box.append(svg(k),title,v);resources.append(box);vals.push(v);
 }
 const phase=make("div","vc-phase"),age=make("strong",null,"—"),timer=make("small",null,"—");phase.append(age,timer);
 const lifetop=make("div","vc-lifetop");top.append(resources,phase,make("div","vc-top-spacer"),lifetop);host.append(top);
 const msg=make("div","vc-message"),box=make("div","vc-box");box.hidden=true;host.append(msg,box);
 const placement=placementPreview?mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld}):null;
 const bottom=make("div","vc-bottom"),mapbox=make("section","vc-map"),map=make("canvas");map.width=map.height=256;map.tabIndex=0;map.setAttribute("role","img");map.setAttribute("aria-label","已探索地圖；點擊可移向指定方向");mapbox.append(map,make("div","vc-minimap-caption","戰術地圖 · 點按移動"));
 const inspect=make("section","vc-inspector"),it=make("h2",null,"選取"),inm=make("strong",null,"未有選取"),detail=make("div","vc-detail"),portraitSlot=make("div","vc-selection-portrait"),inspectorText=make("div","vc-inspect-text");inspectorText.append(it,inm,detail);portraitSlot.hidden=true;inspect.append(portraitSlot,inspectorText);
 const deck=make("section","vc-deck"),cmds=make("div","vc-cmds"),pages=make("div","vc-pages"),prev=button("‹"),next=button("›"),cap=make("div","vc-deck-caption"),captext=make("span",null,"指揮"),pageText=make("span");prev.setAttribute("aria-label","上一頁指令");next.setAttribute("aria-label","下一頁指令");pages.append(prev,next);cap.append(captext,pageText);deck.append(cmds,pages,cap);bottom.append(mapbox,inspect,deck);host.append(bottom);
 const deckToggle=button("","vc-native-deck-toggle");deckToggle.hidden=true;host.append(deckToggle);
 const lifeModal=make("section","vc-life-modal"),lifeCard=make("div","vc-life-card"),lifeTitle=make("h2"),lifeDetail=make("p"),lifeButtons=make("div","vc-life-buttons"),lifeMap=make("canvas","vc-life-map");lifeMap.width=lifeMap.height=256;lifeModal.hidden=true;lifeMap.hidden=true;lifeCard.append(lifeTitle,lifeDetail,lifeMap,lifeButtons);lifeModal.append(lifeCard);host.append(lifeModal);
 const holding=make("div","vc-hold"),holdTitle=make("strong",null,"3D 戰場載入中"),holdMsg=make("p",null,"載入新戰場引擎與實際遊戲資料。"),returnBtn=button("開啟安全選單");holding.append(holdTitle,holdMsg,returnBtn);host.append(holding);parent.append(host);
 let actualDeckToggle=null;
 let snapshot=null,result=null,page=0,commands=[],cols=4,key="",cache="",paintKey="",lifeKey="",inspectKey="",closed=false,gestureSession=null,multi=false,pinch=null;const active=new Map();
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
   const costlessCategory=row.method==="set_deck_category"&&["build","train","economy"].includes(action)&&row.display_cost==null;
   if(costlessCategory&&(JSON.stringify(now.hud.bank)!==JSON.stringify(shown.hud.bank)||now.terrain?.current_b64!==shown.terrain?.current_b64))return null;
   return JSON.stringify([s.session,h.lifecycle_state,action,token,row.label,row.method??null,row.rect,rect,row.display_cost??null,h.selected,h.pending,h.facility,costlessCategory?null:h.bank,h.deck_category??null,s.view,costlessCategory?null:s.terrain?.current_b64,s.terrain?.explored_b64]);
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
 function updateDeckToggle(row){
  actualDeckToggle=row??null;deckToggle.hidden=!row;
  host.classList.toggle("vc-has-native-deck-toggle",!!row);
  if(!row){deckToggle.removeAttribute("data-actual-action");deckToggle.removeAttribute("data-actual-token");deckToggle.removeAttribute("aria-label");return;}
  deckToggle.textContent=row.label;deckToggle.title=row.label;deckToggle.setAttribute("aria-label",row.label);deckToggle.dataset.actualAction=row.action;deckToggle.dataset.actualToken=row.token;deckToggle.disabled=!available();
 }
 bindNativeButton(deckToggle,()=>run(()=>{const row=actualDeckToggle,cur=client.snapshot;if(!row||!available()||!ownsCommand(cur,snapshot.session,row.token)||cur.hud.commands.filter(x=>x.token===row.token&&x.method==="presentation_control"&&x.action===row.action).length!==1)throw Error("實際指令切換已失效");const rid=client.command(row.token);onGesture({type:"command",request_id:rid,token:row.token,action:row.action});}));
 function openNative(){resetGesture();onNativeMenu({session:snapshot?.session??null,reason:"actual-native-lifecycle"});}
 listen(returnBtn,"click",openNative);
 const lifeNames={battle:"戰場",paused:"暫停",confirm:"確認操作",saving:"儲存中",match_menu:"對局選單",map:"戰術地圖",debrief:"戰局結果",orientation:"畫面方向",inactive:"未有對局"};
 function lifeButtonsNow(s){
  const rows=s.hud.lifecycle_commands??[],state=s.hud.lifecycle_state,k=JSON.stringify([s.session,state,rows.map(c=>[c.token,c.action,c.label]),renderReady()]);
  lifeTitle.textContent=lifeNames[state]||"遊戲狀態";lifeDetail.textContent=s.hud.lifecycle_label||"";lifeMap.hidden=state!=="map";
  lifeModal.hidden=state==="battle"||!renderReady();if(k===lifeKey)return;lifeKey=k;lifetop.replaceChildren();lifeButtons.replaceChildren();
  for(const c of rows){
   if(!c.label?.trim())continue;
   const b=button(c.label,"vc-life-action");b.dataset.actualLifecycleAction=c.action;b.dataset.actualToken=c.token;b.setAttribute("aria-label",c.label);const sid=s.session;
   bindNativeButton(b,()=>run(()=>{const now=client.snapshot;if(!now?.active||now.session!==sid||!now.hud.lifecycle_commands?.some(x=>x.token===c.token)||typeof client.lifecycle!=="function")throw Error("實際選單指令已失效");resetGesture();const rid=client.lifecycle(c.token);onGesture({type:"lifecycle",request_id:rid,token:c.token,action:c.action});}));
   b.disabled=!renderReady();(state==="battle"?lifetop:lifeButtons).append(b);
  }
 }
 function buttons(force=false){
  deck.hidden=commands.length===0;
  if(!commands.length){page=0;cmds.replaceChildren();pages.hidden=true;key="";return;}
  const cs=getComputedStyle(deck),gap=parseFloat(cs.columnGap)||0,pad=(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0),width=Math.max(44,deck.clientWidth-pad);
  const cg=parseFloat(getComputedStyle(cmds).columnGap)||4,card=verifiedPortraits?Math.max(76,parseFloat(getComputedStyle(host).getPropertyValue("--vc-actual-card-min"))||86):48,step=card+cg;
  const wide=Math.max(1,Math.min(6,Math.floor((width+cg)/step))),n=commands.length<=wide?wide:Math.max(1,Math.min(6,Math.floor((width-44-gap+cg)/step)));if(n!==cols){cols=n;force=true;}
  const categoryRows=commands.filter(c=>c.method==="set_deck_category"),actionRows=commands.filter(c=>c.method==="command"||c.method==="grand_slot"),nativePages=commands.filter(c=>c.method==="presentation_control"&&["deck_next","deck_prev"].includes(c.action));
  const structured=categoryRows.length===3&&new Set(categoryRows.map(c=>c.action)).size===3&&categoryRows.every(c=>["build","train","economy"].includes(c.action))&&actionRows.length===2&&nativePages.length===1&&categoryRows.length+actionRows.length+nativePages.length===commands.length&&width>=240;
  deck.classList.toggle("vc-structured-deck",structured);cmds.style.setProperty("--deck-cols",structured?3:cols);
  const limit=structured?1:Math.max(1,Math.ceil(commands.length/cols));page=Math.max(0,Math.min(page,limit-1));
  const nk=JSON.stringify([snapshot?.session,page,cols,structured,commands.map(c=>[c.token,c.action,c.label,c.display_cost??null,observedCostStatus(c,snapshot.hud.bank,actualPrice)?.map(x=>x.short)??null]),available()]);if(nk===key&&!force)return;key=nk;
  pages.hidden=limit<=1;deck.hidden=commands.length===0;deck.classList.toggle("vc-with-pages",limit>1);
  const frag=document.createDocumentFragment();
  for(const cmd of (structured?[...categoryRows,...actionRows,...nativePages]:commands.slice(page*cols,(page+1)*cols))){
   const b=button(undefined,"vc-cmd"),s=make("span","vc-label",cmd.label),portrait=verifiedPortraits?.element(cmd,snapshot.hud);b.append(portrait??svg(cmdIcon(cmd)),s);const price=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);if(price&&verifiedPortraits){const row=make("span","vc-command-price");for(let i=0;i<3;i++)if(price[i].amount){const chip=make("span","vc-cost-chip");chip.classList.toggle("vc-observed-short",price[i].short);chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i].amount)));row.append(chip);}b.append(row);}b.title=cmd.label;b.setAttribute("aria-label",cmd.label);b.dataset.actualAction=cmd.action;b.dataset.actualToken=cmd.token;b.disabled=!available();if(structured){b.classList.add(cmd.method==="set_deck_category"?"vc-native-category":cmd.method==="presentation_control"?"vc-native-page":"vc-native-action-card");}const sid=snapshot.session;
   bindNativeButton(b,()=>run(()=>{if(!available()||!exactCurrentCommand(client.snapshot,sid,cmd))throw Error("指令已失效，請重新選取");const rid=client.command(cmd.token);onGesture({type:"command",request_id:rid,token:cmd.token,action:cmd.action});}));frag.append(b);
  }
  cmds.replaceChildren(frag);prev.disabled=page===0;next.disabled=page+1>=limit;pageText.textContent=structured?"":(page+1)+"/"+limit;captext.textContent=commands.length?"實際情境指令":"未有可用指令";
 }
 listen(prev,"click",()=>{page--;buttons(true);});listen(next,"click",()=>{page++;buttons(true);});
 const resize=new ResizeObserver(()=>{buttons(true);});resize.observe(cmds);if(verifiedPortraits)resize.observe(deck);
 function drawMap(s){
  const t=s.terrain,c=map.getContext("2d",{alpha:false}),r=t.radius,size=map.width;
  const fogKey=[s.session,t.known_terrain_b64,t.explored_b64,t.current_b64].join("|");
  if(paintKey!==fogKey||!drawMap.terrain){
   const mm=make("canvas");mm.width=mm.height=t.width;const x=mm.getContext("2d"),data=x.createImageData(t.width,t.width);
   for(let i=0;i<t.known.length;i++){let rgb=[16,24,22];if(t.explored[i]&&[1,2,3].includes(t.known[i]))rgb=t.current[i]?[[57,76,53],[55,99,118],[123,116,88]][t.known[i]-1]:[[33,46,32],[32,54,66],[64,59,47]][t.known[i]-1];data.data.set([...rgb,255],i*4);}
   x.putImageData(data,0,0);drawMap.terrain=mm;paintKey=fogKey;
  }
  c.imageSmoothingEnabled=false;c.drawImage(drawMap.terrain,0,0,size,size);
  const coord=([x,z])=>[(x+r+.5)*size/t.width,(z+r+.5)*size/t.width];
  const ownTeam=s.actors.find(a=>a.seat===s.seat)?.team??s.keeps.find(a=>a.id===s.seat)?.team;
  for(const a of minimapRows(s)){const [x,y]=coord(a.cell);c.fillStyle=a.kind==="stock"?"#c1b681":a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":a.team===ownTeam?"#a3c6a1":"#d88978";
   if(a.kind==="flag"){c.beginPath();c.moveTo(x,y-3);c.lineTo(x+3,y);c.lineTo(x,y+3);c.lineTo(x-3,y);c.closePath();c.fill();}
   else if(a.kind==="actor"){c.beginPath();c.arc(x,y,1.5,0,Math.PI*2);c.fill();if(a.own&&s.hud.selected.includes(a.id)){c.strokeStyle="#fff0b5";c.lineWidth=.8;c.beginPath();c.arc(x,y,3,0,Math.PI*2);c.stroke();}}
   else {const w=a.kind==="keep"?5:a.kind==="site"?3:2;c.fillRect(x-w/2,y-w/2,w,w);}}
  const [vx,vy,vw,vh]=s.view.logical_rect,points=[[vx,vy],[vx+vw,vy],[vx+vw,vy+vh],[vx,vy+vh]].map(q=>ground(s.view,q));
  if(points.every(Boolean)){c.strokeStyle="#f4e3a5";c.lineWidth=1.4;c.beginPath();points.forEach((p,i)=>{const xy=coord([p[0]/t.cell_m,p[2]/t.cell_m]);if(i)c.lineTo(...xy);else c.moveTo(...xy);});c.closePath();c.stroke();}
 }
 listen(map,"pointerup",e=>run(()=>{if(!available())return;const r=map.getBoundingClientRect(),t=snapshot.terrain,x=(e.clientX-r.left)/r.width,z=(e.clientY-r.top)/r.height;
  if(x<0||x>=1||z<0||z>=1)return;const cell=[Math.floor(x*t.width)-t.radius,Math.floor(z*t.width)-t.radius];if(!current(t,cell)||!client.snapshot?.input_allowed||client.snapshot.session!==snapshot.session||!sameVisibleCamera())return;const p=boundedMinimapPan(snapshot.view,t,cell);const rid=client.camera(p,1);onGesture({type:"minimap-pan-bounded",request_id:rid,pan:p});}));
 function sameGesture(){
  const now=client.snapshot;
  return available()&&now?.active&&now.input_allowed&&now.session===gestureSession&&now.view.logical_rect.every((v,i)=>Math.abs(v-snapshot.view.logical_rect[i])<1e-4);
 }
 function sameVisibleCamera(){
  const v=client.snapshot.view,q=snapshot.view;
  return Math.abs(v.orthographic_size-q.orthographic_size)<1e-5&&v.position.every((n,i)=>Math.abs(n-q.position[i])<1e-4)&&v.basis.every((row,i)=>row.every((n,j)=>Math.abs(n-q.basis[i][j])<1e-5));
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
 listen(canvas,"pointerdown",e=>run(()=>{if(!available())return;if(active.size===0)gestureSession=client.snapshot.session;if(!sameGesture()){resetGesture();return;}canvas.setPointerCapture(e.pointerId);active.set(e.pointerId,{a:point(e),p:point(e),css:[e.clientX,e.clientY]});if(active.size>=2){placement?.clear();multi=true;pinch=null;box.hidden=true;}}));
 listen(canvas,"pointermove",e=>run(()=>{const q=active.get(e.pointerId);if(!q)return;if(!sameGesture()){resetGesture();return;}q.p=point(e);
  if(active.size===1&&!multi){if(Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9&&!client.snapshot.hud.pending)drawBox(q.css,[e.clientX,e.clientY]);return;}
  if(active.size!==2)return;const [a,b]=[...active.values()].map(q=>q.p),center=[(a[0]+b[0])/2,(a[1]+b[1])/2],d=Math.hypot(a[0]-b[0],a[1]-b[1]);
  if(pinch&&pinch.d>1&&d>1){const pan=pinch.c.map((n,i)=>n-center[i]),zoom=Math.max(.5,Math.min(2,pinch.d/d));if(Math.hypot(...pan)>=1||Math.abs(zoom-1)>=.015){const rid=client.camera(pan,zoom);onGesture({type:"pinch-pan",request_id:rid,pan,zoom});pinch={c:center,d};}}else pinch={c:center,d};}));
 listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!q)return;const valid=sameGesture(),p=valid?point(e):null;active.delete(e.pointerId);box.hidden=true;
  if(valid&&!multi&&sameVisibleCamera()){const dragged=Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9;if(blockedWorld(p)||blockedWorld(q.a)){fail("此處為原生指令保留區；請使用指令卡。");}else if(dragged){if(!client.snapshot.hud.pending){const rid=client.worldBox(q.a,p);onGesture({type:"box",request_id:rid,a:q.a,b:p});}}else if(placement?.scope(client.snapshot)){if(e.isTrusted)placement.tap(p);else placement.clear();}else{const rid=client.worldTap(p);onGesture({type:"tap",request_id:rid,at:p});}}
  pinch=null;if(!active.size)resetGesture();}));
 listen(canvas,"pointercancel",resetGesture);listen(canvas,"lostpointercapture",e=>{if(active.has(e.pointerId))resetGesture();});
 function sync(s,r){
  if(closed)return;snapshot=s;result=r;if(nativeTouch&&nativeControlContext(nativeTouch.b)!==nativeTouch.context)cancelNativeTouch();placement?.sync(s,renderReady());
  if(!s?.active){host.hidden=true;resetGesture();return;}
  host.hidden=false;host.classList.toggle("vc-partial-hold",result?.actual_backend===expectedBackend&&result.status.startsWith("HOLD_"));holding.hidden=renderReady()&&Array.isArray(s.hud.lifecycle_commands)&&Array.isArray(s.hud.world_input_exclusions);if(!holding.hidden){holdTitle.textContent="3D 戰場仍未完整可玩";holdMsg.textContent=r?.missing?.length?"缺少經核實的可見場景資產："+r.missing.length+" 項。":"尚未證實完整即時畫面或實際遊戲狀態。";resetGesture();}
  vals.forEach((v,i)=>v.textContent=String(s.hud.bank[i]));age.textContent="時代 "+s.hud.age;timer.textContent="戰況 "+s.tick;msg.textContent=s.hud.status||"";
  const view=selectedCurrent(s),hasSelection=view.rows.length>0;
  inm.textContent=view.title;detail.textContent=view.detail;
  const pk=JSON.stringify([s.session,view.portraitKey]);if(pk!==inspectKey){inspectKey=pk;portraitSlot.replaceChildren();const p=view.portraitKey?verifiedPortraits?.selectionElement?.(view.portraitKey):null;if(p)portraitSlot.append(p);portraitSlot.hidden=!p;}
  host.classList.toggle("vc-no-selection",!hasSelection);
  host.classList.toggle("vc-targeting",!!s.hud.pending);
  inspect.classList.toggle("vc-empty-inspector",!hasSelection);
  const all=pickCommands(s),toggles=all.filter(x=>x.method==="presentation_control"&&["deck_open","deck_close"].includes(x.action));if(toggles.length>1)throw Error("實際指令切換不唯一");updateDeckToggle(toggles[0]);const c=all.filter(x=>!toggles.includes(x)),selectionKey=JSON.stringify([s.session,s.hud.selected,s.hud.facility,s.hud.pending,c.map(x=>x.action)]);
  if(selectionKey!==cache){page=0;cache=selectionKey;}commands=c;host.classList.toggle("vc-no-commands",commands.length===0);buttons();drawMap(s);lifeButtonsNow(s);if(s.hud.lifecycle_state==="map"){const l=lifeMap.getContext("2d",{alpha:false});l.imageSmoothingEnabled=false;l.drawImage(map,0,0,256,256);}if(s.hud.lifecycle_state!=="battle")resetGesture();
 }
 return {host,canvas,sync,reply(p){if(placement?.reply(p))return;if(p?.accepted===false)msg.textContent="未能送達："+p.reason;},hide(){cancelNativeTouch();placement?.clear();host.hidden=true;resetGesture();},dispose(){nativeTouch=null;compatTouch=null;placement?.dispose();closed=true;resize.disconnect();resetGesture();listeners.forEach(f=>f());host.remove();}};
}
