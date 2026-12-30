import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Actual existing licensed stable, paid construction/complete source only.
 * No new download files, game entities, queue/capacity, collision, fog or
 * authority mutation. Source bytes are already present in R46 package.
 * The existing native stage art remains genuinely phase-driven during build. */
import {authorizedMask} from './actual-footprint-fit.mjs';
export const STABLE_PINS=Object.freeze([
 {file:'mounted-current/stable-current-site8.glb',bytes:1885264,sha256:'5beea3d1d54f057e4713591ed72b6c7ed3c903604ee7ea6bbe14e0291778ecc0'},
 {file:'mounted-current/ACTUAL-STABLE-INDEPENDENT-AUDIT.json',bytes:12184,sha256:'37487b9a902012fd32e2cd488f807a2f7897667c40aec03c78cad38dd923917a'},
 {file:'mounted-current/ACTUAL-STABLE-SEMANTIC-DEDUP.json',bytes:2922,sha256:'bff468eb957934387670b9afd2ed2f254a181519572f6723ba3eceecee744a61'},
 {file:'mounted-current/ACTUAL-STABLE-SOURCE-MATRIX.json',bytes:34781,sha256:'d61bb0e67edea6496731ca62ad3a64347a7d2ff34a96a2cd7a7c645beb0947bd'}
].map(Object.freeze));
export const STABLE_MASK=Object.freeze([[-2,-1],[-2,0],[-2,1],[-1,-2],[-1,-1],[-1,0],[-1,1],[-1,2],[0,-2],[0,-1],[0,0],[0,1],[0,2],[1,-2],[1,-1],[1,0],[1,1],[1,2],[2,-1],[2,0],[2,1]].map(Object.freeze));
const int=Number.isSafeInteger,finite=Number.isFinite,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const near=(a,b)=>finite(a)&&finite(b)&&Math.abs(a-b)<.0002;
export function qualifyStable(s,a){
 try{
  const t=s?.terrain;
  if(!s?.active||!isAdmittedSpacingFrame(s)||s.seat!==0||!t||t.hex||t.radius!==128||t.width!==257||Math.abs(t.cell_m-.85)>1e-6||!int(s.session)||s.session<=0||!int(s.sequence)||!int(s.tick)||!Array.isArray(s.sites)||a?.kind!=='stable'||!int(a.id)||a.id<0||s.sites.filter(x=>x.id===a.id).length!==1||s.sites.find(x=>x.id===a.id)!==a||!int(a.owner)||a.owner<0||a.owner>3||a.team!==(a.owner<2?0:1)||typeof a.done!=='boolean'||!Array.isArray(a.cell)||a.cell.length!==2||!a.cell.every(int)||!Array.isArray(a.world)||a.world.length!==3||!a.world.every(finite)||!near(a.world[0],a.cell[0]*.85)||!near(a.world[1],0)||!near(a.world[2],a.cell[1]*.85)||!Array.isArray(a.footprint)||a.footprint.length!==21)return null;
  const mask=authorizedMask(t,a.footprint),offsets=a.footprint.map(x=>[x[0]-a.cell[0],x[1]-a.cell[1]]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
  if(mask.size!==21||!eq(offsets,STABLE_MASK))return null;
  if(a.done){if(!finite(a.yaw))return null;}
  else{
   const p=a.construction_art_pose,q=p?.construction_progress;
   if(p?.schema!=='vc-current-native-site-construction-presentation/2'||p.actual_kind!=='stable'||p.actual_owner!==a.owner||p.actual_team!==a.team||p.site_id!==a.id||p.legacy_pad!==false||p.native_footprint_cells!==21||p.source_factory_git_blob!=='e33037c8eeeb2a118b55edbd38b82c8418884d0d'||q?.schema!=='vc-current-native-construction-progress/1'||q.basis!=='actual_paid_work_milestone'||q.phase_count!==4||!int(q.phase)||q.phase<0||q.phase>3||p.native_halted===true)return null;
  }
  return {session:s.session,id:a.id,owner:a.owner,team:a.team,cell:[...a.cell],world:[...a.world],done:a.done,yaw:a.done?a.yaw:null,phase:a.done?null:a.construction_art_pose.construction_progress.phase,mask:mask.size,key:JSON.stringify([s.session,a.id,a.owner,a.team,a.world,a.yaw??null,a.footprint])};
 }catch{return null;}
}
/** Audit actual decoded source without adding any geometry. GLTFLoader splits
 * source primitives into mesh instances. At most ten original material draws
 * per complete stable; this is a primitive inventory, not measured GPU draws. */
export function stableSourceInventory(src){
 if(src?.actualSource!==true||src.sha!==STABLE_PINS[0].sha256||src.local?.length!==1411||!src.scene||!src.ash||src.actualSemanticDedup!==true)return null;
 const count=root=>{let tris=0,primitives=0;const names=new Set();root.traverse(m=>{if(!m.isMesh)return;const g=m.geometry;if(g?.attributes?.position&&g.attributes.normal&&!Array.isArray(m.material)&&m.material&&(["Iron","Window_Dark","Water"].includes(m.material.name)?!g.attributes.uv:!!g.attributes.uv)){tris+=(g.index?.count??g.attributes.position.count)/3;primitives++;names.add(m.material.name);}else tris=NaN;});return {tris,primitives,names:[...names].sort()};};
 const a=count(src.scene),b=count(src.ash),want=['Boards','Boards2','Door_Wood','Hay','Hay2','Iron','Tile_Red','Timber','Water','Window_Dark'].sort();
 if(a.tris!==1411||b.tris!==1411||a.primitives!==10||b.primitives!==10||!eq(a.names,want)||!eq(b.names,want))return null;
 // Preserve complete existing material maps. Actual authored source
 // documents exact PBR textures by material role; no material conversion.
 return {triangles:1411,sourcePrimitives:10,sourceMaterialNames:want,sourceEmbeddedImages:11,sharedOriginalGeometry:true,sourceSHA:src.sha,ashSourceSHA:src.ashActualSourceSha};
}
function disposeComplete(src){
 if(!src)return;
 const geo=new Set(),mat=new Set(),tex=new Set(),images=new Set();
 src.scene?.traverse(m=>{if(!m.isMesh)return;geo.add(m.geometry);for(const q of Array.isArray(m.material)?m.material:[m.material]){if(!q)continue;mat.add(q);for(const v of Object.values(q))if(v?.isTexture)tex.add(v);}});
 // Existing source owns four unique Ash color-material clones.
 src.dispose?.();
 for(const g of geo)g.dispose();for(const m of mat)m.dispose();for(const t of tex){if(t.source?.data?.close)images.add(t.source.data);t.dispose();}for(const x of images)x.close();
}
export function createR47StableLane({enabled,readPinned,load,mount,dispose=disposeComplete}){
 let state='idle',source=null,inventory=null,why=null,loading=null,closed=false,attempts=0,first=null;
 const on=enabled===true;
 function warm(s){
  if(!on||closed||state!=='idle')return null;
  const sites=s?.sites?.map(a=>qualifyStable(s,a)).filter(Boolean)??[];
  if(!sites.length)return null;
  const a=sites[0];state='loading';attempts++;first={session:a.session,id:a.id,phase:a.phase,done:a.done};
  // One bounded asynchronous fetch of four immutable already shipped files,
  // no retry, no external source and no simulation pause/injection.
  loading=Promise.resolve().then(()=>Promise.all(STABLE_PINS.map(readPinned))).then(([bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes])=>load({bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes})).then(src=>{
   if(closed){dispose(src);return null;}
   const info=stableSourceInventory(src);if(!info){dispose(src);throw Error('exact existing stable primitive/material inventory');}
   source=src;inventory=info;state='ready';return src;
  }).catch(e=>{if(!closed){state='failed';why=String(e).slice(0,260);}return null;});
  return loading;
 }
 function classify(s,a){
  if(!on||closed)return {status:'disabled'};
  const scope=qualifyStable(s,a);
  if(!scope)return {status:'not-exact-current-paid-stable'};
  if(!scope.done)return {status:'native-construction',scope};
  if(state!=='ready')return {status:state==='failed'?'source-failed':'source-pending',scope};
  return {status:'ready',scope};
 }
 function create(s,a){
  const q=classify(s,a);if(q.status!=='ready')throw Error(q.status);
  const r=mount(source,s,a);if(r?.fit!==true||r.sourceGeometry!==true||!r.node)throw Error('actual complete physical source fit');
  return {...r,marker:{schema:'vc-r47-current-paid-stable-source/1',actualStableSiteId:a.id,actualOwner:a.owner,actualTeam:a.team,actualNativeCell:[...a.cell],actualNativeWorld:[...a.world],actualNativeYaw:a.yaw,actualNativeOccupiedCells:21,actualFullTriangleSAT:true,actualSourceTriangles:inventory.triangles,actualSourcePrimitives:inventory.sourcePrimitives,actualSourceEmbeddedImages:inventory.sourceEmbeddedImages,actualSourceMaterialNames:[...inventory.sourceMaterialNames],actualCanonicalSourceSha:inventory.sourceSHA,actualTeamSourceSha:a.team===0?inventory.sourceSHA:inventory.ashSourceSHA,actualNativePaidCompleteOnly:true,actualNoNewAssetFiles:true,actualNoGameplayCapacityOrFootprintMutation:true,actualSourceCredit:'Vinish.dev CC BY 4.0; adapted Valley Crown licensed stable',visualAdmission:false}};
 }
 return {warm,classify,create,read(){return {schema:'vc-r47-stable-source-lane/1',enabled:on,state,attempts,first,why,existingPayloadBytes:STABLE_PINS.reduce((z,p)=>z+p.bytes,0),actualLoadedInventory:inventory??null,visualAdmission:false};},dispose(){closed=true;if(source){dispose(source);source=null;}state='disposed';}};
}
