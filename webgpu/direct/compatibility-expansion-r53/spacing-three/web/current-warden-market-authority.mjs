import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Current native 4P Timber Warden completed-market authorization. Pure read-only.
 * No fallback geometry; fully current exact physical paid mask only. The live
 * Tevy pilot independently runs full triangle SAT before mounting each shape. */
const integer=Number.isSafeInteger, key=c=>c[0]+','+c[1];
const vec=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
const equal=(a,b,n)=>vec(a,n)&&vec(b,n)&&a.every((x,i)=>Math.abs(x-b[i])<1e-5);
const cell=c=>Array.isArray(c)&&c.length===2&&c.every(integer)&&c.every(x=>Math.abs(x)<128);
const mask=c=>Array.isArray(c)&&c.length===21&&c.every(cell)&&new Set(c.map(key)).size===21;
function known(t,c){if(!cell(c))return false;const i=(c[1]+128)*257+c[0]+128;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);}
export function currentWardenMarketScope(s){
 const t=s?.terrain;return s?.active===true&&isAdmittedSpacingFrame(s)&&s.seat===0&&t?.hex===false&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-.85)<1e-6&&[t.current,t.explored,t.known].every(x=>x?.length===257*257)&&integer(s.session)&&integer(s.sequence)&&integer(s.tick);
}
export function classifyCurrentWardenMarket(s,native){
 if(native?.kind!=='market'||native.team!==0||native.done!==true)return {state:'delegate'};
 if(!currentWardenMarketScope(s))return {state:'outside_scope'};
 if(!integer(native.id)||native.id<0||!integer(native.owner)||native.owner<0||native.owner>=4||!mask(native.footprint)||!cell(native.cell)||!native.footprint.some(c=>key(c)===key(native.cell))||!vec(native.world,3)||!Number.isFinite(native.yaw))return {state:'hold',reason:'invalid real complete paid market footprint/owner/pose'};
 if(!native.footprint.every(c=>known(s.terrain,c)))return {state:'withheld',reason:'actual full paid mask not current'};
 const a=s.settlement_authority,id='site:'+native.id;
 if(a?.schema!=='vc-r183-settlement-authority/1'||a.eligible!==true||!Array.isArray(a.rows))return {state:'hold',reason:'actual current paid settlement authority unavailable'};
 const rows=a.rows.filter(r=>r?.key===id||(r?.kind==='market'&&r.id===native.id));
 if(rows.length!==1)return {state:'hold',reason:'missing or duplicate actual current market row'};
 const r=rows[0],nset=new Set(native.footprint.map(key));
 if(r.key!==id||r.id!==native.id||r.kind!=='market'||r.team!==native.team||r.complete!==true||!mask(r.cells)||!r.cells.every(c=>nset.has(key(c))&&known(s.terrain,c))||!equal(r.cell,native.cell,2)||!equal(r.pose?.world,native.world,3)||!Number.isFinite(r.pose?.yaw)||Math.abs(r.pose.yaw-native.yaw)>1e-5)return {state:'hold',reason:'native actual completed market row identity/paid mask/pose mismatch'};
 return {state:'admit',row:r,fingerprint:JSON.stringify([native.id,native.owner,native.team,r.pose,r.cells])};
}
