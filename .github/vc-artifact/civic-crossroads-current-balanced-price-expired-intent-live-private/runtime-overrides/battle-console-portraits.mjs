import {logical,ground,current,minimapRows,boundedMinimapPan,pickCommands,ownsCommand} from "./console-contract.mjs";
import {mountAuthoritativePlacementPreview} from "./authoritative-placement-preview.mjs";
import {selectedCurrent} from "./premium-console-presentation.mjs";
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
export function mountBattleConsole({parent,client,canvas=make("canvas","vc-world"),onNativeMenu,onHold=()=>{},onGesture=()=>{},expectedBackend="webgpu",verifiedPortraits=null,premiumSelectedClosedDeck=false,placementPreview=false}){
 if(!parent||!client||typeof onNativeMenu!=="function"||typeof premiumSelectedClosedDeck!=="boolean"||premiumSelectedClosedDeck&&expectedBackend!=="webgpu")throw Error("Actual authority menu host required");
 const host=make("section","vc-battle");if(verifiedPortraits){if(typeof verifiedPortraits.element!=="function"||!verifiedPortraits.manifestSha256)throw Error("actual portrait source required");host.classList.add("vc-actual-portraits");}host.setAttribute("aria-label","霧谷王旗 · 戰場指揮介面");canvas.className="vc-world";host.append(canvas);
 const top=make("header","vc-top"),resources=make("div","vc-resources"),vals=[];
 for(const [k,name] of [["food","糧食"],["wood","木材"],["iron","鐵礦"]]){
  const box=make("div","vc-resource"),title=make("small",null,name),v=make("strong",null,"—");box.append(svg(k),title,v);resources.append(box);vals.push(v);
 }
 const phase=make("div","vc-phase"),age=make("strong",null,"—"),timer=make("small",null,"—");phase.append(age,timer);
 const lifetop=make("div","vc-lifetop");top.append(resources,phase,make("div","vc-top-spacer"),lifetop);host.append(top);
 const msg=make("div","vc-message"),box=make("div","vc-box");box.hidden=true;host.append(msg,box);
 const placement=placementPreview?mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld}):null;
 const bottom=make("div","vc-bottom"),mapbox=make("section","vc-map"),map=make("canvas");map.width=map.height=256;map.tabIndex=0;map.setAttribute("role","img");map.setAttribute("aria-label","已探索地圖；點擊可移向指定方向");mapbox.append(map,make("div","vc-minimap-caption","戰術地圖 · 點按移動"));
 const inspect=make("section","vc-inspector"),it=make("h2",null,"選取"),inm=make("strong",null,"未有選取"),detail=make("div","vc-detail");inspect.append(it,inm,detail);const portraitSlot=make("div","vc-selection-portrait"),inspectorText=make("div","vc-inspect-text");portraitSlot.hidden=true;let premiumVisible=false,inspectKey="";
 const deck=make("section","vc-deck"),cmds=make("div","vc-cmds"),pages=make("div","vc-pages"),prev=button("‹"),next=button("›"),cap=make("div","vc-deck-caption"),captext=make("span",null,"指揮"),pageText=make("span");prev.setAttribute("aria-label","上一頁指令");next.setAttribute("aria-label","下一頁指令");pages.append(prev,next);cap.append(captext,pageText);deck.append(cmds,pages,cap);bottom.append(mapbox,inspect,deck);host.append(bottom);
 const deckToggle=button("","vc-native-deck-toggle");deckToggle.hidden=true;host.append(deckToggle);
 const lifeModal=make("section","vc-life-modal"),lifeCard=make("div","vc-life-card"),lifeTitle=make("h2"),lifeDetail=make("p"),lifeButtons=make("div","vc-life-buttons"),lifeMap=make("canvas","vc-life-map");lifeMap.width=lifeMap.height=256;lifeModal.hidden=true;lifeMap.hidden=true;lifeCard.append(lifeTitle,lifeDetail,lifeMap,lifeButtons);lifeModal.append(lifeCard);host.append(lifeModal);
 const holding=make("div","vc-hold"),holdTitle=make("strong",null,"3D 戰場載入中"),holdMsg=make("p",null,"載入新戰場引擎與實際遊戲資料。"),returnBtn=button("返回原始遊戲（研究模式）");holding.append(holdTitle,holdMsg,returnBtn);host.append(holding);parent.append(host);
 let actualDeckToggle=null;
 let snapshot=null,result=null,page=0,commands=[],cols=4,key="",cache="",paintKey="",lifeKey="",closed=false,gestureSession=null,multi=false,pinch=null;const active=new Map();
 const listeners=[];function listen(e,type,fn){e.addEventListener(type,fn);listeners.push(()=>e.removeEventListener(type,fn));}
 function resetGesture(){active.clear();gestureSession=null;multi=false;pinch=null;box.hidden=true;}
 function fail(err){msg.textContent=String(err);onHold(String(err));}
 function renderReady(){
  if(!snapshot?.active||result?.actual_backend!==expectedBackend||result.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||result.missing?.length!==0||result.session!==snapshot.session||result.sequence!==snapshot.sequence)return false;
  const r=canvas.getBoundingClientRect(),[, ,w,h]=snapshot.view.logical_rect;
  return r.width>0&&r.height>0&&Math.abs(r.width/r.height-w/h)<.035;
 }
 function available(){return renderReady()&&snapshot.input_allowed&&snapshot.hud.lifecycle_state==="battle"&&Array.isArray(snapshot.hud.world_input_exclusions)&&typeof client.worldTap==="function"&&typeof client.worldBox==="function";}
 function run(f){try{f();}catch(e){fail(e);}}
 function updateDeckToggle(row){
  actualDeckToggle=row??null;deckToggle.hidden=!row;
  host.classList.toggle("vc-has-native-deck-toggle",!!row);
  if(!row){deckToggle.removeAttribute("data-actual-action");deckToggle.removeAttribute("data-actual-token");deckToggle.removeAttribute("aria-label");return;}
  deckToggle.textContent=row.label;deckToggle.title=row.label;deckToggle.setAttribute("aria-label",row.label);deckToggle.dataset.actualAction=row.action;deckToggle.dataset.actualToken=row.token;deckToggle.disabled=!available();
 }
 listen(deckToggle,"click",()=>run(()=>{const row=actualDeckToggle,cur=client.snapshot;if(!row||!available()||!ownsCommand(cur,snapshot.session,row.token)||cur.hud.commands.filter(x=>x.token===row.token&&x.method==="presentation_control"&&x.action===row.action).length!==1)throw Error("實際指令切換已失效");const rid=client.command(row.token);onGesture({type:"command",request_id:rid,token:row.token,action:row.action});}));
 function openNative(){resetGesture();onNativeMenu({session:snapshot?.session??null,reason:"actual-native-lifecycle"});}
 listen(returnBtn,"click",openNative);
 const lifeNames={battle:"戰場",paused:"暫停",confirm:"確認操作",saving:"儲存中",match_menu:"對局選單",map:"戰術地圖",debrief:"戰局結果",orientation:"畫面方向",inactive:"未有對局"};
 function lifeButtonsNow(s){
  const rows=s.hud.lifecycle_commands??[],state=s.hud.lifecycle_state,k=JSON.stringify([s.session,state,rows.map(c=>[c.token,c.action,c.label]),renderReady()]);
  lifeTitle.textContent=lifeNames[state]||"遊戲狀態";lifeDetail.textContent=s.hud.lifecycle_label||"";lifeMap.hidden=state!=="map";
  lifeModal.hidden=state==="battle"||!renderReady();if(k===lifeKey)return;lifeKey=k;lifetop.replaceChildren();lifeButtons.replaceChildren();
  for(const c of rows){
   if(!c.label?.trim())continue;
   const b=button(c.label,"vc-life-action");b.dataset.actualLifecycleAction=c.action;b.setAttribute("aria-label",c.label);const sid=s.session;
   b.addEventListener("click",()=>run(()=>{const now=client.snapshot;if(!now?.active||now.session!==sid||!now.hud.lifecycle_commands?.some(x=>x.token===c.token)||typeof client.lifecycle!=="function")throw Error("實際選單指令已失效");resetGesture();const rid=client.lifecycle(c.token);onGesture({type:"lifecycle",request_id:rid,token:c.token,action:c.action});}));
   b.disabled=!renderReady();(state==="battle"?lifetop:lifeButtons).append(b);
  }
 }
 function buttons(force=false){
  deck.hidden=commands.length===0;
  if(!commands.length){page=0;cmds.replaceChildren();pages.hidden=true;key="";return;}
  const cs=getComputedStyle(deck),gap=parseFloat(cs.columnGap)||0,pad=(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0),width=Math.max(44,deck.clientWidth-pad);
  const cg=parseFloat(getComputedStyle(cmds).columnGap)||4,card=verifiedPortraits?Math.max(76,parseFloat(getComputedStyle(host).getPropertyValue("--vc-actual-card-min"))||86):48,step=card+cg;
  const wide=Math.max(1,Math.min(6,Math.floor((width+cg)/step))),n=commands.length<=wide?wide:Math.max(1,Math.min(6,Math.floor((width-44-gap+cg)/step)));if(n!==cols){cols=n;force=true;}
  cmds.style.setProperty("--deck-cols",cols);
  const limit=Math.max(1,Math.ceil(commands.length/cols));page=Math.max(0,Math.min(page,limit-1));
  const nk=JSON.stringify([snapshot?.session,page,cols,commands.map(c=>[c.token,c.action,c.label,c.display_cost??null]),available()]);if(nk===key&&!force)return;key=nk;
  pages.hidden=limit<=1;deck.hidden=commands.length===0;deck.classList.toggle("vc-with-pages",limit>1);
  const frag=document.createDocumentFragment();
  for(const cmd of commands.slice(page*cols,(page+1)*cols)){
   const b=button(undefined,"vc-cmd"),s=make("span","vc-label",cmd.label),portrait=verifiedPortraits?.element(cmd,snapshot.hud);b.append(portrait??svg(cmdIcon(cmd)),s);const price=actualPrice(cmd);if(price&&verifiedPortraits){const row=make("span","vc-command-price");for(let i=0;i<3;i++)if(price[i]){const chip=make("span","vc-cost-chip");chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i])));row.append(chip);}b.append(row);}b.title=cmd.label;b.setAttribute("aria-label",cmd.label);b.dataset.actualAction=cmd.action;b.disabled=!available();const sid=snapshot.session;
   b.addEventListener("click",()=>run(()=>{if(!available()||!ownsCommand(client.snapshot,sid,cmd.token))throw Error("指令已失效，請重新選取");const rid=client.command(cmd.token);onGesture({type:"command",request_id:rid,token:cmd.token,action:cmd.action});}));frag.append(b);
  }
  cmds.replaceChildren(frag);prev.disabled=page===0;next.disabled=page+1>=limit;pageText.textContent=(page+1)+"/"+limit;captext.textContent=commands.length?"實際情境指令":"未有可用指令";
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
  if(premiumVisible){
  for(const a of minimapRows(s)){const [x,y]=coord(a.cell);c.fillStyle=a.kind==="stock"?"#c1b681":a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":a.team===ownTeam?"#a3c6a1":"#d88978";
   if(a.kind==="flag"){c.beginPath();c.moveTo(x,y-3);c.lineTo(x+3,y);c.lineTo(x,y+3);c.lineTo(x-3,y);c.closePath();c.fill();}
   else if(a.kind==="actor"){c.beginPath();c.arc(x,y,1.5,0,Math.PI*2);c.fill();if(a.own&&s.hud.selected.includes(a.id)){c.strokeStyle="#fff0b5";c.lineWidth=.8;c.beginPath();c.arc(x,y,3,0,Math.PI*2);c.stroke();}}
   else {const w=a.kind==="keep"?5:a.kind==="site"?3:2;c.fillRect(x-w/2,y-w/2,w,w);}}
  }else{
  for(const a of minimapRows(s)){const [x,y]=coord(a.cell);c.fillStyle=a.kind==="stock"?"#c1b681":a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":a.team===ownTeam?"#a3c6a1":"#d88978";const w=a.kind==="keep"?5:a.kind==="site"?3:2;c.fillRect(x-w/2,y-w/2,w,w);}
  }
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
  if(closed)return;snapshot=s;result=r;placement?.sync(s,renderReady());
  if(!s?.active){host.hidden=true;resetGesture();return;}
  host.hidden=false;host.classList.toggle("vc-partial-hold",result?.actual_backend===expectedBackend&&result.status.startsWith("HOLD_"));holding.hidden=renderReady()&&Array.isArray(s.hud.lifecycle_commands)&&Array.isArray(s.hud.world_input_exclusions);if(!holding.hidden){holdTitle.textContent="3D 戰場仍未完整可玩";holdMsg.textContent=r?.missing?.length?"缺少經核實的可見場景資產："+r.missing.length+" 項。":"尚未證實完整即時畫面或實際遊戲狀態。";resetGesture();}
  vals.forEach((v,i)=>v.textContent=String(s.hud.bank[i]));age.textContent="時代 "+s.hud.age;timer.textContent="戰況 "+s.tick;msg.textContent=s.hud.status||"";
  const selected=s.actors.filter(a=>a.seat===s.seat&&a.selected&&s.hud.selected.includes(a.id)),site=s.sites.find(a=>a.id===s.hud.facility&&a.owner===s.seat&&a.selected);
  const kinds=new Map();for(const a of selected)kinds.set(a.kind,(kinds.get(a.kind)||0)+1);
  inm.textContent=selected.length?selected.length===1?(actorNames[selected[0].kind]||selected[0].kind):selected.length+" 個單位":site?(siteNames[site.kind]||site.kind):"未有選取";
  detail.textContent=selected.length===1?[Number.isFinite(selected[0].hp)?"生命 "+selected[0].hp:"",selected[0].mode||"",selected[0].has_cargo?"載貨 "+selected[0].cargo_amount:""].filter(Boolean).join(" · "):selected.length?[...kinds].map(([k,n])=>(actorNames[k]||k)+" ×"+n).join(" · "):site?site.done?"已完成":"建造中":"點按選取／拖曳框選\n雙指移動／縮放地圖";
  host.classList.toggle("vc-no-selection",selected.length===0&&!site);
  host.classList.toggle("vc-targeting",!!s.hud.pending);
  inspect.classList.toggle("vc-empty-inspector",selected.length===0&&!site);
  const all=pickCommands(s),toggles=all.filter(x=>x.method==="presentation_control"&&["deck_open","deck_close"].includes(x.action));if(toggles.length>1)throw Error("實際指令切換不唯一");updateDeckToggle(toggles[0]);const c=all.filter(x=>!toggles.includes(x)),selectionKey=JSON.stringify([s.session,s.hud.selected,s.hud.facility,s.hud.pending,c.map(x=>x.action)]);
  // Explicit reviewed selected-worker HUD only when native payable deck is closed.
  // All command/lifecycle/placement listeners and original deck layout stay unchanged.
  const premiumNow=premiumSelectedClosedDeck&&s.hud.lifecycle_state==="battle"&&c.length===0&&!s.hud.pending&&selected.length===1&&selected[0].kind==="worker"&&!!verifiedPortraits?.selectionElement;
  if(premiumVisible!==premiumNow){premiumVisible=premiumNow;host.classList.toggle("vc-premium-current",premiumNow);inspectKey="";if(premiumNow){inspectorText.append(it,inm,detail);inspect.replaceChildren(portraitSlot,inspectorText);}else{portraitSlot.replaceChildren();portraitSlot.hidden=true;inspect.replaceChildren(it,inm,detail);}}
  if(premiumNow){const view=selectedCurrent(s);inm.textContent=view.title;detail.textContent=view.detail;const pk=JSON.stringify([s.session,view.portraitKey]);if(pk!==inspectKey){inspectKey=pk;portraitSlot.replaceChildren();const image=view.portraitKey?verifiedPortraits.selectionElement(view.portraitKey):null;if(image)portraitSlot.append(image);portraitSlot.hidden=!image;}}
  if(selectionKey!==cache){page=0;cache=selectionKey;}commands=c;host.classList.toggle("vc-no-commands",commands.length===0);buttons();drawMap(s);lifeButtonsNow(s);if(s.hud.lifecycle_state==="map"){const l=lifeMap.getContext("2d",{alpha:false});l.imageSmoothingEnabled=false;l.drawImage(map,0,0,256,256);}if(s.hud.lifecycle_state!=="battle")resetGesture();
 }
 return {host,canvas,sync,reply(p){if(placement?.reply(p))return;if(p?.accepted===false)msg.textContent="未能送達："+p.reason;},hide(){placement?.clear();host.hidden=true;resetGesture();},dispose(){placement?.dispose();closed=true;resize.disconnect();resetGesture();listeners.forEach(f=>f());host.remove();}};
}
