(()=>{
/** R180 opt-in presentation adapter, independent of Three.js so validation can
 * run without graphics. No simulation, saves, AI, or production integration. */
const PROTOCOL = "vc-crossroads-render/1";
const finite = n => typeof n === "number" && Number.isFinite(n);
const integer = Number.isSafeInteger;
const vector = (x,n)=>Array.isArray(x)&&x.length===n&&x.every(finite);
const assert=(ok,label)=>{if(!ok)throw new Error("bridge contract: "+label);};
const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
function validateNonwood(s,current,explored,known){
 const p=s.nonwood_stock_art_current,t=s.terrain;
 const supported=t.hex===false&&((t.radius===128&&t.width===257)||(t.radius===98&&t.width===197))||t.hex===true&&t.radius===168&&t.width===337;
 assert(supported,"actual nonwood supported topology");
 const allowed=p?.schema==="vc-r210-current-nonwood-stock-art/1"&&Array.isArray(p.rows);
 assert(allowed,"actual opted-in nonwood authority required");
 const seen=new Set(),covered=new Set(),woodCovered=new Set((s.stock_art_current?.rows??[]).flatMap(r=>r.cells?.map(c=>c.join(","))??[]));
 const currentCell=c=>vector(c,2)&&c.every(integer)&&Math.max(Math.abs(c[0]),Math.abs(c[1]),t.hex?Math.abs(c[0]+c[1]):0)<t.radius&&(()=>{const i=(c[1]+t.radius)*t.width+c[0]+t.radius;return !!current[i]&&!!explored[i]&&[1,2,3].includes(known[i]);})();
 for(const r of p.rows){
  assert(Object.keys(r).sort().join(",")==="cell,cells,id,kind,left,owner,world","exact nonwood wire row fields");
  const actual=s.stocks.find(a=>a.id===r.id);
  assert(integer(r.id)&&!seen.has(r.id)&&actual&&[0,2].includes(r.kind)&&integer(r.left)&&r.left>0&&actual.kind===r.kind&&actual.left===r.left&&actual.owner===r.owner&&currentCell(r.cell)&&JSON.stringify(actual.cell)===JSON.stringify(r.cell)&&JSON.stringify(actual.world)===JSON.stringify(r.world),"same real finite native stock identity");
  assert(Array.isArray(r.cells)&&r.cells.length>0&&r.cells.length<=25&&r.cells.some(c=>c[0]===r.cell[0]&&c[1]===r.cell[1]),"actual full nonwood mask");
  seen.add(r.id);
  for(const c of r.cells){assert(currentCell(c),"nonwood current cell");const k=c.join(",");assert(!covered.has(k)&&!woodCovered.has(k),"nonwood unique disjoint native occupancy");covered.add(k);}
 }
}
function validateOwnLogistics(s,current){
 const p=s.own_logistics_current,t=s.terrain;
 assert(s.lineage===3&&t.radius===128&&t.width===257&&t.hex===false&&p?.schema==="vc-r272-current-own-iron-logistics/1"&&p.session===s.session&&p.tick===s.tick&&Array.isArray(p.workers)&&Array.isArray(p.events)&&p.events.length<=16,"private selected worker logistics scope");
 const cell=c=>vector(c,2)&&c.every(integer)&&Math.max(...c.map(Math.abs))<t.radius&&current[(c[1]+t.radius)*t.width+c[0]+t.radius]>0;
 const ids=new Set;
 for(const r of p.workers){
  const actor=s.actors.find(a=>a.id===r.worker);
  assert(Object.keys(r).sort().join(",")==="cargo,entry,iron_deposited,material,phase,stock,stock_cell,worker"&&integer(r.worker)&&!ids.has(r.worker)&&actor?.kind==="worker"&&actor.seat===s.seat&&s.hud.selected.includes(r.worker)&&actor.selected&&cell(actor.cell)&&cell(r.entry)&&r.cargo===actor.cargo_amount&&r.material===actor.cargo_material&&typeof r.phase==="string"&&integer(r.iron_deposited)&&r.iron_deposited>=0&&integer(r.stock),"current selected own logistics row");
  if(r.stock>=0){const stock=s.stocks.find(z=>z.id===r.stock);assert(cell(r.stock_cell)&&(!stock||(stock.kind===2&&stock.owner===s.seat&&JSON.stringify(stock.cell)===JSON.stringify(r.stock_cell))),"actual current own iron stock");}else assert(r.stock===-1&&Array.isArray(r.stock_cell)&&r.stock_cell.length===0,"no hidden stock detail");
  ids.add(r.worker);
 }
 let last=0;
 for(const e of p.events){
  const row=p.workers.find(r=>r.worker===e.worker);
  assert(Object.keys(e).sort().join(",")==="amount,bank_after,crop_origin,entry,id,iron_deposited_after,kind,session,stock,stock_cell,tick,worker"&&integer(e.id)&&e.id>last&&e.session===s.session&&integer(e.tick)&&e.tick>=0&&e.tick<=s.tick&&row&&e.kind===2&&integer(e.amount)&&e.amount>0&&e.crop_origin===-1&&integer(e.stock)&&e.stock>=0&&cell(e.stock_cell)&&cell(e.entry)&&JSON.stringify(row.entry)===JSON.stringify(e.entry)&&Array.isArray(e.bank_after)&&e.bank_after.length===3&&e.bank_after.every(x=>integer(x)&&x>=0)&&integer(e.iron_deposited_after)&&e.iron_deposited_after>=e.amount&&e.iron_deposited_after<=row.iron_deposited,"actual selected own iron deposit event");
  last=e.id;
 }
}
const validateAshWire=(()=>{
/** Exact private Ash current settlement authority parser, default-off.
 * No guessed footprint, no model edits, no hide/clone fallback. */
const SCHEMA='vc-current-ash-settlement-authority/1',K={town_center:81,housing:9,barracks:21,market:21};
const F=(ok,reason)=>{if(!ok)throw Error('HOLD actual Ash settlement '+reason)};
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]),key=c=>c.join(','),cell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger),vec=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
const legal=(t,c)=>{if(!cell(c)||Math.max(Math.abs(c[0]),Math.abs(c[1]))>=t.radius)return false;const i=(c[1]+t.radius)*t.width+c[0]+t.radius;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
const seteq=(a,b)=>Array.isArray(b)&&a.length===b.length&&new Set(b.map(key)).size===a.length&&b.every(c=>a.some(q=>same(c,q)));
const square81=c=>Array.from({length:81},(_,i)=>[c[0]+i%9-4,c[1]+Math.floor(i/9)-4]);
function scope(s){return s?.active===true&&s.lineage===3&&s.seat===0&&s.terrain?.hex===false&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-.85)<1e-8;}
function validateActualAshSettlement(s,enabled=false){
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

return validateActualAshSettlement;
})();
const validateOutpostWire=(()=>{
/** Exact private native current outpost attachment role, not an art fallback. */
const F=(ok,m)=>{if(!ok)throw Error('HOLD actual outpost stock presentation '+m)};
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
function validateCurrentOutpostStockPresentation(s,enabled=false){
 F(typeof enabled==='boolean','explicit boolean profile');
 if(!s?.active||!enabled){F(!Object.hasOwn(s??{},'outpost_stock_presentation'),'unexpected inactive/opt-out wire');return {rows:[],byId:new Map()};}
 const t=s.terrain,p=s.outpost_stock_presentation;
 F(s.lineage===3&&s.seat===0&&t?.hex===false&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-.85)<1e-6,'exact private Timber4 scope');
 F(p?.schema==='vc-r281-current-outpost-stock-presentation/1'&&p.eligible===true&&p.valid===true&&p.public===false&&Array.isArray(p.rows)&&p.rows.length<=64&&Object.keys(p).sort().join(',')==='eligible,public,rows,schema,valid','actual valid compact current-only source');
 const byId=new Map(),wild=new Set((s.stock_art_current?.rows??[]).map(x=>x.id)),other=new Set((s.nonwood_stock_art_current?.rows??[]).map(x=>x.id));
 for(const r of p.rows){
  F(Object.keys(r).sort().join(',')==='actual_current_support_cells,actual_support_cell_count,actual_support_full_current,cell,id,kind,left,native_marker_visible,native_root_scale,owner,role,state'&&Number.isSafeInteger(r.id)&&!byId.has(r.id)&&!wild.has(r.id)&&!other.has(r.id)&&[0,1,2].includes(r.kind)&&Number.isSafeInteger(r.owner)&&r.owner>=-1&&r.owner<4&&Number.isSafeInteger(r.left)&&r.left>0&&r.role==='native_outpost_stock_attachment'&&typeof r.native_marker_visible==='boolean','exact unique source role no extra data');
  const n=s.stocks.find(x=>x.id===r.id);
  F(n&&n.kind===r.kind&&n.owner===r.owner&&n.left===r.left&&eq(n.cell,r.cell)&&Array.isArray(r.cell)&&r.cell.length===2&&r.cell.every(Number.isSafeInteger)&&Math.max(...r.cell.map(Math.abs))<t.radius,'same current raw stock');
  const i=(r.cell[1]+t.radius)*t.width+r.cell[0]+t.radius;
  F(t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]),'no hidden row');
  F(Array.isArray(r.native_root_scale)&&r.native_root_scale.length===3&&r.native_root_scale.every(x=>Number.isFinite(x)&&Math.abs(x-(r.kind===1?.4:1))<1e-5)&&r.native_marker_visible===(r.owner>=0)&&typeof r.actual_support_full_current==='boolean'&&Number.isSafeInteger(r.actual_support_cell_count)&&r.actual_support_cell_count>=0&&r.actual_support_cell_count<=64&&Array.isArray(r.actual_current_support_cells)&&r.actual_current_support_cells.length<=r.actual_support_cell_count&&r.state===(r.owner>=0?(r.actual_support_full_current?'native_owned_current_full':'native_owned_current_partial'):'native_neutral_hidden'),'actual source marker visibility and physical scale');
  const cseen=new Set();for(const c of r.actual_current_support_cells){F(Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger)&&Math.max(...c.map(Math.abs))<t.radius&&!cseen.has(c.join(',')),'actual unique current support cell');const i=(c[1]+t.radius)*t.width+c[0]+t.radius;F(t.current[i]&&t.explored[i]&&[1,2,3].includes(t.known[i]),'private no hidden support coordinates');cseen.add(c.join(','));}
  F(r.owner<0?r.actual_support_cell_count===0&&cseen.size===0&&!r.actual_support_full_current:r.actual_support_cell_count>0&&r.actual_support_full_current===(cseen.size===r.actual_support_cell_count),'actual neutral/partial/full source support');
  byId.set(r.id,r);
 }
 return {rows:p.rows,byId};
}

return validateCurrentOutpostStockPresentation;
})();
function validateNativeRidgeWire(s,enabled){
 const present=Object.prototype.hasOwnProperty.call(s,'native_ridge_art_current');
 if(!enabled){assert(!present,'unexpected private native ridge source');return;}
 const r=s.native_ridge_art_current,t=s.terrain,a=s.terrain_art_current;
 assert(s.active&&s.lineage===3&&s.seat===0&&!t.hex&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-.85)<1e-6,'exact native ridge 4P scope');
 assert(r?.schema==='vc-current-native-civic-ridge/1'&&r.eligible===true&&r.map_count===4&&r.native_hex===false&&r.source_current_only===true&&r.native_cast_shadow===false&&integer(r.current_cells)&&r.current_cells>=0&&r.current_cells<=768&&r.stride===164,'exact current native ridge envelope');
 assert(vector(r.origin,2)&&vector(r.size,2)&&r.origin.every(integer)&&r.size.every(n=>integer(n)&&n>0&&n<=112)&&JSON.stringify(r.origin)===JSON.stringify(a.origin)&&JSON.stringify(r.size)===JSON.stringify(a.size),'same native current camera crop');
 assert(typeof r.row_sha256==='string'&&/^[a-f0-9]{64}$/.test(r.row_sha256)&&typeof r.data_b64==='string'&&r.data_b64.length===Math.ceil(r.current_cells*r.stride/3)*4,'exact current ridge row encoding');
 const b=Uint8Array.from(atob(r.data_b64),x=>x.charCodeAt(0));assert(b.length===r.current_cells*r.stride,'exact current ridge row bytes');
 if(!b.length)assert(r.row_sha256==='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855','empty current ridge sha');
 const d=new DataView(b.buffer),seen=new Set(),[ox,oz]=r.origin,[w,h]=r.size;
 for(let i=0;i<b.length;i+=r.stride){const ix=d.getUint32(i,true),x=ix%t.width-t.radius,z=Math.floor(ix/t.width)-t.radius;
  assert(ix<t.width*t.width&&!seen.has(ix)&&Math.max(Math.abs(x),Math.abs(z))<t.radius&&x>=ox&&x<ox+w&&z>=oz&&z<oz+h&&t.current[ix]&&t.explored[ix]&&[1,3].includes(t.known[ix]),'no hidden ridge rows');seen.add(ix);
 }
 // Exact async SHA and source vertex/normal/current cell geometry rechecked before mesh mount.
}
// Explicit native current DonorPolearm wire. Missing source stays renderer HOLD;
// no hidden/incorrect source may enter the displayed authority.
function validateCurrentArmourWire(s,enabled){
 const fields=["actual_source_path","clip","duration","id","loop_mode","metallic","native_skeleton_bones","root_scale","schema","skin_binds","team","texture_variant","triangles"].sort().join("|"),clips={Idle:3.16666674613953,Walk:.833333313465118,Run:.5,Attack:.833333313465118},eq=(x,y)=>finite(x)&&Math.abs(x-y)<1e-5;
 for(const a of s?.actors??[]){
  if(!Object.hasOwn(a,"actual_armour_source"))continue;
  const n=a.actual_armour_source,t=s.terrain,v=a.visual,[x,z]=a.cell,i=(z+128)*257+x+128;
  assert(enabled&&s.active&&s.lineage===3&&s.seat===0&&t?.radius===128&&t.width===257&&!t.hex&&integer(x)&&integer(z)&&Math.max(Math.abs(x),Math.abs(z))<128&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]),"current native armour source authorization");
  assert(a.kind==="armour"&&[0,1].includes(a.team)&&n&&Object.keys(n).sort().join("|")===fields&&n.schema==="vc-current-donor-polearm-source-v1"&&n.id===a.id&&n.team===a.team&&n.actual_source_path==="res://art/frontier_donor/man-at-arms.glb"&&n.texture_variant===(a.team===0?"warden-atlas":"original-atlas")&&eq(n.root_scale,.78)&&eq(n.metallic,.48)&&n.triangles===6199&&n.skin_binds===17&&n.native_skeleton_bones===17,"actual current DonorPolearm source identity");
  assert(v&&Object.hasOwn(clips,v.clip)&&n.clip===v.clip&&eq(n.duration,clips[v.clip])&&n.loop_mode===(v.clip==="Attack"?0:1)&&finite(v.phase)&&v.phase>=0&&v.phase<=n.duration+1e-5&&typeof v.playing==="boolean"&&v.speed===1&&v.native_farmer===false,"actual native role animation source");
  if(a.team===1)assert(!("hp" in a)&&!("mode" in a)&&!("cargo_amount" in a)&&!("goal" in a)&&!("path" in a),"enemy private state absent");
 }
}
function validateSnapshot(s,{nonwoodArt=false,logisticsProbe=false,ashSettlementArt=false,outpostStockPresentation=false,nativeRidgeArt=false,nativeArmourSource=false}={}) {
  assert(s?.schema===PROTOCOL&&integer(s.session)&&integer(s.sequence)&&typeof s.active==="boolean","envelope");
  if (!s.active){validateAshWire(s,false);validateOutpostWire(s,false);validateNativeRidgeWire(s,false);validateCurrentArmourWire(s,false);return s;}
  assert(s.session>0&&[2,3].includes(s.lineage)&&integer(s.tick)&&s.tick>=0&&s.seat===0,"scope");
  assert(typeof s.paused==="boolean"&&typeof s.input_allowed==="boolean"&&integer(s.winner),"match state");
  const v=s.view, t=s.terrain;
  assert(vector(v.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&vector(v.position,3)&&vector(v.focus,3)&&Array.isArray(v.basis)&&v.basis.length===3&&v.basis.every(x=>vector(x,3))&&finite(v.orthographic_size)&&v.orthographic_size>0&&[0,1].includes(v.keep_aspect)&&finite(v.near)&&finite(v.far)&&v.far>v.near,"camera");
  assert(integer(t.width)&&t.width>0&&t.width<=512&&integer(t.radius)&&finite(t.cell_m)&&t.cell_m>0,"terrain");
  const current=decode(t.current_b64), explored=decode(t.explored_b64), known=decode(t.known_terrain_b64);
  assert([current,explored,known].every(a=>a.length===t.width*t.width),"fog byte count");
  for(let i=0;i<known.length;i++) {
    assert([0,1,2,3,255].includes(known[i]),"terrain code");
    assert(!(current[i]>0&&explored[i]===0),"current/explored relation");
    assert(!(explored[i]===0&&[1,2,3].includes(known[i])),"unexplored terrain leak");
  }
  for (const list of [s.actors,s.sites,s.stocks,s.keeps,s.flags]) {
    assert(Array.isArray(list),"entity list");
    const ids=new Set;
    for(const row of list) {
      assert(integer(row.id)&&!ids.has(row.id)&&vector(row.cell,2)&&row.cell.every(integer)&&vector(row.world,3),"entity");
      ids.add(row.id);
      assert(!("goal" in row)&&!("path" in row)&&!("bank" in row),"unauthorized detail");
    }
  }
  assert(Array.isArray(s.hud.bank)&&s.hud.bank.length===3&&s.hud.bank.every(x=>integer(x)&&x>=0),"own bank");
  assert(Array.isArray(s.hud.selected)&&s.hud.selected.every(id=>s.actors.some(a=>a.id===id&&a.selected&&a.seat===0)),"selected ownership");
  assert(Array.isArray(s.hud.commands)&&s.hud.commands.every(c=>typeof c.token==="string"&&c.token.startsWith("button:")&&typeof c.action==="string"&&typeof c.label==="string"&&vector(c.rect,4)),"commands");
  if("lifecycle_state" in s.hud){
    assert(["battle","paused","confirm","saving","match_menu","map","debrief","orientation","inactive"].includes(s.hud.lifecycle_state),"actual lifecycle state");
    assert(typeof s.hud.lifecycle_label==="string"&&Array.isArray(s.hud.lifecycle_commands)&&s.hud.lifecycle_commands.every(c=>typeof c.token==="string"&&c.token.startsWith("lifecycle:")&&typeof c.action==="string"&&typeof c.label==="string"&&vector(c.rect,4)),"actual lifecycle buttons");
    assert(Array.isArray(s.hud.world_input_exclusions)&&s.hud.world_input_exclusions.every(r=>vector(r,4)&&r[2]>0&&r[3]>0),"native world exclusions");
  }
  if(nonwoodArt&&s.lineage===3)validateNonwood(s,current,explored,known);
  if(logisticsProbe)validateOwnLogistics(s,current);else assert(!("own_logistics_current" in s),"unexpected private logistics field");
  const decoded={...s,terrain:{...t,current,explored,known}};validateAshWire(decoded,ashSettlementArt);validateOutpostWire(decoded,outpostStockPresentation);validateNativeRidgeWire(decoded,nativeRidgeArt);validateCurrentArmourWire(decoded,nativeArmourSource);return decoded;
}
function worldToLogical(view, point) {
  const delta=point.map((v,i)=>v-view.position[i]);
  const dot=a=>a.reduce((sum,v,i)=>sum+v*delta[i],0);
  const [x,y,w,h]=view.logical_rect, ratio=w/h;
  const worldH=view.keep_aspect===1?view.orthographic_size:view.orthographic_size/ratio;
  const worldW=worldH*ratio;
  return [x+w*(.5+dot(view.basis[0])/worldW),y+h*(.5-dot(view.basis[1])/worldH)];
}
function cssToLogical(view,rect,clientX,clientY) {
  const [x,y,w,h]=view.logical_rect;
  assert(rect.width>0&&rect.height>0,"CSS viewport");
  return [x+(clientX-rect.left)*w/rect.width,y+(clientY-rect.top)*h/rect.height];
}
/** Install only before opt-in development Godot load. Listener callbacks run
 * in a microtask, avoiding JS/Godot synchronous response reentrancy. */
function installBridge(target,{onSnapshot=()=>{},onReply=()=>{},onError=()=>{},artDelta=false,nonwoodArt=false,placementPreview=false,logisticsProbe=false,ashSettlementArt=false,outpostStockPresentation=false,nativeRidgeArt=false,nativeArmourSource=false}={}) {
  assert(!target.ValleyCrownRenderBridge,"single host");
  let callback=null,snapshot=null,nextId=1,art=null,artDigest="",artSession=0;
  function clearArt(){art=null;artDigest="";artSession=0;host.art_cache_digest="";host.art_cache_session=0;}
  const host={
    enabled:true,protocol:PROTOCOL,...(logisticsProbe?{native_logistics_probe:"r272-current-own-iron-logistics-v1"}:{}),...(placementPreview?{placement_preview_profile:"r229-current-barracks-preview-v1"}:{}),...(nonwoodArt?{art_profile:"r190-current-map-art",nonwood_stock_art:"r211b-current-nonwood-v1"}:{}),art_delta:artDelta?"r188-sha256-v1":"",art_cache_digest:"",art_cache_session:0,
    attach(cb){assert(typeof cb==="function","Godot callback");callback=cb;},
    detach(){callback=null;snapshot=null;nextId=1;clearArt();queueMicrotask(()=>onSnapshot(null));},
    receive(encoded){
      try{
        const p=JSON.parse(encoded);assert(p.schema===PROTOCOL,"packet");
        let raw=p.snapshot;
        // Scope/sequence check before consuming any cached art reference.
        if(snapshot?.active&&raw?.active&&snapshot.session===raw.session&&raw.sequence<=snapshot.sequence)return;
        if(!raw?.active||raw.session!==artSession)clearArt();
        if(artDelta&&raw?.active){
          const digest=raw.terrain_art_digest,ref=raw.terrain_art_ref,full=raw.terrain_art_current;
          if(ref!==undefined){
            assert(typeof ref==="string"&&/^[a-f0-9]{64}$/.test(ref)&&digest===ref&&!full,"art reference");
            if(art&&artSession===raw.session&&artDigest===ref){
              raw={...raw,terrain_art_current:art};
            }else{
              // Fail closed on missing reference; never retain old visible
              // art. Native will observe cleared ACK and send a full packet.
              clearArt();
              raw={...raw,terrain_art_current:{schema:"vc-current-terrain-art/1",eligible:false,reason:"art cache miss awaiting authoritative full packet"}};
            }
          }else if(full?.eligible&&typeof digest==="string"&&/^[a-f0-9]{64}$/.test(digest)){
            // ACK only native-defined digest identity; renderer still
            // independently validates exact current crop and masks.
            art=structuredClone(full);Object.freeze(art);
            raw={...raw,terrain_art_current:art};
            artDigest=digest;artSession=raw.session;
            host.art_cache_digest=digest;host.art_cache_session=raw.session;
          }else clearArt();
        }
        const next=validateSnapshot(raw,{nonwoodArt,logisticsProbe,ashSettlementArt,outpostStockPresentation,nativeRidgeArt,nativeArmourSource});
        if(snapshot&&next.active&&(!snapshot.active||next.session!==snapshot.session))nextId=1;
        snapshot=next;queueMicrotask(()=>onSnapshot(next));
        if("accepted" in p)queueMicrotask(()=>onReply(p));
      }catch(e){clearArt();queueMicrotask(()=>onError(e));}
    },
  };
  target.ValleyCrownRenderBridge=host;
  function send(type,data={}){
    assert(callback,"bridge not attached");
    if(type==="lifecycle")assert(snapshot?.active&&snapshot.hud.lifecycle_commands?.some(c=>c.token===data.token),"actual lifecycle button unavailable");
    else if(type!=="snapshot")assert(snapshot?.active&&snapshot.input_allowed,"input unavailable");
    const request_id=type==="snapshot"?0:nextId++;
    callback(JSON.stringify({...data,schema:PROTOCOL,type,session:snapshot?.session??0,request_id}));
    return request_id;
  }
  return {get snapshot(){return snapshot;},snapshotRequest:()=>send("snapshot"),tap:at=>send("tap_px",{at}),box:(a,b)=>send("box_px",{a,b}),placementPreview:placementPreview?(at=>send("placement_preview",{at})):undefined,worldTap:at=>send("world_tap_px",{at}),worldBox:(a,b)=>send("world_box_px",{a,b}),lifecycle:token=>send("lifecycle",{token}),camera:(pan,zoom)=>send("camera",{pan,zoom}),command:token=>{assert(snapshot?.hud.commands.some(c=>c.token===token),"current actual button");return send("command",{token});},dispose(){host.detach();if(target.ValleyCrownRenderBridge===host)delete target.ValleyCrownRenderBridge;}};
}

/** Exact opt-in new-only private route. Legacy host remains untouched.
 * State is a rendering capability signal, never a native input command. */
const DRAW_PROFILE='r222-external-battle-authority-only-v1';
function createNativeDrawLease(host){
 if(!host||host.protocol!=='vc-crossroads-render/1'||host.enabled!==true||Object.hasOwn(host,'native_draw_profile'))throw Error('HOLD explicit new-only draw host');
 host.native_draw_profile=DRAW_PROFILE;
 host.native_draw_state='preload';host.native_draw_session=0;host.native_draw_heartbeat=0;
 let lastSession=0,closed=false;
 const native=(state='native')=>{if(closed)return;host.native_draw_state=state;host.native_draw_session=0;};
 const preload=(session=0)=>{if(closed||!Number.isSafeInteger(session)||session<0)throw Error('bad native draw preload session');lastSession=session;host.native_draw_session=session;host.native_draw_state='preload';};
 // Call only AFTER actual visible and admitted Three scene renders a current
 // authoritative packet, no background marker or hidden stale renderer.
 const present=(s,e,visible)=>{
  if(closed||!visible||!s?.active||!Number.isSafeInteger(s.session)||s.session<=0||e?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e?.missing?.length!==0||!['webgl2','webgpu'].includes(e.actual_backend)){native('failed');return false}
  // A normal asynchronous refresh may briefly lag one authoritative packet.
  // Do not renew that lease or allow stale input; native restores on expiry.
  if(e.session!==s.session||e.sequence!==s.sequence)return false;
  if(lastSession&&lastSession!==s.session){native();return false}
  lastSession=s.session;
  host.native_draw_session=s.session;host.native_draw_heartbeat++;host.native_draw_state='presented';return true;
 };
 return {preload,present,native,dispose(){native();closed=true;delete host.native_draw_profile;delete host.native_draw_state;delete host.native_draw_session;delete host.native_draw_heartbeat;}};
}

const makeStaticEntryTitle=(()=>{
// Actual ordinary native title entry only; no save or routing shortcut.
function installCrossroadsEntryTitle({enabled=false,saveNamespace="",expectedBackend="",parent=document.body,onVisible=()=>{},allowLegacy=true}={}){
 const protocol="vc-crossroads-entry-title/1";
 if(enabled!==true||saveNamespace!=="vc-three-v1"||window.ValleyCrownNewEngineSaveNamespace!==saveNamespace||!["webgpu","webgl2"].includes(expectedBackend)||!parent)throw Error("Explicit new-engine entry required");
 if(Object.hasOwn(window,"ValleyCrownEntryTitleBridge"))throw Error("Duplicate entry host");
 const allowed={primary:{TitleCompactV5:"open_maps"},map_selector:{CompactV5CivicProduct:"open_civic",CompactV5Back:"back"},civic_title:{OpenCrossroads:"open_crossroads",RegionalBackToMaps:"back"},busy:{},inactive:{}};
 const pos=n=>Number.isSafeInteger(n)&&n>=1&&n<=2147483647;
 const el=(tag,cls,t)=>{const a=document.createElement(tag);if(cls)a.className=cls;if(t!==undefined)a.textContent=t;return a;};
 const root=el("main","vct-root");root.hidden=true;root.dataset.actualNewEntry="true";root.setAttribute("aria-label","霧谷王旗 · 戰場入口");parent.append(root);
 let callback=null,lease=null,snapshot=null,pending=null,lastReply=null,id=0,visible=false,fallback=false,lastRender="";
 const requests=[],replies=[];
 function retain(list,item){list.push(structuredClone(item));if(list.length>64)list.shift();}
 function show(value){root.hidden=!value;if(visible!==value){visible=value;onVisible(value);}}
 function valid(s){
  if(!s||s.schema!==protocol||s.lease!==lease||!pos(s.generation)||!pos(s.sequence)||!Object.hasOwn(allowed,s.state)||s.active!==(s.state!=="inactive")||!s.labels||typeof s.labels!=="object"||!Array.isArray(s.rows)||s.rows.length>2)return false;
  const seen=new Set();for(const r of s.rows){
   if(!r||!Object.hasOwn(allowed[s.state],r.name)||allowed[s.state][r.name]!==r.action||seen.has(r.name)||typeof r.token!=="string"||!/^entry_button:\d+$/.test(r.token)||typeof r.label!=="string"||!r.label.trim()||r.label.length>120||typeof r.enabled!=="boolean"||!Array.isArray(r.rect)||r.rect.length!==4||!r.rect.every(Number.isFinite)||r.rect[2]<=0||r.rect[3]<=0)return false;seen.add(r.name);
  }
  return Object.values(s.labels).every(v=>typeof v==="string"&&v.length<=240);
 }
 function request(row){
  if(!callback||!snapshot?.active||pending||!snapshot.rows.some(r=>r.name===row.name&&r.token===row.token&&r.enabled))return;
  const q={schema:protocol,lease,generation:snapshot.generation,sequence:snapshot.sequence,request_id:++id,type:"entry_button",token:row.token};
  pending=q;retain(requests,q);lastRender="";render();callback(JSON.stringify(q));
 }
 function render(){
  const s=snapshot;if(!s?.active||fallback||(!s.rows.length&&s.state!=="busy")){show(false);lastRender="";return;}
  const key=JSON.stringify([s.generation,s.state,s.labels,s.rows,pending?.request_id,lastReply]);if(key===lastRender){show(true);return;}lastRender=key;
  const shell=el("div","vct-shell"),brand=el("section","vct-brand");
  const mark=el("div","vct-entry-medallion","VC");mark.setAttribute("aria-hidden","true");
  brand.append(mark,el("p","vct-eyebrow","VALLEY CROWN"),el("h1","","霧谷王旗"),el("p","vct-subtitle",s.labels.PocketSubtitle||"戰場入口"));
  if(s.labels.PocketTitle)brand.append(el("p","vct-mode",s.labels.PocketTitle));if(!allowLegacy)brand.append(el("p","vct-native-note","本測試版本只開放四人木材戰場。"));
  const main=el("section","vct-main"),heading=el("header","vct-heading");
  heading.append(el("span","vct-kicker","新引擎入口"),el("h2","",({primary:"進入戰場",map_selector:"選擇戰區",civic_title:"戰場入口",busy:"處理中"})[s.state]));main.append(heading);
  const list=el("div","vct-list");
  for(const row of s.rows){const b=el("button","vct-button "+(row.action==="back"?"vct-back":"vct-primary"));b.type="button";b.disabled=!row.enabled||!!pending;b.dataset.actualEntryAction=row.action;b.dataset.actualEntryToken=row.token;b.append(el("span","",row.label));b.addEventListener("click",()=>request(row));list.append(b);}
  if(s.state==="busy")list.append(el("div","vct-loading","等候遊戲確認"));main.append(list);
  const note=el("p","vct-native-note",s.labels.SelectorDescription||s.labels.TitleStatus||s.labels.PocketSlotStatus||"");if(note.textContent)main.append(note);
  if(s.state!=="busy"&&allowLegacy){
   const other=el("button","vct-button vct-back","其他原生選單（舊版路線）");other.type="button";other.addEventListener("click",()=>{fallback=true;show(false);});main.append(other);
  }
  const status=el("p","vct-status",pending?"正在確認遊戲指令…":lastReply&&!lastReply.accepted?"指令未執行，請按實際選項":"");status.setAttribute("aria-live","polite");main.append(status);shell.append(brand,main);root.replaceChildren(shell);show(true);
 }
 const host=Object.freeze({protocol,enabled:true,attach(cb,l){
  if(typeof cb!=="function"||typeof l!=="string"||!l.startsWith("entry:"))return;callback=cb;lease=l;snapshot=null;id=0;pending=null;fallback=false;lastReply=null;lastRender="";show(false);
 },receive(raw,l){
  if(l!==lease||typeof raw!=="string"||raw.length>32768)return;let q;try{q=JSON.parse(raw);}catch{return;}
  if(!q||q.schema!==protocol||q.lease!==lease||!["snapshot","reply"].includes(q.type))return;
  if(q.type==="reply"&&pos(q.request_id)&&typeof q.accepted==="boolean"&&typeof q.reason==="string"){retain(replies,{lease,request_id:q.request_id,accepted:q.accepted,reason:q.reason,generation:pending?.request_id===q.request_id?pending.generation:null,token:pending?.request_id===q.request_id?pending.token:null});if(pending?.request_id===q.request_id){pending=null;lastReply=q;lastRender="";}}
  const s=q.snapshot;if(!valid(s)||snapshot&&(s.sequence<=snapshot.sequence||s.generation<snapshot.generation))return;
  if(!snapshot||s.generation!==snapshot.generation){id=0;pending=null;fallback=false;}
  snapshot=s;render();
 },detach(l){if(l!==lease)return;callback=null;lease=null;snapshot=null;pending=null;show(false);}});
 Object.defineProperty(window,"ValleyCrownEntryTitleBridge",{value:host,writable:false,configurable:false});
 Object.defineProperty(window,"ValleyCrownEntryTitleStatus",{value:Object.freeze({read:()=>structuredClone({snapshot,visible,pending,expectedBackend,fallback,requests,replies})}),writable:false,configurable:false});
 return Object.freeze({root,read:()=>window.ValleyCrownEntryTitleStatus.read()});
}

return installCrossroadsEntryTitle;})();
const makeStaticCrossroadsTitle=(()=>{
/** Opt-in new-engine title: current actual native controls only.
 * No save reads/writes, no direct gameplay commands, no guessed maps.
 * Install before exact official native loader; namespace must be vc-three-v1.
 */
const PROTOCOL="vc-crossroads-title/1",NS="vc-three-v1",STATES=new Set(["inactive","crossroads_title","new_variant","continue_variant","busy","orientation","unsupported_native_modal"]);
const positive=n=>Number.isSafeInteger(n)&&n>=1&&n<=2147483647;
const actions=new Set(["new","continue","back","new_variant","continue_variant","cancel"]),supported=s=>["crossroads_title","new_variant","continue_variant","busy"].includes(s);
function el(tag,cls,text){const x=document.createElement(tag);if(cls)x.className=cls;if(text!==undefined)x.textContent=text;return x;}
function glyph(name){const ns="http://www.w3.org/2000/svg",s=document.createElementNS(ns,"svg");s.setAttribute("viewBox","0 0 32 32");s.setAttribute("aria-hidden","true");s.classList.add("vct-glyph");const p=document.createElementNS(ns,"path");p.setAttribute("fill","none");p.setAttribute("stroke","currentColor");p.setAttribute("stroke-width","1.6");p.setAttribute("stroke-linecap","round");p.setAttribute("stroke-linejoin","round");
const paths={crest:"M16 2 28 7v11c0 5-5 9-12 12C9 27 4 23 4 18V7z M9 20V11h3v3h2v-6h4v6h2v-3h3v9z M14 20v-4h4v4",new:"M16 5v22M5 16h22",continue:"M12 8 23 16 12 24z",back:"M20 8 12 16l8 8M12 16h14",count:"M6 10h5v5H6zM21 10h5v5h-5zM6 20h5v5H6zM21 20h5v5h-5zM16 5v22",standard:"M4 26h24M7 26v-8l6-6 6 6v8M19 26v-5l7-7v12M13 7v5",timber:"M8 27V8m0 2 5 6H3zm0 8 7 7H1zm14 9V4m0 3 6 6H16zm0 8 8 10H14z",slot:"M7 5h18v22H7zM11 5v9h10V5M11 23h10"};p.setAttribute("d",paths[name]||paths.count);s.append(p);return s;}
function valid(s){
 if(!s||s.schema!==PROTOCOL||typeof s.lease!=="string"||!s.lease.startsWith("title:")||!positive(s.generation)||!positive(s.sequence)||typeof s.active!=="boolean"||!STATES.has(s.state)||s.active!==(s.state!=="inactive")||!Array.isArray(s.rows)||s.rows.length>10||!Array.isArray(s.viewport)||s.viewport.length!==2||!s.viewport.every(Number.isFinite)||!s.labels||typeof s.labels!=="object"||!Number.isInteger(s.picker_count)||![0,2,4,6].includes(s.picker_count))return false;
 const names=new Set(),tokens=new Set();
 for(const r of s.rows){if(!r||typeof r.token!=="string"||!/^title_button:\d+$/.test(r.token)||tokens.has(r.token)||typeof r.name!=="string"||names.has(r.name)||!actions.has(r.action)||typeof r.label!=="string"||r.label.length>120||!r.label.trim()||typeof r.enabled!=="boolean"||![0,2,4,6].includes(r.count)||![0,1,2,3].includes(r.lineage)||!Array.isArray(r.rect)||r.rect.length!==4||!r.rect.every(Number.isFinite)||r.rect[2]<=0||r.rect[3]<=0)return false;
 tokens.add(r.token);names.add(r.name);
 if(s.state==="crossroads_title"){
  if(r.action==="back"){if(r.name!=="RegionalBackToMaps"||r.count!==0||r.lineage!==0)return false;}
  else if(!["new","continue"].includes(r.action)||!r.count||r.lineage!==0||r.name!==(r.action==="new"?"NewPockets":"ContinuePockets")+r.count)return false;
 }else if(s.state==="new_variant"||s.state==="continue_variant"){
  if(r.count!==s.picker_count||!r.count)return false;
  if(r.action==="cancel"){if(r.name!=="CrossroadsCancelPicker"||r.lineage!==0)return false;}
  else if(s.state==="new_variant"){if(r.action!=="new_variant"||![2,3].includes(r.lineage)||r.name!==(r.lineage===2?"CrossroadsNewStandard":"CrossroadsNewTimber"))return false;}
  else if(r.action!=="continue_variant"||![1,2,3].includes(r.lineage)||r.name!=="CrossroadsContinueVersion"+r.lineage)return false;
 }else return false;
 }
 return Object.values(s.labels).every(v=>typeof v==="string"&&v.length<=240);
}
function installCrossroadsTitle({enabled=false,saveNamespace="",expectedBackend="",parent=document.body,onVisible=()=>{},onEvidence=()=>{},qualifiedTimber4Only=false}={}){
 if(enabled!==true||saveNamespace!==NS||window.ValleyCrownNewEngineSaveNamespace!==NS||!["webgpu","webgl2"].includes(expectedBackend)||!parent)throw Error("Exact explicit new-engine title namespace/host required");
 if(Object.hasOwn(window,"ValleyCrownTitleBridge"))throw Error("Duplicate title bridge host");
 let transport=null,lease=null,snapshot=null,nextId=0,pending=null,visible=false,lastRender="",lastReply=null;
 const requests=[],replies=[];const retain=(a,v)=>{a.push(structuredClone(v));if(a.length>64)a.shift();};
 const root=el("main","vct-root");root.hidden=true;root.setAttribute("aria-label","霧谷王旗");root.dataset.actualNewTitle="true";parent.append(root);
 const setVisible=value=>{root.hidden=!value;if(visible!==value){visible=value;onVisible(value);}};
 const routeQualified=r=>!qualifiedTimber4Only||["back","cancel"].includes(r.action)||r.count===4&&(["new","continue"].includes(r.action)||r.lineage===3&&["new_variant","continue_variant"].includes(r.action));
 const request=row=>{
  const s=snapshot,r=s?.rows.find(x=>x.token===row.token&&x.name===row.name&&x.enabled);
  if(!transport||!s?.active||pending||!r||!routeQualified(r)||!supported(s.state))return;
  const req={schema:PROTOCOL,lease,generation:s.generation,sequence:s.sequence,request_id:++nextId,type:"title_button",token:r.token};
  retain(requests,req);pending={request_id:req.request_id,generation:req.generation,token:req.token};lastRender="";render();onEvidence({kind:"actual-title-ui-request",request:req,actualNativeRoute:{action:r.action,count:r.count,lineage:r.lineage,token:r.token}});
  try{transport(JSON.stringify(req));}catch(e){onEvidence({kind:"actual-title-transport-error",error:String(e)});}
 };
 function actionButton(row,style,icon){
  const b=el("button","vct-button "+style);b.type="button";b.dataset.actualTitleAction=row.action;b.dataset.actualTitleToken=row.token;b.dataset.actualTitleCount=String(row.count);b.dataset.actualTitleLineage=String(row.lineage);b.setAttribute("aria-label",row.label);b.disabled=!row.enabled||!!pending||!routeQualified(row);if(!routeQualified(row)){b.title="本測試版本暫未開放";b.setAttribute("aria-label",row.label+"（未開放）");}b.append(glyph(icon),el("span","",row.label));b.addEventListener("click",()=>request(row));return b;
 }
 function render(){
  const s=snapshot;if(!s?.active||!supported(s.state)){setVisible(false);lastRender="";return;}
  // Claimed menu without actual visible named rows never replaces native.
  if(s.state!=="busy"&&!s.rows.length){setVisible(false);lastRender="";return;}
  const key=JSON.stringify([s.generation,s.state,s.labels,s.rows,pending?.request_id??null]);if(key===lastRender){setVisible(true);return;}lastRender=key;
  const shell=el("div","vct-shell"),brand=el("section","vct-brand");brand.append(glyph("crest"),el("p","vct-eyebrow","VALLEY CROWN"),el("h1","",s.labels.PocketTitle||"霧谷王旗"),el("p","vct-subtitle",s.labels.PocketSubtitle||"實時戰略"));
  const mode=s.labels.PocketMode;if(mode)brand.append(el("p","vct-mode",mode));
  const note=s.labels.PocketSlotStatus;if(note)brand.append(el("p","vct-native-note",note));if(qualifiedTimber4Only)brand.append(el("p","vct-native-note","本測試版本僅四人木材戰場；其他地圖及存檔未開放。"));
  const main=el("section","vct-main"),heading=el("header","vct-heading");
  if(s.state==="crossroads_title"){
   heading.append(el("span","vct-kicker","戰場選擇"),el("h2","","開始戰局"));
   const list=el("div","vct-list");
   const counts=[...new Set(s.rows.filter(r=>r.count&&["new","continue"].includes(r.action)).map(r=>r.count))].sort((a,b)=>a-b);
   for(const n of counts){
    const rows=s.rows.filter(r=>r.count===n),newRow=rows.find(r=>r.action==="new"),cont=rows.find(r=>r.action==="continue"),data=newRow||cont;
    const card=el("article","vct-card"),info=el("div","vct-card-info");info.append(glyph("count"));const text=el("div","");text.append(el("strong","",data.mode_label||String(n)+" 人"));if(data.count_label)text.append(el("small","",data.count_label));info.append(text);card.append(info);
    const controls=el("div","vct-card-actions");if(newRow)controls.append(actionButton(newRow,"vct-primary","new"));if(cont)controls.append(actionButton(cont,"vct-secondary","continue"));card.append(controls);list.append(card);
   }
   main.append(heading,list);const back=s.rows.find(r=>r.action==="back");if(back){const footer=el("footer","vct-footer");footer.append(actionButton(back,"vct-back","back"));main.append(footer);}
  }else if(s.state==="new_variant"||s.state==="continue_variant"){
   const isNew=s.state==="new_variant";heading.append(el("span","vct-kicker",String(s.picker_count)+" 人戰場"),el("h2","",isNew?(s.labels.NewVariantHeading||"選擇戰場"):(s.labels.SavePickerHeading||"選擇存檔")));
   const list=el("div","vct-list vct-picker-list");
   for(const row of s.rows.filter(r=>r.action!=="cancel")){
    const card=el("article","vct-card vct-picker-card"),info=el("div","vct-card-info");info.append(glyph(isNew?(row.lineage===3?"timber":"standard"):"slot"));const text=el("div","");text.append(el("strong","",row.label));
    const details=isNew?(row.lineage===2?s.labels.StandardVariantDetail:s.labels.TimberVariantDetail):null;if(details)text.append(el("small","",details));
    info.append(text);card.append(info,actionButton(row,row.enabled?"vct-primary":"vct-secondary",isNew?"new":"continue"));list.append(card);
   }
   main.append(heading,list);const cancel=s.rows.find(r=>r.action==="cancel");if(cancel){const footer=el("footer","vct-footer");footer.append(actionButton(cancel,"vct-back","back"));main.append(footer);}
  }else{
   heading.append(el("span","vct-kicker","戰局載入"),el("h2","","處理中"));main.append(heading,el("div","vct-loading","等候遊戲確認"));
  }
  const status=el("div","vct-status",pending?"正在確認遊戲指令…":lastReply&&!lastReply.accepted?"指令未執行，請按實際可用選項":"");status.setAttribute("aria-live","polite");main.append(status);
  shell.append(brand,main);root.replaceChildren(shell);setVisible(true);
 }
 function apply(s){
  if(!valid(s)||s.lease!==lease||snapshot&&(s.sequence<=snapshot.sequence||s.generation<snapshot.generation))return false;
  if(!snapshot||s.generation!==snapshot.generation){nextId=0;pending=null;}
  snapshot=s;render();return true;
 }
 const host=Object.freeze({protocol:PROTOCOL,enabled:true,attach(cb,id){
  if(typeof cb!=="function"||typeof id!=="string"||!id.startsWith("title:"))return;
  transport=cb;lease=id;snapshot=null;pending=null;nextId=0;lastRender="";lastReply=null;setVisible(false);
 },receive(raw,id){
  if(id!==lease||typeof raw!=="string"||raw.length>32768)return;
  let q;try{q=JSON.parse(raw);}catch{return;}
  if(!q||q.schema!==PROTOCOL||q.lease!==lease||!["snapshot","reply"].includes(q.type))return;
  if(q.type==="reply"){
   if(!positive(q.request_id)||typeof q.accepted!=="boolean"||typeof q.reason!=="string")return;
   const requestMatch=pending?.request_id===q.request_id?pending:null;if(requestMatch){pending=null;lastRender="";lastReply={accepted:q.accepted,reason:q.reason};}
   retain(replies,{lease,request_id:q.request_id,accepted:q.accepted,reason:q.reason,generation:requestMatch?.generation??null,token:requestMatch?.token??null});onEvidence({kind:"actual-title-native-reply",request_id:q.request_id,accepted:q.accepted,reason:q.reason,lease,generation:requestMatch?.generation??null,token:requestMatch?.token??null});
  }
  const applied=apply(q.snapshot);if(!applied&&q.type==="reply")render();
 },detach(id){if(id!==lease)return;transport=null;lease=null;snapshot=null;pending=null;lastRender="";setVisible(false);}});
 Object.defineProperty(window,"ValleyCrownTitleBridge",{value:host,writable:false,configurable:false});
 // Sole read-only observation for private raw browser QA, no command hooks.
 Object.defineProperty(window,"ValleyCrownTitleStatus",{value:Object.freeze({read:()=>structuredClone({snapshot,visible,pending,lastReply,expectedBackend,requests,replies})}),writable:false,configurable:false});
 return Object.freeze({root,read:()=>window.ValleyCrownTitleStatus.read()});
}

return installCrossroadsTitle;})();
/* Classic script tail. Exact verified bridge/lease and scoped title factories
 * are prepended by the materializer, BEFORE the original native Engine loader.
 * No synthetic simulator, no storage monkey-patching, no injected QA methods. */
const cfg=window.ValleyCrownStaticConfig;
if(!cfg||cfg.schema!=="vc-static-current-timber-private-candidate/1"||cfg.backend!=="webgpu"||cfg.namespace!=="vc-three-v1"||cfg.public!==false||cfg.private_actual_native_construction_stage_opt_in!==false||cfg.private_actual_native_construction_source_art_opt_in!==true)throw Error("Invalid exact private static route config");
const base=new URL("./",document.baseURI),assetBase=new URL("assets/",base),runtimeBase=new URL("runtime/",base);
if(base.origin!==location.origin||!base.pathname.endsWith("/"))throw Error("Invalid static relative package route");
const cover=document.createElement("section");cover.id="vc-static-loading";cover.setAttribute("role","status");cover.setAttribute("aria-live","polite");
const box=document.createElement("div"),head=document.createElement("h2"),sub=document.createElement("p"),returnButton=document.createElement("button");head.textContent="霧谷王旗";sub.textContent="正在載入遊戲…";returnButton.type="button";returnButton.textContent="返回本版本主選單";returnButton.hidden=true;returnButton.addEventListener("click",()=>location.reload());box.append(head,sub,returnButton);cover.append(box);document.body.append(cover);const nativeMenuBadge=document.createElement("div");nativeMenuBadge.id="vc-native-menu-badge";nativeMenuBadge.textContent="新引擎已暫停 · 可儲存或返回主選單";nativeMenuBadge.hidden=true;document.body.append(nativeMenuBadge);
let message="正在載入遊戲…",fatal=false,titleVisible=false,entryVisible=false,game=null,gameSession=0,startGeneration=0,loading=false,ownedPause=null,latestEvidence=null,latestRequest=null,started=false,nativeMenuPending=false,nativeMenuSawPaused=false;
const errors=[],replies=[],requests=[],events=[],passive=[];const pending=new Map(),recentLifecycleReplies=new Map();const bounded=(a,x,n=128)=>{a.push(x);if(a.length>n)a.shift()};
const log=(kind,data={})=>bounded(events,{kind,ms:Date.now(),...data});
const overlay=(text,visible=true,canReturn=false)=>{message=text;sub.textContent=text;cover.hidden=!visible;returnButton.hidden=!canReturn;};
const wait=async(pred,timeout=30000,ms=50)=>{const until=performance.now()+timeout;while(performance.now()<until){const v=pred();if(v)return v;await new Promise(r=>setTimeout(r,ms));}throw Error("Actual native/render acknowledgement timeout");};
function error(e){const text=String(e?.message??e);bounded(errors,text);log("hold",{text});}
function heldSafe(s){const n=s?.native_viewport_recovery;return s?.active===true&&s.paused===true&&!s.input_allowed&&n?.profile==="r268-viewport-safe-title-recovery-v1"&&n.hold===true&&n.actual_viewport_disable_3d===true&&n.actual_native_battle_attached===true&&n.actual_old_battle_fallback_forbidden===true&&n.actual_paused===true&&n.automatic_save===false&&n.automatic_return===false&&n.actual_hold_tick===n.actual_tick;}
function revealSafe(s){if(!heldSafe(s))return false;const canvas=document.getElementById("canvas");if(!canvas)return false;canvas.style.visibility="visible";canvas.style.pointerEvents="auto";nativeMenuBadge.hidden=false;overlay("",false);if(!nativeMenuPending){nativeMenuPending=true;log("actual-static-safe-canvas-recovery",{session:s.session,tick:s.tick,model:s.native_viewport_recovery.actual_model_identity});}return true;}
function fail(e){if(fatal){error(e);return;}error(e);fatal=true;nativeMenuBadge.hidden=true;loading=false;ownedPause=null;drawLease.native("failed");if(client.snapshot?.active){if(game){try{game.dispose()}catch(x){error(x)}game=null;gameSession=0;}if(!revealSafe(client.snapshot))overlay("新引擎畫面已停止。等候原生暫停及安全儲存選單…",true,false);}else overlay("新引擎未能完成載入。未有改動存檔；請返回主選單。",true,true);}

const titleState=()=>{if(fatal||loading||game)return;if(titleVisible||entryVisible)overlay("",false);else overlay("正在等候原生選單確認…",true);};
Object.defineProperty(window,"ValleyCrownNewEngineSaveNamespace",{value:cfg.namespace,writable:false,configurable:false});
// Bounded read-only current native same-seat build evidence; no model calls,
// no hidden site fields, no broad raw snapshot or authority export.
function observableCurrentBuildReply(p){
 try{
  const s=p?.snapshot,t=s?.terrain,h=s?.hud;if(!s?.active||s.lineage!==3||s.seat!==0||s.session!==p.session||!Number.isSafeInteger(s.tick)||!Number.isSafeInteger(s.sequence)||t?.hex!==false||t.width!==257||t.radius!==128||!Array.isArray(s.sites)||!Array.isArray(s.actors)||!Array.isArray(h?.bank)||h.bank.length!==3||!h.bank.every(n=>Number.isSafeInteger(n)&&n>=0))return null;
  const cur=atob(t.current_b64),expl=atob(t.explored_b64);if(cur.length!==t.width*t.width||expl.length!==cur.length)return null;
  const cell=a=>Array.isArray(a)&&a.length===2&&a.every(Number.isSafeInteger)&&a.every(v=>v>=-t.radius&&v<=t.radius);
  const now=a=>{if(!cell(a))return false;const j=(a[1]+t.radius)*t.width+a[0]+t.radius;return cur.charCodeAt(j)>0&&expl.charCodeAt(j)>0;};
  const mask=a=>Array.isArray(a)&&a.length>0&&a.length<=64&&a.every(now)&&new Set(a.map(x=>x.join(","))).size===a.length;
  const ownVisibleSites=s.sites.filter(x=>x.owner===s.seat&&Number.isSafeInteger(x.id)&&typeof x.kind==="string"&&typeof x.done==="boolean"&&now(x.cell)&&mask(x.footprint)).map(x=>({id:x.id,owner:x.owner,kind:x.kind,cell:[...x.cell],footprint:x.footprint.map(q=>[...q]),done:x.done}));
  let currentPlacementPreview=null;const v=p.placement_preview;
  if(p.accepted===true&&v?.schema==="vc-current-barracks-preview/1"&&v.session===s.session&&v.tick===s.tick&&v.kind==="barracks"&&typeof v.legal==="boolean"&&v.payment===false&&v.model_mutated===false&&Number.isSafeInteger(v.worker)&&Array.isArray(h.selected)&&h.selected.length===1&&h.selected[0]===v.worker&&h.pending==="barracks"&&s.actors.some(a=>a.id===v.worker&&a.seat===s.seat&&a.kind==="worker")&&now(v.cell)&&mask(v.footprint)&&v.footprint.length===21){
   currentPlacementPreview={schema:v.schema,session:v.session,tick:v.tick,worker:v.worker,kind:v.kind,cell:[...v.cell],footprint:v.footprint.map(q=>[...q]),legal:v.legal,payment:false,model_mutated:false};
  }
  return {schema:"vc-current-own-visible-build-reply/1",session:s.session,tick:s.tick,sequence:s.sequence,bank:[...h.bank],ownVisibleSites,currentPlacementPreview};
 }catch{return null;}
}
const client=installBridge(window,{artDelta:true,nonwoodArt:true,placementPreview:true,logisticsProbe:cfg.logisticsProbe===true,ashSettlementArt:cfg.private_actual_ash_live_opt_in===true,outpostStockPresentation:cfg.private_actual_outpost_stock_opt_in===true,nativeRidgeArt:cfg.private_actual_native_ridge_art_opt_in===true,nativeArmourSource:cfg.private_actual_current_armour_source_opt_in===true,onSnapshot:s=>{void handleSnapshot(s);},onReply:p=>{recentLifecycleReplies.set(p.request_id,p);if(recentLifecycleReplies.size>32)recentLifecycleReplies.delete(recentLifecycleReplies.keys().next().value);bounded(replies,{request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot?.hud?.selected,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence,currentBuildEvidence:observableCurrentBuildReply(p)});if(pending.has(p.request_id)){const item=pending.get(p.request_id);pending.delete(p.request_id);clearTimeout(item.timer);if(p.accepted===true&&p.session===item.session)item.resolve(p);else item.reject(Error("Actual native lifecycle refused: "+p.reason));}try{game?.reply(p)}catch(e){error(e)}},onError:e=>{if(loading||cfg.private_actual_ash_live_opt_in===true||cfg.private_actual_outpost_stock_opt_in===true||cfg.private_actual_native_ridge_art_opt_in===true||cfg.private_actual_current_armour_source_opt_in===true)fail(e);else error(e);}});
const host=window.ValleyCrownRenderBridge;host.art_profile="r190-current-map-art";host.nonwood_stock_art="r211b-current-nonwood-v1";host.grand_slot_commands="r198-current-grand-v1";host.current_command_price_profile="r273-authorized-native-build-cost-v1";host.native_viewport_3d_profile="r268-viewport-safe-title-recovery-v1";Object.defineProperty(host,"save_namespace",{value:cfg.namespace,writable:false,configurable:false});
if(cfg.private_actual_native_ridge_art_opt_in===true)Object.defineProperty(host,"native_ridge_art",{value:"r279-current-native-civic-ridge-v1",writable:false,configurable:false});
if(cfg.private_actual_current_armour_source_opt_in===true){if(cfg.public!==false||cfg.backend!=="webgpu"||cfg.namespace!=="vc-three-v1"||cfg.pck_sha256!=="2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8")throw Error("HOLD exact private current armour native pack");Object.defineProperty(host,"current_armour_source_profile",{value:"vc-current-donor-polearm-source-v1",writable:false,configurable:false});}
if(cfg.private_actual_outpost_stock_opt_in===true)Object.defineProperty(host,"outpost_stock_presentation",{value:"r281-current-outpost-stock-v1",writable:false,configurable:false});
if(cfg.private_actual_ash_live_opt_in===true)Object.defineProperty(host,"ash_settlement_art",{value:"r280-current-ash-settlement-v1",writable:false,configurable:false});
Object.defineProperty(host,"construction_source_art_profile",{value:"vc-native-construction-source-art-v2",writable:false,configurable:false});
if(cfg.private_actual_native_construction_progress_art_opt_in===true)Object.defineProperty(host,"construction_progress_art_profile",{value:"vc-native-construction-progress-art-v3",writable:false,configurable:false});
const drawLease=createNativeDrawLease(host);host.native_draw_profile="";
// These actual title factories are isolated closures built from exact verified
// title sources with narrow qualified-route-only UI options, not a routing bypass.
const entry=makeStaticEntryTitle({enabled:true,saveNamespace:cfg.namespace,expectedBackend:cfg.backend,parent:document.body,allowLegacy:false,onVisible:v=>{entryVisible=v;titleState();}});
// Only an actual current title button request and its matching accepted native
// reply can classify startup. Continue never authorizes an owned loading Pause.
let openingIntent=null;
function openingTitleEvidence(e){
 log("title-evidence",{e});
 if(e.kind==="actual-title-ui-request"){
  const q=e.request,r=e.actualNativeRoute;if(!q||!r||r.token!==q.token){openingIntent=null;return;}
  const kind=r.count===4&&((r.action==="continue"&&r.lineage===0)||(r.action==="continue_variant"&&r.lineage===3))?"continue":r.count===4&&r.action==="new_variant"&&r.lineage===3?"new":null;
  openingIntent=kind?{kind,action:r.action,count:r.count,lineage:r.lineage,lease:q.lease,generation:q.generation,request_id:q.request_id,token:q.token,accepted:false,consumed:false}:null;
 }else if(e.kind==="actual-title-native-reply"){
  const i=openingIntent;if(!i||i.lease!==e.lease||i.generation!==e.generation||i.request_id!==e.request_id||i.token!==e.token)return;
  if(e.accepted!==true||e.reason!=="routed_existing_native_title_button"){openingIntent=null;return;}
  i.accepted=true;log("actual-native-opening-intent",{...i});
 }
}
const title=makeStaticCrossroadsTitle({enabled:true,saveNamespace:cfg.namespace,expectedBackend:cfg.backend,parent:document.body,qualifiedTimber4Only:true,onVisible:v=>{titleVisible=v;titleState();},onEvidence:openingTitleEvidence});
const signature=s=>JSON.stringify([s.session,s.tick,s.view,s.hud.bank,s.hud.selected,s.actors.map(a=>[a.id,a.kind,a.world,a.cell,a.hp,a.mode]),s.stocks.map(a=>[a.id,a.left,a.cell]),s.sites.map(a=>[a.id,a.hp,a.done,a.cell]),s.terrain.current_b64,s.terrain.explored_b64]);
const eligible=s=>!!(s?.active&&s.lineage===3&&s.terrain?.hex===false&&s.terrain.width===257&&s.terrain.radius===128&&s.settlement_authority?.schema==="vc-r183-settlement-authority/1"&&s.settlement_authority.eligible===true);
function sendLifecycle(action,sid){const s=client.snapshot;if(!s?.active||s.session!==sid)throw Error("Actual current native lifecycle session unavailable");const rows=s.hud.lifecycle_commands.filter(r=>r.action===action&&typeof r.token==="string"&&r.token.length);if(rows.length!==1)throw Error("Actual current native lifecycle token unavailable: "+action);const seq=s.sequence,tick=s.tick,id=client.lifecycle(rows[0].token);bounded(requests,{request_id:id,session:sid,action,sequence:seq,tick,token:rows[0].token});log("owned-native-lifecycle-request",{request_id:id,session:sid,action,sequence:seq,tick});const immediate=recentLifecycleReplies.get(id);if(immediate&&immediate.session===sid&&immediate.snapshot?.sequence>=seq){if(!immediate.accepted)return Promise.reject(Error("Actual native lifecycle refused: "+immediate.reason));return Promise.resolve(immediate);}return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{pending.delete(id);reject(Error("Actual native lifecycle reply timeout"));},30000);pending.set(id,{session:sid,resolve,reject,timer});});}
const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),v=>v.toString(16).padStart(2,"0")).join("");
async function exactJSON(rel){const p=cfg.assets[rel];if(!p||!Number.isSafeInteger(p.bytes)||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error("Missing immutable runtime asset pin: "+rel);const url=new URL(rel,assetBase);if(url.origin!==location.origin||!url.pathname.startsWith(assetBase.pathname))throw Error("External asset path forbidden");const response=await fetch(url,{cache:"no-store",redirect:"error"});if(!response.ok)throw Error("Actual asset unavailable: "+rel);const raw=await response.arrayBuffer();if(raw.byteLength!==p.bytes||await hash(raw)!==p.sha256)throw Error("Actual asset digest mismatch: "+rel);return {json:JSON.parse(new TextDecoder().decode(raw)),bytes:raw.byteLength,sha256:p.sha256};}
async function exactMountedBytes(rel){const p=cfg.assets[rel];if(!p||!Number.isSafeInteger(p.bytes)||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error("Missing immutable mounted source asset pin: "+rel);const url=new URL(rel,assetBase);if(url.origin!==location.origin||!url.pathname.startsWith(assetBase.pathname))throw Error("External mounted source path forbidden");const r=await fetch(url,{cache:"no-store",redirect:"error"});if(!r.ok)throw Error("Actual mounted source unavailable: "+rel);const raw=await r.arrayBuffer();if(raw.byteLength!==p.bytes||await hash(raw)!==p.sha256)throw Error("Actual mounted source digest mismatch: "+rel);return raw;}
async function loadPrivateCurrentArmourSource(){
 if(cfg.private_actual_current_armour_source_opt_in!==true)return null;
 if(cfg.public!==false||cfg.backend!=="webgpu"||cfg.namespace!=="vc-three-v1"||cfg.pck_sha256!=="2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8")throw Error("HOLD actual private native armour scope");
 const q=await exactJSON("current-armour/ACTUAL-NATIVE-AND-DETACHED-PROOF.json");
 if(q.sha256!=="99f93c754148750554b75c16beccc8f150c67c863ceb608ac2b744a1d3c9d7ca"||q.json.schema!=="vc-private-current-donor-polearm-native-and-detached-proof/1"||!q.json.actual_current_native_two_faction_source||!q.json.actual_current_detached_webgpu_two_faction||q.json.public!==false||q.json.actual_official_pck_sha256!==cfg.pck_sha256)throw Error("HOLD exact actual native/detached armour proof");
 for(const [file,bytes,sha256]of [["mounted-current/rider0.glb",1492360,"2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a"],["mounted-current/rider1.glb",1255272,"26d9cf1dd0ae3024d9fcf727d8a97cc1df4560c9560ca6ea8b515a2b9577e758"]]){const p=cfg.assets[file];if(!p||p.bytes!==bytes||p.sha256!==sha256)throw Error("HOLD exact existing licensed actual role asset");}
 return {actualPrivateNativeCurrentArmourSourceScope:true,nativeSourceProofSha256:q.json.actual_native_source_receipt_sha256,public:false};
}
async function loadPrivateNativeRidgeSource(){
 if(cfg.private_actual_native_ridge_art_opt_in!==true)return null;
 if(cfg.public!==false||cfg.backend!=='webgpu'||cfg.namespace!=='vc-three-v1'||cfg.private_actual_outpost_stock_opt_in!==true)throw Error('HOLD explicit private native ridge with exact outpost authority');
 const pins=[['photo-ore-cluster_boulder_01_diff_1k.jpg',57554,'46fe73926a2cdd7f386e142c40cea3e7a6a064dccc53d4018e9b1cc238378cb4'],['photo-ore-cluster_boulder_01_nor_gl_1k.jpg',65066,'ffca4388e2fa119f68ab54016132ddc123bd72847f9075eb3d0a91245572c539'],['photo-ore-cluster_boulder_01_arm_1k.jpg',33394,'145704e511e01c93c8762dd0291f4c6e553afa42ed21cc5b2f3e6274cf8b72fc'],['meadow_photo.jpg',176486,'2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2']];
 for(const [file,bytes,sha256] of pins){const p=cfg.assets['native-ridge/'+file];if(!p||p.bytes!==bytes||p.sha256!==sha256)throw Error('HOLD exact native ridge source asset '+file);}
 return {actualPrivateCurrentRidgeScope:true,public:false,base:local('native-ridge/')};
}
async function loadPrivateOutpostSource(){
 if(cfg.private_actual_outpost_stock_opt_in!==true)return null;
 if(cfg.public!==false||cfg.backend!=='webgpu'||cfg.namespace!=='vc-three-v1')throw Error('HOLD private actual outpost scope');
 const a=await exactJSON('outpost-stock/catalog.json'),c=a.json;
 if(a.sha256!=='3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6'||c.actual_native_source_only!==true||c.actual_6_source_geometry_verified!==true||c.actual_webgpu_qualified!==false||c.actual_no_capture_world_owner_tick_or_hidden_sight_bytes!==true||c.public!==false||Object.keys(c.rows??{}).length!==6)throw Error('HOLD exact local outpost source catalog');
 for(const p of [c.source_decor_shader,...Object.values(c.rows).map(q=>q.geometry)]){const q=cfg.assets['outpost-stock/'+p.file];if(!q||q.bytes!==p.bytes||q.sha256!==p.sha256)throw Error('HOLD exact outpost asset pin '+p.file);}
 return {actualPrivateLiveOutpostScope:true,sourceCatalogSha256:a.sha256,public:false,base:local('outpost-stock/')};
}
async function loadPrivateAshSource(){
 if(cfg.private_actual_ash_live_opt_in!==true)return null;
 if(cfg.public!==false||cfg.backend!=='webgpu'||cfg.namespace!=='vc-three-v1')throw Error('HOLD actual private Ash scope');
 const [q,p]=await Promise.all([exactJSON('ash/actual-ash-source-catalog.json'),exactJSON('ash/ACTUAL-DETACHED-DAYLIGHT-PROOF.json')]),a=q.json,b=p.json;
 if(q.sha256!=='4e2e917dc4a26ea3270daa358e2e9e7488884922c49795c21eef8cc94ec00faa'||p.sha256!=='de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89'||a.actual_native_source_qualified!==true||a.public!==false||a.playable!==false||Object.keys(a.files??{}).length!==42||Object.keys(a.notices??{}).length!==22||b.private!==true||b.public!==false||b.playable!==false||b.actual_same_source_webgpu_baseline_and_daylight!==true||b.errors?.length!==0||b.denied?.length!==0||b.roles?.length!==4||!b.roles.every(r=>r.actual_light_readability_gate===true))throw Error('HOLD exact native and detached actual Ash source qualification');
 for(const [name,r]of Object.entries(a.files)){const z=cfg.assets['ash/'+name];if(r.file!==name||!z||z.sha256!==r.sha256||z.bytes!==r.bytes)throw Error('HOLD exact Ash source asset pin '+name);}
 for(const [name,r]of Object.entries(a.notices)){const z=cfg.assets['ash/notices/'+name];if(r.file!==name||!z||z.sha256!==r.sha256||z.bytes!==r.bytes)throw Error('HOLD exact Ash source notice pin '+name);}
 return {actualPrivateLiveAshScope:true,sourceCatalogSha256:q.sha256,actualDetachedProofSha256:p.sha256,public:false,base:local('ash/')};
}
async function loadPrivateMountedSources(){if(cfg.private_actual_mounted_live_opt_in!==true||cfg.public!==false||cfg.backend!=="webgpu")return null;const [horseBytes,rider0,rider1,originalLanceBytes,bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes]=await Promise.all(["horse.glb","rider0.glb","rider1.glb","original-core.glb","stable-current-site8.glb","ACTUAL-STABLE-INDEPENDENT-AUDIT.json","ACTUAL-STABLE-SEMANTIC-DEDUP.json","ACTUAL-STABLE-SOURCE-MATRIX.json"].map(n=>exactMountedBytes("mounted-current/"+n)));return{actualPrivateLiveScope:true,horseBytes,riderBytes:[rider0,rider1],originalLanceBytes,stable:{bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes}};}

const local=(rel="")=>new URL(rel,assetBase).href;
async function begin(s){const sid=s.session,generation=++startGeneration;loading=true;ownedPause=null;overlay("正在載入全新 3D 戰場…",true);log("actual-native-session",{session:sid,tick:s.tick,sequence:s.sequence,lineage:s.lineage});
 if(!navigator.gpu)throw Error("WebGPU unsupported; this candidate has no admitted fallback");
 // The first active restore publication may precede the restored pause UI.
 // Wait for the same actual native session and accepted, unconsumed title intent.
 // Native lifecycle rows are from enabled, visible, connected actual Buttons.
 const ready=await wait(()=>{const v=client.snapshot,i=openingIntent;if(generation!==startGeneration||fatal||!i?.accepted||i.consumed||!eligible(v)||v.session!==sid||v.sequence<s.sequence||v.native_viewport_recovery?.hold===true)return false;
  const one=action=>Array.isArray(v.hud.lifecycle_commands)&&v.hud.lifecycle_commands.filter(r=>r.action===action&&typeof r.token==="string"&&r.token.length).length===1;
  const paused=v.paused===true&&v.input_allowed===false&&v.hud.lifecycle_state==="paused"&&one("resume"),battle=v.paused===false&&v.input_allowed===true&&v.hud.lifecycle_state==="battle"&&one("pause");
  return paused||i.kind==="new"&&battle?{v,intent:i,mode:paused?"paused":"battle"}:false;
 },30000);
 if(openingIntent!==ready.intent||ready.intent.consumed||!ready.intent.accepted||client.snapshot.session!==sid||generation!==startGeneration||fatal)throw Error("Actual native title/lifecycle opening intent changed");
 ready.intent.consumed=true;const openingKind=ready.intent.kind;log("actual-coherent-native-opening-lifecycle",{session:sid,initial_sequence:s.sequence,initial_tick:s.tick,initial_lifecycle:s.hud.lifecycle_state,initial_paused:s.paused,initial_input_allowed:s.input_allowed,initial_tokens:s.hud.lifecycle_commands.map(r=>r.action),sequence:ready.v.sequence,tick:ready.v.tick,lifecycle:ready.mode,paused:ready.v.paused,input_allowed:ready.v.input_allowed,actual_title_intent:{...ready.intent}});
 if(ready.mode==="battle"){
  if(openingKind!=="new")throw Error("Actual cold Continue must remain natively paused");
  const beforeTick=ready.v.tick,beforeSequence=ready.v.sequence;const reply=await sendLifecycle("pause",sid);
  const paused=await wait(()=>{const v=client.snapshot;return v?.active&&v.session===sid&&v.sequence>beforeSequence&&v.tick>=beforeTick&&v.hud.lifecycle_state==="paused"&&!v.input_allowed&&v;});
  if(reply.accepted!==true||!reply.snapshot?.active||reply.snapshot.session!==sid||reply.snapshot.hud.lifecycle_state!=="paused")throw Error("Native Pause reply did not authorize owned loading pause");
  ownedPause={session:sid,generation,request_id:reply.request_id,tick:paused.tick,signature:signature(paused)};log("actual-owned-pause",{session:sid,tick:paused.tick,request_id:reply.request_id});
 }else if(ready.mode!=="paused")throw Error("Actual native opening lifecycle not supported");
 if(openingKind==="continue"&&ownedPause)throw Error("Actual cold Continue cannot own loading Pause");
 const current=client.snapshot;if(current.session!==sid||current.hud.lifecycle_state!=="paused"||current.paused!==true||current.input_allowed!==false)throw Error("Actual native scene is not paused for loading");
 const frozenSignature=signature(current),frozenTick=current.tick;
 const [c,b,a]=await Promise.all([exactJSON("assembled-catalog.json"),exactJSON("barracks/barracks-source.json"),exactJSON("barracks/independent-barracks-source-audit.json")]);
 const privateActualMountedSources=await loadPrivateMountedSources(),privateActualAshSource=await loadPrivateAshSource(),privateActualOutpostStockSource=await loadPrivateOutpostSource(),privateActualLiveRidgeSource=await loadPrivateNativeRidgeSource(),privateActualCurrentArmourSource=await loadPrivateCurrentArmourSource();
 if(cfg.private_actual_original_warden_hall_opt_in===true){const p=await exactJSON("warden/ACTUAL-DETACHED-WARDEN-PROOF.json");if(p.sha256!=="06f638a48d2f87cfea4ece114b936bae0933e1444370f73a511a7c6ea5ca2911"||p.json.actual_frozen_webgpu_pair!==true||p.json.actual_same_camera_current81!==true||p.json.public!==false||p.json.actual_candidate_triangles!==7222)throw Error("HOLD exact original Warden current art proof");const v2=await exactJSON("warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json");if(v2.sha256!=="fc345a7c5ff4d105f656524460c2b2adff04ef4a363310fa04577fc69327aa05"||v2.json.actual_same_native_packet_frozen_webgpu_pair!==true||v2.json.actual_prior_v1_pixel_exact!==true||v2.json.public!==false||v2.json.actual_candidate_triangles!==8292)throw Error("HOLD exact original Warden V2 art proof");}
 const module=await import(new URL("hosted-integrate.mjs",runtimeBase).href);const nativeCanvas=document.getElementById("canvas");
 if(generation!==startGeneration||!eligible(client.snapshot)||client.snapshot.session!==sid||signature(client.snapshot)!==frozenSignature)throw Error("Actual paused native state changed during loading");
 game=await module.openActualHostedGame({client,catalog:c.json,assetBase:local(),nativeCanvas,expectedBackend:cfg.backend,artProfile:"tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu",barracksBase:local("barracks/"),barracksManifestPin:{file:"barracks-source.json",bytes:b.bytes,sha256:b.sha256},barracksIndependentAudit:a.json,portraitBase:local("portraits/"),portraitManifestPin:{file:"command-portraits.json",bytes:cfg.assets["portraits/command-portraits.json"].bytes,sha256:cfg.assets["portraits/command-portraits.json"].sha256},tevyBase:local("tevy/"),decoderBase:local("tevy-decoders/"),terrainAssetBase:local("terrain-pbr/"),woodlandAssetBase:local("woodland/"),candidateKeepCourt:true,candidateFortifiedCourt:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateOriginalWardenHall:cfg.private_actual_original_warden_hall_opt_in===true,candidateMatureHouse:true,candidateMatureGarrison:true,candidateNativeConstructionStage:cfg.private_actual_native_construction_stage_opt_in===true,candidateNativeConstructionSourceArt:cfg.private_actual_native_construction_source_art_opt_in===true,candidateNativeConstructionProgressArt:cfg.private_actual_native_construction_progress_art_opt_in===true,candidateCompletedStorehouse:cfg.private_actual_completed_storehouse_opt_in===true,completedStorehouseBase:cfg.private_actual_completed_storehouse_opt_in===true?local("completed-storehouse/"):null,completedStorehouseManifestPin:cfg.private_actual_completed_storehouse_opt_in===true?{file:"storehouse-source-manifest.json",bytes:cfg.assets["completed-storehouse/storehouse-source-manifest.json"].bytes,sha256:cfg.assets["completed-storehouse/storehouse-source-manifest.json"].sha256}:null,nativeConstructionStagePrototypePin:{file:"actual-stage-prototypes-v2.json",bytes:cfg.assets["construction-stage/actual-stage-prototypes-v2.json"].bytes,sha256:cfg.assets["construction-stage/actual-stage-prototypes-v2.json"].sha256},nativeConstructionStageBase:local("construction-stage/"),nativeConstructionStageManifestPin:{file:"manifest.json",bytes:cfg.assets["construction-stage/manifest.json"].bytes,sha256:cfg.assets["construction-stage/manifest.json"].sha256},candidateArchitectureContact:true,drawLease,safeViewportRecovery:true,placementPreview:true,premiumCurrent:true,privateActualMountedSources,privateActualAshSource,privateActualOutpostStockSource,privateActualLiveRidgeSource,privateActualCurrentArmourSource,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:local("nonwood/"),onEvidence:e=>{if(e.kind==="scene-snapshot")latestEvidence=e;else if(e.kind==="ui-routed-request"){latestRequest=e;bounded(requests,e)}else log(e.kind,e);},onError:e=>fail(e)});gameSession=sid;
 if(client.snapshot.native_viewport_recovery?.profile!=="r268-viewport-safe-title-recovery-v1"||client.snapshot.native_viewport_recovery?.actual_viewport_disable_3d!==true)throw Error("Actual safe native viewport profile absent");
 const matched=await wait(()=>{const n=client.snapshot,d=game?.displayedSnapshot,e=game?.evidence;return n?.active&&n.session===sid&&n.tick===frozenTick&&n.hud.lifecycle_state==="paused"&&d?.session===sid&&d.sequence===n.sequence&&d.tick===n.tick&&e?.session===sid&&e.sequence===d.sequence&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&Array.isArray(e.missing)&&e.missing.length===0&&e.actual_backend===cfg.backend&&e;},150000);
 const gpu=await game.firstFrameEvidence();if(generation!==startGeneration||signature(client.snapshot)!==frozenSignature||gpu.actual_backend!=="webgpu"||gpu.actual_gpu_queue_completed!==true||gpu.device_lost||gpu.uncaptured_errors?.length!==0||!eligible(client.snapshot))throw Error("Actual new GPU frame not admitted");
 log("actual-matched-visible-frame",{session:sid,tick:frozenTick,sequence:matched.sequence,backend:gpu.actual_backend,actual_gpu_queue_completed:true});
 if(ownedPause){if(openingKind!=="new"||ownedPause.session!==sid||ownedPause.generation!==generation||ownedPause.signature!==signature(client.snapshot))throw Error("Loading pause ownership no longer exact");const before=client.snapshot;const reply=await sendLifecycle("resume",sid);const resumed=await wait(()=>{const q=client.snapshot;return q?.active&&q.session===sid&&q.sequence>before.sequence&&q.hud.lifecycle_state==="battle"&&q.input_allowed&&q;});if(reply.accepted!==true)throw Error("Actual owned Resume refused");log("actual-owned-resume",{session:sid,tick:resumed.tick,request_id:reply.request_id});ownedPause=null;}
 // Cold Continue or user-existing pause remains paused; visible console must
 // expose the actual Resume token. No automatic resume unless we own pause.
 loading=false;started=true;overlay("",false);log("actual-new-static-game-ready",{session:sid,ownedPause:false,scope:"Timber4",backend:cfg.backend});
}
async function handleSnapshot(s){if(!navigator.gpu)return;if(fatal&&s?.active){revealSafe(s);return;}if(!s?.active){if(game||loading||fatal){startGeneration++;openingIntent=null;ownedPause=null;loading=false;nativeMenuPending=false;nativeMenuSawPaused=false;nativeMenuBadge.hidden=true;try{game?.dispose()}catch(e){error(e)}game=null;gameSession=0;fatal=false;started=false;recentLifecycleReplies.clear();drawLease.preload(0);log("actual-native-inactive-return-title");}titleState();return;}
 if(!eligible(s)){fail(Error("Only actual current Timber4 is admitted in this candidate"));return;}
 if(loading)return;if(!game){try{await begin(s)}catch(e){fail(e)}return;}
 if(gameSession!==s.session){fail(Error("Actual new session must reopen from admitted title"));return;}
 // A safe held native CanvasLayer is permitted only after actual native
 // pause acknowledgement. No restored legacy battlefield or automatic Resume.
 if(game.nativeFallback&&game.nativeFallbackReady){if(!revealSafe(s)){overlay("等候安全暫停選單…",true,false);return;}}

}
// Passive, read-only actual input trace for the no-injection browser audit.
// Never dispatch, prevent, or synthesize user events. Keep only current visible actors.
function passivePointer(ev){const s=client.snapshot,d=game?.displayedSnapshot,c=game?.canvas;if(!ev.isTrusted||ev.pointerType!=="touch"||!s?.active||!d?.active||!c||ev.target!==c)return;const r=c.getBoundingClientRect(),at=cssToLogical(d.view,r,ev.clientX,ev.clientY),actors=d.actors.map(a=>({id:a.id,kind:a.kind,seat:a.seat,mode:a.mode,world:a.world,distance:Math.hypot(...worldToLogical(d.view,[a.world[0],a.world[1]+.52,a.world[2]]).map((v,i)=>v-at[i]))})).sort((a,b)=>a.distance-b.distance).slice(0,4);bounded(passive,{type:ev.type,trusted:ev.isTrusted,pointerType:ev.pointerType,point:[ev.clientX,ev.clientY],logical:at,session:s.session,sequence:s.sequence,shownSequence:d.sequence,tick:s.tick,actors,ms:Date.now()});}
document.addEventListener("pointerdown",passivePointer,true);document.addEventListener("pointerup",passivePointer,true);
Object.defineProperty(window,"ValleyCrownRenderStatus",{value:Object.freeze({read:()=>structuredClone({schema:"vc-static-current-readonly/1",started,loading,fatal,message,native:client.snapshot,displayed:game?.displayedSnapshot??null,evidence:game?.evidence??null,actualNativeFallback:game?.nativeFallback??false,safeRecoveryEvidence:game?.safeRecoveryEvidence??null,ownedPause,requests,replies,events,passive,errors,latestRequest})}),writable:false,configurable:false});
if(!navigator.gpu){fatal=true;overlay("此瀏覽器未支援 WebGPU。此測試版不會將舊引擎當成新版顯示。",true,false);drawLease.native("failed");}

})();
