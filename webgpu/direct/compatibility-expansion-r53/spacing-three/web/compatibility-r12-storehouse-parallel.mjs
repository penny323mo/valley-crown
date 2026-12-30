import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
// Actual native paid complete Granary source only; explicit private 4P Timber opt-in.
// Exact source materials from genuine native assets, no native BRDF/normal pixel equivalence claim.
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
const MANIFEST='d3b582a69d489f29d6953fab6d5fccc22093f1b6f3a28b594819065e2866144c',AUDIT='9c91ce9572297f08aa746e80bafb2db0ee34789a9e1599af8446a28b700dfd22',DONOR='8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f';
const EXPECT={Stone_Trim:1296,Timber:596,Boards:358,Door_Wood:28,Tile_Red:62,Iron:88},PIN={0:'29b720dfce7542e8d8e388b81b796e715513b41ebfaa3c859f1c5f99debb197c',1:'cefac232d713d23f236b8f66be7e8e8e88414bc0e08aaa4a14c6ce18d61d3a97'};
const ck=(x,m)=>{if(!x)throw Error('HOLD actual native completed storehouse '+m)},near=(a,b,e=2e-6)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=e,arr=(a,b,e=2e-6)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>near(v,b[i],e)),integer=Number.isSafeInteger;
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function exact(base,row){ck(row&&typeof row.file==='string'&&integer(row.bytes)&&row.bytes>0&&row.bytes<16000000&&/^[0-9a-f]{64}$/.test(row.sha256),'source asset pin');const u=new URL(row.file,base);ck(u.origin===location.origin,'same origin source asset');const r=await fetch(u,{cache:'no-store',redirect:'error'});ck(r.ok,'source asset HTTP');const b=await r.arrayBuffer();ck(b.byteLength===row.bytes&&await sha(b)===row.sha256,'immutable actual source bytes');return b;}
function glbJSON(b){const d=new DataView(b);ck(d.getUint32(0,true)===0x46546c67&&d.getUint32(4,true)===2&&d.getUint32(8,true)===b.byteLength&&d.getUint32(16,true)===0x4e4f534a,'exact native GLB framing');const n=d.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(b,20,n)));ck(j.buffers?.length===1&&!j.buffers[0].uri&&Array.isArray(j.images)&&j.images.every(x=>!x.uri&&integer(x.bufferView)),'embedded actual native source only');return j;}
function maskOf(s,a){
 const t=s?.terrain;ck(s?.active&&isAdmittedSpacingFrame(s)&&s.seat===0&&t&&!t.hex&&t.radius===128&&t.width===257&&near(t.cell_m,.85,1e-6)&&a?.kind==='storehouse'&&a.done===true&&integer(a.id)&&a.id>=0&&integer(a.owner)&&a.owner>=0&&a.owner<=3&&a.team===(a.owner<2?0:1)&&Array.isArray(a.cell)&&a.cell.length===2&&a.cell.every(integer)&&Array.isArray(a.world)&&a.world.length===3&&a.world.every(Number.isFinite)&&near(a.world[0],a.cell[0]*.85,1e-5)&&near(a.world[2],a.cell[1]*.85,1e-5)&&Number.isFinite(a.yaw)&&Array.isArray(a.footprint)&&a.footprint.length===25&&!a.construction_art_pose,'actual live completed native role and root pose');
 const mask=authorizedMask(t,a.footprint);for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++)ck(mask.has((a.cell[0]+x)+','+(a.cell[1]+z)),'exact original occupied 25-cell granary square');return mask;
}
function fitKey(s,a){return JSON.stringify([s.session,a.id,a.owner,a.team,a.kind,a.done,a.world,a.yaw,a.footprint]);}

// Original granary additions, measured against the audited CC-BY 4.0 source
// mesh (GranaryBody local units). Roof courses follow both actual roof planes;
// low apron/loading crates stay inside the original full 25-cell native mask.
// Each surface bucket shares its corresponding existing PBR source material.
export function buildStorageDetail(body,materialByName,team){
 const rows=new Map(),counts={roofTiles:0,ridgeCaps:0,porchSupports:0,loadingCrates:0,shelterTiles:0,loadingFlagstones:0,grainSacks:0};
 const ceramicTints=[[.83,.87,.91],[.93,.9,.86],[1,1,1],[.78,.82,.84],[.94,.96,.95],[1,.95,.89],[.89,.91,.92]],stoneTints=[[.87,.9,.93],[.97,.94,.89],[.9,.9,.88],[1,1,1]];
 let tint=[1,1,1];
 function row(k){if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});return rows.get(k)}
 function quad(k,pts,n){const q=row(k),a=pts[0],b=pts[1],c=pts[2];const cross=new T.Vector3().subVectors(new T.Vector3(...b),new T.Vector3(...a)).cross(new T.Vector3().subVectors(new T.Vector3(...c),new T.Vector3(...a)));if(cross.dot(new T.Vector3(...n))<0)pts=[pts[0],pts[3],pts[2],pts[1]];for(const i of [0,1,2,0,2,3]){const v=pts[i];q.position.push(...v);q.normal.push(...n);q.color.push(...tint);q.uv.push(...(Math.abs(n[1])>.7?[v[0]*.55,v[2]*.55]:Math.abs(n[0])>.7?[v[2]*.55,v[1]*.55]:[v[0]*.55,v[1]*.55]));}}
 function prism(k,p){const faces=[[[0,1,2,3],null],[[4,7,6,5],null],[[0,4,5,1],null],[[1,5,6,2],null],[[2,6,7,3],null],[[3,7,4,0],null]]; const center=p.reduce((a,x)=>a.map((v,i)=>v+x[i]/8),[0,0,0]);for(const [ids] of faces){const pts=ids.map(i=>p[i]),a=new T.Vector3(...pts[0]),b=new T.Vector3(...pts[1]),c=new T.Vector3(...pts[2]);const n=b.clone().sub(a).cross(c.clone().sub(a)).normalize(),fc=pts.reduce((z,x)=>z.map((v,i)=>v+x[i]/4),[0,0,0]);if(n.dot(new T.Vector3(...fc).sub(new T.Vector3(...center)))<0)n.negate();quad(k,pts,n.toArray());}}
 function box(k,x0,x1,y0,y1,z0,z1){prism(k,[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]]);}
 function timberBrace(k,x0,y0,x1,y1,z,w,d){const l=Math.hypot(x1-x0,y1-y0),u=-(y1-y0)/l*w/2,v=(x1-x0)/l*w/2;prism(k,[[x0+u,y0+v,z-d],[x1+u,y1+v,z-d],[x1-u,y1-v,z-d],[x0-u,y0-v,z-d],[x0+u,y0+v,z+d],[x1+u,y1+v,z+d],[x1-u,y1-v,z+d],[x0-u,y0-v,z+d]])}
 // Measured upper profile y=5.169-1.065|z|, not a new independent structure.
 const roof=(z)=>5.169-1.065*Math.abs(z);
 for(const sign of [-1,1])for(let course=0;course<6;course++){
 const a=.12+course*.292,b=Math.min(1.86,a+.34);
 const xstart=-2.25+(course%2?.10:0);
 for(let i=0;i<11;i++){const x0=xstart+.41*i,x1=Math.min(2.25,x0+.39);if(x1-x0<.11)continue;
 const z0=sign*a,z1=sign*b,ya=roof(z0)+.035,yb=roof(z1)+.075;tint=ceramicTints[(course*13+i*7+(sign===1?3:0))%ceramicTints.length];prism('Tile_Red',[[x0,ya-.025,z0],[x1,ya-.025,z0],[x1,yb-.025,z1],[x0,yb-.025,z1],[x0,ya+.025,z0],[x1,ya+.025,z0],[x1,yb+.025,z1],[x0,yb+.025,z1]]);counts.roofTiles++;
 }}
 for(let i=0;i<12;i++){const x0=-2.25+.375*i,x1=x0+.36;tint=ceramicTints[i%ceramicTints.length];prism('Tile_Red',[[x0,5.065,-.13],[x1,5.065,-.13],[x1,5.065,.13],[x0,5.065,.13],[x0,5.27,-.08],[x1,5.27,-.08],[x1,5.27,.08],[x0,5.27,.08]]);counts.ridgeCaps++;}
 tint=[1,1,1];
 // Functional-looking loading apron, cut stone treads, oak posts & diagonal
 // joinery, shutter frame and two strapped grain crates. Decorative only.
 for(const x of [-1.56,1.56]){box('Stone_Trim',x-.15,x+.15,0,.24,1.92,2.22);box('Timber',x-.065,x+.065,.24,2.88,1.98,2.14);counts.porchSupports++;}
 box('Timber',-1.65,1.65,2.75,2.89,1.98,2.14);
 for(const sign of [-1,1])timberBrace('Timber',sign*1.55,2.25,sign*.98,2.79,2.05,.11,.075);
 for(let i=0;i<8;i++){const x=-1.53+i*.40;box('Boards',x,x+.36,.09,.16,1.53,2.51);}
 for(const z of [1.74,2.35]){box('Stone_Trim',-1.68,1.68,.015,.08,z,z+.10);}
 for(const x of [-1.08,-.54]){
 box('Boards',x,x+.42,.16,.71,2.10,2.49);
 for(const t of [.19,.62])box('Timber',x-.015,x+.435,t,t+.06,2.085,2.505);
 for(const t of [x+.055,x+.31])box('Iron',t,t+.027,.20,.69,2.49,2.515);counts.loadingCrates++;}
 // A readable faction-coloured inset pennant, mounted flat to the apron beam.
 const bannerMat=new T.MeshStandardMaterial({name:'original-granary-house-colour',color:team===0?0x387780:0x8b453b,roughness:.96,metalness:0});materialByName.set('banner',bannerMat);
 box('banner',-.22,.22,2.36,2.77,2.15,2.178);
 box('Timber',-.27,.27,2.765,2.805,2.14,2.19);
 
 // A covered working loading bay attached to the existing granary. A timber
 // lean-to descends from the main wall at z=1.42 to its own eave at z=3.16,
 // protecting the apron without enlarging the actual occupied 25-cell mask.
 const shelterRoof=z=>3.055-.39*(z-1.42);
 for(const x of [-1.56,1.56]){
  box('Stone_Trim',x-.14,x+.14,0,.22,2.83,3.11);
  box('Timber',x-.074,x+.074,.22,2.43,2.9,3.04);
  timberBrace('Timber',x,1.91,x-Math.sign(x)*.46,2.42,2.97,.095,.071);
 }
 // Closed underside and independent courses above it prevent gaps when viewed
 // from the camera. All roof detail remains real, shadow-casting geometry.
 function roofPlate(k,x0,x1,z0,z1,thickness,raise=0){
  const y0=shelterRoof(z0)+raise,y1=shelterRoof(z1)+raise;
  prism(k,[[x0,y0-thickness,z0],[x1,y0-thickness,z0],[x1,y1-thickness,z1],[x0,y1-thickness,z1],[x0,y0,z0],[x1,y0,z0],[x1,y1,z1],[x0,y1,z1]]);
 }
 roofPlate('Boards',-1.78,1.78,1.42,3.16,.08);
 for(let i=0;i<4;i++){
  const x=-1.57+i*1.045;
  roofPlate('Timber',x-.036,x+.036,1.44,3.14,.145,-.075);
 }
 box('Timber',-1.72,1.72,2.295,2.435,2.9,3.065);
 for(let course=0;course<5;course++){
  const z0=1.46+course*.325,z1=Math.min(3.16,z0+.375);
  for(let j=0;j<10;j++){
   let x0=-1.755+j*.356-(course%2?.178:0),x1=x0+.350;
   x0=Math.max(-1.78,x0);x1=Math.min(1.78,x1);
   if(x1-x0<.055)continue;
   tint=ceramicTints[(course*13+j*7)%ceramicTints.length];
   roofPlate('Tile_Red',x0,x1,z0,z1,.043,.043+course*.002);counts.shelterTiles++;
  }
 }
 tint=[1,1,1];
 // Stone flagstones underneath the forward loading area (not a new walkway
 // or collider); door line x=+.25..+1.25 left clear of decorative sacks.
 for(let j=0;j<8;j++){
  const x=-1.58+j*.415;
  tint=stoneTints[j%stoneTints.length];
  box('Stone_Trim',x,x+.396,.015,.11,2.54,2.865);counts.loadingFlagstones++;
  box('Stone_Trim',x+.014,x+.388,.012,.08,2.88,3.13);counts.loadingFlagstones++;
 }
 tint=[1,1,1];
 // A timber sill and cleated doorway surround read in silhouette, using the
 // original source timber map; no collision or interaction geometry.
 for(const x of [.19,1.26])box('Timber',x-.032,x+.032,1.025,2.89,1.558,1.657);
 box('Timber',.11,1.35,2.87,2.99,1.548,1.665);
 box('Stone_Trim',.20,1.30,.96,1.04,1.54,1.69);
 // Linen is an authored procedural weave, not another downloaded asset.
 // The texture is deterministic, tiny (16x16 RGBA), repeating and opaque.
 const clothData=new Uint8Array(16*16*4);
 for(let z=0;z<16;z++)for(let x=0;x<16;x++){
  const b=(z*16+x)*4,v=((x^z)&1?8:-6)+((x%4===0||z%4===0)?-10:2);
  clothData[b]=194+v;clothData[b+1]=169+v;clothData[b+2]=124+v;clothData[b+3]=255;
 }
 const clothMap=new T.DataTexture(clothData,16,16,T.RGBAFormat);
 clothMap.colorSpace=T.SRGBColorSpace;clothMap.wrapS=clothMap.wrapT=T.RepeatWrapping;
 clothMap.magFilter=T.LinearFilter;clothMap.minFilter=T.LinearMipmapLinearFilter;
 clothMap.generateMipmaps=true;clothMap.repeat.set(7,7);clothMap.needsUpdate=true;
 materialByName.set('linen',new T.MeshStandardMaterial({name:'r6-handwoven-grain-sack',map:clothMap,roughness:1,metalness:0}));
 for(const [cx,cz,rot,scale] of [[1.49,2.27,.16,1],[1.43,2.61,-.20,.9],[-1.43,2.46,.35,.82]]){
  const rings=[[.09,.125],[.17,.182],[.39,.18],[.54,.111],[.58,.055]];
  const p=(i,k)=>{const [y,r]=rings[i],th=rot+k*Math.PI/5,r2=r*(k%2?.96:1);return [cx+Math.cos(th)*r2*scale,.10+y*scale,cz+Math.sin(th)*r2*.75*scale]};
  tint=[.89+scale*.11,.87+scale*.13,.85+scale*.15];
  for(let i=0;i<rings.length-1;i++)for(let k=0;k<10;k++){
   const pts=[p(i,k),p(i,k+1),p(i+1,k+1),p(i+1,k)],a=new T.Vector3(...pts[0]),b=new T.Vector3(...pts[1]),c=new T.Vector3(...pts[2]);
   const n=b.sub(a).cross(c.sub(a)).normalize(),mid=pts.reduce((v,p)=>v.add(new T.Vector3(...p)),new T.Vector3()).multiplyScalar(.25);
   if(n.dot(new T.Vector3(mid.x-cx,0,mid.z-cz))<0)n.negate();
   quad('linen',pts,n.toArray());
  }
  // Cap the tied neck without a false square silhouette.
  const crown=[cx,.10+.595*scale,cz];for(let k=0;k<10;k++){
   const a=p(4,k),b=p(4,k+1);quad('linen',[a,b,crown,crown],[0,1,0]);
  }
  tint=[.56,.43,.29];box('linen',cx-.061*scale,cx+.061*scale,.10+.555*scale,.10+.57*scale,cz-.048*scale,cz+.048*scale);
  counts.grainSacks++;
 }
 tint=[1,1,1];

 let triangles=0;const geometries=[];
 for(const [key,q] of rows){const source=materialByName.get(key);ck(source?.isMeshStandardMaterial,'licensed source or original detail material '+key);const m=['linen','banner'].includes(key)?source:source.clone();m.vertexColors=true;
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(q.position,3));g.setAttribute('normal',new T.Float32BufferAttribute(q.normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(q.uv,2)); g.setAttribute('color',new T.Float32BufferAttribute(q.color,3));g.computeBoundingBox();g.computeBoundingSphere();const mesh=new T.Mesh(g,m);mesh.name='r6-granary:'+key;mesh.castShadow=mesh.receiveShadow=true;body.add(mesh);triangles+=q.position.length/9;geometries.push(g);}
 return {...counts,triangles,materialBuckets:rows.size,originalSourceGeometryUnchanged:true,actualR6WorkingGranary:true,actualSourcePBRMapsRetained:true,actualPerTileVertexTint:true,actualProceduralWeaveSize:16};
}

export async function loadCurrentCompletedStorehouse({renderer,base,manifestPin}){
 ck(renderer?.backend?.isWebGLBackend===true&&(isSpacingRendererHostAdmitted(window))&&manifestPin?.sha256===MANIFEST&&manifestPin.bytes===2033,'explicit exact private WebGPU source');
 const raw=await exact(base,manifestPin),m=JSON.parse(new TextDecoder().decode(raw));
 ck(m.schema==='vc-actual-current-completed-storehouse-native-source/1'&&m.actual_native_source_qualified===true&&m.actual_original_source_sha256===DONOR&&m.actual_native_receipt_sha256==='e936db092462e6048e45df7141ae707c38f222ab0f2c30a2631ba32adeeb646c'&&m.actual_native_render_equivalence===false&&m.public===false&&m.audit.sha256===AUDIT&&m.teams?.length===2,'actual native source admission manifest');
 const [auditBytes,creditBytes]=await Promise.all([exact(base,m.audit),exact(base,m.credits)]),audit=JSON.parse(new TextDecoder().decode(auditBytes)),credits=new TextDecoder().decode(creditBytes);
 ck(audit.schema==='vc-current-native-completed-storehouse-independent-source/1'&&audit.actual_source_qualified===true&&audit.actual_native_geometry_array_dedup_exact===true&&audit.public===false&&audit.actual_rows?.length===3&&credits.includes('Granary / Storehouse')&&credits.includes('8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f')&&credits.includes('Creative Commons Attribution 4.0'),'actual native independent audit and authorized source credit');
 const templates=new Map(),teamKeys=new Set();
 for(const p of m.teams){ck(p.team in PIN&&p.sha256===PIN[p.team]&&!teamKeys.has(p.team),'actual unique team variant');teamKeys.add(p.team);}
 // Manifest is exact; exactly two independent pinned team variants. Separate
 // parsers keep GLTF decoder state independent, preserve original mesh checks
 // and install templates in their original order only after both succeed.
 const variants=await Promise.all(m.teams.map(async p=>{
  const loader=new GLTFLoader();
  const row=audit.actual_rows.find(x=>x.team===p.team&&x.role===p.source_role);
  ck(row&&row.glb_sha256===p.sha256&&row.glb_bytes===p.bytes&&row.source_receipt_sha256===p.source_receipt_sha256&&row.actual_source_transform&&row.actual_min_mask_boundary_clearance>.82&&row.actual_triangles===2428&&row.actual_native_full_current_cells===25&&row.actual_full_native_square_mask_triangle_support===true&&row.actual_native_local_geometry_verified===true&&row.actual_original_source_sha256===DONOR&&row.actual_native_render_equivalence===false,'actual qualified team source geometry');
  const b=await exact(base,p),j=glbJSON(b);ck(j.nodes?.length===2&&j.nodes[0].name==='ActualPaidStorehouseSource'&&j.nodes[1].name==='GranaryBody'&&j.meshes?.length===1&&j.meshes[0].primitives?.length===6&&j.materials?.length===6&&arr(j.nodes[1].scale,[.55,.55,.55])&&arr(j.nodes[1].translation,row.actual_source_transform.origin),'actual native source local root and scale');
  const seen=new Set(),proof=new Map(row.actual_materials.map(x=>[x.name,x]));for(const prim of j.meshes[0].primitives){const mat=j.materials[prim.material],a=proof.get(mat.name),pbr=mat.pbrMetallicRoughness??{},n=j.accessors[prim.indices]?.count??j.accessors[prim.attributes.POSITION].count;ck(a&&!seen.has(mat.name)&&EXPECT[mat.name]===n/3&&a.triangles===n/3&&prim.mode===4&&arr(pbr.baseColorFactor??[1,1,1,1],a.export_color)&&near(pbr.roughnessFactor??1,a.roughness)&&near(pbr.metallicFactor??1,a.metallic)&&!!pbr.baseColorTexture===Object.hasOwn(a.textures,'albedo_texture')&&!!mat.normalTexture===Object.hasOwn(a.textures,'normal_texture')&&!pbr.metallicRoughnessTexture&&!mat.occlusionTexture&&(!mat.alphaMode||mat.alphaMode==='OPAQUE'),'actual native material/source primitive contract '+mat.name);seen.add(mat.name);}
  const scene=(await loader.parseAsync(b,base)).scene;scene.updateMatrixWorld(true);const loaded=new Set();let tri=0;const meshes=[];
  scene.traverse(n=>{if(!n.isMesh)return;const mat=n.material,a=proof.get(mat?.name),g=n.geometry,count=g?.index?.count??g?.getAttribute('position')?.count;ck(!n.isSkinnedMesh&&!Array.isArray(mat)&&mat?.isMeshStandardMaterial&&a&&!loaded.has(mat.name)&&count/3===a.triangles&&g.getAttribute('position')&&g.getAttribute('normal')&&(!(mat.map||mat.normalMap)||g.getAttribute('uv'))&&near(mat.roughness,a.roughness)&&near(mat.metalness,a.metallic)&&arr(mat.color.toArray(),a.export_color.slice(0,3))&&near(mat.opacity,a.export_color[3])&&!mat.transparent&&!!mat.map===Object.hasOwn(a.textures,'albedo_texture')&&!!mat.normalMap===Object.hasOwn(a.textures,'normal_texture')&&!mat.roughnessMap&&!mat.metalnessMap&&!mat.aoMap,'actual loaded native painted material '+mat?.name);if(mat.map)ck(a.textures.albedo_texture.actual_rgb_pixels_exact,'source native albedo pixels confirmed');if(mat.normalMap)ck(near(Math.abs(mat.normalScale.x),1)&&near(Math.abs(mat.normalScale.y),1),'actual source normal scale');tri+=count/3;loaded.add(mat.name);n.castShadow=true;n.receiveShadow=true;meshes.push(n);});
  ck(tri===2428&&loaded.size===6&&meshes.length===6,'actual six native source meshes');const body=scene.getObjectByName('GranaryBody');ck(body,'actual source local body');const byMaterial=new Map(meshes.map(n=>[n.material.name,n.material]));const detail=buildStorageDetail(body,byMaterial,p.team);return {scene,row,p,detail};
 }));
 for(const t of variants)templates.set(t.p.team,t);
 ck(templates.size===2,'actual both native teams');
 return {mount(s,a){const mask=maskOf(s,a),t=templates.get(a.team);ck(t,'actual team source');const node=t.scene.clone(true);node.name='Actual current native completed storehouse '+a.id;node.position.fromArray(a.world);node.rotation.y=a.yaw;node.updateMatrixWorld(true);let triangles=0;const point=new T.Vector3();node.traverse(n=>{if(!n.isMesh)return;const g=n.geometry,pos=g.getAttribute('position'),ix=g.index,count=ix?.count??pos.count;for(let i=0;i<count;i+=3){const tri=[];for(let k=0;k<3;k++){const at=ix?ix.getX(i+k):i+k;point.fromBufferAttribute(pos,at).applyMatrix4(n.matrixWorld);tri.push([point.x,point.z]);}ck(triangleSupported(s.terrain,mask,tri),'actual completed storehouse triangle outside full native current mask');triangles++;}});ck(triangles===2428+t.detail.triangles,'all original and authored storehouse triangles supported');return {node,key:fitKey(s,a),evidence:{actual_completed_storehouse_source:true,actual_source_team:a.team,actual_source_sha256:t.p.sha256,actual_source_manifest_sha256:MANIFEST,actual_independent_source_audit_sha256:AUDIT,actual_source_triangles:2428,actual_current_occupied_cells:25,actual_full_triangle_support:true,actual_native_source_factory_sha:'bccb24e83c8ac74b9c88d2b35b96c2aef9935d96',actual_source_materials:t.row.actual_materials.map(x=>x.name),actual_native_albedo_pixels_exact:true,actual_native_normal_texture_conversion_equivalence:false,actual_native_render_equivalence:false,actual_source_geometry_preserved:true,actual_authored_storage_detail:t.detail,actual_rendered_triangles:triangles,actual_model_mutation:true,public:false}};},canReuse(s,a,row){maskOf(s,a);return row?.key===fitKey(s,a);},dispose(){const gs=new Set(),ms=new Set(),tx=new Set();for(const t of templates.values())t.scene.traverse(n=>{if(!n.isMesh)return;gs.add(n.geometry);ms.add(n.material);for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap'])if(n.material[k])tx.add(n.material[k]);});for(const g of gs)g.dispose();for(const m of ms)m.dispose();for(const x of tx)x.dispose();templates.clear();}};
}
