"""R12 visible local building-search guidance after a rejected native preview.

An amber candidate is only an advisory nearby patch of current visible grass,
with native-visible work contacts from the selected worker. The original
trusted first preview and trusted second confirmation are unchanged.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R12 placement anchor "+a[:110])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'./authoritative-placement-receipt-r10.mjs','./authoritative-placement-receipt-r12.mjs')
    return once(s,'mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld}):null;',
        'mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld,getShown:()=>snapshot}):null;')

def advice(s):
    s=once(s,'{kind,excluded=[],pointOf,hit,near})','{kind,excluded=[],pointOf,hit,near,localAnchor=null})')
    s=once(s,'if(!eq(home?.cell,liveHome?.cell)||!current(s,home.cell)||!current(n,home.cell))return [];',
        'const local=cell(localAnchor)&&current(s,localAnchor)&&current(n,localAnchor);\n if(localAnchor!==null&&!local)return [];\n if(!local&&(!eq(home?.cell,liveHome?.cell)||!current(s,home.cell)||!current(n,home.cell)))return [];')
    s=once(s,'lead=eq(lead0,lead1)?lead0:null','lead=!local&&eq(lead0,lead1)?lead0:null')
    s=once(s,'const h=home.cell,w=Math.max(1,Math.min(27,t.radius-1)),memo=new Map(),out=[];',
        'const h=local?localAnchor:home.cell,w=local?14:Math.max(1,Math.min(27,t.radius-1)),memo=new Map(),out=[];')
    s=once(s,'if(dist(t,[dx,dz])<7||dist(t,[dx,dz])>w','if(dist(t,[dx,dz])<(local?5:7)||dist(t,[dx,dz])>w')
    s=once(s,'const d=lead?meters(t,c,lead)/t.cell_m:Math.abs(distance-14)',
        'const d=local?distance:lead?meters(t,c,lead)/t.cell_m:Math.abs(distance-14)')
    s=once(s,"basis:hasLead&&shortest!==null?'matched-r7-home-side-reachable-lead':shortest!==null?'visible-native-topology-work-contact'",
        "basis:hasLead&&shortest!==null?'matched-r7-home-side-reachable-lead':shortest!==null?(local?'visible-local-work-contact':'visible-native-topology-work-contact')")
    return s + r'''
// R12 advisory revalidation uses the same strict observed current mask, not
// only reported overlaps. Missing/changed native authority clears the hint.
export function localFootprintClear(s,footprint){
 if(!scoped(s)||!Array.isArray(footprint)||!footprint.length)return false;
 const lookup=facts(s);
 return footprint.every(c=>{const f=lookup(c);return f.current&&f.grass&&f.authority&&!f.reserved&&!f.actor&&!f.resource&&!f.building;});
}
'''

def preview(s):
    s=once(s,'import {rejectionAdvice} from "./current-placement-advice-r10.mjs";',
        'import {rejectionAdvice} from "./current-placement-advice-r10.mjs";\nimport {localPlacementGuide,guideStillCurrent,drawLocalPlacementGuide} from "./local-placement-guide-r12.mjs";')
    s=once(s,'mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld})',
        'mountAuthoritativePlacementPreview({host,canvas,client,onGesture,blockedWorld,getShown})')
    s=once(s,'probeTimer=null,receiptTimer=null;','probeTimer=null,receiptTimer=null,suggestion=null,baseRejection="";')
    s=once(s,' function clear(all=true){clearProbeTimer();',' function dropSuggestion(){suggestion=null;overlay.querySelector("[data-local-placement-guide]")?.remove();delete overlay.dataset.localCandidateCell;if(baseRejection&&text.textContent!==baseRejection)text.textContent=baseRejection;baseRejection="";}\n function clear(all=true){dropSuggestion();clearProbeTimer();')
    s=once(s,'function draw(p,s,recheck=false){const v=s.view','function draw(p,s,recheck=false){dropSuggestion();const v=s.view')
    s=once(s,'text.textContent="原生未核准 · "+advice.detail+" · 未扣款";}',
        '''text.textContent="原生未核准 · "+advice.detail+" · 未扣款";
    // One local search after an exact negative native preview. No extra request.
    if(ready&&typeof getShown==="function"){
     const displayed=getShown(),bounds=canvas.getBoundingClientRect();
     const hit=(logical,css)=>!blockedWorld(logical)&&document.elementFromPoint(...css)===canvas;
     try{suggestion=localPlacementGuide(displayed,s,p,{bounds,hit});
      if(suggestion){baseRejection=text.textContent;drawLocalPlacementGuide(overlay,s,suggestion);text.textContent=baseRejection+" · 琥珀色候選：可試點一次核實";}
     }catch(_advisoryError){dropSuggestion();}
    }
   }''')
    s=once(s,'if((shown&&!footprintCurrent(s,shown.preview))',
        'if(suggestion){try{if(!nextReady||!guideStillCurrent(s,suggestion)||(client.snapshot!==s&&!guideStillCurrent(client.snapshot,suggestion)))dropSuggestion();}catch(_advisoryError){dropSuggestion();}}\n if((shown&&!footprintCurrent(s,shown.preview))')
    s=once(s,'if(!confirm){intent=null;shown=null;overlay.replaceChildren();',
        'if(!confirm){dropSuggestion();intent=null;shown=null;overlay.replaceChildren();')
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {
        'runtime/current-placement-advice-r12.mjs':advice((d/'current-placement-advice-r10.mjs').read_text()).encode(),
        'runtime/local-placement-guide-r12.mjs':JS.encode(),
        'runtime/authoritative-placement-receipt-r12.mjs':preview((d/'authoritative-placement-receipt-r10.mjs').read_text()).encode(),
    }

JS=r'''
/** One conservative local candidate beside an actually rejected barracks.
 * Current visible facts only; no fog disclosure, model mutation, payment,
 * auto-action or optimistic legal color. Any tap still goes through the
 * existing native read-only preview. No new 2P/6P renderer admission.
 */
import {worldToLogical} from "./bridge-client.mjs";
import {cellIndex,physicalCenter} from "./actual-topology.mjs";
import {candidateFootprint,rankHomeCandidates,nativePreviewProtocolAvailable,localFootprintClear} from "./current-placement-advice-r12.mjs";
const NS="http://www.w3.org/2000/svg",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),integer=Number.isSafeInteger;
const point=a=>Array.isArray(a)&&a.length===2&&a.every(Number.isFinite);
const validCell=c=>point(c)&&c.every(integer);
const scope=s=>s?.active===true&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&s.hud.pending==="barracks"&&Array.isArray(s.hud.selected)&&s.hud.selected.length===1&&nativePreviewProtocolAvailable(s)&&s.actors?.some(a=>a.id===s.hud.selected[0]&&a.seat===s.seat&&a.kind==="worker"&&a.selected===true&&a.hp>0);
function clearFootprint(s,f){
 const t=s?.terrain;
 if(!Array.isArray(f)||f.length!==21||!f.every(c=>{const i=cellIndex(t,...c);return i>=0&&t.current[i]&&t.explored[i]&&t.known[i]===1;}))return false;
 return localFootprintClear(s,f);
}
export function localPlacementGuide(shown,live,rejected,{bounds,hit}){
 if(!scope(shown)||!scope(live)||shown.session!==live.session||shown.tick>live.tick||live.tick-shown.tick>4||!eq(shown.view,live.view)||!eq(shown.hud.selected,live.hud.selected)||rejected?.legal!==false||rejected.session!==live.session||rejected.worker!==live.hud.selected[0]||rejected.tick!==live.tick||!validCell(rejected.cell))return null;
 if(!bounds||![bounds.left,bounds.top,bounds.width,bounds.height].every(Number.isFinite)||bounds.width<=0||bounds.height<=0||typeof hit!=="function")return null;
 const v=shown.view,[x,y,w,h]=v.logical_rect;
 if(w<=0||h<=0)return null;
 const logicalOf=(x,z,y=.02)=>worldToLogical(v,[x,y,z]);
 const cssOf=p=>[bounds.left+(p[0]-x)*bounds.width/w,bounds.top+(p[1]-y)*bounds.height/h];
 const safePoint=p=>point(p)&&p[0]>=x&&p[0]<x+w&&p[1]>=y&&p[1]<y+h;
 const visible=p=>safePoint(p)&&hit(p,cssOf(p));
 const logicalByCss=p=>[x+(p[0]-bounds.left)*w/bounds.width,y+(p[1]-bounds.top)*h/bounds.height];
 const people=(shown.actors??[]).filter(a=>Array.isArray(a.world)&&a.world.length===3&&a.world.every(Number.isFinite)).map(a=>cssOf(logicalOf(a.world[0],a.world[2],a.world[1]+.52)));
 const near=p=>Math.min(Infinity,...people.map(q=>Math.hypot(q[0]-p[0],q[1]-p[1])));
 const rejectPoint=cssOf(logicalOf(...physicalCenter(live.terrain,...rejected.cell)));
 const rows=rankHomeCandidates(shown,live,{kind:"barracks",localAnchor:rejected.cell,excluded:[rejected.cell],
  pointOf:(_c,xz)=>cssOf(logicalOf(...xz)),
  hit:p=>point(p)&&Math.hypot(p[0]-rejectPoint[0],p[1]-rejectPoint[1])>=34&&visible(logicalByCss(p)),near});
 const found=rows.find(q=>q.rankEvidence?.visibleBothWorkContacts>0&&q.rankEvidence.nativeLegalUnverified===true);
 if(!found)return null;
 const f=candidateFootprint(live.terrain,found.cell,"barracks");
 if(!clearFootprint(shown,f)||!clearFootprint(live,f))return null;
 // Every corner must remain on-screen; only the center needs to be tappable.
 const m=live.terrain.cell_m;
 if(!f.every(c=>[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]].every(([dx,dz])=>safePoint(logicalOf((c[0]+dx)*m,(c[1]+dz)*m)))))return null;
 return {session:live.session,worker:rejected.worker,tick:live.tick,view:live.view,cell:found.cell,footprint:f,nativeLegalUnverified:true,visibleContacts:found.rankEvidence.visibleBothWorkContacts};
}
export function guideStillCurrent(s,q){
 if(!scope(s)||!q||s.session!==q.session||s.hud.selected[0]!==q.worker||s.tick<q.tick-4||s.tick>q.tick+20||!eq(s.view,q.view)||!validCell(q.cell)||q.nativeLegalUnverified!==true)return false;
 if(!eq(candidateFootprint(s.terrain,q.cell,"barracks"),q.footprint))return false;
 return clearFootprint(s,q.footprint);
}
export function drawLocalPlacementGuide(overlay,s,q){
 const g=document.createElementNS(NS,"g"),v=s.view,m=s.terrain.cell_m;
 g.dataset.localPlacementGuide="advisory-only";g.setAttribute("pointer-events","none");
 for(const c of q.footprint){
  const p=document.createElementNS(NS,"polygon"),pts=[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]].map(d=>worldToLogical(v,[(c[0]+d[0])*m,.025,(c[1]+d[1])*m]).join(",")).join(" ");
  p.setAttribute("points",pts);p.setAttribute("fill","#d9a65032");p.setAttribute("stroke","#f4cb81");p.setAttribute("stroke-width","1.3");p.setAttribute("stroke-dasharray","4 3");g.append(p);
 }
 const [x,y]=worldToLogical(v,[q.cell[0]*m,.03,q.cell[1]*m]),ring=document.createElementNS(NS,"circle");
 ring.setAttribute("cx",x);ring.setAttribute("cy",y);ring.setAttribute("r","11");ring.setAttribute("fill","#694b1fcc");ring.setAttribute("stroke","#f8d990");ring.setAttribute("stroke-width","2");g.append(ring);
 const label=document.createElementNS(NS,"text");label.setAttribute("x",x);label.setAttribute("y",y+4);label.setAttribute("text-anchor","middle");label.setAttribute("font-size","13");label.setAttribute("font-weight","700");label.setAttribute("fill","#fff2c7");label.textContent="?";g.append(label);
 overlay.dataset.localCandidateCell=q.cell.join(",");overlay.append(g);
}
'''
