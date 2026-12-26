// Source-only v2 contract for richer authored construction art. Exact 717 v1 stays unchanged.
// The observed own-stage donor arrays become reusable new visual art for ally/enemy.
// No claim of equivalence to native ally/enemy BoxMesh or to other own native scene instances.
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
import {stageSHA256} from './native-construction-stage-contract.mjs';
const CK=(ok,msg)=>{if(!ok)throw Error('HOLD actual native construction source art v2 '+msg)};
const HEX=/^[a-f0-9]{64}$/,BASIS=[[1,0,0],[0,1,0],[0,0,1]],KINDS=['barracks'];
const SOURCE='e33037c8eeeb2a118b55edbd38b82c8418884d0d',SOIL='fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb';
const NAMES=['WeatheredOccupiedEarth','StakesAndCarpentry','DressedStoneStock'],FAMILIES=['soil','boards','ashlar'];
const TEX=['res://art/civic/civic_earth.png','res://art/settlement/barracks_boards.jpg','res://art/settlement/barracks_ashlar.jpg'];
const COLORS=[null,[169/255,154/255,128/255,1],[197/255,187/255,166/255,1]];
const BOX={housing:[2.2,.19,1.8],barracks:[3.08,.19,1.84],stable:[3.68,.19,2.42],market:[2.7,.19,2],storehouse:[2.9,.19,2.9]};
const PROTOTYPE_SHA={barracks:'c1e7462d2b5c3eb2326a48655bbfed4eb95be6168fc8c97beb2271146315ff74'};
const near=(a,b,e=1e-5)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=e,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),finite=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite),integers=(a,n)=>finite(a,n)&&a.every(Number.isSafeInteger),hashText=x=>stageSHA256(new TextEncoder().encode(x));
const same=(a,b,e=1e-5)=>finite(a,b.length)&&a.every((x,i)=>near(x,b[i],e));
const sortedOffsets=(fp,cell)=>fp.map(c=>[c[0]-cell[0],c[1]-cell[1]]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
function slotDecode(row,k){const arity=[0,1].includes(k)?3:k===4?2:1;CK(row.slot===k&&row.arity===arity&&Number.isSafeInteger(row.count)&&row.count>0&&row.count<=20000&&row.encoding===(k===12?'u32le':'f32le')&&row.bytes===row.count*arity*4&&HEX.test(row.sha256)&&typeof row.b64==='string'&&row.b64.length===4*Math.ceil(row.bytes/3)&&/^[A-Za-z0-9+/]+={0,2}$/.test(row.b64),'slot framing');const raw=Uint8Array.from(atob(row.b64),x=>x.charCodeAt(0));CK(raw.length===row.bytes&&stageSHA256(raw)===row.sha256,'slot byte identity');const view=new DataView(raw.buffer),out=k===12?new Uint32Array(row.count):new Float32Array(row.count*arity);for(let i=0;i<out.length;i++){out[i]=k===12?view.getUint32(i*4,true):view.getFloat32(i*4,true);CK(Number.isFinite(out[i]),'nonfinite source');}return out;}
export function decodeStageArtPrototypes(raw){
 CK(raw instanceof Uint8Array&&raw.length===75471&&stageSHA256(raw)==='98896c539987a29f37c05f71b813948712859b1f8367c435f7e1d508f05a576a','immutable actual square2 paid native prototype bytes');
 const j=JSON.parse(new TextDecoder().decode(raw));CK(j.schema==='vc-native-square2-paid-barracks-source-art-prototype/1'&&j.actual_native_pck_sha256==='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'&&j.actual_native_bridge_source_sha256==='8702fb894ae38ea32fab4f704bc96e567ae841421ffea880d35c862339b72e92'&&j.actual_native_receipt_sha256==='ea160e47697fee17e243c3933d45a7b913d3658fa3f5817d9720d9b34d3295a7'&&j.actual_native_geometry_sha256==='b9e46a6e61489f9595de86290141382257303170982201d296d3db9e0b56e86e'&&j.actual_source_factory_git_blob===SOURCE&&j.actual_exact_native_role_mask===true&&j.actual_gpu_pending===true&&j.public===false&&eq(j.rows.map(q=>q.kind),KINDS),'actual native count2 donor/manifest scope');
 const out=new Map();
 for(const row of j.rows){
  const count=21,tri=[count*4,288,72],vertices=[count*12,576,144];
  CK(row.mask_offsets.length===count&&row.mask_offsets.every(c=>integers(c,2))&&new Set(row.mask_offsets.map(c=>c.join(','))).size===count&&row.source_geometry_sha256===PROTOTYPE_SHA[row.kind]&&HEX.test(row.source_stage_row_sha256)&&row.source_triangles===tri.reduce((a,b)=>a+b,0)&&row.layers.length===3,'exact observed role source');
  const words=[],layers=[];
  for(let i=0;i<3;i++){
   const l=row.layers[i],mat=l.material;CK(l.name===NAMES[i]&&l.triangles===tri[i]&&l.shadow===false&&mat.family===FAMILIES[i]&&mat.source_texture===TEX[i],'exact source material/layer');
   if(i===0)CK(mat.shader_sha256===SOIL&&mat.halted===false,'source nonhalted soil');else CK(same(mat.srgb,COLORS[i],1e-6)&&near(mat.roughness,.96,1e-6)&&near(mat.metallic_specular,.04,1e-6),'source tint/PBR');
   const keys=i===0?[0,1,2,4]:[0,1,2,4,12];CK(l.slots.length===keys.length,'source slots');const ar=new Map();
   for(let k=0;k<keys.length;k++){const slot=l.slots[k];ar.set(keys[k],slotDecode(slot,keys[k]));words.push(l.name+':'+keys[k]+':'+slot.sha256);}
   const pos=ar.get(0),norm=ar.get(1),tan=ar.get(2),uv=ar.get(4),n=pos.length/3,ix=ar.get(12)??Uint32Array.from({length:n},(_,v)=>v);
   CK(n===vertices[i]&&norm.length===n*3&&tan.length===n*4&&uv.length===n*2&&ix.length===tri[i]*3&&ix.every(v=>v<n),'source measured geometry arrays');
   const flip=new Uint32Array(ix.length);
   for(let a=0;a<ix.length;a+=3){const k=[ix[a],ix[a+1],ix[a+2]],P=k.map(v=>[pos[v*3],pos[v*3+1],pos[v*3+2]]),[A,B,C]=P,u=B.map((v,h)=>v-A[h]),v=C.map((x,h)=>x-A[h]),cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];CK(cross.reduce((s,x,h)=>s+x*norm[k[0]*3+h],0)<0,'source native clockwise triangles');flip.set([k[0],k[2],k[1]],a);}
   layers.push({name:l.name,triangles:l.triangles,material:mat,pos,norm,tan,uv,indices:flip});
  }
  CK(hashText(words.join('|'))===row.source_geometry_sha256,'source geometry identity');
  out.set(row.kind,{kind:row.kind,mask_offsets:row.mask_offsets,source_geometry_sha256:row.source_geometry_sha256,source_stage_row_sha256:row.source_stage_row_sha256,source_triangles:row.source_triangles,layers});
 }
 return out;
}
// q is compact native opt-in metadata from actual scene graph (never constructed in JS).
export function sourceArtInstance(s,a,prototypes,prior=null){
 const t=s?.terrain,q=a?.construction_art_pose,p=prototypes.get(a?.kind);
 CK(s?.active&&s.lineage===3&&s.seat===0&&t&&!t.hex&&t.radius===98&&t.width===197&&near(t.cell_m,.85,1e-6)&&p&&a.done===false&&Number.isSafeInteger(a.id)&&a.id>=0&&Number.isSafeInteger(a.owner)&&a.owner===0&&a.team===0&&a.kind==='barracks'&&integers(a.cell,2)&&finite(a.world,3),'exact current native site scope');
 CK(q?.schema==='vc-current-native-site-construction-presentation/2'&&q.actual_kind===a.kind&&q.actual_owner===a.owner&&q.actual_team===a.team&&q.site_id===a.id&&q.legacy_pad===false&&q.source_factory_git_blob===SOURCE&&finite(q.origin,3)&&eq(q.basis,BASIS)&&same(q.origin,[a.world[0],a.world[1]+.095,a.world[2]])&&near(a.world[0],a.cell[0]*.85)&&near(a.world[2],a.cell[1]*.85),'actual current native pose/identity');
 CK(Array.isArray(a.footprint)&&a.footprint.every(c=>integers(c,2))&&q.native_footprint_cells===a.footprint.length&&eq(sortedOffsets(a.footprint,a.cell),p.mask_offsets),'exact actual observed role mask');const mask=authorizedMask(t,a.footprint);
 CK(a.owner===s.seat&&q.form==='own_native_stage'&&q.native_halted===false&&q.native_mesh_class==='null'&&eq(q.native_layer_triangles,p.layers.map(l=>l.triangles)),'actual square2 owned nonhalted paid native stage');
 const instanceKey=JSON.stringify([s.session,a.id,a.footprint,q]),cached=prior?.prototype===p&&prior.instanceKey===instanceKey;
 if(!cached)for(const l of p.layers){const pos=l.pos,ix=l.indices;for(let i=0;i<ix.length;i+=3){const tri=[ix[i],ix[i+1],ix[i+2]].map(k=>[pos[k*3]+q.origin[0],pos[k*3+2]+q.origin[2]]);CK(triangleSupported(t,mask,tri),'actual new source-art triangle outside complete current native mask');}}
 return {prototype:p,origin:q.origin.slice(),instanceKey,evidence:{actual_cached_triangle_support_reused:cached,actual_native_role:a.kind,actual_native_owner:a.owner,actual_native_team:a.team,actual_native_form:q.form,actual_native_footprint_cells:mask.size,actual_native_halted:q.native_halted,actual_reusable_source_geometry_sha256:p.source_geometry_sha256,actual_reusable_source_row_sha256:p.source_stage_row_sha256,actual_source_triangles:p.source_triangles,source_art_not_native_box_equivalent:true,actual_render_pending:true,material_render_equivalence:false}};
}
