import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
// R35 presentation only. Native positions, collisions, orders, economic state,
// fog and clip samples remain authoritative. No movement or cargo is invented.
import * as T from 'three/webgpu';
import {contactFootprint} from './compatibility-actor-contact-r32.mjs';
const finite=Number.isFinite,int=Number.isSafeInteger;
const pin=Object.freeze({
 'actor:worker:0':'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7',
 'actor:worker:1':'bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66',
 'actor:spear:0':'10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293',
 'actor:spear:1':'738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1',
 'actor:bow:0':'4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075',
 'actor:bow:1':'886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f'});
const moving=new Set(['Walk','Run','carry_walk','walk']);
const xyz=x=>Array.isArray(x)&&x.length===3&&x.every(finite);
const cell=x=>Array.isArray(x)&&x.length===2&&x.every(int);
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const same=(a,b)=>a.every((v,i)=>v===b[i]);
const sameLive=(a,s)=>s?.active&&isAdmittedSpacingFrame(s)&&xyz(a?.world)&&cell(a?.cell)&&finite(a.yaw)&&finite(a.hp)&&a.hp>0&&int(a.id)&&int(a.team)&&int(s.sequence)&&int(s.tick)&&int(s.session);
// Entire segment plus small body extent must be known CURRENT land, including
// the previous footprint in this new snapshot. No stale/hidden body offset.
const clearSweep=(t,last,now)=>{
 const mid=[(last[0]+now[0])*.5,(last[2]+now[2])*.5];
 const rx=.30+Math.abs(last[0]-now[0])*.5,rz=.30+Math.abs(last[2]-now[2])*.5;
 // contactFootprint is conservative, with an axis-aligned cell rectangle.
 return contactFootprint(t,mid[0],mid[1],rx,rz,0);
};
export function prepareR35Body(node,key,sha){
 if(typeof key!=='string'||!Object.hasOwn(pin,key)||pin[key]!==sha||!node||!node.getObjectByName('ReusableRole_'+key.split(':').slice(1).join('_')))return null;
 // Keep the authoritative root exactly where Godot put it. The independent
 // child group moves only the model/skeleton, not a.selection or row.node.
 // Existing child local transforms and all joint/clip names stay unchanged.
 if(!node.children.length||node.getObjectByName('vc-r35-native-body-presentation'))return null;
 const body=new T.Group();body.name='vc-r35-native-body-presentation';
 const children=node.children.slice();node.add(body);for(const child of children)body.add(child);
 return {body,prior:null,active:null,receipt:null,frames:0};
}
export function resetR35Body(row,forget=true){
 const m=row.r35Body;if(!m)return;
 m.body.position.set(0,0,0);m.active=null;if(forget)m.prior=null;
}
export function observeR35Body(row,a,s,now,onCamera,exact){
 const m=row.r35Body;if(!m)return null;
 resetR35Body(row,false);
 const v=a.visual,valid=sameLive(a,s)&&v&&typeof v.clip==='string'&&finite(v.phase)&&v.phase>=0&&finite(v.speed)&&v.speed>0&&typeof v.playing==='boolean'&&finite(now)&&exact;
 const n=valid?{id:a.id,team:a.team,kind:a.kind,session:s.session,sequence:s.sequence,tick:s.tick,world:a.world.slice(),yaw:a.yaw,phase:v.phase,clip:v.clip,playing:v.playing,paused:!!s.paused,onCamera:!!onCamera,now}:null,p=m.prior;
 m.prior=n;
 const evidence={status:'ACTUAL_R35_NATIVE_BODY_SETTLE',mode:'exact-current-anchor',source_exact:!!valid,native_root_position_unchanged:true,native_actor_hit_test_unchanged:true,native_clip_clock_unchanged:true,source_geometry_and_skin_unchanged:true,max_visual_lag_m:.28,extra_draws:0,actual_intermediate_rendered_frames:0};
 m.receipt=evidence;
 if(!p||!n||n.paused||p.paused||!n.playing||!p.playing||!n.onCamera||!p.onCamera||!moving.has(p.clip)||!moving.has(n.clip)||!sameLive(a,s)||n.session!==p.session||n.id!==p.id||n.kind!==p.kind||n.team!==p.team||n.sequence<=p.sequence||n.tick<=p.tick||n.tick-p.tick>3||n.now-p.now<8||n.now-p.now>180||Math.abs(n.world[1]-p.world[1])>1e-4||!same(row.node.position.toArray(),a.world))return evidence;
 const dx=p.world[0]-n.world[0],dz=p.world[2]-n.world[2],distance=Math.hypot(dx,dz);
 if(distance<.02||distance>.85*1.5||!clearSweep(s.terrain,p.world,n.world))return evidence;
 // Keep body no more than ⅓ cell behind its current anchor, and settle to
 // exact within one brief visual interval. No position ahead of native.
 const amplitude=Math.min(.28,distance*.55),weight=amplitude/distance,c=Math.cos(n.yaw),sn=Math.sin(n.yaw);
 const x=(c*dx-sn*dz)*weight,z=(sn*dx+c*dz)*weight,span=clamp((n.now-p.now)*.65,24,72);
 m.active={x,z,start:now,duration:span,pending:false};
 m.body.position.set(x,0,z);
 Object.assign(evidence,{mode:'adjacent-current-land-native-step',previous_native_sequence:p.sequence,current_native_sequence:n.sequence,previous_native_tick:p.tick,current_native_tick:n.tick,previous_native_world:p.world,current_native_world:n.world,observed_step_distance_m:distance,initial_body_offset_m:amplitude,convergence_ms:span,conservative_current_land_sweep:true});
 return evidence;
}
export function advanceR35Body(row,now){
 const m=row.r35Body,active=m?.active;if(!active||!finite(now))return false;
 const t=clamp((now-active.start)/active.duration,0,1);
 if(t>=1){m.body.position.set(0,0,0);m.active=null;return false;}
 const f=(1-t)*(1-t);m.body.position.set(active.x*f,0,active.z*f);active.pending=true;
 return true;
}
export function confirmR35Body(row){
 const m=row.r35Body;if(!m?.active?.pending)return false;
 m.active.pending=false;m.frames++;m.receipt.actual_intermediate_rendered_frames++;m.receipt.actual_lifetime_intermediate_rendered_frames=m.frames;return true;
}
// Hand-made small load silhouettes on the existing animated pannier. Vertex
// pigments represent bark, end-grain, flax and weathered ore; no extra actor.
const colors={bark:[0x6d4b2d,0x8c653a,0x49321d],cut:[0xd1aa6c,0xb28b51],rope:[0xc3ad78,0x7f6b45],flax:[0xa58f5a,0xbca879,0x857343],ore:[0x4e5051,0x6b6660,0x343b3c]};
export function buildR35Cargo(kind){
 if(![0,1,2].includes(kind))throw Error('HOLD R35 cargo material');
 const pos=[],rgb=[],idx=[];
 const add=(x,y,z,pigment,light=1)=>{const c=new T.Color(pigment).multiplyScalar(light),i=pos.length/3;pos.push(x,y,z);rgb.push(c.r,c.g,c.b);return i;};
 const join=(a,b)=>{for(let i=0;i<a.length-1;i++)idx.push(a[i],a[i+1],b[i],b[i],a[i+1],b[i+1]);};
 const cap=(ring,centre,reverse=false)=>{for(let i=0;i<ring.length-1;i++)idx.push(...(reverse?[ring[i+1],ring[i],centre]:[ring[i],ring[i+1],centre]));};
 const N=14;
 if(kind===1){
  // Horizontal split logs tied against the pannier face, ends visible.
  for(const [dy,dz,rad,L,k]of [[-.095,.425,.068,.50,0],[.020,.423,.070,.53,1],[.118,.412,.055,.43,2]]){
   const rings=[];
   for(const [x,f]of [[-L*.5,.87],[-L*.46,1],[-L*.12,.98],[L*.14,1.02],[L*.46,1],[L*.5,.89]]){
    const r=[];for(let i=0;i<=N;i++){const t=i/N*Math.PI*2,wiggle=1+.063*Math.sin(3*t+k)+.036*Math.cos(7*t+k*2);r.push(add(x,dy+Math.cos(t)*rad*f*wiggle,dz+Math.sin(t)*rad*f*wiggle,colors.bark[(i+k)%3],.95+.05*Math.cos(t+1)));}
    if(rings.length)join(rings.at(-1),r);rings.push(r);
   }
   for(const sign of [-1,1]){
    let prev=rings[sign===1?rings.length-1:0];
    for(const [rr,p]of [[.86,colors.cut[0]],[.56,colors.cut[1]],[.43,colors.cut[0]]]){const r=[];for(let i=0;i<=N;i++){const t=i/N*Math.PI*2;r.push(add(sign*L*.501,dy+Math.cos(t)*rad*rr,dz+Math.sin(t)*rad*rr,p));}join(prev,r);prev=r;}
    cap(prev,add(sign*L*.502,dy,dz,colors.cut[1]),sign===-1);
   }
  }
  for(const x0 of [-.14,.14]){
   const rings=[];for(const x of [x0-.018,x0+.018]){const r=[];for(let i=0;i<=N;i++){const t=i/N*Math.PI*2;r.push(add(x,-.013+Math.cos(t)*.192,.422+Math.sin(t)*.081,colors.rope[i%2],.92+.08*Math.cos(t)));}if(rings.length)join(rings[0],r);rings.push(r);}
  }
 }else{
  // Flax tied bag (food unspecified, not a fabricated grain/fruit type)
  // or darker ore-filled leather sling. Irregular rounded faceted folds.
  const bag=kind===0?colors.flax:colors.ore;
  let prev=null,first=null;
  for(const [y,rx,rz]of [[-.218,.045,.036],[-.184,.16,.09],[-.10,.244,.115],[.035,.241,.117],[.13,.186,.093],[.19,.084,.055],[.224,.043,.034],[.253,.079,.037]]){
   const r=[];for(let i=0;i<=N;i++){const t=i/N*Math.PI*2,fold=1+.05*Math.cos(5*t)+.025*Math.sin(7*t+y*30);r.push(add(Math.cos(t)*rx*fold,y,.421+Math.sin(t)*rz*fold,bag[(i+Math.floor(y*40)+30)%3],.91+.09*Math.sin(t+1)));}if(prev)join(prev,r);else first=r;prev=r;
  }
  cap(first,add(0,-.220,.421,bag[2]),true);cap(prev,add(0,.258,.421,bag[1]));
  // Belt around the gathered neck and diagonal lashing over sling.
  let earlier=null;for(const y of [.203,.235]){const r=[];for(let i=0;i<=N;i++){const t=i/N*Math.PI*2;r.push(add(Math.cos(t)*.069,y,.421+Math.sin(t)*.043,colors.rope[i%2]));}if(earlier)join(earlier,r);earlier=r;}
  if(kind===2){
   // Coarse iron ore pieces peek from the open tied sling, not a numeric
   // cargo counter. Low-sheen mixed iron stone rather than shiny ingots.
   for(const [x,y,z,R]of [[-.09,.105,.48,.066],[.055,.117,.49,.083],[-.018,.16,.477,.079]]){
    const top=add(x,y+R*.7,z,colors.ore[1]),bottom=add(x,y-R*.6,z,colors.ore[2]),rings=[];
    for(let i=0;i<7;i++){const t=i/7*Math.PI*2,rr=R*(.82+.15*Math.sin(i*2.1));rings.push(add(x+Math.cos(t)*rr,y+.013*Math.sin(i*1.2),z+Math.sin(t)*rr,colors.ore[i%3]));}
    rings.push(rings[0]);cap(rings,top);cap(rings,bottom,true);
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 return {geometry:g,triangles:idx.length/3};
}
export function createR35CargoSupport(){
 const cache=new Map();
 const get=kind=>{if(cache.has(kind))return cache.get(kind);const q=buildR35Cargo(kind),mat=new T.MeshStandardMaterial({name:'VC_R35_VISIBLE_NATIVE_CARGO_'+kind,vertexColors:true,roughness:kind===2?.93:.98,metalness:kind===2?.06:0,side:T.DoubleSide});
 const x={...q,material:mat};cache.set(kind,x);return x;};
 function sync(row,a,s,onCamera,exact){
  const existing=row.r35Cargo;if(existing)existing.visible=false;
  const key=row.template?.key,sha=row.template?.sha256;
  if(!sameLive(a,s)||!row.node||!exact||!onCamera||a.kind!=='worker'||a.seat!==s.seat||a.team!==Number(key?.at(-1))||!/^actor:worker:[01]$/.test(key)||pin[key]!==sha||a.has_cargo!==true||!int(a.cargo_amount)||a.cargo_amount<=0||!int(a.cargo_material)||a.cargo_material<0||a.cargo_material>2||!contactFootprint(s.terrain,a.world[0],a.world[2],.20,.20,0))return null;
  const pack=row.node.getObjectByName('RoundedWovenWorkPack');
  if(!pack?.isMesh||pack.isSkinnedMesh||pack.parent?.name!=='Chest'||!pack.parent?.isBone||pack.material?.name!=='VC_R17_WOVEN_NATIVE_PACK'||!pack.parent.parent)return null;
  const asset=get(a.cargo_material);
  const mesh=existing??new T.Mesh(asset.geometry,asset.material);
  if(!existing){mesh.name='vc-r35-native-visible-cargo';mesh.receiveShadow=true;mesh.castShadow=true;pack.add(mesh);row.r35Cargo=mesh;}
  mesh.geometry=asset.geometry;mesh.material=asset.material;mesh.visible=true;
  return {status:'ACTUAL_R35_OWN_NATIVE_CARGO_MODEL',actor_id:a.id,material:a.cargo_material,amount:a.cargo_amount,native_sequence:s.sequence,source_world:a.world.slice(),actual_source_role_sha256:sha,actual_rig_parent:pack.parent.name,triangle_count:asset.triangles,single_reusable_mesh:true,quantity_not_inferred_from_art:true,source_pack_unchanged:true,extra_draws:1,simulation_mutated:false};
 }
 return {sync,clear(row){if(row.r35Cargo)row.r35Cargo.visible=false;},dispose(){for(const x of cache.values()){x.geometry.dispose();x.material.dispose();}cache.clear();}};
}
