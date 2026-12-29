/** Read-only R39 actual six-player visual layer. Existing native game stays
 * authoritative and visible outside this explicit preview. All assets are
 * existing licensed, digest-pinned sources. No fake world/road or unsupported
 * model substitution. The render receipt reports each omitted native item. */
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
import {createTevyCatalog} from './tevy-catalog-loader.mjs';
import {sixGroundBuffers,fullStaticBounds,SIX_PROFILE} from './compatibility-six-authority-r39.mjs';
const CATALOG={file:'assembled-catalog.json',bytes:51688,sha256:'766c125e6e9556399f575bb2c96a98ae4920805e838bbc37acba3875df8ac381'};
const need=(v,m)=>{if(!v)throw Error('HOLD_R39_SIX_RENDER '+m)};
const finite=Number.isFinite;
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function pinned(base,row){
 const u=new URL(row.file,base);need(u.origin===location.origin&&!u.search&&!u.hash,'same-origin pinned asset');
 const r=await fetch(u,{cache:'no-store'});need(r.ok&&new URL(r.url).href===u.href,'exact asset HTTP');
 const b=await r.arrayBuffer();need(b.byteLength===row.bytes&&await digest(b)===row.sha256,'exact asset SHA');return b;
}
async function texture(base,row){
 const b=await pinned(base,row),bitmap=await createImageBitmap(new Blob([b]));
 const t=new T.Texture(bitmap);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.needsUpdate=true;return t;
}
function setCamera(cam,v){
 const [,,w,h]=v.logical_rect,ratio=w/h,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 cam.left=-hh*ratio/2;cam.right=hh*ratio/2;cam.top=hh/2;cam.bottom=-hh/2;cam.near=v.near;cam.far=v.far;
 cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...v.position,1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
}
function inFrustum(v,p,margin=5){
 const [,,w,h]=v.logical_rect,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),d=p.map((n,i)=>n-v.position[i]),dot=a=>a.reduce((s,n,i)=>s+n*d[i],0);
 return Math.abs(dot(v.basis[0]))<=hh*w/h/2+margin&&Math.abs(dot(v.basis[1]))<=hh/2+margin;
}
function geo(a){
 const g=sixGroundBuffers(a),z=new T.BufferGeometry();
 for(const [k,b,n] of [['position',g.position,3],['normal',g.normal,3],['uv',g.uv,2],['vcCell',g.vcCell,2]])z.setAttribute(k,new T.BufferAttribute(b,n));
 z.setIndex(new T.BufferAttribute(g.index,1));for(const r of g.groups)z.addGroup(r.start,r.count,r.materialIndex);
 return {geometry:z,triangles:g.triangles,groups:g.groups};
}
function staticNodeFits(n,source,t){
 n.updateMatrixWorld(true);const b=new T.Box3().setFromObject(n,true);
 return !b.isEmpty()&&fullStaticBounds(t,source,[b.min.x,b.min.z,b.max.x,b.max.z]);
}
export async function createSixScene({canvas,assetBase,pixelRatio=1}){
 need(canvas instanceof HTMLCanvasElement,'actual canvas');
 const renderer=new T.WebGPURenderer({canvas,forceWebGL:true,antialias:true,powerPreference:'low-power'});
 await renderer.init();need(renderer.backend?.isWebGLBackend===true&&(renderer.backend.gl??renderer.backend.context) instanceof WebGL2RenderingContext,'actual WebGL2');
 renderer.setPixelRatio(Math.max(1,Math.min(1.5,pixelRatio)));renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
 // Native direct WebGL2 canvas continues; a second scene isn't admitted as
 // optimized gameplay. Disable its shadow map rather than double native load.
 renderer.shadowMap.enabled=false;
 const scene=new T.Scene();scene.background=new T.Color(0x17201b);
 const cam=new T.OrthographicCamera();cam.matrixAutoUpdate=false;
 const sun=new T.DirectionalLight(0xffebcc,2.05),sky=new T.HemisphereLight(0xcddde5,0x74624d,1.05);
 scene.add(sky,sun,sun.target);
 const group=new T.Group();scene.add(group);
 const catalog=JSON.parse(new TextDecoder().decode(await pinned(assetBase,CATALOG)));
 need(catalog.schema==='vc-r181-live-assembled-catalog-v1'&&catalog.actual_role_export_audited===true&&catalog.no_world_geometry===true&&catalog.public_admission===false,'exact reusable source catalog');
 const [meadow,earth]=await Promise.all([texture(assetBase,catalog.textures.meadow),texture(assetBase,catalog.textures.earth)]);
 const materials=[
  new T.MeshStandardMaterial({map:meadow,color:0xe3dfbf,roughness:.96,metalness:0}),
  new T.MeshStandardMaterial({color:0x315861,roughness:.47,metalness:.05}),
  new T.MeshStandardMaterial({map:earth,color:0xc6bca9,roughness:.97,metalness:0}),
  new T.MeshBasicMaterial({map:meadow,color:0x62655c}),
  new T.MeshBasicMaterial({color:0x25383b}),
  new T.MeshBasicMaterial({map:earth,color:0x686964})
 ];
 const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);
 const loader=new GLTFLoader(),templates=new Map(),failedTemplates=new Map(),failedSettlements=new Map();
 const allowed=new Map([...catalog.roles,...catalog.statics].filter(r=>r.actual_reusable_audit===true&&r.source_license_pins?.length>0&&r.world_geometry===false).map(r=>[r.key,r]));
 // Qualified exact role/stock templates reused. No generic replacement for
 // unknown kind. Warm only on actual current snapshot (derived from rows).
 let tevy=null;const tevyTemplates=new Map();
 async function acquire(key){
  if(templates.has(key))return templates.get(key);
  const r=allowed.get(key);if(!r)throw Error('no exact reusable source '+key);
  const b=await pinned(assetBase,r),g=await loader.parseAsync(b,new URL('.',new URL(r.file,assetBase)).href);
  need(g.scene?.isObject3D,'exact GLTF decoded');let triangles=0,skins=0;
  g.scene.traverse(x=>{if(x.isMesh){need(x.geometry?.getAttribute('position')&&x.geometry.getAttribute('normal'),'source geometry');triangles+=(x.geometry.index?.count??x.geometry.attributes.position.count)/3;}if(x.isSkinnedMesh)skins++;});
  need(triangles>0&&Number.isInteger(triangles)&&(!r.triangles||r.triangles===triangles)&&(r.category!=='actor'||skins>0),'source triangles/skin');
  const t={source:g.scene,animations:g.animations,row:r,triangles};templates.set(key,t);return t;
 }
 async function acquireSettlement(k){
  if(tevyTemplates.has(k))return tevyTemplates.get(k);
  const slug={town_center:'castle-keep',housing:'timber-frame-house',market:'bakers-awning-stall'}[k];if(!slug)throw Error('no exact licensed completed settlement source');
  if(!tevy)tevy=await createTevyCatalog({renderer,assetBase:new URL('tevy/',assetBase),decoderBase:new URL('tevy-decoders/',assetBase)});
  const t=await tevy.get(slug,1);tevyTemplates.set(k,t);return t;
 }
 const live=new Map();let lastGround=null,lastSession=null,lastSeq=0,disposed=false;
 let busy=false,queued=null,generation=0,receipt={status:'WAITING_ACTUAL_LIVE_SIX_SNAPSHOT',actualFrame:false,readOnly:true};
 function clearNodes(){for(const q of live.values()){q.mixer?.stopAllAction();q.node.removeFromParent();}live.clear();}
 function clear(){generation++;clearNodes();ground.visible=false;lastGround=null;lastSession=null;lastSeq=0;canvas.style.visibility='hidden';receipt={status:'HOLD_R39_SIX_NO_CURRENT_RENDER',actualFrame:false,readOnly:true};}
 function actorClip(t,row){
  let clip=t.animations.find(c=>c.name===row.visual?.clip);
  if(!clip||!finite(row.visual?.phase)||row.visual.phase<0||row.visual.phase>clip.duration+1e-5)return null;
  return clip;
 }
 async function draw(a){
  // Latest admitted state, current-only; the prior frame never claims a newer
  // sequence while async assets load. Recheck after every awaited source path.
  if(disposed||!a?.active||a.proof?.profile!==SIX_PROFILE)return;const gen=generation;
  if(lastSession===a.session&&a.sequence<=lastSeq)return;
  canvas.style.visibility='hidden';
  if(lastSession!==a.session){clearNodes();lastGround=null;lastSeq=0;lastSession=a.session;}
  let fog=[a.terrain.current_b64,a.terrain.explored_b64,a.terrain.known_terrain_b64];
  if(!lastGround||fog.some((b,i)=>b!==lastGround[i])){
   const g=geo(a);ground.geometry.dispose();ground.geometry=g.geometry;lastGround=fog;
  }
  ground.visible=true;setCamera(cam,a.view);sun.target.position.fromArray(a.view.focus);sun.position.copy(sun.target.position).add(new T.Vector3(-30,44,22));
  const [,,w,h]=a.view.logical_rect;renderer.setSize(w,h,false);
  let wanted=new Set(),rend=[],missing=[];
  const put=(id,reason,row)=>{missing.push({id,reason,nearNativeCamera:inFrustum(a.view,row.world)});};
  for(const [kind,rows] of Object.entries(a.rows))for(const r of rows){
   const id=kind.replace(/s$/,'')+':'+r.id;if(!inFrustum(a.view,r.world))continue;
   if(kind==='keeps'&&!r.alive||kind==='stocks'&&r.left<=0)continue;
   try{
    let t,k,mask=null,assetSha,triangles;
    if(kind==='actors'){
     k='actor:'+r.kind+':'+r.team;if(failedTemplates.has(k))throw Error(failedTemplates.get(k));try{t=await acquire(k)}catch(e){failedTemplates.set(k,String(e));throw e;}assetSha=t.row.sha256;triangles=t.triangles;
    }else if(kind==='sites'||kind==='keeps'){
     if(kind==='sites'&&!r.done)throw Error('no six-player incomplete site art qualification');
     if(r.team!==0)throw Error('no exact six-player faction settlement source');
     mask=a.masks.get(id);if(!mask||!finite(r.yaw))throw Error('missing complete current settlement mask / yaw');
     k='settlement:'+(kind==='keeps'?'town_center':r.kind);if(failedSettlements.has(k))throw Error(failedSettlements.get(k));try{t=await acquireSettlement(k.slice(11));}catch(e){failedSettlements.set(k,String(e));throw e;}assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;
    }else if(kind==='stocks'){
     mask=a.masks.get(id);if(!mask)throw Error('missing complete current stock mask');k='stock:'+r.kind;if(failedTemplates.has(k))throw Error(failedTemplates.get(k));try{t=await acquire(k)}catch(e){failedTemplates.set(k,String(e));throw e;}assetSha=t.row.sha256;triangles=t.triangles;
    }else{throw Error('six-player flag footprint and exact source not yet qualified');}
    if(disposed||generation!==gen)return;
    let q=live.get(id);
    if(q&&q.key!==k){q.mixer?.stopAllAction();q.node.removeFromParent();live.delete(id);q=null;}
    if(!q){const n=kind==='actors'?cloneSkeleton(t.source):t.wrapper?t.wrapper.clone(true):t.source.clone(true);q={node:n,key:k,mixer:kind==='actors'&&t.animations.length?new T.AnimationMixer(n):null};group.add(n);live.set(id,q);}
    q.node.position.fromArray(r.world);q.node.rotation.y=finite(r.yaw)?r.yaw:0;
    if(mask){const sig=JSON.stringify([r.world,r.yaw??0,mask]);if(q.fitSig!==sig){if(!staticNodeFits(q.node,mask,a.terrain))throw Error('actual decoded source full bounds outside current native hex support');q.fitSig=sig;}}
    let pose=false;
    if(q.mixer){const c=actorClip(t,r);if(c){if(q.playing!==c.name){q.mixer.stopAllAction();q.mixer.clipAction(c).play();q.playing=c.name;}q.mixer.setTime(r.visual.phase);pose=true;}else{q.mixer.stopAllAction();q.playing=null;}}
    wanted.add(id);rend.push({id,key:k,assetSha,triangles,fullStaticBounds:!!mask,actualNativePose:pose});
   }catch(e){put(id,String(e),r);}
  }
  for(const [id,x] of live)if(!wanted.has(id)){x.mixer?.stopAllAction();x.node.removeFromParent();live.delete(id);}
  // Actual packet changed while source acquisition? The last queued admitted
  // snapshot is handled before exposing a newly outdated frame.
  if(disposed||generation!==gen)return;
  if(queued&&(queued.session!==a.session||queued.sequence>a.sequence))return;
  renderer.info.reset();renderer.render(scene,cam);
  const gl=renderer.backend.gl??renderer.backend.context;need(!gl.isContextLost(),'lost WebGL2 context');
  canvas.style.visibility='visible';
  lastSeq=a.sequence;
  receipt={status:'R39_ACTUAL_SIX_READ_ONLY_PROJECTION',readOnly:true,playable:false,fullArtQualified:false,actualFrame:true,session:a.session,sequence:a.sequence,tick:a.tick,backend:'webgl2',actualMapCount:6,actualCamera:a.view,actualKnownCells:a.terrain.knownCells,actualCurrentCells:a.terrain.currentCells,actualTerrainTriangles:a.terrain.knownCells*6,unknownGeometry:false,nativeDrawLease:false,rendered:rend,missing,withheld:a.withheld,actualNoRoadCourtFabrication:true,nativeMutation:false,public:false};
 }
 async function pump(){if(busy||disposed)return;busy=true;try{while(queued&&!disposed){let a=queued;queued=null;await draw(a);}}catch(e){clear();receipt={...receipt,error:String(e)}}finally{busy=false;}}
 return {sync(a){if(disposed)return;if(!a?.active){queued=null;clear();return;}if(!queued||a.session>queued.session||a.session===queued.session&&a.sequence>queued.sequence){queued=a;pump();}},
   read(){return structuredClone(receipt)},clear,
   dispose(){disposed=true;queued=null;clearNodes();ground.geometry.dispose();materials.forEach(m=>m.dispose());for(const t of [meadow,earth]){t.image?.close?.();t.dispose();}for(const t of templates.values())t.source.traverse(n=>{if(n.isMesh){n.geometry?.dispose();for(const m of Array.isArray(n.material)?n.material:[n.material])m?.dispose();}});tevy?.dispose();renderer.dispose();canvas.style.visibility='hidden';}}
}
