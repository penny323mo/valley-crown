/** Exact current owned native outpost marker source pilot. No old fallback,
 * guessed map/stock, or partial full-geometry visibility. */
import * as T from 'three/webgpu';
import {attribute,positionWorld,vec2,vec3,float,dot,mix,step,smoothstep,fwidth} from 'three/tsl';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
import {validateCurrentOutpostStockPresentation} from './current-outpost-stock-authority.mjs';
const F=(x,m)=>{if(!x)throw Error('HOLD actual owned outpost source '+m)};
const H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
const CATALOG='3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6';
const RECEIPT='d4248b11f5668b5b0775f7426a8877b42667c93e97a0d3c49728d2484002cdf9';
const SHADER='bc5ba52e0414ef0aec780670fbf87161fb2057ec30ccfd6e2858d539019b23bc';
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),keys=c=>c.map(x=>x.join(',')).sort(),scope=s=>s?.active&&s.lineage===3&&s.seat===0&&s.terrain?.hex===false&&s.terrain.radius===128&&s.terrain.width===257;
const worldMatrixMatches=(actual,expected)=>actual?.isMatrix4&&expected?.isMatrix4&&actual.elements.length===16&&expected.elements.length===16&&actual.elements.every((x,i)=>Number.isFinite(x)&&Number.isFinite(expected.elements[i])&&Math.abs(x-expected.elements[i])<=1e-9);
const current=(t,c)=>{const i=(c[1]+t.radius)*t.width+c[0]+t.radius;return Math.max(...c.map(Math.abs))<t.radius&&!!t.current[i]&&!!t.explored[i]&&[1,2,3].includes(t.known[i]);};
function near(v,p){const [,,w,h]=v.logical_rect,d=p.map((x,i)=>x-v.position[i]),dot=b=>b.reduce((a,x,i)=>a+x*d[i],0),ratio=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;return Math.abs(dot(v.basis[0]))<=height*ratio/2+3&&Math.abs(dot(v.basis[1]))<=height/2+3;}
const lin=c=>mix(c.div(12.92),c.add(.055).div(1.055).pow(2.4),step(vec3(.04045),c));
// Exact source decor branch color equations; no terrain-only or remembered
// fog shader branch, since render admission requires complete current support.
function hash(p){const a=vec3(p.x,p.y,p.x).mul(.1031).fract(),q=a.add(dot(a,a.yzx.add(33.33)));return q.x.add(q.y).mul(q.z).fract();}
function rolling(p){const cell=p.floor(),f0=p.fract(),f=f0.mul(f0).mul(vec2(3).sub(f0.mul(2)));return mix(mix(hash(cell),hash(cell.add(vec2(1,0))),f.x),mix(hash(cell.add(vec2(0,1))),hash(cell.add(vec2(1,1))),f.x),f.y);}
function makeMaterial(row){
 const d=row.material,c=attribute('color','vec4').rgb;
 if(row.kind===1){F(d.family==='native-decor-current-only'&&d.source_shader_sha256===SHADER&&d.native_cull_disabled&&d.native_specular_disabled&&!d.actual_dynamic_sight_bytes_in_assets,'exact native decor source material');const p=positionWorld.xz,grain=fwidth(p).length(),mid=rolling(p.mul(.73)).sub(.5),fine=rolling(p.mul(2.6)).sub(.5).mul(float(1).sub(smoothstep(.18,.68,grain))),broad=rolling(p.mul(.17)).sub(.5);
 const m=new T.MeshPhysicalNodeMaterial({name:'ACTUAL_NATIVE_OUTPOST_WOOD',side:T.DoubleSide,transparent:false,vertexColors:false});m.colorNode=lin(c.mul(float(1).add(broad.mul(.16)).add(mid.mul(.086)).add(fine.mul(.064))).max(0));m.roughnessNode=float(.95);m.metalnessNode=float(0);m.specularIntensityNode=float(0);return m;
 }
 F(d.family==='native-standard-vertex-color'&&Math.abs(d.roughness-.94)<1e-5&&d.metallic===0&&Math.abs(d.metallic_specular-.10)<1e-5&&d.vertex_color_is_srgb===false&&d.cull_mode===0,'exact native linear vertex-color source');
 const m=new T.MeshPhysicalNodeMaterial({name:row.kind===0?'ACTUAL_NATIVE_OUTPOST_BERRY':'ACTUAL_NATIVE_OUTPOST_IRON',side:T.FrontSide,transparent:false,vertexColors:false});m.colorNode=c;m.roughnessNode=float(d.roughness);m.metalnessNode=float(0);m.specularIntensityNode=float(4*d.metallic_specular*d.metallic_specular);return m;
}
export async function createCurrentOutpostStockPilot({renderer,entityGroup,base,enabled=false,matureArt=null}){
 F(enabled===true&&renderer?.backend?.isWebGPUBackend===true&&entityGroup?.isGroup,'private explicit actual WebGPU source');F(matureArt===null||matureArt?.actualRoleSpecificMatureOutpost===true,'explicit role-specific mature source only');
 const url=new URL(base,location.href);F(url.origin===location.origin&&url.pathname.endsWith('/'),'exact same-origin source root');
 async function bytes(n,h,size){F(typeof n==='string'&&!n.includes('/')&&!n.includes('..')&&/^[a-f0-9]{64}$/.test(h),'safe immutable asset name');const r=await fetch(new URL(n,url),{cache:'no-store',redirect:'error'});F(r.ok,'source asset response '+n);const b=await r.arrayBuffer();F(b.byteLength===size&&await H(b)===h,'source asset exact '+n);return b;}
 const catalog=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(await bytes('catalog.json',CATALOG,17782)));
 F(catalog.schema==='vc-r281-actual-outpost-stock-source-catalog/1'&&catalog.actual_native_source_only&&catalog.actual_6_source_geometry_verified&&!catalog.actual_webgpu_qualified&&catalog.actual_no_capture_world_owner_tick_or_hidden_sight_bytes&&catalog.actual_native_receipt_sha256===RECEIPT&&!catalog.public&&eq(Object.keys(catalog.rows).sort(),['40','43','44','46','47','48']),'six actual local source closure');
 F(catalog.source_decor_shader.sha256===SHADER);await bytes(catalog.source_decor_shader.file,SHADER,catalog.source_decor_shader.bytes);
 const source=new Map(),group=new T.Group();group.name='ACTUAL_CURRENT_OUTPOST_ATTACHMENTS';entityGroup.add(group);
 const sizes={position:3,normal:3,color:4,tangent:4,index:1};
 for(const [id,row] of Object.entries(catalog.rows)){
  F(row.id===+id&&row.source_art_only&&[0,1,2].includes(row.kind)&&row.triangles===[330,1340,126][row.kind]&&row.source_index_convention==='godot_clockwise'&&row.source_local_matrix.length===16&&row.source_local_matrix.every(Number.isFinite)&&row.native_cast_shadow===(row.kind===1?0:1)&&row.source_support_relative_cells.length===(row.kind===1?5:8)&&eq(Object.keys(row.streams).sort(),Object.keys(sizes).sort()),'actual source row '+id);
  const b=await bytes(row.geometry.file,row.geometry.sha256,row.geometry.bytes),a={},ranges=[];
  for(const[k,x]of Object.entries(row.streams)){F(x.components===sizes[k]&&x.count===(k==='index'?row.triangles*3:row.vertices)&&x.offset%4===0&&x.bytes===x.count*x.components*4&&x.offset>=0&&x.offset+x.bytes<=b.byteLength,'actual stream dimensions');const v=b.slice(x.offset,x.offset+x.bytes);F(await H(v)===x.sha256,'source stream SHA');ranges.push([x.offset,x.offset+x.bytes]);const d=new DataView(v);a[k]=k==='index'?Int32Array.from({length:x.count},(_,i)=>d.getInt32(i*4,true)):Float32Array.from({length:x.count*x.components},(_,i)=>d.getFloat32(i*4,true));F(a[k].every(Number.isFinite),'finite source stream');}
  let off=0;for(const [lo,hi]of ranges.sort((a,b)=>a[0]-b[0])){F(lo===off,'source partition');off=hi;}F(off===b.byteLength&&a.index.every(x=>x>=0&&x<row.vertices),'source geometry closure');
  const geo=new T.BufferGeometry();for(const [k,x] of Object.entries(a))if(k!=='index')geo.setAttribute(k,new T.BufferAttribute(x,sizes[k]));const ix=new Uint32Array(a.index.length);for(let i=0;i<ix.length;i+=3){ix[i]=a.index[i];ix[i+1]=a.index[i+2];ix[i+2]=a.index[i+1];}geo.setIndex(new T.BufferAttribute(ix,1));geo.computeBoundingBox();geo.computeBoundingSphere();
  source.set(+id,{row,geo,material:makeMaterial(row)});
 }
 const mounted=new Map(),decisions=new Map();let session=null,sequence=-1,evidence=null,disposed=false;
 const drop=id=>{const x=mounted.get(id);if(x){x.node.removeFromParent();mounted.delete(id);}};
 function reset(){for(const id of [...mounted.keys()])drop(id);decisions.clear();session=null;sequence=-1;evidence=null;group.visible=false;}
 function sync(s){
  F(!disposed,'pilot not disposed');if(!scope(s)){reset();return {status:'HOLD_ACTUAL_OUTPOST_SCOPE',rendered:[],withheld:[],missing:[],public:false};}
  if(s.session!==session){reset();session=s.session;}if(s.sequence<=sequence)return evidence;sequence=s.sequence;decisions.clear();group.visible=true;
  let a;try{a=validateCurrentOutpostStockPresentation(s,true);}catch(e){reset();return{status:'HOLD_ACTUAL_OUTPOST_AUTHORITY',rendered:[],withheld:[],missing:[{id:'outpost-authority',reason:String(e)}],public:false};}
  const rendered=[],withheld=[],missing=[],keep=new Set();
  for(const r of a.rows){const id='stock:'+r.id,raw=s.stocks.find(x=>x.id===r.id),src=source.get(r.id),isNear=near(s.view,raw.world);
   if(r.state==='native_neutral_hidden'||r.state==='native_owned_current_partial'){drop(id);const w={id,state:r.state,actualNativeMarkerVisible:r.native_marker_visible,actualFullSupportCurrent:r.actual_support_full_current,actualCurrentCells:r.actual_current_support_cells.length,actualSupportCells:r.actual_support_cell_count,actualNoFallback:true};withheld.push(w);decisions.set(id,{handled:true,withheld:w});continue;}
   if(!isNear){drop(id);const w={id,state:'actual_full_current_offcamera',actualFullSupportCurrent:true,actualNoFallback:true};withheld.push(w);decisions.set(id,{handled:true,withheld:w});continue;}
   if(!src){drop(id);const m={id,kind:'actual-outpost-owned-source',reason:'actual full-current owned attachment source not yet acquired'};missing.push(m);decisions.set(id,{handled:true,missing:m});continue;}
   try{
    F(src.row.kind===r.kind&&src.row.scale.every((x,i)=>Math.abs(x-r.native_root_scale[i])<1e-5),'actual source native role/scale');
    const cells=src.row.source_support_relative_cells.map(c=>[r.cell[0]+c[0],r.cell[1]+c[1]]);F(eq(keys(cells),keys(r.actual_current_support_cells))&&cells.length===r.actual_support_cell_count&&cells.every(c=>current(s.terrain,c)),'actual native exact source support');
    const sig=JSON.stringify([s.session,r.kind,r.cell,raw.world,r.native_root_scale]);let m=mounted.get(id);
    if(m&&m.sig!==sig){drop(id);m=null;}
    if(!m){
     const mask=authorizedMask(s.terrain,cells),node=new T.Group();node.position.fromArray(raw.world);node.scale.fromArray(r.native_root_scale);node.name='ACTUAL_OUTPOST_'+r.id;node.updateMatrixWorld(true);
     const L=new T.Matrix4().fromArray(src.row.source_local_matrix),M=new T.Matrix4().multiplyMatrices(node.matrixWorld,L),pos=src.geo.getAttribute('position'),ix=src.geo.index;
     for(let k=0;k<ix.count;k+=3){const tri=[0,1,2].map(i=>new T.Vector3().fromBufferAttribute(pos,ix.getX(k+i)).applyMatrix4(M));F(triangleSupported(s.terrain,mask,tri.map(x=>[x.x,x.z])),'actual complete source physical SAT');}
     if(matureArt){const candidate=matureArt.instantiate(s,r,raw),n=candidate.root;n.name='ACTUAL_OUTPOST_'+r.id;group.add(n);group.updateWorldMatrix(true,false);if(!candidate.validateMounted()){n.removeFromParent();throw Error('HOLD actual mature candidate matrix mismatch after attachment');}m={node:n,sig,mature:candidate};}
     else {const mesh=new T.Mesh(src.geo,src.material);mesh.name=src.row.source_name;mesh.matrixAutoUpdate=false;mesh.matrix.copy(L);mesh.matrixWorldNeedsUpdate=true;mesh.castShadow=src.row.native_cast_shadow===1;mesh.receiveShadow=true;node.add(mesh);node.updateMatrixWorld(true);F(worldMatrixMatches(mesh.matrixWorld,M),'actual source Mesh matrix finite/equal exact native SAT before attachment');group.add(node);group.updateWorldMatrix(true,false);node.updateMatrixWorld(true);if(!worldMatrixMatches(mesh.matrixWorld,M)){node.removeFromParent();throw Error('HOLD actual source Mesh world transform differs from native SAT after attachment');}m={node,sig,mesh,expectedWorld:M.clone()};}
     mounted.set(id,m);
    }
    group.updateWorldMatrix(true,false);m.node.updateMatrixWorld(true);F(m.mature?m.mature.validateMounted():worldMatrixMatches(m.mesh.matrixWorld,m.expectedWorld),'actual reused source Mesh world transform remains finite and exact original/candidate SAT');
    keep.add(id);const fact={id,kind:r.kind,owner:r.owner,left:r.left,actualMeshWorldTransformFinite:true,...(m.mature?{actualMatureOutpostArt:m.mature.evidence,actualCandidateMeshWorldMatchesOwnPhysicalSAT:true,actualCandidateMeshWorldMatrices:m.mature.proof.matrices.map(q=>({name:q.mesh.name,matrix:q.mesh.matrixWorld.toArray()})),actualNativeSourceTriangles:src.row.triangles}:{actualMeshWorldMatchesNativeSAT:true,actualMeshWorldMatrix:m.mesh.matrixWorld.toArray()}),actualSourceGeometrySha256:src.row.geometry.sha256,actualBodyTriangles:m.mature?m.mature.evidence.actualSourceTriangles:src.row.triangles,actualSupportCells:cells.length,actualFullSupportCurrent:true,actualSourcePhysicalSAT:true,actualNativeCastShadow:src.row.native_cast_shadow===1,actualNoFallback:true};rendered.push(fact);decisions.set(id,{handled:true,rendered:fact});
   }catch(e){drop(id);const m={id,kind:'actual-outpost-owned-source',reason:String(e)};missing.push(m);decisions.set(id,{handled:true,missing:m});}
  }
  for(const id of [...mounted.keys()])if(!keep.has(id))drop(id);
  evidence={status:missing.length?'HOLD_ACTUAL_OUTPOST_SOURCE':'PRIVATE_ACTUAL_CURRENT_OUTPOST_SOURCE',rendered,withheld,missing,actualMountedIds:[...mounted.keys()],actualNoFallback:true,public:false};return evidence;
 }
 return {sync,classify(a){return decisions.get('stock:'+a.id)??null;},reset,dispose(){if(disposed)return;reset();group.removeFromParent();for(const x of source.values()){x.geo.dispose();x.material.dispose();}matureArt?.dispose();disposed=true;}};
}
