/** Private actual R186 new-engine Tevy candidate. Same source game and
 * full current occupied footprints. No placement, no model or old engine release.
 */
import * as T from 'three/webgpu';
import {classifyCurrentWardenMarket} from './current-warden-market-authority.mjs';
import {createTevyCatalog} from './tevy-catalog-loader.mjs';
import {createPaidHouseMass} from './paid-settlement-architectural-mass.mjs';
import {createMatureHouseFrontage} from './mature-house-frontage-dormer.mjs';
import {createKeepCourtArchitecture} from './keep-court-architecture.mjs';
import {createFortifiedKeepCourt} from './fortified-keep-court.mjs';
import {createMatureFortressCourt} from './mature-fortress-court-bartizan.mjs';
import {candidateKeepEnvelope} from './keep-envelope-candidate.mjs';
const expected={town_center:'castle-keep',housing:'timber-frame-house',market:'bakers-awning-stall'};
const key=(x,z)=>x+','+z,integer=Number.isSafeInteger;
const same=(x,y)=>Array.isArray(x)&&Array.isArray(y)&&x.length===y.length&&x.every((v,i)=>Math.abs(v-y[i])<1e-5);
function current(t,c){
 if(!Array.isArray(c)||c.length!==2||!c.every(integer)||t.hex)return false;
 const [x,z]=c,r=t.radius;if(Math.max(Math.abs(x),Math.abs(z))>=r)return false;
 const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);
}
function triangles(root){
 let n=0;root.traverse(x=>{if(x.isMesh){if(x.isSkinnedMesh||!x.geometry?.getAttribute("position")||!x.geometry?.getAttribute("normal")||!x.geometry?.getAttribute("uv"))throw Error("actual static prefab geometry invalid");n+=(x.geometry.index?.count??x.geometry.getAttribute("position").count)/3}});
 return n;
}
function overlapTriangleSquare(a,b,c,x,z,h){
 // SAT inclusive overlap in physical XZ, excluding zero-area contact only
 // with numerical tolerance. Ground support only, not an input collider.
 const q=[[x-h,z-h],[x+h,z-h],[x+h,z+h],[x-h,z+h]],tri=[a,b,c],axes=[[1,0],[0,1]];
 for(let i=0;i<3;i++){const d=[tri[(i+1)%3][0]-tri[i][0],tri[(i+1)%3][1]-tri[i][1]];if(Math.hypot(...d)>1e-12)axes.push([-d[1],d[0]])}
 for(const [u,v] of axes){const f=p=>p[0]*u+p[1]*v,ap=tri.map(f),bp=q.map(f),eps=1e-8*Math.hypot(u,v);if(Math.max(...ap)<Math.min(...bp)+eps||Math.max(...bp)<Math.min(...ap)+eps)return false;}
 return true;
}
function fit(root,row,t){
 // Entire actual triangles, including elevated eaves/towers (no footprint
 // expansion). Check source candidate geometry against exact authoritative
 // actual occupied cell union at real pose. Cache result outside per-frame.
 const mask=new Set(row.cells.map(c=>key(...c))),m=t.cell_m,h=m/2;
 let tested=0;
 root.updateMatrixWorld(true);const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
 root.traverse(node=>{
  if(!node.isMesh)return;
  const p=node.geometry.getAttribute("position"),idx=node.geometry.index,N=idx?.count??p.count;
  for(let i=0;i<N;i+=3){
   a.fromBufferAttribute(p,idx?idx.getX(i):i).applyMatrix4(node.matrixWorld);b.fromBufferAttribute(p,idx?idx.getX(i+1):i+1).applyMatrix4(node.matrixWorld);c.fromBufferAttribute(p,idx?idx.getX(i+2):i+2).applyMatrix4(node.matrixWorld);
   const pts=[[a.x,a.z],[b.x,b.z],[c.x,c.z]];
   // Every actual vertex nearest-cell support as separate strict check.
   for(const q of pts){const xx=Math.floor(q[0]/m+.5),zz=Math.floor(q[1]/m+.5);if(!mask.has(key(xx,zz)))throw Error("actual prefab vertex outside paid footprint "+row.key)}
   const loX=Math.ceil(Math.min(...pts.map(q=>q[0]))/m-.5),hiX=Math.floor(Math.max(...pts.map(q=>q[0]))/m+.5),loZ=Math.ceil(Math.min(...pts.map(q=>q[1]))/m-.5),hiZ=Math.floor(Math.max(...pts.map(q=>q[1]))/m+.5);
   for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++)if(overlapTriangleSquare(...pts,x*m,z*m,h)&&!mask.has(key(x,z)))throw Error("actual prefab triangle support outside paid footprint "+row.key);
   tested++;
  }
 });
 if(tested!==row.qualified_source_triangles)throw Error("actual triangles altered");
 return tested;
}
export async function createTevySettlementPilot({renderer,assetBase,decoderBase,entityGroup,lod=1,candidateKeepScale=false,candidateKeepCourt=false,terrainAssetBase=null,candidatePaidMass=false,barracksBase=null,candidateFortifiedCourt=false,candidateMatureFortress=false,candidateMainKeepDetail=false,candidateOriginalWardenHall=false,candidateMatureHouse=false,candidateTradeHall=false}){
 if(typeof candidateKeepScale!=='boolean'||candidateKeepScale&&lod!==1)throw Error('exact private candidate keep LOD1 required');
 if(typeof candidateKeepCourt!=='boolean'||candidateKeepCourt&&(!candidateKeepScale||lod!==1||!terrainAssetBase))throw Error('HOLD exact alternate current keep court scope');
 if(typeof candidatePaidMass!=='boolean'||candidatePaidMass&&(lod!==1||!barracksBase))throw Error('HOLD exact private paid house scope');
 if(![1,2].includes(lod))throw Error('actual fixed qualified source LOD only');
 const catalog=await createTevyCatalog({renderer,assetBase,decoderBase}),templates=new Map(),live=new Map();
 for(const [kind,slug] of Object.entries(expected)){
  const a=await catalog.get(slug,lod);if(a.kind!==kind)throw Error('actual asset role mismatch');templates.set(kind,a);
 }
 if(typeof candidateFortifiedCourt!=="boolean"||candidateFortifiedCourt&&(!candidateKeepCourt||!barracksBase||renderer.backend?.isWebGPUBackend!==true))throw Error("HOLD explicit actual WebGPU fortified court only");
 if(typeof candidateMatureFortress!=="boolean"||candidateMatureFortress&&(!candidateFortifiedCourt||renderer.backend?.isWebGPUBackend!==true))throw Error("HOLD explicit mature fortress WebGPU candidate");
 if(typeof candidateOriginalWardenHall!=="boolean"||candidateOriginalWardenHall&&!candidateMainKeepDetail)throw Error("HOLD explicit original Warden art scope");
 if(typeof candidateMainKeepDetail!=="boolean"||candidateMainKeepDetail&&!candidateMatureFortress)throw Error("HOLD explicit actual main keep detail scope");
 const court=candidateKeepCourt?await (candidateMatureFortress?createMatureFortressCourt:candidateFortifiedCourt?createFortifiedKeepCourt:createKeepCourtArchitecture)({catalog,keepTemplate:templates.get("town_center"),houseTemplate:templates.get("housing"),terrainAssetBase,barracksBase,candidateMainKeepDetail,candidateOriginalWardenHall}):null;
 if(typeof candidateMatureHouse!=="boolean"||candidateMatureHouse&&(!candidatePaidMass||renderer.backend?.isWebGPUBackend!==true))throw Error("HOLD explicit original mature completed paid housing");
 const houseMass=candidatePaidMass?(candidateMatureHouse?await createMatureHouseFrontage({renderer,template:templates.get("housing"),barracksBase}):await createPaidHouseMass({barracksBase})):null;
 if(typeof candidateTradeHall!=='boolean'||candidateTradeHall&&(!candidateMatureHouse||!candidatePaidMass||lod!==1||renderer.backend?.isWebGPUBackend!==true))throw Error('HOLD explicit actual current complete Warden market21 private WebGPU candidate');
 const marketMass=candidateTradeHall?(await import('./r285-market-exchange-clerestory.mjs')).createActualOpenTradeMarket({renderer,materialContext:houseMass.materialContext,stallTemplate:templates.get('market')}):null;
 let session=null,lastSeq=0;
 function clear(id){const o=live.get(id);if(o){o.node.removeFromParent();live.delete(id)}}
 function reset(){for(const id of [...live.keys()])clear(id)}
 return {actualMatureHouseMaterialContext:()=>{if(!candidateMatureHouse||!houseMass?.materialContext)throw Error("HOLD actual original mature house material owner");return houseMass.materialContext},sync(s){
  const a=s?.settlement_authority;
  if(!s?.active||s.lineage!==3||s.seat!==0||s.terrain.hex||s.terrain.radius!==128||s.terrain.width!==257||Math.abs(s.terrain.cell_m-.85)>1e-6||a?.schema!=='vc-r183-settlement-authority/1'||!a.eligible){reset();return {status:'HOLD_TEVY_SCOPE_OR_AUTHORITY',rendered:[],held:[]}}
  if(s.session!==session){reset();session=s.session;lastSeq=0}
  if(s.sequence<=lastSeq)return {status:'IGNORED_STALE_TEVY',rendered:[...live.keys()].map(key=>({id:key})),held:[]};lastSeq=s.sequence;
  const keep=new Set(),rendered=[],held=[];
  for(const row of a.rows){
   const template=templates.get(row.kind);if(!template)continue;
   try{
    if(row.team!==0||!row.complete||!Array.isArray(row.cells)||!row.cells.length||new Set(row.cells.map(c=>key(...c))).size!==row.cells.length||!row.cells.every(c=>current(s.terrain,c)))throw Error('not complete full-current authority');
    const native=row.kind==='town_center'?s.keeps.find(x=>x.id===row.id&&x.team===0&&x.alive):s.sites.find(x=>x.id===row.id&&x.kind===row.kind&&x.team===0&&x.done);
    if(!native||!same(native.world,row.pose?.world)||!same(native.cell,row.cell)||!Number.isFinite(row.pose?.yaw)||row.key!==(row.kind==='town_center'?'keep:':'site:')+row.id)throw Error('native same entity pose mismatch');
    if(row.kind!=='town_center'){const mask=new Set(native.footprint.map(c=>key(...c)));if(mask.size!==row.cells.length||row.cells.some(c=>!mask.has(key(...c))))throw Error('actual native paid cells mismatch')}
    const marketGate=candidateTradeHall&&row.kind==='market'?classifyCurrentWardenMarket(s,native):null;
    if(marketGate&&marketGate.state!=='admit')throw Error('HOLD exact current Warden paid market: '+marketGate.state);
    const fingerprint=marketGate?marketGate.fingerprint:JSON.stringify([row.kind,row.pose,row.cells]);
    let o=live.get(row.key);
    if(o&&o.fingerprint!==fingerprint){clear(row.key);o=null}
    if(!o){
      const composed=court&&row.kind==='town_center'?court.instantiate(row):houseMass&&row.kind==='housing'?houseMass.instantiate(row,template):marketMass&&row.kind==='market'?marketMass.instantiate(row):null;
      const node=composed?.node??template.wrapper.clone(true);node.name='tevy-live:'+row.key;node.position.fromArray(row.pose.world);node.rotation.y=row.pose.yaw;node.scale.set(1,1,1);
      const envelope=composed?null:candidateKeepEnvelope(node,row,template,candidateKeepScale);
      if(!composed)node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true}});
      const matureHouse=candidateMatureHouse&&row.kind==="housing";let prebucketed=null;if(matureHouse){const meshes=[];node.traverse(m=>{if(m.isMesh)meshes.push(m)});if(row.cells.length!==9||meshes.length!==6||new Set(meshes.map(m=>m.material)).size!==6||triangles(node)!==3980||!composed?.evidence.original_authored_geometry)throw Error("HOLD actual original mature house nine current cells/six distinct material buckets");prebucketed={actualOriginalAuthoredGeometry:true,actualDistinctMaterialBuckets:6,actualSourceTriangles:3980,actualNoArtificialBatch:true};}
      if(candidateTradeHall&&row.kind==='market'){const meshes=[];node.traverse(m=>{if(m.isMesh)meshes.push(m)});if(row.cells.length!==21||meshes.length!==7||new Set(meshes.map(m=>m.material)).size!==7||triangles(node)!==6210||composed?.evidence.schema!=='vc-r285-original-mature-current-market-source/1')throw Error('HOLD actual 21-cell original licensed trade exchange; no generic fallback');}
      const tested=fit(node,{...row,qualified_source_triangles:composed?.qualified_total_triangles??composed?.triangles??template.actual_source_triangles},s.terrain);if(row.kind==="town_center"||row.kind==="housing")node.userData.actualArchitectureContactKey=row.key;entityGroup.add(node);o={node,fingerprint,tested,envelope,prebucketed,court:row.kind==='town_center'?composed?.evidence??null:null,house:row.kind==='housing'?composed?.evidence??null:null,market:row.kind==='market'?composed?.evidence??null:null};live.set(row.key,o);
    }
    keep.add(row.key);rendered.push({id:row.key,kind:row.kind,triangles:o.tested,actual_asset_sha:template.actual_source_sha,actual_source_degenerate_cpu:template.actual_source_degenerate_cpu_reference,actual_loader_degenerate:template.actual_render_loader_degenerate,actual_current_occupied_cells:row.cells.length,world:row.pose.world,yaw:row.pose.yaw,lod,...(o.house?{actual_paid_house_mass:o.house,actual_full_triangle_sat:o.tested===(candidateMatureHouse?3980:10982),...(o.prebucketed?{actualMatureHousePrebucketed:o.prebucketed}:{})}:o.market?{actual_paid_market_hall:o.market,actual_full_triangle_sat:o.tested===6210}:o.court?{actual_keep_court:o.court,actual_full_triangle_sat:o.tested===(o.court.actual_original_warden_hall?8824:candidateMatureFortress?(candidateMainKeepDetail?20516:20266):candidateFortifiedCourt?19606:18816)}:candidateKeepScale&&row.kind==='town_center'?{candidate_keep_envelope:o.envelope,actual_geometry_scale:o.node.scale.toArray(),actual_full_triangle_sat:o.tested===template.actual_source_triangles}: {})});
   }catch(e){clear(row.key);held.push({key:row.key,error:String(e)})}
  }
  for(const id of [...live.keys()])if(!keep.has(id))clear(id);
  return {status:held.length?'HOLD_SOME_TEVY_PREFABS':'PRIVATE_TEVY_PREFABS_PRESENTED',rendered,held,model_mutation:false,no_static_world:true,visual_admission:false,public:false};
 },dispose(){reset();court?.dispose();marketMass?.dispose();houseMass?.dispose();catalog.dispose()}};
}
