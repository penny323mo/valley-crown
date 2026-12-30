import {exclusiveGLTFOwner} from "./r94-private-art-ownership.mjs";
import {makeStartupRollback} from "./r93-startup-lifetime.mjs";
import {createVerifiedKTX2} from "./verified-decoder-byte-pool.mjs";
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r83-startup-admission.mjs";
/** Source-only original current food/iron stock presentation, no new resource,
 * quantity, occupancy, collision, model authority or hidden map data. */
import * as T from 'three/webgpu';
import {texture,positionLocal,dot,vec3,float,sin,smoothstep,mix} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {MAPS,cellIndex,physicalCenter} from './actual-topology.mjs';
import {authorizedMask,aabbSupported,triangleSupported} from './actual-footprint-fit-r33.mjs';
import {createR286bIronstoneLedge} from './compatibility-r33-sat-mineral-atlas.mjs';
import {chooseHarvestBasket} from './harvest-basket-r32.mjs';
const Apple={file:'apple-tree-lod2.glb',bytes:482968,sha:'d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100',source:4398,real:3366,zero:1032,bounds:[[-2.614549398422241,-.20000000298023224,-2.113589064284073],[2.6977665424346924,4.809567453724481,2.87397146582236]]};
const OLD={berry:{key:'stock:0',sha:'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767',tris:584},ore:{key:'stock:2',sha:'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db',tris:2040}};
const dec={'basis_transcoder.js':[57529,'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1'],'basis_transcoder.wasm':[527333,'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a'],'meshopt_decoder.module.js':[28989,'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47']};
const ck=(x,m)=>{if(!x)throw Error('HOLD nonwood '+m)},eq=(a,b,e=1e-5)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((n,i)=>Number.isFinite(n)&&Math.abs(n-b[i])<=e),hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exactly(u,n,h){ck(u.origin===location.origin,'origin');const r=await fetch(u,{cache:'no-store'});ck(r.ok,'asset HTTP');const b=await r.arrayBuffer();ck(b.byteLength===n&&await hash(b)===h,'asset source bytes');return b;}
function triangleWalk(root,fn){let total=0;const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();root.updateMatrixWorld(true);root.traverse(n=>{if(!n.isMesh)return;const g=n.geometry,p=g.getAttribute('position'),normal=g.getAttribute('normal'),uv=g.getAttribute('uv'),idx=g.index,N=idx?.count??p?.count;const mats=Array.isArray(n.material)?n.material:[n.material];ck(!n.isSkinnedMesh&&p&&normal&&mats.every(m=>!m?.map||!!uv)&&N%3===0,'actual static attributes');for(let i=0;i<N;i+=3){const ids=[0,1,2].map(k=>idx?idx.getX(i+k):i+k);a.fromBufferAttribute(p,ids[0]).applyMatrix4(n.matrixWorld);b.fromBufferAttribute(p,ids[1]).applyMatrix4(n.matrixWorld);c.fromBufferAttribute(p,ids[2]).applyMatrix4(n.matrixWorld);ck(fn(a,b,c,n,ids)!==false,'triangle geometry');total++;}});return total;}
function sourceTemplate(row,expected){ck(row?.scene&&row.row?.sha256===expected.sha&&row.row?.triangles===expected.tris&&row.row?.actual_reusable_audit&&!row.row.world_geometry,'actual prior source identity');const clone=row.scene.clone(true);ck(triangleWalk(clone,()=>true)===expected.tris,'actual prior source triangles');const box=new T.Box3().setFromObject(clone,true);ck(!box.isEmpty()&&box.min.y>=-.005&&box.max.y>0,'grounded donor bounds');return {root:clone,box,tri:expected.tris,sha:expected.sha};}
function applePrototype(g,owner){ck(g.animations.length===0,'static orchard source');const root=g.scene;root.updateMatrixWorld(true);const box=new T.Box3().setFromObject(root,true);ck(eq(box.min.toArray(),Apple.bounds[0],.002)&&eq(box.max.toArray(),Apple.bounds[1],.002),'exact creator bounds');const rows=[],counts=new Map(),keepIndex=new Map(),u=new T.Vector3(),v=new T.Vector3();let zero=0;
 root.traverse(n=>{if(!n.isMesh)return;const m=n.material;ck(!Array.isArray(m)&&m.isMeshStandardMaterial&&m.map&&!m.transparent,'actual apple materials');const name=m.name,leaf=name==='apple_leaves_lod2',fruit=name==='apple_lod2',bark=name==='apple_bark_lod2';ck(leaf||fruit||bark,'creator material identity');ck(!!m.normalMap===!fruit&&!m.roughnessMap&&!m.metalnessMap&&!m.aoMap&&Math.abs(m.alphaTest-(leaf?.5:0))<1e-6&&m.side===(leaf||fruit?T.DoubleSide:T.FrontSide),'creator map/alpha contract');ck(n.geometry.index,'exact indexed donor');keepIndex.set(n,[]);counts.set(n,{material:name,source:0,zero:0,kept:0});});
 const all=triangleWalk(root,(a,b,c,n,ids)=>{const r=counts.get(n);r.source++;const cross=u.subVectors(b,a).cross(v.subVectors(c,a));const length=cross.length();if(length===0){ck(r.material==='apple_lod2','zero triangle only fruit');r.zero++;zero++;}else{ck(length>=1e-10,'near-zero source triangle');keepIndex.get(n).push(...ids);r.kept++;}return true;});
 ck(all===Apple.source&&zero===Apple.zero&&counts.size===4,'exact source zero-only removal count');for(const[n,r]of counts){if(r.zero){const before=n.geometry;n.geometry=before.clone();n.geometry.setIndex(keepIndex.get(n));owner.retireGeometry(before);}rows.push(r);}ck(triangleWalk(root,()=>true)===Apple.real&&rows.filter(x=>x.zero).length===1,'real filtered topology');return {root,box,tri:Apple.real,sha:Apple.sha,repair:{source_triangles:all,exact_zero_removed:zero,nonzero_triangles_retained:Apple.real,parts:rows,source_materials_unchanged:true}};
}
// Only the exact authorized iron photogrammetry template receives a local
// mineral material. Existing licensed base/normal/roughness textures stay;
// authored iron/oxide surface strata do not create geometry, quantity or ore.
function portIronOutcrop(src,onOwned){
 let port=null;src.root.traverse(n=>{if(!n.isMesh)return;const m=n.material;
 ck(!port&&!Array.isArray(m)&&m.isMeshStandardMaterial&&m.name==='boulder_01'&&m.map&&m.normalMap&&m.roughnessMap&&m.side===T.DoubleSide&&!m.transparent&&m.alphaTest===0&&m.metalness===0,'exact iron source PBR family');
 port=new T.MeshStandardNodeMaterial({name:'VC_CURRENT_WEATHERED_IRON_SOURCE',map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughness:m.roughness,roughnessMap:m.roughnessMap,metalness:m.metalness,metalnessMap:m.metalnessMap,side:m.side,transparent:m.transparent,depthTest:m.depthTest,depthWrite:m.depthWrite,opacity:m.opacity,alphaTest:m.alphaTest,toneMapped:m.toneMapped});
 onOwned(port);
 const sample=texture(m.map).rgb,luma=dot(sample,vec3(.23,.68,.09)),P=positionLocal;
 const strata=sin(P.y.mul(13.1).add(P.x.mul(4.3)).add(sin(P.z.mul(6.7)).mul(.55)));
 const vein=smoothstep(.70,.96,strata).mul(smoothstep(.045,.18,luma)).mul(.76);
 const oxide=smoothstep(.18,.72,strata).mul(float(1).sub(vein)).mul(.34);
 const rock=sample.mul(vec3(.89,.95,1.00)),oxidized=sample.mul(vec3(1.04,.69,.42)),iron=sample.mul(vec3(.56,.64,.67)).add(vec3(.020,.024,.026));
 port.colorNode=mix(mix(rock,oxidized,oxide),iron,vein);
 port.roughnessNode=mix(texture(m.roughnessMap).g.mul(m.roughness),float(.60),vein);port.metalnessNode=vein.mul(.24);
 ck(port.map===m.map&&port.normalMap===m.normalMap&&port.normalScale.equals(m.normalScale)&&port.roughnessMap===m.roughnessMap,'original iron texture/normal identity');n.material=port;
 });ck(port,'exact iron material port');return port;
}

// Original R5 render-only, source-surface-attached fruit models. The world
// stock is still one exact native finite stock and no gameplay node is added.
function adornSourceFruit(src,kind,own){
 ck(kind==='apple'||kind==='berry','admitted R5 source fruit kind');
 const bounds=src.box,root=src.root,center=bounds.getCenter(new T.Vector3());
 const lo=bounds.min,hi=bounds.max,source=src.tri,points=[],cross=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3();
 // Apple anchors are centroids of the actual fruit polygons, not invented
 // floating coordinates. Berry anchors are actual source upper shrub faces.
 triangleWalk(root,(a,b,c,n)=>{
  const p=a.clone().add(b).add(c).multiplyScalar(1/3);const N=cross.copy(u.subVectors(b,a)).cross(v.subVectors(c,a));const area=N.length();if(area<1e-8)return true;
  if(kind==='apple'){if(n.material?.name!=='apple_lod2')return true;}
  else if(p.y<lo.y+(hi.y-lo.y)*.57||area<.003)return true;
  const edge=kind==='apple'?.30:.125;
  if(p.x<lo.x+edge||p.x>hi.x-edge||p.z<lo.z+edge||p.z>hi.z-edge||p.y<lo.y+edge)return true;
  points.push({p,score:p.y+.5*Math.hypot(p.x-center.x,p.z-center.z)});return true;
 });
 points.sort((a,b)=>b.score-a.score||a.p.x-b.p.x||a.p.z-b.p.z);
 const picked=[],max=kind==='apple'?20:8,spacing=kind==='apple'?.43:.22;
 for(const {p} of points){if(picked.length===max)break;if(picked.every(q=>q.distanceTo(p)>spacing))picked.push(p);}
 // Surface samples can vary per source; no geometry if the actual source
 // does not have an admitted fruit anchor. Never invent a fallback object.
 if(!picked.length)return null;

 // Fruit geometry remains attached only to admitted source triangle centroids.
 // Variety is pigment (russet/golden-green ripe apples, dark crimson berries),
 // not a native stock count or a claim about individual gathered fruit.
 const position=[],normal=[],color=[],uv=[],palette=(kind==='apple'?
 ['#bd3d27','#c95828','#d0a24b','#9ca543','#d2b453','#a23525']:
 ['#99512f','#b34237','#802f3b','#b45a47','#672333','#a36b56']).map(x=>new T.Color(x)),
 stems=new T.Color('#62412a'),leaves=new T.Color('#536d31'),tau=Math.PI*2;
 const emit=(a,b,c,paint)=>{
  const N=new T.Vector3().subVectors(b.point,a.point).cross(new T.Vector3().subVectors(c.point,a.point));
  if(N.lengthSq()<1e-12)return;const outward=a.n.clone().add(b.n).add(c.n);
  if(N.dot(outward)<0)[b,c]=[c,b];
  for(const x of [a,b,c]){position.push(...x.point.toArray());normal.push(...x.n.toArray());const C=paint(x);color.push(C.r,C.g,C.b);uv.push(...x.uv);}
 };
 const fruit=(p,rx,ry,rz,ci,phase)=>{
  const ring=(theta,phi)=>{
   const t=Math.cos(theta),r=Math.sin(theta),angle=phi+phase;
   // Real apple shoulders and tapered calyx; shallow polar dimples and
   // naturally irregular radial lobes. Berries stay near-round, not apples.
   const shoulders=kind==='apple'?1+.11*Math.cos(5*angle)*r+.11*t:1+.035*Math.cos(3*angle)*r;
   const dimple=kind==='apple'?.20*Math.pow(Math.abs(t),8):.04*Math.pow(Math.abs(t),6);
   const y=t*(1-dimple),x=r*Math.cos(phi)*shoulders,z=r*Math.sin(phi)*shoulders;
   const n=new T.Vector3(x/rx,t/ry,z/rz).normalize(),point=p.clone().add(new T.Vector3(x*rx,y*ry,z*rz));
   return {point,n,uv:[phi/tau,theta/Math.PI],angle,t};
  };
  const paint=x=>{
   const pole=x.t,blush=.5+.5*Math.cos(2*x.angle+phase),fleck=.5+.5*Math.sin(17*x.angle+pole*25+phase);
   return palette[ci].clone().lerp(palette[(ci+2)%palette.length],kind==='apple'?.14*blush:.10*blush)
    .multiplyScalar(.84+.13*Math.max(0,pole)+.09*fleck);
  };
  const rings=4,sectors=7;
  for(let i=0;i<rings;i++)for(let j=0;j<sectors;j++){
   const a=ring(Math.PI*i/rings,tau*j/sectors),b=ring(Math.PI*(i+1)/rings,tau*j/sectors),
    c=ring(Math.PI*(i+1)/rings,tau*(j+1)/sectors),d=ring(Math.PI*i/rings,tau*(j+1)/sectors);
   if(i>0)emit(a,b,d,paint);if(i<rings-1)emit(b,c,d,paint);
  }
  if(kind==='apple'){
   // Short natural stalk and a single thin curved leaf on some apples. No
   // overhead markers or extra object/draw; stays in the same source envelope.
   const y=p.y+ry*.77,dx=Math.cos(phase)*rx*.12,dz=Math.sin(phase)*rz*.12;
   const stemPoint=(j,top)=>{
    const a=tau*j/4,r=rx*(top?.045:.061),h=top?ry*.23:0;
    return {point:new T.Vector3(p.x+Math.cos(a)*r+(top?dx:0),y+h,p.z+Math.sin(a)*r+(top?dz:0)),n:new T.Vector3(Math.cos(a),.1,Math.sin(a)).normalize(),uv:[.5,.84]};
   };
   const shade=x=>stems.clone().multiplyScalar(.84+.10*x.n.y);
   for(let j=0;j<4;j++){emit(stemPoint(j,false),stemPoint(j,true),stemPoint(j+1,false),shade);emit(stemPoint(j,true),stemPoint(j+1,true),stemPoint(j+1,false),shade);}
   if(ci%2===0){
    const point=(u,v,h)=>({point:new T.Vector3(p.x+dx+rx*(u*Math.cos(phase)-v*Math.sin(phase)),y+ry*h,p.z+dz+rz*(u*Math.sin(phase)+v*Math.cos(phase))),n:new T.Vector3(0,1,0),uv:[.5,.9]});
    const a=point(0,0,.20),b=point(.64,.22,.25),c=point(1.01,0,.11),d=point(.64,-.22,.22),e=point(.60,0,.31);
    const shade=x=>leaves.clone().multiplyScalar(.89+.12*(x.point.y-y)/ry);
    emit(a,b,e,shade);emit(b,c,e,shade);emit(c,d,e,shade);emit(d,a,e,shade);
   }
  }
 };
 let fruitCount=0;
 for(const [i,p] of picked.entries()){
  const angle=i*2.399963,rad=kind==='apple'?.177+.022*Math.sin(i*1.91):.071+.007*Math.cos(i*2.17),ci=(i*7+(i>>1))%palette.length;
  const offsets=kind==='apple'?[[0,0,0]]:[[0,.022,0],[.065*Math.cos(angle),-.016,.065*Math.sin(angle)],[.064*Math.cos(angle+2.05),-.026,.064*Math.sin(angle+2.05)]];
  for(const [j,[dx,dy,dz]] of offsets.entries()){fruit(p.clone().add(new T.Vector3(dx,dy,dz)),rad,rad*(kind==='apple'?.91:.94),rad*.97,ci,angle+j*.4);fruitCount++;}
 }
 if(!position.length)return null;
 const g=new T.BufferGeometry();own.ownGeometry(g);g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeBoundingBox();g.computeBoundingSphere();
 const mat=new T.MeshStandardMaterial({name:'R10 authored ripe '+kind,vertexColors:true,roughness:kind==='apple'?.31:.48,metalness:0});own.material(mat);const mesh=new T.Mesh(g,mat);mesh.name='actual-source-attached-r5-'+kind;mesh.castShadow=false;mesh.receiveShadow=true;
 // Coordinates above are absolute in the unplaced source mesh hierarchy.
 // Convert back to its root local frame before mounting the source prototype.
 root.updateMatrixWorld(true);mesh.matrix.copy(root.matrixWorld.clone().invert());mesh.matrixAutoUpdate=false;root.add(mesh);root.updateMatrixWorld(true);
 const extra=position.length/9;const newBox=new T.Box3().setFromObject(root,true);
 ck(triangleWalk(root,()=>true)===source+extra,'all R5 original and authored fruit triangles');
 src.tri+=extra;src.box=newBox;src.r5Fruit={source_triangles:source,authored_triangles:extra,source_surface_anchors:picked.length,fruit_models:fruitCount,merged_material_draws:1,source_geometry_unchanged:true,native_quantity_unchanged:true};
 // Apple source owned by pilot; berry is an independently cloned source and
 // new resources alone need disposal, never dispose shared donor geometry.
 return {geometry:g,material:mat};
}


// One merged decorative mesh per blueprinted native stock. The old R5 source
// fruit meshes are renderer-owned overlays, so baking them into the stock
// local coordinates changes neither the admitted donor nor its material/UVs.
function createR10OrchardMaterial(){
 const n=16,bytes=new Uint8Array(n*n*4);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=4*(y*n+x);bytes[i]=255;bytes[i+1]=y<n/2?153:240;bytes[i+2]=0;bytes[i+3]=255;}
 const rough=new T.DataTexture(bytes,n,n,T.RGBAFormat,T.UnsignedByteType);
 rough.wrapS=rough.wrapT=T.ClampToEdgeWrapping;rough.magFilter=rough.minFilter=T.NearestFilter;rough.needsUpdate=true;
 return {map:rough,material:new T.MeshStandardMaterial({name:'VC_R10_SOURCE_FRUIT_AND_ORCHARD_EARTH',vertexColors:true,roughness:1,roughnessMap:rough,metalness:0,side:T.DoubleSide})};
}
function mergeR10FoodDetails(root,row,t,mask,decor){
 const pieces=[];root.traverse(n=>{if(n.isMesh&&/^actual-source-attached-r5-(apple|berry)$/.test(n.name))pieces.push(n);});
 if(!pieces.length)return null;
 const position=[],normal=[],color=[],uv=[],P=new T.Vector3(),N=new T.Vector3();
 const inv=root.matrixWorld.clone().invert(),brown=['#50422c','#645039','#735b38','#86734b','#665635'].map(x=>new T.Color(x));
 let fruitTri=0;
 for(const n of pieces){
  const g=n.geometry,p=g.getAttribute('position'),no=g.getAttribute('normal'),c=g.getAttribute('color'),u=g.getAttribute('uv'),idx=g.index;
  ck(p&&no&&c&&u&&(!idx||idx.count%3===0),'exact original authored fruit merge attributes');
  const mat=inv.clone().multiply(n.matrixWorld),nm=new T.Matrix3().getNormalMatrix(mat),length=idx?.count??p.count;
  for(let i=0;i<length;i++){const j=idx?idx.getX(i):i;P.fromBufferAttribute(p,j).applyMatrix4(mat);N.fromBufferAttribute(no,j).applyNormalMatrix(nm);
   position.push(...P.toArray());normal.push(...N.toArray());color.push(c.getX(j),c.getY(j),c.getZ(j));uv.push(u.getX(j),.08+.35*u.getY(j));
  }fruitTri+=length/3;
 }
 // Quiet irregular earth and fallen leaf flecks around the orchard trunk.
 // Not a decal across neighboring cells: every triangle and combined AABB
 // must pass the existing strict SAT support before geometry is admitted.
 const count=19,angle=row.id*.71,seed=x=>{const v=Math.sin(x*127.1+row.id*19.71)*43758.5453;return v-Math.floor(v)};
 const rings=r=>Array.from({length:count},(_,j)=>{const a=j/count*Math.PI*2+angle,w=.84+.13*Math.sin(j*2.4+angle)+.05*seed(j);
   return [Math.cos(a)*r*w,.014+.002*seed(j+99),Math.sin(a)*r*w*.72];});
 const center=[0,.018,-.04];let soil=[],soilR=0;
 const validate=pts=>triangleSupported(t,mask,pts.map(([x,y,z])=>[x+row.world[0],z+row.world[2]]));
 const donorBounds=new T.Box3().setFromObject(root,true);
 for(const r of [1.20,1.10,.99,.85,.68,.52]){
  const inner=rings(r*.57),outer=rings(r);const rows=[];
  for(let j=0;j<count;j++){
   const k=(j+1)%count,pattern=(j+row.id)%brown.length;
   rows.push([center,inner[k],inner[j],0],[inner[j],inner[k],outer[j],pattern],[inner[k],outer[k],outer[j],(pattern+1)%brown.length]);
  }
  const a=outer.map(p=>p[0]+row.world[0]),b=outer.map(p=>p[2]+row.world[2]),
   min=[Math.min(donorBounds.min.x,...a),Math.min(donorBounds.min.z,...b)],max=[Math.max(donorBounds.max.x,...a),Math.max(donorBounds.max.z,...b)];
  if(!aabbSupported(t,mask,min,max)||!rows.every(q=>validate(q.slice(0,3))))continue;
  // Dozens of low, mottled fallen brown and ochre leaf fragments add organic
  // detail. Color changes only; they do not represent individual resources.
  for(let i=0;i<36;i++){
    const a=seed(i+150)*Math.PI*2,d=r*(.24+.57*seed(i+250)),x=Math.cos(a)*d,z=Math.sin(a)*d*.68,rot=seed(i+350)*Math.PI*2,l=.052+.062*seed(i+450);
    const A=[x-Math.cos(rot)*l,.022,z-Math.sin(rot)*l],B=[x+Math.sin(rot)*l*.49,.028,z-Math.cos(rot)*l*.49],C=[x+Math.cos(rot)*l,.022,z+Math.sin(rot)*l],
     D=[x-Math.sin(rot)*l*.42,.023,z+Math.cos(rot)*l*.42];
    if(validate([A,B,C])&&validate([A,C,D]))rows.push([A,B,C,5+i%3],[A,C,D,5+(i+1)%3]);
  }
  // Exposed tapering roots originate at actual low bark triangle
  // centroids on the existing orchard render, never at an inferred stock center.
  const tree=root.getObjectByName('nonwood-art:orchard-apple');const bark=[];
  if(tree)triangleWalk(tree,(a,b,c,n)=>{
   if(n.material?.name!=='apple_bark_lod2')return true;
   const p=a.clone().add(b).add(c).multiplyScalar(1/3).applyMatrix4(inv);
   if(p.y>=.003&&p.y<=.19&&Math.hypot(p.x-tree.position.x,p.z-tree.position.z)<.44)bark.push(p);
   return true;
  });
  const roots=[];
  if(bark.length){
   const cx=bark.reduce((s,p)=>s+p.x,0)/bark.length,cz=bark.reduce((s,p)=>s+p.z,0)/bark.length;
   for(let k=0;k<5;k++){
    const a=k*2*Math.PI/5+angle,dx=Math.cos(a),dz=Math.sin(a),near=bark.reduce((p,q)=>(q.x-cx)*dx+(q.z-cz)*dz>(p.x-cx)*dx+(p.z-cz)*dz?q:p);
    const d=.28+.07*seed(k+430),w=.045+.018*seed(k+530),x=near.x,z=near.z,y=Math.max(.025,Math.min(.10,near.y));
    const A=[x-dz*w,.019,z+dx*w],B=[x,y,z],C=[x+dz*w,.019,z-dx*w],E=[x+dx*d,.018,z+dz*d],F=[x+dx*d*.53,.043,z+dz*d*.53];
    const ts=[[A,B,F,8],[B,C,F,8],[A,F,E,8],[F,C,E,8]];
    // Same native triangle SAT; no root that enters a neighboring cell.
    if(ts.every(q=>validate(q.slice(0,3))))roots.push(...ts);
   }
  }
  rows.push(...roots);
  soil=rows;soilR=r;break;
 }
 const leafColors=['#ad884c','#9c7541','#696037','#554023'].map(x=>new T.Color(x));
 for(const [a,b,c,ci] of soil){
  const q=ci<5?brown[ci]:leafColors[ci-5],margin=new T.Color('#48542f'),core=new T.Color('#463c2b');
  const rootFace=ci===8,N=rootFace?new T.Vector3().fromArray(b).sub(new T.Vector3().fromArray(a)).cross(new T.Vector3().fromArray(c).sub(new T.Vector3().fromArray(a))).normalize():null;
  const flip=rootFace&&N.y<0;
  if(flip)N.negate();
  for(const p of flip?[a,c,b]:[a,b,c]){
   position.push(...p);normal.push(...(N?N.toArray():[0,1,0]));
   const radius=Math.hypot(p[0],p[2]/.72)/Math.max(soilR,.001);
   const blend=Math.max(0,Math.min(1,(radius-.56)*2.25));
   const shade=q.clone();
   if(ci<5){shade.lerp(core,Math.max(0,.62-radius)*.67).lerp(margin,blend*(.63+.19*seed(p[0]*11+p[2]*7)));}
   shade.multiplyScalar(.94+.12*seed(p[0]*17+p[2]*13));
   color.push(shade.r,shade.g,shade.b);uv.push(.5,.85);
  }
 }
 // R32: fit one small medieval willow hamper in genuine current orchard.
 // It merges into the established fruit/earth draw, not a resource object.
 const low=[];
 if(soilR>=.85)triangleWalk(root,(a,b,c,n)=>{
  if(/^actual-source-attached-r5-(apple|berry)$/.test(n.name))return true;
  const ps=[a,b,c].map(v=>v.clone().applyMatrix4(inv));
  if(Math.min(...ps.map(v=>v.y))>.35||Math.max(...ps.map(v=>v.y))<.025)return true;
  low.push([Math.min(...ps.map(v=>v.x)),Math.max(...ps.map(v=>v.x)),Math.min(...ps.map(v=>v.z)),Math.max(...ps.map(v=>v.z))]);return true;
 });
 const blocked=(x,z,r)=>low.some(([a,b,c,d])=>x+r+.025>a&&x-r-.025<b&&z+r+.025>c&&z-r-.025<d);
 const boxFits=(x,z,r)=>aabbSupported(t,mask,[Math.min(donorBounds.min.x,row.world[0]+x-r),Math.min(donorBounds.min.z,row.world[2]+z-r)],
   [Math.max(donorBounds.max.x,row.world[0]+x+r),Math.max(donorBounds.max.z,row.world[2]+z+r)]);
 const hamper=chooseHarvestBasket({stockId:row.id,soilRadius:soilR,blocked,boxFits,validate:pts=>triangleSupported(t,mask,pts.map(([x,y,z])=>[x+row.world[0],z+row.world[2]]))});
 if(hamper)for(const f of hamper.faces){
  const C=new T.Color(f.color);
  for(const v of f.points){position.push(...v);normal.push(...f.normal);color.push(C.r,C.g,C.b);uv.push(.5,f.fruit?.30:.89);}
 }
 // Donors retain exact original meshes / material instances; only our
 // previously authored fruit geometry is flattened. No donor disposed here.
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeBoundingBox();g.computeBoundingSphere();
 // Float32 baking may nudge a triangle toward a strict cell edge. Recheck
 // actual final float32 positions *before* touching source scene children;
 // if a decorated result is not admissible, retain original licensed donor
 // scene and the independent source-attached fruit rather than hiding stock.
 const pos=g.getAttribute('position'),corners=[new T.Vector3(),new T.Vector3(),new T.Vector3()];
 for(let i=0;i<pos.count;i+=3){
   const xz=corners.map((v,j)=>{v.fromBufferAttribute(pos,i+j).applyMatrix4(root.matrixWorld);return [v.x,v.z]});
   if(!triangleSupported(t,mask,xz)){g.dispose();return null;}
 }
 const mergedWorld=g.boundingBox.clone().applyMatrix4(root.matrixWorld).union(donorBounds);
 if(!aabbSupported(t,mask,[mergedWorld.min.x,mergedWorld.min.z],[mergedWorld.max.x,mergedWorld.max.z])){g.dispose();return null;}
 const combined=new T.Mesh(g,decor.material);combined.name='actual-r10-stock-fruit-and-earth';combined.castShadow=false;combined.receiveShadow=true;
 for(const n of pieces)n.removeFromParent();root.add(combined);root.updateMatrixWorld(true);
 return {geometry:g,evidence:{status:'ACTUAL_R10_SOURCE_ORCHARD_DETAIL',source_attached_fruit_triangles:fruitTri,merged_prior_fruit_draws:pieces.length,actual_decoration_draws:1,fallen_leaf_earth_triangles:soil.length,actualR32HarvestBasket:hamper?{actual_model:true,actual_triangles:hamper.faces.length,actual_center:hamper.center,actual_radius:hamper.radius,actual_scale:hamper.scale,shared_orchard_draw:true,scenery_not_quantity:true}:null,earth_nominal_radius:soilR,source_fruit_shape:'dimpled asymmetrical apples with stalk/leaves and crimson berry clusters',actualR13FeatheredOrchardSoil:true,actualR13MatteRipeFruit:true,actualR18SourceBarkGroundRoots:soil.filter(q=>q[3]===8).length/4,actualR18NaturalRipeFruitColors:true,actualR18OrganicGroundLitter:true,actual_finite_stock_mask:true,native_quantity_unchanged:true,source_geometry_materials_unchanged:true}};
}

function relativeOffset(x,z,a){return [x*Math.cos(a)+z*Math.sin(a),-x*Math.sin(a)+z*Math.cos(a)];}
function cameraNear(v,p){const [,,w,h]=v.logical_rect,d=p.map((a,i)=>a-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0),r=w/h,high=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/r;return Math.abs(dot(v.basis[0]))<=high*r/2+4&&Math.abs(dot(v.basis[1]))<=high/2+4;}
function place(src,{x,z,yaw,scale,ys=scale}){const root=new T.Group(),n=src.root.clone(true),center=src.box.getCenter(new T.Vector3());n.position.x-=center.x;n.position.z-=center.z;n.position.y-=src.box.min.y;root.add(n);root.position.set(x,0,z);root.rotation.y=yaw;root.scale.set(scale,ys,scale);return root;}
function groupPlan(parts,row,t,mask,decor=null){const root=new T.Group();root.position.fromArray(row.world);for(const p of parts){const n=place(p.src,p);n.name='nonwood-art:'+p.name;root.add(n);}root.updateMatrixWorld(true);const bb=new T.Box3().setFromObject(root,true);if(!aabbSupported(t,mask,[bb.min.x,bb.min.z],[bb.max.x,bb.max.z]))return null;let tri=0;try{tri=triangleWalk(root,(a,b,c)=>triangleSupported(t,mask,[[a.x,a.z],[b.x,b.z],[c.x,c.z]]));}catch{return null;}const expected=parts.reduce((n,p)=>n+p.src.tri,0);ck(tri===expected,'all full source triangles');
 const decoration=row.kind===0&&decor?mergeR10FoodDetails(root,row,t,mask,decor):null;
 if(decoration){tri=triangleWalk(root,(a,b,c)=>triangleSupported(t,mask,[[a.x,a.z],[b.x,b.z],[c.x,c.z]]));ck(tri===expected+decoration.evidence.fallen_leaf_earth_triangles+(decoration.evidence.actualR32HarvestBasket?.actual_triangles??0),'R10 exact donor and admitted decoration triangles');bb.setFromObject(root,true);}
 root.traverse(n=>{if(n.isMesh){n.castShadow=n.name!=='actual-r10-stock-fruit-and-earth';n.receiveShadow=true;}});return{node:root,tri,decoration,parts:parts.map(({src,...p})=>({...p,source_sha256:src.sha,triangles:src.tri,...(src.repair?{actual_source_zero_face_repair:src.repair}:{}),...(src.r5Fruit?{actualR5AuthoredFruit:src.r5Fruit}:{})})),bounds:[bb.min.toArray(),bb.max.toArray()]};}
export async function createCurrentNonwoodStockPilot({renderer,entityGroup,templates,assetBase,decoderBase,mapCount,expectedBackend="webgpu",candidateIronstoneLedge=false}){
 ck(typeof candidateIronstoneLedge==='boolean'&&(!candidateIronstoneLedge||mapCount===4&&expectedBackend==='webgl2'&&(isSpacingRendererHostAdmitted(window))),'explicit private R286 natural square stock candidate');
 ck(MAPS[mapCount]&&["webgpu","webgl2"].includes(expectedBackend),'explicit private backend/count');const backend=renderer.backend?.isWebGPUBackend===true?"webgpu":renderer.backend?.isWebGLBackend===true?"webgl2":"unknown";ck(backend===expectedBackend,'actual renderer backend mismatch; no fallback');if(backend==="webgpu")ck(renderer.backend.device?.queue?.onSubmittedWorkDone,'actual WebGPU device/queue');else ck((renderer.backend.gl??renderer.backend.context) instanceof WebGL2RenderingContext,'actual WebGL2 context');const ab=new URL(assetBase,location.href),db=new URL(decoderBase,location.href);ck(ab.pathname.endsWith('/')&&db.pathname.endsWith('/'),'exact local asset directories');const rollback=makeStartupRollback(),owner=exclusiveGLTFOwner();try{
 const ktx=await createVerifiedKTX2(renderer,db.href);rollback.own("nonwood decoder",()=>ktx.dispose());rollback.own("private apple source",()=>owner.dispose());
 const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);
 const parsed=await loader.parseAsync(await exactly(new URL(Apple.file,ab),Apple.bytes,Apple.sha),'./');owner.capture(parsed.scene);let apple;
 try{apple=applePrototype(parsed,owner);}finally{owner.capture(parsed.scene);}
 const berry=sourceTemplate(templates.get(OLD.berry.key),OLD.berry),ore=sourceTemplate(templates.get(OLD.ore.key),OLD.ore);
 const appleFruit=adornSourceFruit(apple,'apple',owner);
 const berryOwner=exclusiveGLTFOwner();rollback.own("separate authored berry fruit only",()=>berryOwner.dispose());const berryFruit=adornSourceFruit(berry,'berry',berryOwner);let licensedOreMaterial=null;ore.root.traverse(n=>{if(n.isMesh){ck(!licensedOreMaterial,"one actual scanned material");licensedOreMaterial=n.material;}});const orePort=portIronOutcrop(ore,m=>rollback.own("borrower iron port material only",()=>m.dispose()));const ironstone=candidateIronstoneLedge?await createR286bIronstoneLedge({renderer,oreSource:ore,licensedMaterial:licensedOreMaterial,assetBase}):null;
 if(ironstone)rollback.own("private mineral material",()=>ironstone.dispose());
 const r10Decoration=createR10OrchardMaterial();rollback.own("orchard decoration",()=>{r10Decoration.material.dispose();r10Decoration.map.dispose();});let session=null,seq=-1,last=null;const live=new Map();const clear=id=>{const r=live.get(id);if(r){r.node.removeFromParent();r.decoration?.geometry.dispose();live.delete(id);}};const reset=()=>{for(const id of live.keys())clear(id);};
 function plan(row,t,mask){
  const large=row.cells.length>=19,rot=(row.id%4)*Math.PI/2,tries=[0,Math.PI/2,Math.PI,3*Math.PI/2];
  // Each part is exact real source geometry inside one actual stock, never a
  // separate gameplay object. All transforms pass the original SAT in groupPlan.
  const piece=(src,name,x,z,yaw,scale,ys,angle)=>{const [px,pz]=relativeOffset(x,z,angle);return {name,src,x:px,z:pz,yaw,scale,ys};};
  if(row.kind===2&&ironstone&&row.cells.length===9)return ironstone.instantiate(row,t,mask);
  if(row.kind===0){
   for(const scale of large?[.52,.47,.42,.37,.33]:[.36,.33,.30,.27])for(const density of [1,.91,.82])for(const yaw of tries){
    const a=yaw+rot,reach=large?.78:.53,bs=(large?.92:.70)*density;
    const p=groupPlan([
     piece(apple,'orchard-apple',-.12,-.16,a-.32,scale,scale*1.29,a),
     piece(berry,'berry-perimeter-a',reach*.91,.50,a+.56,bs*.95,bs*1.31,a),
     piece(berry,'berry-perimeter-b',-reach*.96,.34,a-1.68,bs*.82,bs*1.18,a)
    ],row,t,mask,r10Decoration);if(p){p.r13OrchardLayout=true;p.r18OrchardLayout=true;return p;}
    const prior=groupPlan([
     piece(apple,'orchard-apple',0,-.10,a,scale,scale,a),
     piece(berry,'berry-perimeter-a',reach,.48,a+.32,bs,bs*1.39,a),
     piece(berry,'berry-perimeter-b',-reach,.42,a-1.13,bs*.89,bs*1.27,a)
    ],row,t,mask,r10Decoration);if(prior)return prior;
   }
  }else{
   for(const scale of large?[1.48,1.35,1.22,1.1,.98]:[1.10,1.00,.92,.84,.76])for(const yaw of tries){
    const a=yaw+rot,reach=large?.78:.53;
    const p=groupPlan([
     piece(ore,'weathered-main-iron-slab',-.15,-.10,a,scale,scale*1.30,a),
     piece(ore,'fractured-iron-shoulder',reach,.35,a+1.07,scale*.49,scale*.66,a),
     piece(ore,'weathered-iron-fragment',reach*.82,-.49,a-.86,scale*.36,scale*.42,a)
    ],row,t,mask);if(p)return p;
   }
  }return null;
 }
 rollback.commit();let disposed=false;return{sync(s){const a=s?.nonwood_stock_art_current,t=s?.terrain,g=MAPS[mapCount];if(!s?.active||!isAdmittedSpacingFrame(s)||s.seat!==0||t?.hex!==g.hex||t.radius!==g.radius||t.width!==g.width||Math.abs(t.cell_m-.85)>1e-6||a?.schema!=='vc-r210-current-nonwood-stock-art/1'||!Array.isArray(a.rows)){reset();session=null;seq=-1;last=null;return {status:'HOLD_NONWOOD_CURRENT_AUTHORITY',rendered:[],held:[]};}if(s.session!==session){reset();session=s.session;seq=-1;}if(s.sequence<=seq)return last;seq=s.sequence;
 const eligible=new Set(),rendered=[],held=[],seen=new Set();let tri=0,culled=0;for(const row of a.rows){try{ck(Number.isSafeInteger(row.id)&&!seen.has(row.id)&&[0,2].includes(row.kind)&&row.left>0,'positive exact natural stock');seen.add(row.id);const r=s.stocks.find(v=>v.id===row.id);ck(r&&r.kind===row.kind&&r.left===row.left&&r.owner===row.owner&&eq(r.cell,row.cell)&&eq(r.world,row.world),'same authorized stock identity');const mask=authorizedMask(t,row.cells);ck(mask.has(row.cell.join(','))&&eq(physicalCenter(t,...row.cell),[row.world[0],row.world[2]],1e-4)&&row.world[1]===0,'actual center');if(!cameraNear(s.view,row.world)){culled++;continue;}ck(rendered.length<24,'bounded near-camera stock count');const fingerprint=JSON.stringify([row.kind,row.world,row.cells]);let p=live.get(row.id);if(p?.fingerprint!==fingerprint){clear(row.id);p=null;}if(!p){p=plan(row,t,mask);ck(p,'no actual full footprint resource fit');p.fingerprint=fingerprint;live.set(row.id,p);}ck(tri+p.tri<=96000,'bounded source tri budget');tri+=p.tri;eligible.add(row.id);if(!p.node.parent)entityGroup.add(p.node);rendered.push({id:'stock:'+row.id,stock:row.id,kind:row.kind,actual_left:row.left,actual_owner:row.owner,actual_current_mask_cells:row.cells.length,actual_center:row.world,actual_full_triangle_sat:true,triangles:p.tri,parts:p.parts,actual_world_bounds:p.bounds,...(p.decoration?{actualR10OrchardDetail:p.decoration.evidence}:{}),...(p.r13OrchardLayout?{actualR13AsymmetricalOrchardLayout:true}:{}),...(p.r18OrchardLayout?{actualR18TallerRecognizableOrchardCanopy:true}:{}),...(p.r286Evidence?{actualR286IronstoneLedge:p.r286Evidence}:{})});}catch(e){clear(row.id);held.push({id:row.id,kind:row.kind,error:String(e)});}}for(const id of live.keys())if(!eligible.has(id))clear(id);last={status:held.length?'HOLD_SOME_CURRENT_NONWOOD':'PRIVATE_CURRENT_NONWOOD_ART',rendered,held,culled,actual_rendered_triangles:tri,actual_backend:backend,requested_backend:expectedBackend,actual_no_backend_fallback:true,actual_finite_visibility:true,source_model_mutation:false,actual_stock_count_changed:false,actualResourceClusterCandidate:{scope:'private exact authored current food/iron cluster',actual_food_source_materials_unchanged:true,actualR5SurfaceAttachedFruitGeometry:true,actualR10ConsolidatedOrchardDetail:true,actual_iron_source_albedo_normal_roughness_textures_unchanged:true,actual_iron_weathered_material_port:true,actual_stock_semantics_unchanged:true,maximum_parts_per_stock:3,actual_private_candidate:true,visual_admission:false},public:false};return last;},dispose(){if(disposed)return;disposed=true;const errors=[],step=f=>{try{f()}catch(e){errors.push(String(e))}};step(reset);step(()=>r10Decoration.material.dispose());step(()=>r10Decoration.map.dispose());step(()=>ironstone?.dispose());step(()=>orePort.dispose());step(()=>berryOwner.dispose());step(()=>owner.dispose());step(()=>ktx.dispose());if(errors.length)throw Error("R94 nonwood cleanup "+JSON.stringify(errors));}};
 }catch(e){rollback.rollback(e);throw e;}
}
