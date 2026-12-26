/** Exact private Ash current settlement authority parser, default-off.
 * No guessed footprint, no model edits, no hide/clone fallback. */
const SCHEMA='vc-current-ash-settlement-authority/1',K={town_center:81,housing:9,barracks:21,market:21};
const F=(ok,reason)=>{if(!ok)throw Error('HOLD actual Ash settlement '+reason)};
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]),key=c=>c.join(','),cell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger),vec=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
const legal=(t,c)=>{if(!cell(c)||Math.max(Math.abs(c[0]),Math.abs(c[1]))>=t.radius)return false;const i=(c[1]+t.radius)*t.width+c[0]+t.radius;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
const seteq=(a,b)=>Array.isArray(b)&&a.length===b.length&&new Set(b.map(key)).size===a.length&&b.every(c=>a.some(q=>same(c,q)));
const square81=c=>Array.from({length:81},(_,i)=>[c[0]+i%9-4,c[1]+Math.floor(i/9)-4]);
function scope(s){return s?.active===true&&s.lineage===3&&s.seat===0&&s.terrain?.hex===false&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-.85)<1e-8;}
export function validateActualAshSettlement(s,enabled=false){
 F(typeof enabled==='boolean','boolean explicit opt-in');
 if(!enabled||!s?.active){F(!Object.hasOwn(s??{},'ash_settlement_authority'),'unexpected opt-out/inactive field');return {rows:[],withheld:[],nativeScope:false};}
 F(scope(s),'exact 4P Timber source scope');const a=s.ash_settlement_authority,t=s.terrain;
 F(a?.schema===SCHEMA&&a.eligible===true&&a.actual_full_current_only===true&&a.no_new_model_geometry===true&&a.public===false&&Array.isArray(a.rows)&&a.rows.length<=64&&Object.keys(a).sort().join(',')==='actual_full_current_only,eligible,no_new_model_geometry,public,rows,schema','actual gated field');
 const rows=[],ids=new Set();for(const r of a.rows){
  const keep=r.kind==='town_center',map=keep?s.keeps:s.sites,n=map.find(q=>q.id===r.id);
  F(Object.hasOwn(K,r.kind)&&r.team===1&&r.complete===true&&Number.isSafeInteger(r.id)&&r.id>=0&&r.key===(keep?'keep:':'site:')+r.id&&!ids.has(r.key),'actual source identity');
  F(Object.keys(r).sort().join(',')===(keep?'cell,cells,complete,id,key,kind,pose,team':'cell,cells,complete,id,key,kind,owner,pose,team'),'no hidden source extra metadata');
  F(n?.team===1&&same(n.cell,r.cell)&&cell(r.cell)&&vec(r.pose?.world)&&same(n.world,r.pose.world)&&Number.isFinite(n.yaw)&&Number.isFinite(r.pose.yaw)&&Math.abs(n.yaw-r.pose.yaw)<1e-6&&Object.keys(r.pose).sort().join(',')==='world,yaw','actual native visible root pose');
  F(Array.isArray(r.cells)&&r.cells.length===K[r.kind]&&new Set(r.cells.map(key)).size===r.cells.length&&r.cells.every(c=>legal(t,c))&&r.cells.some(c=>same(c,r.cell)),'actual full current occupied mask');
  if(keep)F(n.alive===true&&[2,3].includes(n.id)&&seteq(square81(r.cell),r.cells),'exact current native square keep81');
  else F(n.done===true&&n.kind===r.kind&&n.owner===r.owner&&[2,3].includes(n.owner)&&seteq(r.cells,n.footprint),'exact current completed nonlegacy paid site');
  ids.add(r.key);rows.push(r);
 }
 const withheld=[];for(const [kind,pool] of [['keep',s.keeps],['site',s.sites]]){
  for(const n of pool){if(n.team!==1||!(kind==='keep'?n.alive===true:n.done===true&&['housing','barracks','market'].includes(n.kind)))continue;const id=kind+':'+n.id;if(ids.has(id))continue;const cs=kind==='keep'?square81(n.cell):n.footprint;const full=Array.isArray(cs)&&cs.length>0&&cs.every(c=>legal(t,c));withheld.push({id,reason:full?'actual_native_source_authority_not_admitted':'native_full_mask_not_current',raw_full_current:full});}
 }
 return {rows,withheld,nativeScope:true};
}
