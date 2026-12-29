"""R18 practical current-site survey. Pure advisory rendering, never payment.
Exact R17 source; native input and barracks read-only confirmation unchanged.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R18 survey exact anchor: '+a[:120])
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {mountAuthoritativePlacementPreview} from "./authoritative-placement-receipt-r12.mjs";','import {mountAuthoritativePlacementPreview} from "./authoritative-placement-receipt-r12.mjs";\nimport {mountSiteSurvey} from "./compatibility-site-survey-r18.mjs";')
 s=once(s,'const placement=placementPreview?mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld,getShown:()=>snapshot}):null;', 'const placement=placementPreview?mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld,getShown:()=>snapshot}):null;\n const siteSurvey=mountSiteSurvey({host,canvas,message:msg,getLive:()=>client.snapshot,blockedWorld});')
 s=once(s,'placement?.sync(s,renderReady());','placement?.sync(s,renderReady());siteSurvey.sync(s,renderReady());')
 s=once(s,'placement?.clear();host.hidden=true;','placement?.clear();siteSurvey.hide();host.hidden=true;')
 s=once(s,'placement?.dispose();closed=true;','placement?.dispose();siteSurvey.dispose();closed=true;')
 return s

BATCH=r'''
// Re-check only small bounded advisory candidates; decode observed authority
// and collect visible occupied cells once per snapshot, never once per cell.
export function clearFootprintBatch(s,list){
 if(!scoped(s)||!Array.isArray(list)||list.length>8)return [];
 const lookup=facts(s);
 return list.map(footprint=>Array.isArray(footprint)&&footprint.length>0&&footprint.length<=25&&footprint.every(c=>{
   if(!cell(c))return false;
   const f=lookup(c);return f.current&&f.grass&&f.authority&&!f.reserved&&!f.actor&&!f.resource&&!f.building;
 }));
}
'''

SURVEY=r'''/** Current-view building site survey, not a placement authority.
 * No new input surface; original canvas owns all trusted actions.
 * Amber candidate footprints never imply native legality or payment.
 */
import {actualPrice} from './verified-command-portraits.mjs';
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
import {cellPolygon,physicalCenter,uniqueCell} from './actual-topology.mjs';
import {worldToLogical} from './bridge-client.mjs';
import {planningMapCount,candidateFootprint,rankHomeCandidates,clearFootprintBatch} from './current-placement-advice-r18.mjs';
const NS='http://www.w3.org/2000/svg',eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),num=n=>Number.isSafeInteger(n)&&n>=0;
const names={housing:'民居',barracks:'兵營'},R=['糧','木','鐵'];
const bank=b=>Array.isArray(b)&&b.length===3&&b.every(num);
const finite=Number.isFinite,point=p=>Array.isArray(p)&&p.length===2&&p.every(finite);
const active=s=>!!(s?.active&&s.input_allowed&&s.hud?.lifecycle_state==='battle'&&num(s.session)&&num(s.tick)&&Array.isArray(s.hud.selected)&&s.hud.selected.length===1&&s.hud.selected.every(num)&&Array.isArray(s.actors)&&planningMapCount(s));
export function selectedPlanWorker(s){
 if(!active(s))return null;
 const rows=s.actors.filter(a=>a.id===s.hud.selected[0]&&a.seat===s.seat&&a.kind==='worker'&&a.selected===true&&finite(a.hp)&&a.hp>0&&a.mode!=='build'&&Array.isArray(a.cell)&&a.cell.length===2&&a.cell.every(Number.isSafeInteger)&&mapCellCurrent(s.terrain,a.cell));
 return rows.length===1?rows[0]:null;
}
export function pendingSurvey(s){
 const w=selectedPlanWorker(s),kind=s?.hud?.pending;
 if(!w||!Object.hasOwn(names,kind))return null;
 return {session:s.session,tick:s.tick,kind,worker:w.id,cell:[...w.cell],mapCount:planningMapCount(s),view:s.view};
}
function samePending(a,b){return !!(a&&b&&a.session===b.session&&a.worker===b.worker&&a.kind===b.kind&&a.mapCount===b.mapCount&&eq(a.view,b.view));}
function matched(s,n){
 const a=pendingSurvey(s),b=pendingSurvey(n);
 return samePending(a,b)&&n.tick>=s.tick&&n.tick-s.tick<=5?{a,b}:null;
}
const actionKind=row=>row?.method==='grand_slot'&&row.action==='grand_house'?'housing':row?.method==='command'&&['barracks','housing'].includes(row.action)?row.action:null;
export function currentQuotes(s,n){
 const w=selectedPlanWorker(s),nw=selectedPlanWorker(n);
 if(!w||!nw||s.session!==n.session||n.tick<s.tick||n.tick-s.tick>5||nw.id!==w.id||s.hud.pending||n.hud.pending||!eq(s.hud.age,n.hud.age))return [];
 const rows=s.hud.commands,live=n.hud.commands;
 if(!Array.isArray(rows)||!Array.isArray(live))return [];
 const out=[];
 for(const r of rows){const kind=actionKind(r),price=actualPrice(r);if(!kind||!price||typeof r.token!=='string'||!r.token.startsWith('button:')||rows.filter(x=>x.token===r.token).length!==1)continue;
  const matches=live.filter(x=>x.token===r.token&&x.action===r.action&&x.method===r.method&&x.label===r.label&&eq(actualPrice(x),price));if(matches.length!==1)continue;
  out.push({kind,session:s.session,worker:w.id,age:s.hud.age,tick:s.tick,price:price.slice()});
 }
 return out;
}
export function previousQuote(q,s,n){
 const p=matched(s,n);if(!p||!q||q.kind!==p.a.kind||q.worker!==p.a.worker||q.session!==p.a.session||q.age!==s.hud.age||q.age!==n.hud.age||q.tick>p.a.tick||n.tick-q.tick>120||!bank(q.price)||!q.price.some(Boolean)||!bank(n.hud.bank))return null;
 return {price:q.price.slice(),short:q.price.map((v,i)=>Math.max(0,v-n.hud.bank[i])),tick:q.tick};
}
function projection(s,bounds,hit){
 const v=s.view,[x,y,w,h]=v.logical_rect??[],ok=[x,y,w,h,bounds.left,bounds.top,bounds.width,bounds.height].every(finite)&&w>0&&h>0&&bounds.width>0&&bounds.height>0;
 if(!ok||typeof hit!=='function')return null;
 const logicalOf=(xz,h=.025)=>worldToLogical(v,[xz[0],h,xz[1]]);
 const cssOf=p=>[bounds.left+(p[0]-x)*bounds.width/w,bounds.top+(p[1]-y)*bounds.height/h];
 const logicalByCss=p=>[x+(p[0]-bounds.left)*w/bounds.width,y+(p[1]-bounds.top)*h/bounds.height];
 const inside=p=>point(p)&&p[0]>=x&&p[0]<x+w&&p[1]>=y&&p[1]<y+h;
 const on=p=>inside(p)&&hit(p,cssOf(p));
 const footOn=f=>f.every(c=>cellPolygon(s.terrain,...c).every(xz=>on(logicalOf(xz))));
 const people=s.actors.filter(a=>Array.isArray(a.world)&&a.world.length===3&&a.world.every(finite)&&mapCellCurrent(s.terrain,a.cell)).map(a=>cssOf(worldToLogical(v,[a.world[0],a.world[1]+.52,a.world[2]])));
 const near=p=>Math.min(Infinity,...people.map(q=>Math.hypot(q[0]-p[0],q[1]-p[1])));
 return {logicalOf,cssOf,logicalByCss,on,footOn,near};
}
export function surveyCandidates(s,n,{bounds,hit}){
 const p=matched(s,n);if(!p)return [];
 const {a,b}=p,g=projection(s,bounds,hit);if(!g)return [];
 // Rank locally around the selected builder/current camera, not preassigned
 // home pads. A visible worker start is not itself proof of a route.
 const focus=s.view.focus,focusCell=Array.isArray(focus)&&focus.length===3&&focus.every(finite)?uniqueCell(s.terrain,focus[0],focus[2]):null;
 const anchor=focusCell&&mapCellCurrent(s.terrain,focusCell)&&mapCellCurrent(n.terrain,focusCell)?focusCell:b.cell;
 if(!mapCellCurrent(s.terrain,anchor)||!mapCellCurrent(n.terrain,anchor))return [];
 const rows=rankHomeCandidates(s,n,{kind:a.kind,localAnchor:anchor,
  pointOf:(_c,xz)=>g.cssOf(g.logicalOf(xz)),hit:px=>g.on(g.logicalByCss(px)),near:g.near});
 const kept=[],occupied=new Set;
 for(const row of rows){
  const e=row.rankEvidence;if(!e?.currentBoth||e.nativeLegalUnverified!==true||!num(e.visibleBothWorkContacts)||e.visibleBothWorkContacts<1)continue;
  const footprint=candidateFootprint(s.terrain,row.cell,a.kind);
  if(!footprint.length||footprint.some(c=>occupied.has(c.join(',')))||!g.footOn(footprint)||kept.some(k=>Math.hypot(k.point[0]-row.point[0],k.point[1]-row.point[1])<48))continue;
  const q={session:a.session,worker:a.worker,tick:n.tick,kind:a.kind,cell:row.cell.slice(),point:row.point.slice(),footprint,contacts:e.visibleBothWorkContacts,nativeLegalUnverified:true,view:a.view};
  kept.push(q);for(const c of footprint)occupied.add(c.join(','));if(kept.length===2)break;
 }
 return kept;
}
export function stillCurrent(s,n,rows,{bounds,hit}){
 const p=matched(s,n);if(!p||!Array.isArray(rows)||rows.length>2)return [];
 const g=projection(s,bounds,hit);if(!g)return [];
 const af=clearFootprintBatch(s,rows.map(r=>r.footprint)),bf=clearFootprintBatch(n,rows.map(r=>r.footprint));
 return rows.filter((r,i)=>r.session===p.a.session&&r.worker===p.a.worker&&r.kind===p.a.kind&&r.tick<=n.tick&&n.tick-r.tick<=28&&eq(r.view,p.a.view)&&r.nativeLegalUnverified===true&&eq(candidateFootprint(s.terrain,r.cell,r.kind),r.footprint)&&af[i]&&bf[i]&&g.footOn(r.footprint)&&g.near(g.cssOf(g.logicalOf(physicalCenter(s.terrain,...r.cell))))>=18);
}
const E=(tag,cl)=>{const e=document.createElement(tag);e.className=cl;return e;};
const S=tag=>document.createElementNS(NS,tag);
const setText=(el,v)=>{if(el.textContent!==v)el.textContent=v;};
const styleText='.vc-r18-site-survey{position:absolute;inset:0;width:100%;height:100%;z-index:1;pointer-events:none!important}.vc-r18-site-survey[hidden],.vc-r18-site-context[hidden]{display:none!important}.vc-r18-site-context{display:block;border-top:1px solid #d6b57160;margin-top:3px;padding-top:3px;color:#f5d58a;font:650 10px/1.26 system-ui,sans-serif;pointer-events:none}';
export function mountSiteSurvey({host,canvas,message,getLive,blockedWorld}){
 const style=E('style','');style.textContent=styleText;host.append(style);
 const layer=S('svg');layer.classList.add('vc-r18-site-survey');layer.setAttribute('aria-hidden','true');layer.hidden=true;layer.style.display='none';host.append(layer);
 const context=E('small','vc-r18-site-context');context.hidden=true;message.append(context);
 let candidates=[],lastScope='',lastScan=-Infinity,lastRender='',quotes=new Map(),quoteKey='',disposed=false;
 function clearVisual(){layer.hidden=true;layer.style.display='none';layer.replaceChildren();delete layer.dataset.candidateCells;delete layer.dataset.advisoryOnly;lastRender='';}
 function hide(){clearVisual();context.hidden=true;delete context.dataset.siteKind;delete context.dataset.quoteTick;candidates=[];lastScope='';quotes.clear();quoteKey='';}
 function showRows(s,rows){
  const [x,y,w,h]=s.view.logical_rect,signature=JSON.stringify([s.view,rows.map(q=>q.cell)]);
  if(!rows.length){clearVisual();return;}
  if(signature===lastRender)return;lastRender=signature;layer.setAttribute('viewBox',[x,y,w,h].join(' '));layer.replaceChildren();
  rows.forEach((q,i)=>{
   const g=S('g');g.dataset.candidateCell=q.cell.join(',');g.dataset.nativeLegalUnverified='true';
   for(const c of q.footprint){const poly=S('polygon');poly.setAttribute('points',cellPolygon(s.terrain,...c).map(xz=>worldToLogical(s.view,[xz[0],.028,xz[1]]).join(',')).join(' '));poly.setAttribute('fill','#d3ae491f');poly.setAttribute('stroke','#e8c77a');poly.setAttribute('stroke-width','1.35');poly.setAttribute('stroke-dasharray','5 4');g.append(poly);}
   const [px,py]=worldToLogical(s.view,[physicalCenter(s.terrain,...q.cell)[0],.04,physicalCenter(s.terrain,...q.cell)[1]]),mark=S('circle');mark.setAttribute('cx',px);mark.setAttribute('cy',py);mark.setAttribute('r',12);mark.setAttribute('fill','#473619');mark.setAttribute('stroke','#fbe2a0');mark.setAttribute('stroke-width','2');g.append(mark);
   const label=S('text');label.setAttribute('x',px);label.setAttribute('y',py+4.5);label.setAttribute('text-anchor','middle');label.setAttribute('fill','#ffe9b2');label.setAttribute('font-size','14');label.setAttribute('font-weight','800');label.textContent=String(i+1);g.append(label);layer.append(g);
  });
  layer.dataset.advisoryOnly='true';layer.dataset.candidateCells=rows.map(q=>q.cell.join(',')).join('|');layer.hidden=false;layer.style.display='';
 }
 function sync(s,ready){
  try{
   if(disposed||host.hidden||!ready||!s?.active){hide();return;}
   const n=getLive(),w=selectedPlanWorker(s),nw=selectedPlanWorker(n);
   if(!w||!nw||w.id!==nw.id||s.session!==n.session){hide();return;}
   const key=JSON.stringify([s.session,w.id,s.hud.age]);if(key!==quoteKey){quoteKey=key;quotes.clear();}
   // This only observes previously shown real paid buttons. Never static prices.
   if(!s.hud.pending){for(const q of currentQuotes(s,n))quotes.set(q.kind,q);clearVisual();context.hidden=true;candidates=[];lastScope='';return;}
   const p=matched(s,n);
   if(!p){clearVisual();context.hidden=true;candidates=[];lastScope='';return;}
   const scope=JSON.stringify([p.a.session,p.a.kind,p.a.worker,p.a.view]),changed=scope!==lastScope;
   if(changed){lastScope=scope;candidates=[];lastRender='';clearVisual();}
   const blocker=host.querySelector('.vc-life-modal:not([hidden]),.vc-intel-overlay:not([hidden]),.vc-dev-overlay:not([hidden]),.vc-strategic-atlas:not([hidden]),.vc-r9-field-shade:not([hidden]),.vc-economy-ledger:not([hidden]),.vc-box:not([hidden]),[data-actual-preview-state]');
   if(blocker){clearVisual();context.hidden=true;candidates=[];return;}
   const br=canvas.getBoundingClientRect(),opts={bounds:br,hit:(logical,css)=>!blockedWorld(logical)&&document.elementFromPoint(...css)===canvas};
   candidates=stillCurrent(s,n,candidates,opts);
   const now=performance.now(),expired=candidates.some(q=>n.tick-q.tick>=20);
   if((changed||!candidates.length||expired)&&now-lastScan>=450){lastScan=now;candidates=surveyCandidates(s,n,opts);}
   showRows(s,candidates);
   context.hidden=false;context.dataset.siteKind=p.a.kind;const q=previousQuote(quotes.get(p.a.kind),s,n);
   const price=q?q.price.map((n,i)=>n?R[i]+n:'').filter(Boolean).join(' · '):'暫無已見價格';
   const shortage=q?q.short.map((n,i)=>n?R[i]+'欠'+n:'').filter(Boolean).join(' · '):'';
   if(q)context.dataset.quoteTick=String(q.tick);else delete context.dataset.quoteTick;
   const action=p.a.kind==='barracks'&&p.a.mapCount===4?'點格先核實':'點空地交原生判定';
   setText(context,names[p.a.kind]+' · '+(q?'上次原生價 '+price+(shortage?'（'+shortage+'）':'（目前資源足）'):price)+' · '+(candidates.length?'琥珀 '+candidates.length+' 個候選，未核准；':'未標示不等於不能建造；')+action);
  }catch(_e){clearVisual();context.hidden=true;candidates=[];lastScope='';}
 }
 return {sync,hide,dispose(){disposed=true;hide();style.remove();layer.remove();context.remove();}};
}
'''

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/current-placement-advice-r18.mjs':((d/'current-placement-advice-r12.mjs').read_text()+BATCH).encode(),
         'runtime/compatibility-site-survey-r18.mjs':SURVEY.encode()}
