/** Exact native Ash completed settlement source importer, public=false candidate.
 * Both rotated native seat sources, exact canonical geometry and material audit.
 * No game state write, no fallback, no visibility bypass. */
import * as T from 'three/webgpu';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
import {validateActualAshSettlement} from './ash-current-settlement-authority.mjs';
import {portActualAshStandard} from './ash-native-standard-port.mjs';
import {portActualAshKnownShader} from './ash-native-known-shader-port.mjs';
import {portActualAshSignal,portActualAshGround} from './ash-native-additional-port.mjs';
import {loadActualAshFortressCavity,makeActualAshFortressMasonry} from './ash-fortress-local-masonry.mjs';
const F=(x,m)=>{if(!x)throw Error('HOLD actual native Ash source '+m)};
const H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
const P={
 barracks:{ids:[6,7],bytes:449900,g:'8900bbb3ef6810a0b7a28a5a10b4693b34a7c28d6adaa9f7d4b3f91db7d2e257',body:4566,shadow:4428,ground:0,source:['da7883fc1d449d5398f4f1d4dda4d2ad92c90653a0ae4cf0de32ada766b65cfa','b098fda1a9dd87b4f24b53b6f4c06654dca7bdf61f0348a62e1998221a4f9548']},
 housing:{ids:[2,3],bytes:550536,g:'549e27bc5c35e9be56c14afe3db958fefd29d42dcd4f79f6d33eb606031db7bd',body:4667,shadow:4667,ground:4,source:['77948b573a44b214a0dc932b549109b1ddfb60a653c718a20d933b2d6c123b96','9c703283c03fa170f33133761c653dcc76ec000e1671e2e4ce438d0cf0d39ef5']},
 town_center:{ids:[2,3],bytes:929940,g:'bce8372e808f7ff56e60843bc85970480c63d061c98331f144b5d23319367a81',body:5360,shadow:5360,ground:0,source:['a6860350b3a0955b6d2d083d25012627517d1846235df35697999f9c63915957','f7b6f0f2b55c19c4b8b2f6d182c8e66893fac6c9d817f8c113ca428e22051a09']},
 market:{ids:[10,11],bytes:61944,g:'649626231289afba278fa57faef70509dfdd6fbe56ca29352e7be3b4965b0fb7',body:494,shadow:0,ground:4,source:['c55a371ab8b4d089884385da79bb39c94a2d1ba2b6169c6b64c946430ec258b1','7af6cfa2e6dd4d1721bfeb9d9b0202cc94ca20044da4280aec144d71d1b38c63']}
};
const auditPins=['853daffefe0f1dac11d87b43b05f29d480bc5e594d8445d390441c956b276c99','0c23859fd07118f28414536773e1e8dac1f9f1c67c95c722d95ecc174376efc2'];
const CAP='6e5944da97cffc116fcb391ca88830d6f987694f46b75423ac5ee3de41f62332',ROOF='7986fcc88dd734f989f42eb435ed34a57561c382073f7ead1c5e1113e0648251',ROLE='bcfdaf9f64103d31e26549f6ce3f0f1df9865696ab05596641e2eeb99757404f',GROUND='bf28e6a5fa181e87e2783df99c88272f22e3e6ef1874c6230efb7d590f81a92d';
const shaderBytes={[CAP]:4149,[ROOF]:1999,[ROLE]:3199,[GROUND]:932};
const layer=31,sourceKey=Symbol('actual-native-ash-source'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function exactFetcher(base){
 const root=new URL(base,location.href);F(root.origin===location.origin&&root.pathname.endsWith('/'),'same-origin exact source root');
 return async(file,sha,n)=>{F(typeof file==='string'&&/^[a-zA-Z0-9_.-]+$/.test(file)&&!file.includes('..')&&/^[a-f0-9]{64}$/.test(sha),'exact source pin');const u=new URL(file,root);F(u.origin===location.origin&&u.pathname.startsWith(root.pathname),'local authorized source');const r=await fetch(u,{cache:'no-store'});F(r.ok,'exact HTTP '+file);const b=await r.arrayBuffer();F(b.byteLength<=8e6&&(!n||n===b.byteLength)&&await H(b)===sha,'actual file bytes '+file);return b;};
}
const J=b=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
export function configureActualAshShadowLayer(camera,lights){
 F(camera?.isCamera&&Array.isArray(lights)&&lights.length&&lights.every(l=>l?.isLight&&l.castShadow&&l.shadow?.camera),'actual separate native shadow camera scope');
 camera.layers.disable(layer);
 for(const l of lights){l.shadow.camera.layers.enable(layer);F(l.shadow.camera.layers.mask!==camera.layers.mask,'separate exact native shadow layer');}
 return {bodyCameraMask:camera.layers.mask,shadowCameraMasks:lights.map(l=>l.shadow.camera.layers.mask),actualSeparateNativeShadowLayer:layer};
}
function assertMasks(camera,lights){F(camera?.isCamera&&camera.layers.isEnabled(layer)===false&&lights.length&&lights.every(l=>l.shadow.camera.layers.isEnabled(layer)&&l.castShadow),'actual source shadow layer binding');}
export async function loadActualAshCompleted({base,renderer,privateMasonryBase=null}){
 F(renderer?.backend?.isWebGPUBackend===true,'actual WebGPU renderer');
 const exact=exactFetcher(base),audits=await Promise.all(auditPins.map(async(h,i)=>J(await exact('independent-seat-'+(i+2)+'.json',h,3548))));
 for(let i=0;i<2;i++)F(audits[i].actual_native_source_qualified&&audits[i].actual_zero_native_errors&&audits[i].actual_native_target_seat===i+2&&audits[i].actual_rows.length===4&&audits[i].actual_source_textures===24&&!audits[i].public,'exact independent native source qualification');
 const bitmapCache=new Map(),texCache=new Map(),materials=new Set(),geometries=new Set(),shaderCache=new Set(),roles={};
 const masonryCavity=privateMasonryBase?await loadActualAshFortressCavity(privateMasonryBase):null;
 async function textureFor(desc,srgb,filter=5,repeat=true){
  const q=desc?.exact_top_texture;F(q&&q.width>0&&q.height>0&&q.file==='tex-'+q.width+'x'+q.height+'-'+q.actual_top_rgba8_sha256+'.png'&&Number.isSafeInteger(q.bytes),'exact source texture descriptor');
  const id=q.sha256;if(!bitmapCache.has(id)){const b=await exact(q.file,q.sha256,q.bytes),bmp=await createImageBitmap(new Blob([b],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});F(bmp.width===q.width&&bmp.height===q.height,'source texture dimensions');bitmapCache.set(id,bmp);}
  const key=[id,srgb,filter,repeat].join(':');if(!texCache.has(key)){F(Number.isInteger(filter)&&filter>=0&&filter<=5&&typeof repeat==='boolean','exact source sampling');const t=new T.Texture(bitmapCache.get(id));t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=repeat?T.RepeatWrapping:T.ClampToEdgeWrapping;t.magFilter=[0,2,4].includes(filter)?T.NearestFilter:T.LinearFilter;t.minFilter=filter===0?T.NearestFilter:filter===1?T.LinearFilter:[2,4].includes(filter)?T.NearestMipmapLinearFilter:T.LinearMipmapLinearFilter;t.generateMipmaps=filter>=2;t.anisotropy=filter>=4?4:1;t.needsUpdate=true;texCache.set(key,t);}return texCache.get(key);
 }
 async function shaderCheck(d){const q=d.shader_code;F(Object.hasOwn(shaderBytes,q.sha256)&&q.file==='shader-'+q.sha256+'.gdshader','exact actual shader id');if(!shaderCache.has(q.sha256)){await exact(q.file,q.sha256,shaderBytes[q.sha256]);shaderCache.add(q.sha256);}return true;}
 async function surface(G,s,offsets,shadow=false){
  const S=s.streams,FIELDS={position:3,normal:3,tangent:4,color:4,uv:2,uv2:2,index:1};F(s.source_index_convention==='godot_clockwise'&&S.position&&S.index&&s.vertices>0&&s.triangles>0,'source geometry layout');
  const A={};for(const [k,r] of Object.entries(S)){F(Object.hasOwn(FIELDS,k)&&r.components===FIELDS[k]&&r.count===(k==='index'?s.triangles*3:s.vertices)&&r.offset%4===0&&r.bytes===r.count*r.components*4&&r.offset>=0&&r.offset+r.bytes<=G.byteLength,'exact attribute stream dimensions '+k);const b=G.slice(r.offset,r.offset+r.bytes);F(await H(b)===r.sha256,'exact attribute SHA '+k);offsets.push([r.offset,r.offset+r.bytes]);const v=new DataView(b);A[k]=k==='index'?Int32Array.from({length:r.count},(_,i)=>v.getInt32(i*4,true)):Float32Array.from({length:r.count*r.components},(_,i)=>v.getFloat32(i*4,true));F(A[k].every(Number.isFinite),'finite source array '+k);}
  F(A.index.every(x=>x>=0&&x<s.vertices)&&(!shadow?!!A.normal:true),'actual index range and vertex normal source');
  const flat=(name,n)=>{const a=A[name],dim=FIELDS[name];if(!a)return false;for(let i=0;i<A.index.length;i+=3)for(let k=0;k<n;k++)if(a[A.index[i]*dim+k]!==a[A.index[i+1]*dim+k]||a[A.index[i]*dim+k]!==a[A.index[i+2]*dim+k])return false;return true;};
  const evidence={actual_source_streams_verified:true,uv:!!A.uv,colorRGBA:!!A.color,flatRoleUV:flat('uv',1),flatRoofRG:flat('color',2)};
  const geo=new T.BufferGeometry();for(const [k,a] of Object.entries(A))if(k!=='index')geo.setAttribute(k==='uv2'?'uv1':k,new T.BufferAttribute(a,FIELDS[k]));
  const index=new Uint32Array(A.index.length);for(let i=0;i<index.length;i+=3){index[i]=A.index[i];index[i+1]=A.index[i+2];index[i+2]=A.index[i+1];}geo.setIndex(new T.BufferAttribute(index,1));geo.computeBoundingBox();geo.computeBoundingSphere();geometries.add(geo);return {geo,evidence,triangles:s.triangles};
 }
 for(const [kind,p] of Object.entries(P)){
  const reads=await Promise.all(p.ids.map(async(id,i)=>J(await exact('ash-'+kind+'-'+id+'-source.json',p.source[i]))));
  for(let i=0;i<2;i++){const d=reads[i],r=d.actual_native_row,a=audits[i].actual_rows.find(x=>x.kind===kind);F(r.kind===kind&&r.team===1&&r.complete&&r.id===p.ids[i]&&d.actual_full_native_current_mask&&d.actual_native_source_only&&!d.actual_render_material_qualified&&!d.actual_gameplay_mutation&&!d.public&&a.actual_full_body_and_shadow_triangle_sat&&a.actual_source_geometry_sha256===p.g&&d.actual_geometry_sha256===p.g&&d.actual_geometry_bytes===p.bytes&&d.actual_body_triangles===p.body&&d.actual_ground_effect_triangles===p.ground&&d.actual_native_secondary_shadow_triangles===p.shadow,'exact role/source physical qualification '+kind);}
  const d=reads[0],other=reads[1],G=await exact(d.actual_geometry_file,p.g,p.bytes),offsets=[],rows=[];
  F(d.actual_geometry_source_rows.length===other.actual_geometry_source_rows.length,'source rotated node cardinality');
  for(let j=0;j<d.actual_geometry_source_rows.length;j++){
   const n=d.actual_geometry_source_rows[j],n2=other.actual_geometry_source_rows[j];F(n.source_role===n2.source_role&&n.native_cast_shadow===n2.native_cast_shadow&&same(n.surfaces,n2.surfaces)&&same(n.actual_native_shadow_mesh_streams,n2.actual_native_shadow_mesh_streams)&&n.source_local_matrix.length===16&&n2.source_local_matrix.length===16&&n.source_local_matrix.every((x,i)=>Number.isFinite(x)&&Math.abs(x-n2.source_local_matrix[i])<=(n.source_role==='ground_effect'?3e-6:1e-12)),'actual rotated same canonical geometry/material '+kind);
   F(['body','ground_effect'].includes(n.source_role)&&n.native_cast_shadow===(n.source_role==='body'?1:0),'exact native caster ownership');
   for(const s of n.surfaces){const g=await surface(G,s,offsets),desc=s.material_capture;let mat=null,ground=null;
    if(s.source_material_type==='StandardMaterial3D'){F(n.source_role==='body'&&desc.properties.transparency.value===0,'exact actual opaque source');mat=(await portActualAshStandard({renderer,materialCapture:desc,textureFor,geometryEvidence:g.evidence})).material;}
    else if(s.source_material_type==='ShaderMaterial'){
     const sh=desc.shader_code.sha256,shaderBytesVerified=await shaderCheck(desc);
     if(sh===GROUND){F(n.source_role==='ground_effect'&&g.evidence.uv,'actual source ground geometry');ground={descriptor:desc,shaderBytesVerified};}
     else if(sh===ROLE){F(n.source_role==='body','actual source signal role');mat=(await portActualAshSignal({renderer,descriptor:desc,textureFor,shaderBytesVerified,geometryEvidence:g.evidence})).material;}
     else {F(n.source_role==='body'&&(sh!==ROOF||g.evidence.flatRoofRG),'actual roof flat native role-coded triangles');mat=(await portActualAshKnownShader({renderer,descriptor:desc,textureFor,shaderBytesVerified})).material;}
    }else throw Error('HOLD actual unknown native source material');
    let masonry=null;if(masonryCavity&&kind==='town_center'&&n.source_path==='LicensedCompleteCastle'&&n.source_role==='body'&&[0,1].includes(s.surface)){masonry=await makeActualAshFortressMasonry({renderer,descriptor:desc,textureFor,geometryEvidence:g.evidence,geometry:g.geo,surface:s,cavity:masonryCavity});materials.add(masonry.material);}
    if(mat)materials.add(mat);rows.push({g,mat,masonry,ground,L:n.source_local_matrix,L2:n2.source_local_matrix,source:n.source_path,surface:s.surface,role:n.source_role,cast:n.native_cast_shadow===1&&n.actual_native_shadow_mesh_streams.length===0});}
   for(const s of n.actual_native_shadow_mesh_streams){const g=await surface(G,s,offsets,true);const body=rows.find(x=>x.source===n.source_path&&x.surface===s.surface&&x.role==='body');F(body?.mat&&n.source_role==='body','exact native secondary shadow corresponding body surface');const mat=new T.MeshBasicNodeMaterial({side:body.mat.side});mat.shadowSide=body.mat.side;materials.add(mat);rows.push({g,mat,L:n.source_local_matrix,L2:n2.source_local_matrix,source:n.source_path,surface:s.surface,role:'native_secondary_shadow',cast:true});}
  }
  let end=0;for(const [a,b] of offsets.sort((a,b)=>a[0]-b[0])){F(a===end,'exact native geometry stream partition');end=b;}F(end===G.byteLength,'exact source closure');
  for(const [r,n] of [['body',p.body],['ground_effect',p.ground],['native_secondary_shadow',p.shadow]])F(rows.filter(x=>x.role===r).reduce((a,x)=>a+x.g.triangles,0)===n,'actual source triangle count '+kind+' '+r);
  roles[kind]={rows,pin:p};
 }
 F(bitmapCache.size===24&&shaderCache.size===4,'exact actual source texture/shader closure');
 return {actualSource:true,[sourceKey]:true,renderer,roles,privateMasonryCavity:masonryCavity,dispose(){for(const x of geometries)x.dispose();for(const x of materials)x.dispose();for(const x of texCache.values())x.dispose();for(const x of bitmapCache.values())x.close();}};
}
export function mountActualAshCompleted(src,s,row,{camera,shadowLights,enabled=false,privateMasonryCandidate=false}){
 F(src?.[sourceKey]&&enabled&&s.active,'explicit actual Ash source opt-in');assertMasks(camera,shadowLights);
 const auth=validateActualAshSettlement(s,enabled);F(auth.rows.includes(row),'exact current authorized row (no raw center-visible fallback)');
 const item=src.roles[row.kind],mask=authorizedMask(s.terrain,row.cells),owner=row.kind==='town_center'?row.id:row.owner;F([2,3].includes(owner),'actual qualified rotated seat');F(!privateMasonryCandidate||(row.kind==='town_center'&&src.privateMasonryCavity&&item.rows.filter(x=>x.masonry).length===2),'private fortress-only current source material scope');
 const node=new T.Group();node.name='ACTUAL_ASH_'+row.key;node.position.fromArray(row.pose.world);node.rotation.y=row.pose.yaw;node.updateMatrixWorld(true);
 const disposables=[],bodyWorldTriangles=[],counts={body:0,ground:0,secondary:0,bodyCast:0};
 try{
  for(const r of item.rows){const L=owner===2?r.L:r.L2;const wm=new T.Matrix4().multiplyMatrices(node.matrixWorld,new T.Matrix4().fromArray(L));const p=r.g.geo.getAttribute('position'),ix=r.g.geo.index;
   if(r.role!=='ground_effect')for(let i=0;i<ix.count;i+=3){const tri=[0,1,2].map(j=>new T.Vector3().fromBufferAttribute(p,ix.getX(i+j)).applyMatrix4(wm));F(triangleSupported(s.terrain,mask,tri.map(q=>[q.x,q.z])),'actual current full physical source triangle support '+row.key+':'+r.source);if(r.role==='body')bodyWorldTriangles.push(tri.map(q=>q.toArray()));}
   let mat=privateMasonryCandidate&&r.masonry?r.masonry.material:r.mat;if(r.ground){const part=portActualAshGround({renderer:src.renderer,...r.ground,row,terrain:s.terrain});mat=part.material;disposables.push(mat,part.mask);}
   const mesh=new T.Mesh(r.g.geo,mat);mesh.matrixAutoUpdate=false;mesh.matrix.fromArray(L);mesh.name=r.source+':'+r.surface+':'+r.role;mesh.castShadow=r.cast;mesh.receiveShadow=r.role==='body';
   if(r.role==='native_secondary_shadow'){mesh.layers.set(layer);counts.secondary+=r.g.triangles;}else if(r.role==='ground_effect')counts.ground+=r.g.triangles;else{counts.body+=r.g.triangles;if(r.cast)counts.bodyCast+=r.g.triangles;}
   node.add(mesh);
  }
  node.updateMatrixWorld(true);
  return {node,counts,actualSource:true,currentFullPhysicalSAT:true,bodyWorldTriangles,actualNativeShadowGeometryPreserved:true,actualGpuShadowMaterialQualified:false,actualGroundClippedToOccupiedCurrent:true,privateMasonryEvidence:privateMasonryCandidate?{actualTwoMasonrySurfacesOnly:true,surfaces:item.rows.filter(x=>x.masonry).map(x=>({sourceSurface:x.surface,...Object.fromEntries(Object.entries(x.masonry).filter(([k])=>k!=='material'))})),aoSha256:src.privateMasonryCavity.aoSha256,aoManifestSha256:src.privateMasonryCavity.manifestSha256,actualPhysicalRays:src.privateMasonryCavity.actualPhysicalRays}:null,dispose(){node.removeFromParent();for(const d of disposables)d.dispose();}};
 }catch(e){for(const d of disposables)d.dispose();throw e;}
}
