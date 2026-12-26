import {MAPS,cellIndex,physicalCenter} from './actual-topology.mjs';
import {authorizedMask,aabbSupported,rotateAxial} from './actual-footprint-fit.mjs';
import * as T from 'three/webgpu';
import {texture,normalWorldGeometry,dot,vec3,float} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const P={pine:['scots-pine-lod2.glb',317720,'56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b',1942,[[-4.46623420715332,-.15000000596046448,-5.837009059748724],[6.324289798736572,20.800319230701646,4.828376876673773]],3],spruce:['norway-spruce-lod2.glb',507592,'2dbb026f880470e94924e9eb99acba144a7486ecc27908487235a1558b91285f',2520,[[-5.2835910783091915,-.15000000596046448,-4.417302390150654],[4.71921806195177,20.122289657592773,5.548733969740498]],2],beech:['european-beech-lod2.glb',450368,'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00',5708,[[-6.452722309848433,-.20000000298023224,-7.259529873475451],[7.825581311008101,24.62909507751465,8.206341549500841]],3]};
const D={'basis_transcoder.js':[57529,'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1'],'basis_transcoder.wasm':[527333,'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a'],'meshopt_decoder.module.js':[28989,'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47']};
// Exact decoded alpha-visible source albedo. The only altered families are
// thin alpha-masked leaf cards; source bark, geometry, shadows remain unchanged.
// Bounded daylight transmission approximation, not true volumetric GI.
const LEAF={
 pine_needles_lod2:{ambient:.34,directional:.48,linearMean:.06889799031187832,decoded:'3ab7f9dfb93f79e183e722f05d61f42aee6fe2242c8583cf91d7f8a575c5041a'},
 spruce_needles_lod2:{ambient:.43,directional:.56,linearMean:.04221441754303646,decoded:'9fb3caa7c512aaec6ac4af5aa57af12a98c8a75514e9041afe0db02d5e6cacd1'},
 beech_leaves_lod2:{ambient:.28,directional:.39,linearMean:.08664476798558733,decoded:'a79b6f095eee242382648f78644a7e811786c9d183dbee8539e978bf56a401cc'}
};
function portThinLeaf(m,cache,proof){
 if(m.alphaTest<=0)return m;
 const p=LEAF[m.name];ck(p&&m.isMeshStandardMaterial&&!m.transparent&&m.side===T.DoubleSide&&Math.abs(m.alphaTest-.5)<1e-5&&m.map&&m.normalMap&&m.map.channel===0&&m.map.colorSpace===T.SRGBColorSpace&&m.normalMap.colorSpace===T.NoColorSpace&&!m.emissiveMap&&m.emissive.r===0&&m.emissive.g===0&&m.emissive.b===0,'exact original leaf PBR family');
 if(cache.has(m))return cache.get(m);
 const leaf=new T.MeshStandardNodeMaterial({name:m.name,color:m.color.clone(),map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughness:m.roughness,roughnessMap:m.roughnessMap,metalness:m.metalness,metalnessMap:m.metalnessMap,aoMap:m.aoMap,aoMapIntensity:m.aoMapIntensity,alphaMap:m.alphaMap,alphaTest:m.alphaTest,opacity:m.opacity,side:m.side,transparent:m.transparent,depthWrite:m.depthWrite,depthTest:m.depthTest,vertexColors:m.vertexColors,premultipliedAlpha:m.premultipliedAlpha,alphaToCoverage:m.alphaToCoverage,toneMapped:m.toneMapped});
 // Original fixed live daylight = normalized (-28,0,19) at 42 degrees.
 // Original albedo retained for ordinary diffuse/alpha; bounded source-color
 // transport through either face of the thin leaf, including shadowed cards.
 const daylight=vec3(-.6149343399471349,.6691306063588582,.41727687353555576);
 const incidence=dot(normalWorldGeometry,daylight).abs().clamp(0,1),scatter=float(p.ambient).add(incidence.mul(p.directional));
 leaf.emissiveNode=texture(m.map).rgb.mul(vec3(m.color.r,m.color.g,m.color.b)).mul(scatter).mul(vec3(1.00,1.03,.84));
 ck(leaf.map===m.map&&leaf.normalMap===m.normalMap&&leaf.alphaTest===m.alphaTest&&leaf.side===m.side&&leaf.normalScale.equals(m.normalScale),'leaf source PBR opacity/normal preserved');
 cache.set(m,leaf);proof.push({family:m.name,source_decoded_rgba_sha256:p.decoded,actual_source_alpha_visible_linear_luma:p.linearMean,alpha_test:m.alphaTest,original_source_albedo:true,original_source_normal:true,original_source_alpha:true,thin_transmission_ambient:p.ambient,thin_transmission_directional:p.directional,maximum_scatter:p.ambient+p.directional});return leaf;
}
const MAX=24,key=(x,z)=>`${x},${z}`,int=Number.isSafeInteger,ck=(v,m)=>{if(!v)throw Error(m)},same=(a,b,e=1e-5)=>a?.length===b?.length&&a?.every((n,i)=>Number.isFinite(n)&&Math.abs(n-b[i])<=e),sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exactly(u,n,h){ck(u.origin===location.origin,'external asset');const r=await fetch(u,{cache:'no-store'});ck(r.ok,'asset HTTP');const b=await r.arrayBuffer();ck(b.byteLength===n&&await sha(b)===h,'exact source bytes');return b;}
function current(t,c){if(!Array.isArray(c)||c.length!==2||!c.every(int))return false;const i=cellIndex(t,...c);return i>=0&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);}
function cameraNear(v,p){const[,,w,h]=v.logical_rect,d=p.map((a,i)=>a-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0),ratio=w/h,high=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;return Math.abs(dot(v.basis[0]))<=high*ratio/2+5&&Math.abs(dot(v.basis[1]))<=high/2+5;}
function maskFits(b,mask,m){if(b.isEmpty())return false;const e=1e-5;for(let z=Math.ceil(b.min.z/m-.5-e);z<=Math.floor(b.max.z/m+.5+e);z++)for(let x=Math.ceil(b.min.x/m-.5-e);x<=Math.floor(b.max.x/m+.5+e);x++)if(!mask.has(key(x,z)))return false;return true;}
function turn(x,z,q){for(let i=0;i<q;i++)[x,z]=[-z,x];return[x,z]}
export async function createCurrentWoodsPilot({renderer,entityGroup,assetBase,decoderBase,mapCount=4,composition="prior-count"}){
 ck(["prior-count","mature-five-canopy"].includes(composition),"explicit count composition");const mature=composition==="mature-five-canopy", CAP=MAX*(mature?5:3);
 ck(MAPS[mapCount],'exact explicit map count');
 ck(renderer.backend?.isWebGPUBackend===true||renderer.backend?.isWebGLBackend===true,'actual Three backend');const ab=new URL(assetBase,location.href),db=new URL(decoderBase,location.href);ck(ab.pathname.endsWith('/')&&db.pathname.endsWith('/'),'local directories');for(const[f,p]of Object.entries(D))await exactly(new URL(f,db),...p);await MeshoptDecoder.ready;const ktx=new KTX2Loader().setTranscoderPath(db.href).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),proto=new Map(),leafCache=new Map(),leafProof=[];
 for(const[kind,p]of Object.entries(P)){const model=(await loader.parseAsync(await exactly(new URL(p[0],ab),p[1],p[2]),'./')).scene;model.updateMatrixWorld(true);const b=new T.Box3().setFromObject(model,true);ck(same(b.min.toArray(),p[4][0],.002)&&same(b.max.toArray(),p[4][1],.002),'source bounds');let count=0,masked=0;const pieces=[];model.traverse(n=>{if(!n.isMesh)return;ck(!n.isSkinnedMesh&&!n.morphTargetInfluences?.length&&n.geometry?.getAttribute('position')&&n.geometry?.getAttribute('normal')&&n.geometry?.getAttribute('uv'),'actual static geometry');const N=n.geometry.index?.count??n.geometry.getAttribute('position').count;ck(N%3===0,'triangles');count+=N/3;n.geometry.computeBoundingBox();for(const m of Array.isArray(n.material)?n.material:[n.material]){ck(m.map&&m.normalMap&&!m.transparent,'source PBR');if(m.alphaTest>0){ck(Math.abs(m.alphaTest-.5)<1e-5&&m.side===T.DoubleSide,'source alpha');masked++;}}if(mature)n.material=Array.isArray(n.material)?n.material.map(m=>portThinLeaf(m,leafCache,leafProof)):portThinLeaf(n.material,leafCache,leafProof);const instance=new T.InstancedMesh(n.geometry,n.material,CAP);instance.count=0;instance.instanceMatrix.setUsage(T.DynamicDrawUsage);instance.frustumCulled=false;instance.castShadow=true;instance.receiveShadow=true;instance.name='actual-stock-'+kind+'-'+pieces.length;entityGroup.add(instance);pieces.push({n,instance,matrix:n.matrixWorld.clone(),box:n.geometry.boundingBox.clone()});});ck(count===p[3]&&pieces.length===p[5]&&masked>0,'source geometry/alpha counts');proto.set(kind,{p,pieces});}
 if(mature)ck(leafProof.length===3&&new Set(leafProof.map(p=>p.family)).size===3,"exact three original PBR leaf families");
 let session=null,seq=0,last={rendered:[],held:[]};const clear=()=>{for(const t of proto.values())for(const o of t.pieces)o.instance.count=0;};
 function placement(kind,height,x,z,yaw,y){const o=proto.get(kind),[lo,hi]=o.p[4],k=height/(hi[1]-lo[1]);const M=new T.Matrix4().compose(new T.Vector3(x,y-lo[1]*k,z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),yaw),new T.Vector3(k,k,k));return{kind,height,scale:k,o,M};}
 function plan(row,t){const mask=new Set(row.cells.map(c=>key(...c))),m=t.cell_m,rot=(row.id*2654435761>>>0)%4,species=row.id%3===0?['spruce','pine','beech']:['spruce','spruce','pine'],heights=species.includes('beech')?[4.15,3.65,3.15]:[4.15,3.55,3.8],patterns=[[[-1,-1],[1,-1],[0,1]],[[-1,0],[1,0],[0,1]],[[-1,-1],[1,1],[-1,1]]];for(const pattern of patterns)for(let q=0;q<4;q++)for(let mode=0;mode<2;mode++){const out=[];const ang=((row.id*137+q*31)%360)*Math.PI/180;let ok=true;for(let i=0;i<3;i++){const[dx,dz]=turn(...pattern[i],(rot+q)%4);if(!mask.has(key(row.cell[0]+dx,row.cell[1]+dz))){ok=false;break;}const yaw=mode===0?ang+i*1.8:((row.id+q+i)%4)*Math.PI/2,p=placement(species[i],heights[i],row.world[0]+dx*m*.8,row.world[2]+dz*m*.8,yaw,row.world[1]);for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!maskFits(b,mask,m)){ok=false;break;}}if(!ok)break;out.push(p);}if(ok&&out.length===3)return out;}return null;}
 function planAxial(row,t){
  const mask=authorizedMask(t,row.cells),start=(row.id*2654435761>>>0)%6,yr=(row.id*137)%12;
  const species=row.id%3===0?['spruce','beech']:['spruce','pine'],heights=species[1]==='beech'?[4.15,3.15]:[4.15,3.8];
  for(const dist of [.70,.60,.50,.40,.30])for(let j=0;j<6;j++)for(let k=0;k<12;k++){
   const q=(start+j)%6,rot=(yr+k)%12,ox=Math.cos(q*Math.PI/3)*dist,oz=Math.sin(q*Math.PI/3)*dist,out=[];let ok=true;
   for(let i=0;i<2;i++){
    const sign=i===0?1:-1,yaw=(rot+i*3)*Math.PI/6,p=placement(species[i],heights[i],row.world[0]+sign*ox,row.world[2]+sign*oz,yaw,row.world[1]);
    for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!aabbSupported(t,mask,[b.min.x,b.min.z],[b.max.x,b.max.z])){ok=false;break;}}
    if(!ok)break;out.push(p);
   }
   if(ok&&out.length===2)return out;
  }
  return null;
 }
 function planCanopy(row,t){
  const mask=new Set(row.cells.map(c=>key(...c))),m=t.cell_m,rot=(row.id*2654435761>>>0)%4,sets=[["beech","pine","spruce","beech","pine"],["pine","beech","beech","spruce","pine"],["spruce","beech","pine","beech","pine"]],hs=[[4.25,4.,4.4,3.75,3.05],[4.1,4.25,4.,4.4,3.1],[4.4,4.2,4.05,3.75,3.1]],iSet=row.id%3,species=sets[iSet],heights=hs[iSet],patterns=[[[-1,-1],[1,-1],[-1,1],[1,1],[0,0]],[[-1,-1],[1,-1],[-1,1],[1,1],[0,.1]],[[-1,0],[1,0],[0,-1],[0,1],[0,0]]];
  // Full current 25-cell stock only. No extra harvest objects/collision.
  if(mask.size!==25)return null;
  for(const pattern of patterns)for(let q=0;q<4;q++)for(let mode=0;mode<3;mode++){const out=[];const ang=((row.id*137+q*31)%360)*Math.PI/180;let ok=true;for(let i=0;i<5;i++){const[dx,dz]=turn(...pattern[i],(rot+q)%4);const yaw=mode===0?ang+i*1.8:mode===1?((row.id+q+i)%4)*Math.PI/2:0,p=placement(species[i],heights[i],row.world[0]+dx*m*.82,row.world[2]+dz*m*.82,yaw,row.world[1]);
   // Independently CPU-decoded full-source bounds, stronger conservative gate, then actual live per-mesh bounds.
   const aggregate=new T.Box3(new T.Vector3(...p.o.p[4][0]),new T.Vector3(...p.o.p[4][1])).applyMatrix4(p.M);if(!maskFits(aggregate,mask,m)){ok=false;break;}
   for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!maskFits(b,mask,m)){ok=false;break;}}if(!ok)break;out.push(p);
  }if(ok&&out.length===5)return out;}return null;
 }

 function planAxialCanopy(row,t){
 const mask=authorizedMask(t,row.cells);if(mask.size!==19)return null;
 const start=(row.id*2654435761>>>0)%6,yr=(row.id*137)%12;
 // Dominant broad deciduous crown, four staggered understory conifers.
 // Distinct trunk roots, no new harvest entities or physical paths.
 const center=['beech','spruce','pine'][row.id%3],species=[center,'pine','spruce','pine','spruce'],heights=[center==='beech'?3.7:4.05,3.1,3.22,3.0,3.18];
 for(const dist of [.92,.83,.75])for(let j=0;j<6;j++)for(let k=0;k<12;k++){
  const q=(start+j)%6,rot=(yr+k)%12,out=[];let ok=true;
  for(let i=0;i<5;i++){
   const ang=(q+[0,0,1,3,4][i])*Math.PI/3,ox=i?Math.cos(ang)*dist:0,oz=i?Math.sin(ang)*dist:0,yaw=(rot+i*3)*Math.PI/6;
   const p=placement(species[i],heights[i],row.world[0]+ox,row.world[2]+oz,yaw,row.world[1]);
   const aggregate=new T.Box3(new T.Vector3(...p.o.p[4][0]),new T.Vector3(...p.o.p[4][1])).applyMatrix4(p.M);
   if(!aabbSupported(t,mask,[aggregate.min.x,aggregate.min.z],[aggregate.max.x,aggregate.max.z])){ok=false;break;}
   for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!aabbSupported(t,mask,[b.min.x,b.min.z],[b.max.x,b.max.z])){ok=false;break;}}
   if(!ok)break;out.push(p);
  }if(ok&&out.length===5)return out;
 }return null;
}
 function append(p){for(const piece of p.o.pieces){const o=piece.instance;ck(o.count<CAP,'bounded batch');o.setMatrixAt(o.count,new T.Matrix4().multiplyMatrices(p.M,piece.matrix));o.count++;}}
 return{sync(s){const a=s?.stock_art_current;if(!s?.active||s.lineage!==3||s.seat!==0||s.terrain.hex!==MAPS[mapCount].hex||s.terrain.radius!==MAPS[mapCount].radius||s.terrain.width!==MAPS[mapCount].width||mapCount!==4&&s.terrain_art_current?.actual_map_count!==mapCount||Math.abs(s.terrain.cell_m-.85)>1e-6||a?.schema!=='vc-r188-current-stock-art/1'||!Array.isArray(a.rows)){clear();last={status:'HOLD_WOODS_AUTHORITY',rendered:[],held:[]};return last;}if(s.session!==session){clear();session=s.session;seq=0;}if(s.sequence<=seq)return last;seq=s.sequence;clear();const rendered=[],held=[],seen=new Set();let outOfView=0;const plans=[],layoutFallbackIds=[];for(const row of a.rows)try{ck(int(row.id)&&!seen.has(row.id)&&row.kind===1&&row.left>0,'finite timber');seen.add(row.id);const n=s.stocks.find(x=>x.id===row.id);ck(n&&n.kind===row.kind&&n.owner===row.owner&&n.left===row.left&&same(n.cell,row.cell)&&same(n.world,row.world),'same stock');ck(Array.isArray(row.cells)&&row.cells.length&&new Set(row.cells.map(c=>key(...c))).size===row.cells.length&&row.cells.every(c=>current(s.terrain,c))&&current(s.terrain,row.cell),'full current mask');const [worldX,worldZ]=physicalCenter(s.terrain,...row.cell);ck(Math.abs(row.world[0]-worldX)<1e-4&&Math.abs(row.world[2]-worldZ)<1e-4,'world cell alignment');if(!cameraNear(s.view,row.world)){outOfView++;continue;}ck(plans.length<MAX,'bounded grove capacity');const ordinary=s.terrain.hex?planAxial(row,s.terrain):plan(row,s.terrain);if(!ordinary)throw Error('no full-mask mature tree layout');const candidate=mature?(s.terrain.hex?planAxialCanopy(row,s.terrain):planCanopy(row,s.terrain)):ordinary;if(mature&&!candidate)layoutFallbackIds.push(row.id);const proposed=candidate??ordinary;plans.push({row,ordinary,proposed});}catch(e){held.push({id:row.id,error:String(e)})}
const total=plans.reduce((n,r)=>n+r.proposed.reduce((m,p)=>m+p.o.p[3],0),0),budgetFallback=mature&&total>180000;const ordinaryTotal=plans.reduce((n,r)=>n+r.ordinary.reduce((m,p)=>m+p.o.p[3],0),0);if(mature&&budgetFallback&&ordinaryTotal>180000)throw Error("HOLD even prior geometry exceeds explicit mature count budget; no omitted stock");
for(const {row,ordinary,proposed} of plans){const p=budgetFallback?ordinary:proposed;for(const u of p)append(u);rendered.push({id:'stock:'+row.id,stock:row.id,wood_left:row.left,cells:row.cells.length,trees:p.map(t=>({species:t.kind,height:t.height,source_sha256:t.o.p[2],triangles:t.o.p[3],matrix:t.M.toArray()})),triangles:p.reduce((n,x)=>n+x.o.p[3],0),all_source_geometry_inside_actual_mask:true});}for(const t of proto.values())for(const p of t.pieces)p.instance.instanceMatrix.needsUpdate=true;last={composition,matureFiveCanopy: mature&&!budgetFallback&&!layoutFallbackIds.length,proposed_source_triangles:total,budgetFallback,layoutFallbackIds,actualFallbackGeometryOnly:mature&&(budgetFallback||layoutFallbackIds.length>0),actualFallbackRetainsOpticalPort:mature&&(budgetFallback||layoutFallbackIds.length>0),actualLeafThinDaylight:mature?leafProof:[],status:held.length?'HOLD_SOME_WOODS':'PRIVATE_CURRENT_WOODS',rendered,held,outOfView,actual_same_stock_no_model_change:true,wind_animated:false,public:false};return last;},dispose(){clear();for(const t of proto.values())for(const p of t.pieces){p.instance.removeFromParent();p.instance.dispose();p.n.geometry.dispose();for(const m of Array.isArray(p.n.material)?p.n.material:[p.n.material])m.dispose();}for(const m of leafCache.keys())m.dispose();ktx.dispose();}};
}
