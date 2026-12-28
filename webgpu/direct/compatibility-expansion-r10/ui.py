"""R10 native construction HUD: sighted paid milestones, in-world badges and site inspection.
No model, native routing, command, placement, economy mutation or synthetic timing."""
MODULE='runtime/compatibility-construction-tracker-r10.mjs'

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R10 UI exact anchor '+a[:160])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'import {mountFieldDesk,updateReserveRail}', 'import {mountConstructionTracker} from "./compatibility-construction-tracker-r10.mjs";\nimport {mountFieldDesk,updateReserveRail}')
    s=once(s,'const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});',
           'const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});\n const construction=mountConstructionTracker({host,canvas,top,message:msg,bottom,inspector:inspect,inspectorText,before:squad});')
    s=once(s,'if(!s?.active){field.hide();','if(!s?.active){construction.hide();field.hide();')
    s=once(s,'if(s.hud.lifecycle_state!=="battle")resetGesture();',
           'if(s.hud.lifecycle_state!=="battle")resetGesture();construction.sync(s,r,renderReady());')
    s=once(s,'hide(){field.hide();','hide(){construction.hide();field.hide();')
    s=once(s,'dispose(){field.dispose();','dispose(){construction.dispose();field.dispose();')
    return s

def overlay(p):
    return {MODULE:JS.encode('utf8')}

JS=r'''
import {project} from "./console-contract.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
const LABEL=Object.freeze({housing:"民居",house:"民居",barracks:"兵營",stable:"馬廄",market:"市場",warehouse:"貨倉",storehouse:"貨倉",farm:"農田",woodlot:"林場",siege_workshop:"攻城工場",range:"射箭場",watchtower:"瞭望塔",depot:"物資前哨"});
const ROMAN=["I","II","III","IV"];
const safe=v=>Number.isSafeInteger(v)&&v>=0;
const cell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const world=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
const sameWorld=(a,b)=>world(a)&&world(b)&&a.every((x,i)=>Math.abs(x-b[i])<1e-4);
const unique=(rows,key)=>{const m=new Map,dupes=new Set;for(const q of rows){const k=key(q);if(m.has(k))dupes.add(k);m.set(k,q);}for(const k of dupes)m.delete(k);return m;};
export function actualMilestone(a){
 const p=a?.construction_art_pose?.construction_progress;
 return a?.done===false&&p?.schema==="vc-current-native-construction-progress/1"&&p.basis==="actual_paid_work_milestone"&&p.phase_count===4&&safe(p.phase)&&p.phase<4?p.phase:null;
}
function valid(s,r){
 return !!(s?.active&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&safe(s.session)&&safe(s.tick)&&safe(s.sequence)&&safe(s.seat)&&Array.isArray(s.sites)&&Array.isArray(s.actors)&&mapCapability(s).ready&&r?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&r.actual_backend==="webgl2"&&r.session===s.session&&r.sequence===s.sequence&&Array.isArray(r.missing)&&r.missing.length===0&&Array.isArray(r.staticRows)&&Array.isArray(r.actors));
}
// Read only the actual same-sequence rendered and native rows. All footprints
// must still be current. No reveal, inference from animation, work assignment,
// percentage, or wall-clock prediction. "Builder count" is never a site worker
// assignment; the native actor mode is the only available evidence.
export function constructionFacts(s,r){
 if(!valid(s,r))return null;
 const validCell=c=>cell(c)&&mapCellCurrent(s.terrain,c);
 const rendered=unique(r.staticRows,a=>a?.id),drawnActors=unique(r.actors,a=>a?.id);
 const ownActors=unique(s.actors,a=>a?.id);
 let builders=0,idle=0,workers=0;
 for(const a of ownActors.values()){
  if(!safe(a?.id)||a.seat!==s.seat||a.kind!=="worker"||!Number.isFinite(a.hp)||a.hp<=0||!validCell(a.cell))continue;
  const d=drawnActors.get(a.id);if(!d||d.kind!==a.kind||d.team!==a.team||!sameWorld(a.world,d.position))continue;
  workers++;if(a.mode==="build"||a.mode==="depot_build")builders++;if(a.mode==="idle")idle++;
 }
 const sites=[];
 for(const a of unique(s.sites,a=>a?.id).values()){
  if(!safe(a?.id)||a.owner!==s.seat||typeof a.done!=="boolean"||typeof a.kind!=="string"||!a.kind||!validCell(a.cell)||!world(a.world)||!Array.isArray(a.footprint)||!a.footprint.length||!a.footprint.every(validCell)||new Set(a.footprint.map(c=>c.join(","))).size!==a.footprint.length)continue;
  const d=rendered.get("site:"+a.id);
  if(!d||typeof d.kind!=="string")continue;
  const phase=actualMilestone(a),art=d.actual_progress_art_v3;
  // If the renderer claims a distinct progress-art instance, it must agree
  // with the current model. The site label is suppressed on disagreement.
  if(art&&(a.done||phase===null||art.phase!==phase||art.actual_native_milestone!==phase))continue;
  const selected=a.selected===true&&s.hud.facility===a.id;
  const signature=JSON.stringify([a.kind,a.owner,a.cell,a.footprint]);
  sites.push({id:a.id,kind:a.kind,name:LABEL[a.kind]??"設施",done:a.done,phase,selected,cell:[...a.cell],world:[...a.world],signature,artPhase:art?.phase??null});
 }
 sites.sort((a,b)=>Number(b.selected)-Number(a.selected)||a.id-b.id);
 return {session:s.session,tick:s.tick,sites,unfinished:sites.filter(a=>!a.done),builders,idle,workers};
}
const E=(tag,cl,t)=>{const e=document.createElement(tag);if(cl)e.className=cl;if(t!==undefined)e.textContent=String(t);return e;};
const text=(e,t)=>{t=String(t);if(e.textContent!==t)e.textContent=t;};
const hide=(e,v)=>{if(e.hidden!==v)e.hidden=v;};
function rail(cl){const el=E("div",cl),steps=ROMAN.map((name)=>E("span",null,name));el.append(...steps);return {el,steps};}
function fillRail(p,phase,done){
 const key=done?"complete":phase===null?"unknown":String(phase);if(p.el.dataset.phase===key)return;
 p.el.dataset.phase=key;hide(p.el,phase===null&&!done);
 for(let i=0;i<4;i++){const q=p.steps[i];q.classList.toggle("vc-r10-phase-earned",done||phase!==null&&i<phase);q.classList.toggle("vc-r10-phase-current",!done&&i===phase);if(!done&&i===phase)q.setAttribute("aria-current","step");else q.removeAttribute("aria-current");}
 p.el.setAttribute("aria-label",done?"原生已確認完工":phase===null?"未有原生工程階段":"原生已付工程階段 "+(phase+1)+"/4，並非完成百分比");
}
const styleText=`
.vc-r10-site-layer{position:absolute;inset:0;z-index:2;pointer-events:none!important;overflow:hidden}
.vc-r10-site-layer[hidden],.vc-r10-site-pin[hidden],.vc-r10-site-pin .vc-r10-phase-rail[hidden],.vc-r10-work-summary[hidden],.vc-r10-inspector-track[hidden],.vc-r10-inspector-track .vc-r10-phase-rail[hidden]{display:none!important}
.vc-r10-site-pin{position:absolute;transform:translate(-50%,-100%);width:106px;box-sizing:border-box;pointer-events:none!important;text-align:center;padding:3px 5px 4px;background:linear-gradient(170deg,#394238ec,#152621ed 65%);border:1px solid #c4a76c;border-radius:4px;box-shadow:0 2px 7px #000a,inset 0 0 0 1px #121b17;line-height:1.05;color:#ffedc1}
.vc-r10-site-pin:after{content:"";position:absolute;left:calc(50% - 4px);top:100%;width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent;border-top:6px solid #c4a76c}
.vc-r10-site-pin[data-complete=true]{border-color:#9ac393;background:linear-gradient(160deg,#334b37ed,#142e24ef);color:#e4f6ce}
.vc-r10-site-pin[data-complete=true]:after{border-top-color:#9ac393}
.vc-r10-site-pin-title{display:block;font:750 10px/1.2 system-ui,-apple-system,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vc-r10-site-pin small{display:block;margin-top:2px;color:#d5d7c3;font:600 9px/1.1 system-ui,-apple-system,sans-serif}
.vc-r10-phase-rail{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px}
.vc-r10-site-pin .vc-r10-phase-rail{margin-top:3px}
.vc-r10-phase-rail span{font:700 9px/12px system-ui,-apple-system,sans-serif;text-align:center;border:1px solid #66796c;background:#14251f;color:#9dafa1;border-radius:2px;box-sizing:border-box}
.vc-r10-phase-rail span.vc-r10-phase-earned{background:#455e42;border-color:#91b083;color:#def0cf}
.vc-r10-phase-rail span.vc-r10-phase-current{background:#d8b770;border-color:#ffe1a2;color:#1b241d}
.vc-r10-work-summary{display:flex;justify-content:center;align-items:center;flex-wrap:wrap;gap:2px 7px;margin-top:4px;padding-top:3px;border-top:1px solid #a994614d;color:#e6d7b3;font:650 10px/1.2 system-ui,-apple-system,sans-serif;pointer-events:none}
.vc-r10-work-summary b{color:#f9da98;white-space:nowrap}.vc-r10-work-summary small{color:#c8d6c4;font:600 10px/1.2 system-ui,-apple-system,sans-serif;white-space:nowrap}
.vc-r10-inspector-track{display:grid;gap:2px;min-width:0}.vc-r10-inspector-track small{font:650 9px/1.2 system-ui,-apple-system,sans-serif;color:#d8c38e;white-space:nowrap}
.vc-r10-inspector-track .vc-r10-phase-rail span{font-size:9px;line-height:12px}
.vc-inspector.vc-r10-inspecting-phase{max-height:112px}
@media(max-width:660px){.vc-r10-site-pin{width:90px}.vc-r10-site-pin-title{font-size:9px}.vc-r10-site-pin small{font-size:8px}.vc-r10-phase-rail span{font-size:8px;line-height:10px}.vc-r10-inspector-track .vc-r10-phase-rail span{font-size:8px}.vc-inspector.vc-r10-inspecting-phase{max-height:100px}}
`;
const visibleRect=e=>!e?.hidden&&e?.getClientRects().length?e.getBoundingClientRect():null;
const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
export function mountConstructionTracker({host,canvas,top,message,bottom,inspector,inspectorText,before}){
 const style=E("style");style.textContent=styleText;host.append(style);
 const overlay=E("div","vc-r10-site-layer");overlay.setAttribute("aria-hidden","true");hide(overlay,true);host.append(overlay);
 const summary=E("div","vc-r10-work-summary"),job=E("b"),count=E("small"),duty=E("small");
 summary.setAttribute("role","status");summary.setAttribute("aria-live","polite");summary.append(job,count,duty);hide(summary,true);message.append(summary);
 const inspectTrack=E("div","vc-r10-inspector-track"),inspectLabel=E("small"),inspectRail=rail("vc-r10-phase-rail");
 inspectTrack.append(inspectLabel,inspectRail.el);hide(inspectTrack,true);inspectorText.insertBefore(inspectTrack,before);
 let previous=new Map,completed=new Map,pins=new Map,session=null,tick=-1;
 const clearHistory=()=>{previous.clear();completed.clear();session=null;tick=-1;};
 function clearPins(){for(const p of pins.values())p.pin.remove();pins.clear();hide(overlay,true);}
 function hideAll(reset=true){hide(summary,true);hide(inspectTrack,true);inspector.classList.remove("vc-r10-inspecting-phase");clearPins();if(reset)clearHistory();}
 function sync(s,r,ready){
  const q=ready?constructionFacts(s,r):null;
  if(!q){hideAll(false);if(!s?.active||s?.session!==session)clearHistory();return;}
  if(q.session!==session||q.tick<tick){clearHistory();session=q.session;}
  tick=q.tick;
  const observed=new Map(q.sites.map(a=>[a.id,a]));
  for(const [id,b] of completed)if(!observed.get(id)?.done||observed.get(id).signature!==b.signature||tick>b.until)completed.delete(id);
  for(const a of q.sites){const old=previous.get(a.id);if(a.done&&old&&!old.done&&old.signature===a.signature)completed.set(a.id,{signature:a.signature,until:tick+24});}
  previous=observed;
  const selected=q.sites.find(a=>a.selected&&!a.done),post=q.sites.filter(a=>a.done&&completed.has(a.id));
  const first=q.unfinished[0];
  // Reuse existing message surface. Do not create another HUD control or
  // obscure construction placement with a clickable overlay.
  hide(summary,!first&&!post.length);
  if(first||post.length){
   text(job,first?first.name+" · "+(first.phase===null?"工程階段未回報":"階段 "+ROMAN[first.phase]+"/IV"):post[0].name+" · 已完工");
   text(count,first?"未完成 "+q.unfinished.length+" 處":"原生已確認");
   text(duty,q.workers?"可見村民：建造 "+q.builders+" · 待命 "+q.idle:"");
   hide(duty,!q.workers);
  }
  hide(inspectTrack,!selected);
  inspector.classList.toggle("vc-r10-inspecting-phase",!!selected);
  if(selected){text(inspectLabel,selected.phase===null?"工程階段未回報":"原生工程階段 "+(selected.phase+1)+"/4");fillRail(inspectRail,selected.phase,false);}
  // Pending placement and native menus take precedence. No marker should
  // appear on top of selection rectangles, native action cards or drawers.
  const other=host.querySelector(".vc-life-modal:not([hidden]),.vc-intel-overlay:not([hidden]),.vc-dev-overlay:not([hidden]),.vc-strategic-atlas:not([hidden]),.vc-r9-field-shade:not([hidden]),.vc-economy-ledger:not([hidden]),.vc-box:not([hidden])");
  if(s.hud.pending||other){clearPins();return;}
  const cr=canvas.getBoundingClientRect(),hr=host.getBoundingClientRect(),v=s.view;
  if(!(cr.width>0&&cr.height>0&&hr.width>0&&hr.height>0&&Array.isArray(v?.logical_rect)&&v.logical_rect.length===4)){clearPins();return;}
  const [vx,vy,vw,vh]=v.logical_rect;if(!(vw>0&&vh>0)){clearPins();return;}
  const obstacle=[top,message,bottom,host.querySelector(".vc-world-feedback-label"),host.querySelector(".vc-native-deck-toggle")].map(visibleRect).filter(Boolean);
  const rows=[...q.unfinished,...post],projected=[];
  for(const a of rows){
   const pt=project(v,[a.world[0],a.world[1]+.35,a.world[2]]);
   if(!pt.every(Number.isFinite)||pt[0]<vx||pt[0]>=vx+vw||pt[1]<vy||pt[1]>=vy+vh)continue;
   const x=cr.left+(pt[0]-vx)*cr.width/vw,y=cr.top+(pt[1]-vy)*cr.height/vh-24;
   projected.push({a,x,y,d:Math.hypot(x-(cr.left+cr.width/2),y-(cr.top+cr.height/2))});
  }
  projected.sort((a,b)=>Number(b.a.selected)-Number(a.a.selected)||Number(a.a.done)-Number(b.a.done)||a.d-b.d||a.a.id-b.a.id);
  const kept=new Set,occupied=[];
  const width=hr.width<=660?90:106;
  for(const {a,x,y} of projected){
   if(kept.size>=2)break;
   const box={left:x-width/2-3,right:x+width/2+3,top:y-42,bottom:y+8};
   if(box.left<cr.left+3||box.right>cr.right-3||box.top<cr.top+3||box.bottom>cr.bottom-3||obstacle.some(b=>intersects(box,b))||occupied.some(b=>intersects(box,b)))continue;
   let p=pins.get(a.id);
   if(!p){const pin=E("div","vc-r10-site-pin"),name=E("strong","vc-r10-site-pin-title"),status=E("small"),progress=rail("vc-r10-phase-rail");pin.append(name,status,progress.el);pin.dataset.actualNativeSiteId=String(a.id);overlay.append(pin);p={pin,name,status,progress};pins.set(a.id,p);}
   p.pin.dataset.complete=String(a.done);p.pin.style.left=(x-hr.left).toFixed(1)+"px";p.pin.style.top=(y-hr.top).toFixed(1)+"px";
   text(p.name,a.name+" #"+a.id);text(p.status,a.done?"原生已完工":a.phase===null?"工程階段未回報":"已付工程階段");
   fillRail(p.progress,a.phase,a.done);kept.add(a.id);occupied.push(box);
  }
  for(const [id,p] of pins)if(!kept.has(id)){p.pin.remove();pins.delete(id);}
  hide(overlay,kept.size===0);
 }
 return {sync,hide(){hideAll();},dispose(){hideAll();style.remove();overlay.remove();summary.remove();inspectTrack.remove();}};
}
'''
