import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Visible selected unit task readback. Ground markers remain purely
 * presentation: no target/range/navigation/command/assignment inference.
 * Same R15 per-role contours and 80 triangles, one instanced draw per role.
 * Each inner band is tinted by exact displayed native mode / valid cargo. */
import * as T from "three/webgpu";
import {selectionMarkerGeometry} from "./compatibility-actual-selection-r15.mjs";
import {mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
const ok=Number.isSafeInteger;
export const DUTIES=Object.freeze({
 idle:Object.freeze({name:"待命",ink:"#f4da91"}),
 move:Object.freeze({name:"移動",ink:"#89d9f2"}),
 gather:Object.freeze({name:"採集",ink:"#a9e28b"}),
 carry:Object.freeze({name:"載貨",ink:"#ffb773"}),
 engineer:Object.freeze({name:"工程",ink:"#dba9ed"}),
 attack:Object.freeze({name:"交戰",ink:"#ff8477"}),
 other:Object.freeze({name:"其他",ink:"#ece7d4"})
});
const roles=new Set(["worker","spear","bow","horse","armour"]);
const roleOf=k=>roles.has(k)?k:"other";
const work=new Set(["build","depot_build","repair"]);
export function nativeDuty(a){
 if(!a||typeof a.mode!=="string")return null;
 // Cargo is a current burden, not a confirmed delivery/return task.
 const loaded=a.kind==="worker"&&a.has_cargo===true&&ok(a.cargo_amount)&&a.cargo_amount>0&&ok(a.cargo_material)&&a.cargo_material>=0&&a.cargo_material<=2;
 const cargo=loaded?{material:a.cargo_material,amount:a.cargo_amount}:null;
 const duty=loaded?"carry":a.mode==="idle"?"idle":a.mode==="move"?"move":a.kind==="worker"&&a.mode==="gather"?"gather":a.kind==="worker"&&work.has(a.mode)?"engineer":a.mode==="attack"?"attack":"other";
 return {duty,mode:a.mode,cargo};
}
const roleProfiles={worker:"four-lug worker contour",spear:"angular infantry contour",bow:"soft archery oval",horse:"cavalry ellipse",armour:"broad heavy infantry",other:"neutral contour"};
const bands=Object.freeze({innerVertices:120,totalVertices:240});
export function dutyGeometry(role){
 const g=selectionMarkerGeometry(role);
 const c=g.getAttribute("color");
 if(c.count!==bands.totalVertices)throw Error("R37 selection geometry topology changed");
 // Original first 120 vertices are the inner band. Preserve all geometry
 // and the dark outline, replace only the luminous band base with white.
 for(let i=0;i<bands.innerVertices;i++)c.setXYZ(i,1,1,1);
 c.needsUpdate=true;
 return g;
}
function active(s){return s?.active===true&&isAdmittedSpacingFrame(s)&&s.seat===0&&ok(s.session)&&s.session>0&&ok(s.sequence)&&ok(s.tick)&&s.hud?.lifecycle_state==="battle"&&Array.isArray(s.hud.selected)&&s.hud.selected.length<=96&&s.hud.selected.every(x=>ok(x)&&x>0)&&new Set(s.hud.selected).size===s.hud.selected.length&&s.terrain?.current&&s.terrain.explored&&s.terrain.known;}
function visibleOwn(s,a){
 return !!(a&&a.seat===s.seat&&a.selected===true&&ok(a.id)&&a.id>0&&Number.isFinite(a.hp)&&a.hp>0&&Array.isArray(a.world)&&a.world.length===3&&a.world.every(Number.isFinite)&&Array.isArray(a.cell)&&a.cell.length===2&&a.cell.every(ok)&&mapCellCurrent(s.terrain,a.cell));
}
export function createNativeDutySelectionBatches(group){
 const material=new T.MeshBasicMaterial({color:0xffffff,vertexColors:true,side:T.DoubleSide,toneMapped:false,depthWrite:false});
 const palette=Object.fromEntries(Object.entries(DUTIES).map(([k,v])=>[k,new T.Color(v.ink)]));
 const cache=new Map(),frame=new Map(),seen=new Set(),q=new T.Quaternion(),up=new T.Vector3(0,1,0),pos=new T.Vector3(),one=new T.Vector3(1,1,1),mat=new T.Matrix4();
 let scope=null,selected=null,onCamera=null;
 const clear=()=>{scope=selected=onCamera=null;seen.clear();frame.clear();for(const row of cache.values()){row.mesh.visible=false;row.mesh.count=0;}};
 function begin(s,visible){clear();if(active(s)&&typeof visible==="function"){scope=s;selected=new Set(s.hud.selected);onCamera=visible;}}
 function add(a){
  if(!scope||!selected.has(a?.id)||seen.has(a.id)||!visibleOwn(scope,a)||!onCamera(scope.view,a.world))return false;
  const d=nativeDuty(a);if(!d)return false;
  seen.add(a.id);const k=roleOf(a.kind);
  if(!frame.has(k))frame.set(k,[]);
  frame.get(k).push({id:a.id,world:a.world.slice(),yaw:Number.isFinite(a.yaw)?a.yaw:0,...d});return true;
 }
 function flush(){
  const result={actualSelectedRenderedIds:[],actualVisibleSelectedRoleCounts:{},actualMarkerRoleProfiles:{},actualInstancedMarkerBatches:0,actualOldPerActorDrawUpperBound:0,actualMarkerTriangles:0,actualWorldPositionBasis:"native world + 0.025m ground marker clearance only",actualNativeSelectionUnchanged:true,noFabricatedOrdersOrFormation:true,actualR37DutySelection:{session:scope?.session??null,sequence:scope?.sequence??null,tick:scope?.tick??null,rows:[],counts:{},unloaded_or_unknown_not_assigned:true,positive_cargo_is_not_delivery:true,same_r15_triangles_per_marker:80,no_new_draw_per_duty:true}};
  for(const [kind,rows] of frame){
   const n=rows.length;if(!n)continue;let row=cache.get(kind);
   if(!row||row.capacity<n){
    const capacity=2**Math.ceil(Math.log2(n)),g=row?.geometry??dutyGeometry(kind);
    if(row){row.mesh.removeFromParent();row.mesh.dispose();}
    const mesh=new T.InstancedMesh(g,material,capacity);mesh.name="actual-r37-duty-selection:"+kind;
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.frustumCulled=false;mesh.renderOrder=2;group.add(mesh);row={geometry:g,mesh,capacity};cache.set(kind,row);
   }
   row.mesh.count=n;row.mesh.visible=true;
   for(let i=0;i<n;i++){
    const a=rows[i];pos.set(a.world[0],a.world[1]+.025,a.world[2]);q.setFromAxisAngle(up,kind==="horse"?a.yaw:0);mat.compose(pos,q,one);row.mesh.setMatrixAt(i,mat);
    row.mesh.setColorAt(i,palette[a.duty]);
    result.actualSelectedRenderedIds.push(a.id);
    const d=result.actualR37DutySelection;d.rows.push({id:a.id,role:kind,duty:a.duty,native_mode:a.mode,actual_cargo:a.cargo,ink:DUTIES[a.duty].ink});
    d.counts[a.duty]=(d.counts[a.duty]??0)+1;
   }
   row.mesh.instanceMatrix.needsUpdate=true;row.mesh.instanceColor.needsUpdate=true;
   result.actualVisibleSelectedRoleCounts[kind]=n;result.actualMarkerRoleProfiles[kind]=roleProfiles[kind]+"; native duty-tinted inner band";result.actualInstancedMarkerBatches++;result.actualOldPerActorDrawUpperBound+=n;result.actualMarkerTriangles+=(row.geometry.attributes.position.count/3)*n;
  }
  return result;
 }
 return {begin,add,flush,clear,dispose(){clear();for(const row of cache.values()){row.mesh.removeFromParent();row.mesh.dispose();row.geometry.dispose();}cache.clear();material.dispose();}};
}
// Rendered marker legend only. Join actual receipt with exact displayed
// packet, compare every marker's mode/cargo again. Off-camera actors are
// not counted as visible markers. No click target or world exclusion.
export function readDutyLegend(shown,evidence,ready){
 if(!ready||!active(shown))return null;
 const d=evidence?.actualR15Selection?.actualR37DutySelection;
 if(!d||d.session!==shown.session||d.sequence!==shown.sequence||d.tick!==shown.tick||!Array.isArray(d.rows)||d.rows.length===0||d.rows.length>shown.hud.selected.length||!Array.isArray(shown.actors))return null;
 const selected=new Set(shown.hud.selected),wanted=new Set(d.rows.map(a=>a.id)),index=new Map();
 if(wanted.size!==d.rows.length)return null;
 for(const a of shown.actors)if(wanted.has(a.id)){if(index.has(a.id))return null;index.set(a.id,a);}
 const counts={};
 for(const p of d.rows){
  const a=index.get(p.id),n=nativeDuty(a);
  if(!selected.has(p.id)||!visibleOwn(shown,a)||!n||n.duty!==p.duty||n.mode!==p.native_mode||roleOf(a.kind)!==p.role||DUTIES[n.duty].ink!==p.ink||JSON.stringify(n.cargo)!==JSON.stringify(p.actual_cargo))return null;
  counts[p.duty]=(counts[p.duty]??0)+1;
 }
 if(Object.keys(counts).length!==Object.keys(d.counts??{}).length||Object.keys(counts).some(k=>counts[k]!==d.counts[k]))return null;
 return {rows:Object.keys(DUTIES).filter(k=>counts[k]).map(k=>({duty:k,count:counts[k],...DUTIES[k]})),rendered:d.rows.length,total:shown.hud.selected.length};
}
export function mountDutyLegend({host,inspectorText,squad}){
 const doc=host.ownerDocument,el=doc.createElement("div"),style=doc.createElement("style");el.className="vc-r37-duty-legend";el.hidden=true;el.setAttribute("role","group");
 style.textContent=".vc-r37-duty-legend{display:flex;align-items:center;flex-wrap:wrap;gap:2px 7px;min-height:13px;min-width:0;line-height:1.15;font:700 10px/1.15 system-ui,-apple-system,PingFang TC,sans-serif;color:#e0d5b3;pointer-events:none}.vc-r37-duty-legend[hidden]{display:none!important}.vc-r37-duty-legend span{white-space:nowrap;display:inline-flex;align-items:center;gap:3px}.vc-r37-duty-legend i{display:inline-block;width:8px;height:8px;border-radius:50%;border:1px solid #171d1a;box-shadow:0 0 0 1px #ddcfaa44;background:var(--duty-ink)}";
 inspectorText.insertBefore(el,squad);host.append(style);
 let key="";
 function reset(){el.hidden=true;key="";if(el.dataset.r37NativeDuties!==undefined)delete el.dataset.r37NativeDuties;}
 return {sync(shown,evidence,ready){const v=readDutyLegend(shown,evidence,ready);if(!v){reset();return;}const k=JSON.stringify(v);if(k!==key){
  key=k;el.replaceChildren(...v.rows.map(r=>{const s=doc.createElement("span"),i=doc.createElement("i");i.style.setProperty("--duty-ink",r.ink);i.setAttribute("aria-hidden","true");s.append(i,doc.createTextNode(r.name+" "+r.count));return s;}));
  el.title="畫面內選取色圈 "+v.rendered+"/"+v.total+"；載貨未入庫";
  el.setAttribute("aria-label",el.title+"："+v.rows.map(r=>r.name+" "+r.count).join("、"));
  el.dataset.r37NativeDuties=k;
 }el.hidden=false;},reset,dispose(){reset();el.remove();style.remove();}};
}
