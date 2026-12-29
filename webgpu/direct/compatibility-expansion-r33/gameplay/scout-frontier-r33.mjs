/** Strategic reconnaissance aid, based solely on decoded current/explored
 * native terrain. An edge is a current known ground cell sharing an edge
 * with a legally in-domain unexplored cell. Never reads unknown terrain type,
 * predicts threats, guarantees paths, reveals fog, or issues unit orders.
 */
import {cellIndex,physicalCenter} from "./actual-topology.mjs";
import {mapCapability,mapCellCurrent,mapTransform} from "./compatibility-native-map-topology-r6.mjs";
const square=[[1,0],[-1,0],[0,1],[0,-1]];
const hex=[...square,[1,-1],[-1,1]];
const finite=Number.isFinite;
function scope(s){
 const cap=mapCapability(s),t=s?.terrain;
 return cap.ready&&s.active===true&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&Array.isArray(s.view?.focus)&&s.view.focus.length===3&&s.view.focus.every(finite)&&[t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width);
}
function edge(s,q,r){
 const t=s.terrain,idx=cellIndex(t,q,r);
 if(idx<0||!mapCellCurrent(t,[q,r])||t.known[idx]!==1)return null;
 let unknown=0;
 for(const [dq,dr] of (t.hex?hex:square)){
  const i=cellIndex(t,q+dq,r+dr);
  if(i>=0&&!t.explored[i]&&!t.current[i])unknown++;
 }
 if(!unknown)return null;
 const [x,z]=physicalCenter(t,q,r);
 return {id:idx,kind:"scout",cell:[q,r],unknown,label:"探索邊線",distance:Math.round(Math.hypot(x-s.view.focus[0],z-s.view.focus[2])*10)/10,x,z};
}
const cache=new WeakMap();
export function scoutFrontier(s){
 if(!scope(s))return null;
 if(cache.has(s))return cache.get(s);
 const t=s.terrain,edges=[];let known=0,domain=0;
 for(let r=1-t.radius;r<t.radius;r++)for(let q=1-t.radius;q<t.radius;q++){
  const i=cellIndex(t,q,r);if(i<0)continue;domain++;
  if(t.explored[i]&&[1,2,3].includes(t.known[i]))known++;
  if(!t.current[i]||t.known[i]!==1)continue;
  const e=edge(s,q,r);if(e)edges.push(e);
 }
 // Diversify by physical separation: three different scout directions
 // rather than three indistinguishable marks on the same patch.
 edges.sort((a,b)=>a.distance-b.distance||b.unknown-a.unknown||a.id-b.id);
 const targets=[];
 for(const e of edges){if(targets.every(a=>Math.hypot(a.x-e.x,a.z-e.z)>=8.5)){targets.push(e);if(targets.length===3)break;}}
 const out={count:edges.length,known,domain,percent:Math.floor(1000*known/domain)/10,contacts:targets};
 cache.set(s,out);return out;
}
export function exactScoutFrontier(shown,now,row){
 if(!scope(shown)||!scope(now)||shown.session!==now.session||shown.terrain.width!==now.terrain.width||shown.terrain.hex!==now.terrain.hex||row?.kind!=="scout"||!Array.isArray(row.cell)||row.cell.length!==2||!row.cell.every(Number.isSafeInteger))return null;
 const first=scoutFrontier(shown)?.contacts.find(r=>r.id===row.id&&r.cell.every((n,i)=>n===row.cell[i]));
 const second=edge(now,...row.cell);
 return first&&second?.id===row.id?second:null;
}
export function drawScoutFrontiers(ctx,s,report,side){
 if(!report?.contacts?.length||!finite(side)||side<=0)return;
 const m=mapTransform(s,side,side);ctx.save();ctx.font="bold 10px system-ui,sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
 for(const [i,row] of report.contacts.entries()){
  if(!edge(s,...row.cell))continue;
  const [x,y]=m.cell(row.cell);if(!finite(x)||!finite(y))continue;
  ctx.lineWidth=2;ctx.strokeStyle="#8fe1dd";ctx.fillStyle="#203f42";ctx.beginPath();ctx.arc(x,y,7,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle="#e4f8e7";ctx.fillText(String(i+1),x,y+.4);
 }
 ctx.restore();
}
