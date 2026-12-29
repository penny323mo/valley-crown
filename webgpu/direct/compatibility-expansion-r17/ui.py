"""R17 touchscreen formation selection. Adds conservative live projected preview,
sticky single-finger drag, actual native group selection/status feedback and a
legible role/mode breakdown. No new command, model, movement, formation rules,
automatic retry or native authority. Existing R16 single taps stay intact."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R17 UI anchor {s.count(a)}: {a[:150]}")
    return s.replace(a,b,1)

def transform_html(s):
    a='<link rel="stylesheet" href="runtime/compatibility-direct-ground-r16.css">'
    return once(s,a,a+'\n<link rel="stylesheet" href="runtime/compatibility-group-touch-r17.css">')

def transform_console(s):
    s=once(s,'import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r16.mjs";',
        '''import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r17.mjs";
import {previewGroup,groupSelection,groupModeSummary,formatRoles,mountBoxPreview} from "./compatibility-group-touch-r17.mjs";''')
    s=once(s,'const worldFeedback=mountWorldFeedback({host,canvas,onMilitaryReceipt:v=>onGesture({type:"military-ground-receipt",...v})});installStableCommandStyle(host);',
        '''const worldFeedback=mountWorldFeedback({host,canvas,onMilitaryReceipt:v=>onGesture({type:"military-ground-receipt",...v}),onGroupReceipt:v=>onGesture(v)}),boxPreview=mountBoxPreview({host,canvas,box});installStableCommandStyle(host);''')
    s=once(s,'function resetGesture(){worldFeedback.cancel();active.clear();gestureSession=null;multi=false;pinch=null;box.hidden=true;}',
        'function resetGesture(){worldFeedback.cancel();active.clear();gestureSession=null;multi=false;pinch=null;boxPreview.hide();}')
    s=once(s,'function drawBox(a,b){const r=host.getBoundingClientRect();box.hidden=false;box.style.left=Math.min(a[0],b[0])-r.left+"px";box.style.top=Math.min(a[1],b[1])-r.top+"px";box.style.width=Math.abs(a[0]-b[0])+"px";box.style.height=Math.abs(a[1]-b[1])+"px";}',
        '''function drawBox(q){if(!sameGesture()||!sameVisibleCamera()||!q.boxing||q.outside||client.snapshot.hud.pending||snapshot.hud.pending||blockedWorld(q.a)||blockedWorld(q.p)){boxPreview.hide();return;}
   boxPreview.show(q.css,q.endCss,previewGroup(snapshot,result,q.a,q.p));}''')
    s=once(s,'active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],actorIntent,groundIntent});',
        'active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],endCss:[e.clientX,e.clientY],boxing:false,outside:false,actorIntent,groundIntent});')
    s=once(s,'multi=true;box.hidden=true;','multi=true;boxPreview.hide();')
    s=once(s,'q.p=point(e);\n  if(active.size===1&&!multi){if(Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9&&!client.snapshot.hud.pending){worldFeedback.cancel();drawBox(q.css,[e.clientX,e.clientY]);}return;}',
        '''q.p=point(e);q.endCss=[e.clientX,e.clientY];q.outside=!pointInside(canvas,e);
  if(active.size===1&&!multi){
   if(Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=12)q.boxing=true;
   if(q.boxing){worldFeedback.cancel();drawBox(q);}else boxPreview.hide();return;}''')
    s=once(s,'active.delete(e.pointerId);box.hidden=true;', 'active.delete(e.pointerId);boxPreview.hide();')
    s=once(s,'const dragged=Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9;',
        'const dragged=q.boxing||Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=12;')
    # Native worldBox internally emulates a drag using endpoints only. If a
    # latched drag shrinks back to a tap, cancel rather than accidentally
    # dispatch a native contextual command; 2 CSS px guard for viewport ratio.
    s=once(s,'else if(dragged){if(!client.snapshot.hud.pending){',
        'else if(dragged&&Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])<14){worldFeedback.reject(xy,"框選範圍太細 · 未有發出指令");}else if(dragged){if(!client.snapshot.hud.pending){')
    s=once(s,'const state=client.snapshot,rid=client.worldBox(q.a,p);worldFeedback.sent(rid,state,{type:"box",xy});onGesture({type:"box",request_id:rid,session:state.session,a:q.a,b:p});',
        '''const state=client.snapshot,prospective=previewGroup(snapshot,result,q.a,p),rid=client.worldBox(q.a,p);
      worldFeedback.sent(rid,state,{type:"box",xy,prospective});
      onGesture({type:"box",request_id:rid,session:state.session,a:q.a,b:p,preview_r17:{ready:prospective.ready,displayed_sequence:prospective.sequence,prospective_ids:prospective.ids,authoritative:false}});''')
    # Keep preview current while the real displayed game progresses. Hide when a
    # second finger, pause, stale camera or blocked region invalidates it.
    s=once(s,'if(s.hud.lifecycle_state!=="battle")resetGesture();construction.sync',
        'if(s.hud.lifecycle_state!=="battle")resetGesture();else if(active.size===1&&!multi){const q=active.values().next().value;if(q.boxing)drawBox(q);}construction.sync')
    # Change only the native selected-group inspector. The original detail text
    # remains in the existing accessible hidden role summary.
    s=once(s,'const squad=make("div","vc-squad-register");\n squad.hidden=true;inspectorText.append(it,inm,detail,squad);',
        '''const squad=make("div","vc-squad-register"),groupModes=make("div","vc-r17-group-modes");
 squad.hidden=true;groupModes.hidden=true;inspectorText.append(it,inm,detail,squad,groupModes);''')
    s=once(s,'setStableText(it,military?"部隊 · 點地移動":"選取");',
        'setStableText(it,view.rows.length>1?"部隊 · "+(military?"點地移動":"情境指令"):military?"部隊 · 點地移動":"選取");')
    s=once(s,'item.append(svg(({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",guardian:"shield",ram:"ram"})[kind]??"command"),make("b",null,String(n)));squad.append(item);',
        '''item.append(svg(({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",guardian:"shield",ram:"ram"})[kind]??"command"),make("span","vc-r17-role-name",label),make("b",null,"×"+n));squad.append(item);''')
    s=once(s,'squad.hidden=group.size===0;detail.classList.toggle("vc-squad-summary",group.size>0);',
        '''squad.hidden=group.size===0;detail.classList.toggle("vc-squad-summary",group.size>0);
  const actualGroup=groupSelection(s);groupModes.hidden=!actualGroup||actualGroup.rows.length<2;
  if(!groupModes.hidden){const summary=groupModeSummary(actualGroup.rows);setStableText(groupModes,summary.text+" · "+(military?"點空地行軍":"按目標發指令"));setStableAttr(groupModes,"data-native-moving-count",String(summary.moving));setStableAttr(groupModes,"aria-label","實際部隊狀態："+summary.text);}
  else {groupModes.removeAttribute("data-native-moving-count");groupModes.removeAttribute("aria-label");}
''')
    s=once(s,'worldFeedback.dispose();campaign.dispose();','worldFeedback.dispose();boxPreview.dispose();campaign.dispose();')
    return s

GROUP=r"""
/** Exact displayed native packet + rendered evidence: read-only projected
 * preview. Model anchor matches native select_rectangle (+0.52m); a camera
 * movement, mismatching packet, or pending context invalidates the preview.
 * Actual box selection and formation commands are exclusively Godot-native. */
import {project} from "./console-contract.mjs";
import {mapCellCurrent,mapCapability} from "./compatibility-native-map-topology-r6.mjs";
const finite=Number.isFinite,pt=(p,n=2)=>Array.isArray(p)&&p.length===n&&p.every(finite),id=n=>Number.isSafeInteger(n)&&n>0;
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
const positionSame=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((n,i)=>Math.abs(n-b[i])<.001);
const alive=(s,a)=>a?.seat===s.seat&&id(a.id)&&finite(a.hp)&&a.hp>0&&typeof a.kind==="string";
const roles=Object.freeze({worker:"村民",spear:"長矛",bow:"弓兵",horse:"騎兵",armor:"重甲",armour:"重甲",ram:"攻城槌",guardian:"護盾兵"});
const modes=Object.freeze({idle:"待命",move:"移動",attack:"攻擊",gather:"採集",build:"建造",repair:"修復",return:"回程"});
function totals(rows,field){const m=new Map();for(const a of rows){const k=a[field]??"unknown";m.set(k,(m.get(k)??0)+1);}return m;}
export function formatRoles(rows){return [...totals(rows,"kind")].map(([k,n])=>(roles[k]??"其他")+" ×"+n).join(" · ");}
export function groupModeSummary(rows){return {moving:rows.filter(a=>a.mode==="move").length,text:[...totals(rows,"mode")].map(([k,n])=>(modes[k]??"其他")+" "+n).join(" · ")};}
export function groupSelection(s){
 if(!s?.active||!Array.isArray(s.hud?.selected)||!Array.isArray(s.actors))return null;
 const ids=s.hud.selected.slice().sort((a,b)=>a-b);
 if(!ids.every(id)||new Set(ids).size!==ids.length)return null;
 const rows=ids.map(i=>s.actors.filter(a=>a.id===i&&alive(s,a)&&a.selected===true));
 if(rows.some(a=>a.length!==1))return null;
 return {ids,rows:rows.map(a=>a[0])};
}
export function previewGroup(s,e,a,b){
 const none={ready:false,sequence:s?.sequence??null,ids:[],rows:[]};
 if(!s?.active||!s.input_allowed||s.hud?.lifecycle_state!=="battle"||s.hud.pending||e?.session!==s.session||e.sequence!==s.sequence||!Array.isArray(e.actors)||!pt(a)||!pt(b)||!mapCapability(s).ready)return none;
 const v=s.view,l=v.logical_rect,x0=Math.min(a[0],b[0]),x1=Math.max(a[0],b[0]),y0=Math.min(a[1],b[1]),y1=Math.max(a[1],b[1]);
 if(!pt(l,4)||l[2]<=0||l[3]<=0||x0<l[0]||y0<l[1]||x1>=l[0]+l[2]||y1>=l[1]+l[3])return none;
 const shown=new Map(e.actors.map(r=>[r.id,r])),rows=[];
 for(const r of s.actors){
  if(!alive(s,r)||!pt(r.world,3)||!mapCellCurrent(s.terrain,r.cell))continue;
  const rShown=shown.get(r.id);
  if(!rShown||rShown.kind!==r.kind||!positionSame(rShown.position,r.world))continue;
  const p=project(v,[r.world[0],r.world[1]+.52,r.world[2]]);
  if(pt(p)&&p[0]>=x0&&p[0]<x1&&p[1]>=y0&&p[1]<y1)rows.push(r);
 }
 rows.sort((a,b)=>a.id-b.id);
 if(new Set(rows.map(a=>a.id)).size!==rows.length)return none;
 return {ready:true,sequence:s.sequence,ids:rows.map(a=>a.id),rows};
}
/* Native response only. Prospective rows are not an instruction nor proof. */
export function classifyGroupBox(p,q){
 if(!p||!q||p.request_id!==q.id||p.session!==q.session||p.snapshot?.session!==q.session||typeof p.accepted!=="boolean")return null;
 const s=p.snapshot,g=groupSelection(s),status=s.hud?.status??"";
 const proven=p.accepted&&!!g&&(g.rows.length?status==="已選 "+g.rows.length+" 個單位。":status==="未揀中單位。");
 const count=proven?g.rows.length:null;
 const text=!p.accepted?"框選未送達":!proven?"原生已回覆 · 框選結果未確認":count?"已框選 "+count+" 個單位 · "+formatRoles(g.rows):"框內沒有可選單位";
 return {type:"group-box-receipt",tone:!p.accepted?"error":count?"success":"neutral",text,actualAccepted:p.accepted,actorConfirmed:false,selectionConfirmed:proven,request_id:p.request_id,session:p.session,native_status:status,selected_ids:proven?g.ids:null,prospective_ids:q.prospective?.ready?q.prospective.ids:null};
}
export function classifyGroupContext(p,q){
 if(!p||!q||!Array.isArray(q.groupBefore)||q.groupBefore.length<2||p.request_id!==q.id||p.session!==q.session||p.snapshot?.session!==q.session||typeof p.accepted!=="boolean")return null;
 const s=p.snapshot,g=groupSelection(s),status=s.hud?.status??"";
 if(!p.accepted||status!=="已落移動指令。"||!g||!same(g.ids,q.groupBefore))return null;
 const moving=g.rows.filter(a=>a.mode==="move").map(a=>a.id);
 return {type:"group-context-receipt",tone:moving.length?"success":"neutral",text:"原生移動回覆 · "+moving.length+"/"+g.rows.length+" 個正移動",actualAccepted:true,actorConfirmed:false,movementConfirmed:moving.length>0,request_id:p.request_id,session:p.session,native_status:status,selected_ids:g.ids,moving_ids:moving,all_observed_moving:moving.length===g.rows.length,arrivalConfirmed:false};
}
export function mountBoxPreview({host,canvas,box}){
 const badge=document.createElement("div"),headline=document.createElement("strong"),sub=document.createElement("span");
 badge.className="vc-r17-box-preview";badge.setAttribute("aria-hidden","true");badge.append(headline,sub);host.append(badge);
 box.setAttribute("data-r17-preview","");box.setAttribute("aria-hidden","true");
 const write=(e,t)=>{if(e.textContent!==t)e.textContent=t;};
 function hide(){box.hidden=true;badge.hidden=true;box.removeAttribute("data-r17-candidate-count");box.removeAttribute("data-r17-preview-sequence");}
 function show(a,b,q){
  if(!pt(a)||!pt(b)){hide();return;}
  const r=host.getBoundingClientRect(),c=canvas.getBoundingClientRect();
  const lo=[Math.max(c.left,Math.min(a[0],b[0])),Math.max(c.top,Math.min(a[1],b[1]))];
  const hi=[Math.min(c.right,Math.max(a[0],b[0])),Math.min(c.bottom,Math.max(a[1],b[1]))];
  // Keep a near-zero drag visibly distinct from a tap without extending the
  // logical native rectangle or counting outside it.
  if(hi[0]<lo[0]||hi[1]<lo[1]){hide();return;}
  box.style.left=lo[0]-r.left+"px";box.style.top=lo[1]-r.top+"px";box.style.width=Math.max(0,hi[0]-lo[0])+"px";box.style.height=Math.max(0,hi[1]-lo[1])+"px";
  write(headline,q.ready?"預覽 "+q.ids.length+" 個單位":"等待同步戰場");
  write(sub,q.ready?(formatRoles(q.rows)||"框內暫無單位")+" · 放手確認":"放手由原生判定");
  box.dataset.r17CandidateCount=q.ready?String(q.ids.length):"unknown";box.dataset.r17PreviewSequence=String(q.sequence??"");
  box.hidden=false;badge.hidden=false;
  const br=badge.getBoundingClientRect(),left=Math.max(4,Math.min(r.width-br.width-4,(lo[0]+hi[0])/2-r.left-br.width/2));
  const above=lo[1]-r.top-br.height-7,top=above>=4?above:Math.max(4,Math.min(r.height-br.height-4,hi[1]-r.top+7));
  badge.style.left=left+"px";badge.style.top=top+"px";
 }
 hide();return {show,hide,dispose(){hide();badge.remove();}};
}
"""

def feedback(s):
    s=once(s,'import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";',
        '''import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";
import {groupSelection,classifyGroupBox,classifyGroupContext} from "./compatibility-group-touch-r17.mjs";''')
    s=once(s,'if(q.militaryGround)return classifyMilitaryReceipt(p,q.militaryGround);',
        '''if(q.type==="box")return classifyGroupBox(p,q);
 const contextualGroup=q.type==="tap"&&!q.build?classifyGroupContext(p,q):null;
 if(contextualGroup)return contextualGroup;
 if(q.militaryGround)return classifyMilitaryReceipt(p,q.militaryGround);''')
    # No generic box success even if previous selection persists.
    s=once(s,"if(q.type==='box')return {tone:selected.length?'success':'neutral',text:selected.length?'已選取 '+selected.length+' 個單位':'未有選取單位',actualAccepted:true,actorConfirmed:false};","")
    s=once(s,'onMilitaryReceipt=()=>{}}){','onMilitaryReceipt=()=>{},onGroupReceipt=()=>{}}){')
    s=once(s,'shown=null,militaryGround=null})','shown=null,militaryGround=null,prospective=null})')
    s=once(s,'build,militaryGround:militaryGround?{...militaryGround,id}:null};',
        'build,militaryGround:militaryGround?{...militaryGround,id}:null,prospective,groupBefore:groupSelection(s)?.ids??null};')
    s=once(s,"militaryGround?'等待原生移動回覆':'等待原生戰場回覆'",
        "militaryGround?'等待原生移動回覆':type==='box'?'等待原生框選結果':'等待原生戰場回覆'")
    s=once(s,"if(q.militaryGround)onMilitaryReceipt(out);show(out.tone,out.text,q.xy,2400);",
        'if(out.type==="group-box-receipt"||out.type==="group-context-receipt")onGroupReceipt(out);else if(q.militaryGround)onMilitaryReceipt(out);show(out.tone,out.text,q.xy,2400);')
    return s

CSS=r"""
/* Four thin corners plus translucent center communicate prospective, not
   authoritative selection. All decorations are pointer-transparent. */
.vc-command-r2.vc-premium-current .vc-box[data-r17-preview]{
 z-index:3;border:1.5px solid #f0d69a!important;background:#c1dba514!important;
 box-shadow:inset 0 0 0 1px #1b332b77,0 0 12px #f1d89944;
 pointer-events:none;min-width:0;min-height:0;
}
.vc-command-r2.vc-premium-current .vc-box[data-r17-preview]::before,
.vc-command-r2.vc-premium-current .vc-box[data-r17-preview]::after{
 content:"";position:absolute;inset:-2px;pointer-events:none;
 background:linear-gradient(#fff2c9,#fff2c9) top left/9px 2px no-repeat,
 linear-gradient(#fff2c9,#fff2c9) top left/2px 9px no-repeat,
 linear-gradient(#fff2c9,#fff2c9) bottom right/9px 2px no-repeat,
 linear-gradient(#fff2c9,#fff2c9) bottom right/2px 9px no-repeat;
}
.vc-command-r2.vc-premium-current .vc-box[data-r17-preview]::after{transform:scaleX(-1)}
.vc-command-r2.vc-premium-current .vc-box[data-r17-candidate-count="0"]{border-color:#d0c3ae!important;background:#d0c3ae18!important}
.vc-command-r2.vc-premium-current .vc-r17-box-preview{position:absolute;z-index:5;display:grid;gap:2px;
 max-width:min(86vw,340px);padding:5px 9px;border:1px solid #d4b77a;border-radius:3px;
 background:#162a25ed;box-shadow:0 2px 9px #0009;color:#f3e0a6;pointer-events:none;font:600 11px/1.3 system-ui,sans-serif;text-align:center}
.vc-command-r2.vc-premium-current .vc-r17-box-preview strong{font-size:13px;color:#e9f1ba}
.vc-command-r2.vc-premium-current .vc-r17-box-preview span{color:#d8e0c4;white-space:normal}
.vc-command-r2.vc-premium-current .vc-r17-box-preview[hidden],
.vc-command-r2.vc-premium-current .vc-r17-group-modes[hidden],
.vc-command-r2.vc-premium-current .vc-box[data-r17-preview][hidden]{display:none!important}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-register{
 display:flex;flex-wrap:wrap;max-height:46px;overflow:hidden;gap:3px!important}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-chip{gap:4px!important;white-space:nowrap;padding:2px 5px!important}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-r17-role-name{font:650 10px/1.05 system-ui,sans-serif;color:#cddcb9}
.vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-squad-chip b{font-size:11px!important;color:#f4dfac}
.vc-command-r2.vc-premium-current .vc-r17-group-modes{font:600 10px/1.2 system-ui,sans-serif;color:#b9d2c1;
 white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(orientation:landscape) and (min-width:700px){
 .vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-inspector .vc-inspect-text{min-width:148px}
 .vc-command-r2.vc-premium-current.vc-native-squad-r15 .vc-inspector{min-width:158px}
}
"""

def overlay(p):
    return {"runtime/compatibility-group-touch-r17.mjs":GROUP.encode(),
            "runtime/compatibility-group-touch-r17.css":CSS.encode(),
            "runtime/compatibility-world-feedback-r17.mjs":feedback((p/"runtime/compatibility-world-feedback-r16.mjs").read_text()).encode()}
