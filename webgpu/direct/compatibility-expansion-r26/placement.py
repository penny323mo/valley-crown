"""R26 current-only selection visualization and a stable quick-pick press.
No new native RPC; previous artifact routes untouched."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R26 exact anchor {a[:100]} x{s.count(a)}')
 return s.replace(a,b,1)

PREVIEW=r'''import {project} from './console-contract.mjs';
import {groupSelection} from './compatibility-group-touch-r17.mjs';
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const pt=(p,n=2)=>Array.isArray(p)&&p.length===n&&p.every(Number.isFinite);
const exact=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const sameCamera=(a,b)=>a?.session===b?.session&&a?.seat===b?.seat&&exact(a?.view,b?.view);
const allowed=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true;
const role={worker:'work',spear:'melee',armor:'melee',armour:'melee',guardian:'melee',bow:'ranged',horse:'mounted',ram:'siege',siege_crew:'siege'};
/** Only exact delivered, current, owned actors. These projected contacts
 * illustrate the drag BEFORE the native box: not selected actor IDs. */
export function prospectiveContacts(s,live,e,preview){
 try {
  if(!allowed(s)||!allowed(live)||!sameCamera(s,live)||live.sequence<s.sequence||live.tick<s.tick||live.tick-s.tick>8||!preview?.ready||preview.sequence!==s.sequence||e?.session!==s.session||e.sequence!==s.sequence||e.missing?.length!==0||e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||!Array.isArray(preview.ids)||!Array.isArray(preview.rows)||!exact(preview.ids,preview.rows.map(a=>a.id))||new Set(preview.ids).size!==preview.ids.length||preview.ids.length>96)return [];
  return preview.rows.flatMap(a=>{
   const old=s.actors.filter(b=>b.id===a.id&&b.seat===s.seat&&b.hp>0&&b.kind===a.kind),now=live.actors.filter(b=>b.id===a.id&&b.seat===live.seat&&b.hp>0&&b.kind===a.kind),drawn=e.actors.filter(b=>b.id===a.id&&b.kind===a.kind);
   if(old.length!==1||now.length!==1||drawn.length!==1||!mapCellCurrent(s.terrain,old[0].cell)||!mapCellCurrent(live.terrain,now[0].cell)||!pt(old[0].world,3)||!pt(drawn[0].position,3)||old[0].world.some((n,i)=>Math.abs(n-drawn[0].position[i])>.001))return [];
   const w=old[0].world,p=project(s.view,[w[0],w[1],w[2]]),head=project(s.view,[w[0],w[1]+.52,w[2]]);
   const r=s.view.logical_rect;if(!pt(p)||!pt(head)||!pt(r,4)||p[0]<r[0]||p[0]>=r[0]+r[2]||p[1]<r[1]||p[1]>=r[1]+r[3]||head[0]<r[0]||head[0]>=r[0]+r[2]||head[1]<r[1]||head[1]>=r[1]+r[3])return [];
   return [{id:a.id,role:role[a.kind]??'other',at:p}];
  });
 }catch{return []}
}
/** This is informational; no selected unit can be ordered by the UI cue.
 * Both current and presented native selections must agree. */
export function mixedOrderCue(shown,live){
 if(!allowed(shown)||!allowed(live)||shown.session!==live.session||shown.seat!==live.seat||live.sequence<shown.sequence||live.tick<shown.tick||live.tick-shown.tick>8)return null;
 const g=groupSelection(shown),n=groupSelection(live);
 if(!g||!n||g.ids.length<2||!exact(g.ids,n.ids)||!exact(g.rows.map(a=>a.kind),n.rows.map(a=>a.kind))||g.rows.some(a=>!mapCellCurrent(shown.terrain,a.cell))||n.rows.some(a=>!mapCellCurrent(live.terrain,a.cell)))return null;
 const workers=g.rows.filter(a=>a.kind==='worker').length,combat=g.rows.filter(a=>['spear','bow','horse','armor','armour','guardian','ram','siege_crew'].includes(a.kind)).length;
 if(!workers||!combat||workers+combat!==g.ids.length)return null;
 return {total:g.ids.length,workers,combat,text:'混合部隊 · 空地行軍，目標由各單位判定'};
}
export function mountProspectiveContacts({host,canvas}){
 const root=document.createElement('div'),css=document.createElement('style'),pool=new Map();
 root.className='vc-r26-box-contacts';root.hidden=true;root.setAttribute('aria-hidden','true');
 css.textContent=`
.vc-r26-box-contacts{position:absolute;inset:0;pointer-events:none;z-index:15;overflow:hidden}
.vc-r26-box-contacts[hidden]{display:none!important}
.vc-r26-contact{position:absolute;box-sizing:border-box;left:0;top:0;width:23px;height:11px;border-radius:50%;border:1.5px dashed #fff3be;box-shadow:0 1px 2px #141b10,0 0 5px #0008;transform:translate(-50%,-50%);pointer-events:none;background:#d3b76523}
.vc-r26-contact[data-role=work]{border-color:#c2eab3;background:#8ccf5b28}
.vc-r26-contact[data-role=mounted]{width:29px;height:13px}
.vc-r26-contact[data-role=siege]{width:32px;height:15px}
`;
 host.append(css,root);
 function hide(){root.hidden=true;for(const p of pool.values())p.remove();pool.clear();delete root.dataset.count;}
 function show(s,live,e,preview){
  const rows=prospectiveContacts(s,live,e,preview);
  if(!rows.length){hide();return;}
  const cv=canvas.getBoundingClientRect(),hr=host.getBoundingClientRect(),r=s.view.logical_rect;
  if(!cv.width||!cv.height){hide();return;}
  const used=new Set();for(const row of rows){const x=cv.left-hr.left+(row.at[0]-r[0])*cv.width/r[2],y=cv.top-hr.top+(row.at[1]-r[1])*cv.height/r[3];if(!Number.isFinite(x)||!Number.isFinite(y))continue;
    let node=pool.get(row.id);if(!node){node=document.createElement('i');node.className='vc-r26-contact';node.dataset.role=row.role;pool.set(row.id,node);root.append(node);}
    node.style.left=x+'px';node.style.top=y+'px';used.add(row.id);
  }for(const [id,node] of pool){if(!used.has(id)){node.remove();pool.delete(id);}}root.hidden=!used.size;root.dataset.count=String(used.size);
 }
 return {show,hide,dispose(){hide();css.remove();root.remove();}};
}
'''

def overlay(p):
 base=(Path(p)/'runtime/compatibility-quick-worker-r25.mjs').read_text()
 # Maintain actor identity through a transient render lag only while the
 # button is physically held. Re-resolve from live and exact current
 # delivered evidence on release; do not extend native visibility checks.
 base=once(base,"function hide(){cancel();b.hidden=true;b.disabled=true;delete b.dataset.actualActorId;}","""function hide(){cancel();b.hidden=true;b.disabled=true;delete b.dataset.actualActorId;}
 // A lagging frame can momentarily make 'ready' false during valid pointer
 // delivery. Do not hide or disable the actual contact surface mid-press.
 // The release still requires a fresh qualified actor or sends nothing.
 function preserve(s){return !!press&&!disposed&&!host.hidden&&context(s)&&context(getCurrent())&&s.session===press.q.session&&getCurrent().session===press.q.session&&performance.now()-press.stamp<=1100;}""")
 base=once(base,'if(!valid||!context(s)||!eligible()){hide();return;}','if(preserve(s)){return;}if(!valid||!context(s)||!eligible()){hide();return;}')
 base=once(base,"function up(e){const old=press;if(!e.isTrusted||!e.isPrimary||!old||e.pointerId!==old.id)return;const still=inside(e)&&d(old.xy,[e.clientX,e.clientY])<10&&performance.now()-old.stamp<=650;const q=still?target(old.q):null;cancel();if(!still)return;if(!q||q.id!==old.q.id){onUnavailable();return;}onPick(q);}","""function up(e){const old=press;if(!e.isTrusted||!e.isPrimary||!old||e.pointerId!==old.id)return;const still=inside(e)&&d(old.xy,[e.clientX,e.clientY])<10&&performance.now()-old.stamp<=1100;const q=still?target(old.q):null;cancel();if(!still)return;if(!q||q.id!==old.q.id){onUnavailable();return;}onPick(q);}
 function canceled(e){if(e.isTrusted&&press?.id===e.pointerId)cancel();}""")
 base=once(base,"b.addEventListener('pointerdown',down);b.addEventListener('pointermove',move);b.addEventListener('pointerleave',cancel);b.addEventListener('pointercancel',cancel);b.addEventListener('pointerup',up);b.addEventListener('click',keyboard);\n document.addEventListener('pointerdown',other,true);","""b.addEventListener('pointerdown',down);b.addEventListener('click',keyboard);
 document.addEventListener('pointerdown',other,true);
 document.addEventListener('pointermove',move,true);document.addEventListener('pointerup',up,true);document.addEventListener('pointercancel',canceled,true);""")
 base=once(base,"document.removeEventListener('pointerdown',other,true);b.remove();css.remove();","document.removeEventListener('pointerdown',other,true);document.removeEventListener('pointermove',move,true);document.removeEventListener('pointerup',up,true);document.removeEventListener('pointercancel',canceled,true);b.remove();css.remove();")
 return {'runtime/compatibility-quick-worker-r26.mjs':base.encode(),'runtime/compatibility-box-contacts-r26.mjs':PREVIEW.encode()}
def transform_console(s):
 s=once(s,'import {mountQuickWorker} from "./compatibility-quick-worker-r25.mjs";','import {mountQuickWorker} from "./compatibility-quick-worker-r26.mjs";\nimport {mountProspectiveContacts,mixedOrderCue} from "./compatibility-box-contacts-r26.mjs";')
 s=once(s,'boxPreview=mountBoxPreview({host,canvas,box});installStableCommandStyle(host);','boxPreview=mountBoxPreview({host,canvas,box}),boxContacts=mountProspectiveContacts({host,canvas});installStableCommandStyle(host);')
 # Every box hide path must remove contacts, including cancellation, pinch,
 # blockers and release. Current source only, no old routes modified.
 if s.count('boxPreview.hide();')!=5:raise ValueError('R26 expected box hide paths')
 s=s.replace('boxPreview.hide();','{boxPreview.hide();boxContacts.hide();}')
 s=once(s,'boxPreview.show(q.css,q.endCss,previewGroup(snapshot,result,q.a,q.p));','const prospective=previewGroup(snapshot,result,q.a,q.p);boxPreview.show(q.css,q.endCss,prospective);boxContacts.show(snapshot,client.snapshot,result,prospective);')
 s=once(s,'boxPreview.dispose();','boxPreview.dispose();boxContacts.dispose();')
 s=once(s,'paintMarchReadback(groupModes,marchReadback.observe(s,renderReady()));','''const mixedCue=renderReady()?mixedOrderCue(s,client.snapshot):null;
  if(mixedCue&&!groupModes.hidden){setStableAttr(groupModes,"data-r26-mixed-order",String(mixedCue.total));setStableText(groupModes,groupModeSummary(actualGroup.rows).text+" · "+mixedCue.text);groupModes.setAttribute("title","村民 "+mixedCue.workers+" · 戰鬥 "+mixedCue.combat+"；原生逐個單位判定指令");}
  else groupModes.removeAttribute("data-r26-mixed-order");
  paintMarchReadback(groupModes,marchReadback.observe(s,renderReady()));''')
 # R19 painter clears title when no summary; mixed cue title is unnecessary
 # except when no readback, so visual text remains primary.
 return s
