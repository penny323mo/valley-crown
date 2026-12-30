import {makeStartupRollback} from "./r93-startup-lifetime.mjs";
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r83-startup-admission.mjs";
/** Private actual R186 new-engine Tevy candidate. Same source game and
 * full current occupied footprints. No placement, no model or old engine release.
 */
import * as T from 'three/webgpu';
import {createTownPrecinct} from './compatibility-r4-town-precinct.mjs';
import {createR7TownDetail} from './compatibility-r7-town-detail.mjs';
import {createR8Courtyard} from './compatibility-r8-courtyard.mjs';
import {createR9Gatehouse} from './compatibility-r9-gatehouse.mjs';
import {createR10Armoury} from './compatibility-r10-armoury.mjs';
import {createR11HallRoof} from './compatibility-r11-hall-roof.mjs';
import {createR13Gatefront} from './compatibility-r13-gatefront.mjs';
import {createR15CrownTower} from './compatibility-r15-crown-tower.mjs';
import {createR16CornerTowers} from './compatibility-r16-corner-towers.mjs';
import {createR19CurtainWorks} from './compatibility-r19-curtain-works.mjs';
import {createR20RoofLanguage} from './compatibility-r20-roof-language.mjs';
import {createR22TownRegalia} from './compatibility-r22-regalia-and-guild.mjs';
import {createR23CourtColours} from './compatibility-r23-court-colours.mjs';
import {createR25AshlarFacing} from './compatibility-r25-ashlar-facing.mjs';
import {createR26EntranceArchitecture} from './compatibility-r26-entrance-architecture.mjs';
import {createR31CivicMaterials} from './compatibility-r31-civic-materials.mjs';
import {createR34HallLantern} from './compatibility-r34-hall-lantern.mjs';
import {createR39HallGallery} from './compatibility-r39-great-hall-gallery.mjs';
import {createR40MasonDaylight} from './compatibility-r40-mason-daylight.mjs';
import {classifyCurrentWardenMarket} from './current-warden-market-authority.mjs';
import {createTevyCatalog} from './tevy-catalog-loader.mjs';
import {createPaidHouseMass} from './paid-settlement-architectural-mass.mjs';
import {createMatureHouseFrontage} from './compatibility-r45-house-frontage.mjs';
import {houseRoofUsesThatch} from './compatibility-r45-house-thatch.mjs';
import {createKeepCourtArchitecture} from './keep-court-architecture.mjs';
import {createFortifiedKeepCourt} from './fortified-keep-court.mjs';
import {createMatureFortressCourt} from './r58-four-hd-fortress.mjs';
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
   // A paid current cell cannot violate the support test. Preserve the
   // exact original overlap function for every uncovered candidate cell.
   for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++)if(!mask.has(key(x,z))&&overlapTriangleSquare(...pts,x*m,z*m,h))throw Error("actual prefab triangle support outside paid footprint "+row.key);
   tested++;
  }
 });
 if(tested!==row.qualified_source_triangles)throw Error("actual triangles altered");
 return tested;
}
export async function createTevySettlementPilot({renderer,sharedCourtPool=null,r93VisiblePaidKinds=null,r58HDMode,hdAssetBase,assetBase,decoderBase,entityGroup,lod=1,candidateKeepScale=false,candidateKeepCourt=false,terrainAssetBase=null,candidatePaidMass=false,barracksBase=null,candidateFortifiedCourt=false,candidateMatureFortress=false,candidateMainKeepDetail=false,candidateOriginalWardenHall=false,candidateMatureHouse=false,candidateTradeHall=false,candidateCoherentSettlementArt=false}){
 if(typeof candidateKeepScale!=='boolean'||candidateKeepScale&&lod!==1)throw Error('exact private candidate keep LOD1 required');
 if(typeof candidateKeepCourt!=='boolean'||candidateKeepCourt&&(!candidateKeepScale||lod!==1||!terrainAssetBase))throw Error('HOLD exact alternate current keep court scope');
 if(typeof candidatePaidMass!=='boolean'||candidatePaidMass&&(lod!==1||!barracksBase))throw Error('HOLD exact private paid house scope');
 if(![1,2].includes(lod))throw Error('actual fixed qualified source LOD only');
 if(r93VisiblePaidKinds!==null&&(!Array.isArray(r93VisiblePaidKinds)||r93VisiblePaidKinds.some(k=>!["housing","market"].includes(k))))throw Error("R93 invalid current paid settlement scope");
 const wantMarket=r93VisiblePaidKinds===null||r93VisiblePaidKinds.includes("market"),wantHouseMass=r93VisiblePaidKinds===null||r93VisiblePaidKinds.includes("housing")||wantMarket;
 const rollback=makeStartupRollback();try{
 const catalog=await createTevyCatalog({renderer,assetBase,decoderBase}),templates=new Map(),live=new Map();rollback.own("Tevy source catalog",()=>catalog.dispose());
 // Same three exact licensed source and LOD contracts, bounded 2-wide
 // independent asynchronous GLB loading, stable template insertion order.
 // A failed batch is fully settled before disposing this catalog.
 const sourceRows=Object.entries(expected).filter(([kind])=>kind!=="market"||wantMarket),sourceStart=performance.now();
 for(let i=0;i<sourceRows.length;i+=1){
  const rows=sourceRows.slice(i,i+1),result=await Promise.allSettled(rows.map(async ([kind,slug])=>{
   const a=await catalog.get(slug,lod);if(a.kind!==kind)throw Error('actual asset role mismatch');return [kind,a];
  }));
  const failure=result.find(x=>x.status==='rejected');
  if(failure)throw failure.reason;
  for(const x of result)templates.set(...x.value);
 }
 const actualR10TemplateStartup={source_count:sourceRows.length,parallel_width:1,duration_ms:Math.round(performance.now()-sourceStart),unchanged_exact_source_validation:true};
 if(typeof candidateFortifiedCourt!=="boolean"||candidateFortifiedCourt&&(!candidateKeepCourt||!barracksBase||renderer.backend?.isWebGLBackend!==true))throw Error("HOLD explicit actual WebGPU fortified court only");
 if(typeof candidateMatureFortress!=="boolean"||candidateMatureFortress&&(!candidateFortifiedCourt||renderer.backend?.isWebGLBackend!==true))throw Error("HOLD explicit mature fortress WebGPU candidate");
 if(typeof candidateOriginalWardenHall!=="boolean"||candidateOriginalWardenHall&&!candidateMainKeepDetail)throw Error("HOLD explicit original Warden art scope");
 if(typeof candidateMainKeepDetail!=="boolean"||candidateMainKeepDetail&&!candidateMatureFortress)throw Error("HOLD explicit actual main keep detail scope");
 if(typeof candidateCoherentSettlementArt!=="boolean"||candidateCoherentSettlementArt&&(!candidateOriginalWardenHall||!candidateMatureHouse||!candidateTradeHall||!candidateMatureFortress||renderer.backend?.isWebGPUBackend!==true))throw Error("HOLD explicit coherent Warden current art scope");
 const fortressFactory=candidateCoherentSettlementArt?(await import("./r58-four-hd-fortress.mjs")).createMatureFortressCourt:createMatureFortressCourt;
 const court=candidateKeepCourt?await (candidateMatureFortress?fortressFactory:candidateFortifiedCourt?createFortifiedKeepCourt:createKeepCourtArchitecture)({catalog,sharedCourtPool,r58HDMode,hdAssetBase,keepTemplate:templates.get("town_center"),houseTemplate:templates.get("housing"),terrainAssetBase,barracksBase,candidateMainKeepDetail,candidateOriginalWardenHall}):null;
 if(court)rollback.own("actual castle court",()=>court.dispose());
 if(typeof candidateMatureHouse!=="boolean"||candidateMatureHouse&&(!candidatePaidMass||renderer.backend?.isWebGLBackend!==true||!(isSpacingRendererHostAdmitted(window))))throw Error("HOLD explicit original mature completed paid housing");
 const houseFactory=createMatureHouseFrontage;
 const houseMass=candidatePaidMass&&wantHouseMass?(candidateMatureHouse?await houseFactory({renderer,template:templates.get("housing"),barracksBase}):await createPaidHouseMass({barracksBase})):null;
 if(houseMass)rollback.own("actual paid house mass",()=>houseMass.dispose());
 if(typeof candidateTradeHall!=='boolean'||candidateTradeHall&&(!candidateMatureHouse||!candidatePaidMass||lod!==1||renderer.backend?.isWebGPUBackend!==true))throw Error('HOLD explicit actual current complete Warden market21 private WebGPU candidate');
 const localPaidMarket=wantMarket&&candidateMatureHouse&&candidatePaidMass&&candidateOriginalWardenHall&&renderer.backend?.isWebGLBackend===true&&(isSpacingRendererHostAdmitted(window));
 let marketMass=null,marketInitFailure=null;
 if(wantMarket&&(candidateTradeHall||localPaidMarket)){try{marketMass=(await import(localPaidMarket?'./compatibility-r22-market-exchange.mjs':candidateCoherentSettlementArt?'./r285-market-exchange-clerestory.mjs':'./r285-market-exchange.mjs')).createActualOpenTradeMarket({renderer,materialContext:houseMass.materialContext,stallTemplate:templates.get('market')});}catch(e){if(!localPaidMarket)throw e;marketInitFailure=String(e)}};

 if(marketMass)rollback.own("actual paid market mass",()=>marketMass.dispose());
 const precinct=createTownPrecinct(),r7Detail=createR7TownDetail(),r8Courtyard=createR8Courtyard(),r9Gatehouse=createR9Gatehouse(),r10Armoury=createR10Armoury(),r11Roof=createR11HallRoof(),r13Gate=createR13Gatefront(),r15Tower=createR15CrownTower(),r16Corners=createR16CornerTowers(),r19Curtain=createR19CurtainWorks(),r20Roof=createR20RoofLanguage(),r22Regalia=createR22TownRegalia(),r23Colours=createR23CourtColours(),r25Facing=createR25AshlarFacing(),r26Entrance=createR26EntranceArchitecture(),r31Civic=createR31CivicMaterials(),r34Lantern=createR34HallLantern(),r36Masonry=createR40MasonDaylight(),r39Gallery=createR39HallGallery();
 for(const x of [precinct,r7Detail,r8Courtyard,r9Gatehouse,r10Armoury,r11Roof,r13Gate,r15Tower,r16Corners,r19Curtain,r20Roof,r22Regalia,r23Colours,r25Facing,r26Entrance,r31Civic,r34Lantern,r36Masonry,r39Gallery])rollback.own("authored architecture helper",()=>x.dispose());
 let session=null,lastSeq=0;
 function clear(id){const o=live.get(id);if(o){o.node.removeFromParent();live.delete(id)}}
 function reset(){for(const id of [...live.keys()])clear(id)}
 rollback.commit();return {actualMatureHouseMaterialContext:()=>{if(!candidateMatureHouse||!houseMass?.materialContext)throw Error("HOLD actual original mature house material owner");return houseMass.materialContext},sync(s){
  const a=s?.settlement_authority;
  if(!s?.active||!isAdmittedSpacingFrame(s)||s.seat!==0||s.terrain.hex||s.terrain.radius!==128||s.terrain.width!==257||Math.abs(s.terrain.cell_m-.85)>1e-6||a?.schema!=='vc-r183-settlement-authority/1'||!a.eligible){reset();return {status:'HOLD_TEVY_SCOPE_OR_AUTHORITY',rendered:[],held:[]}}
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
    const marketGate=(candidateTradeHall||localPaidMarket)&&row.kind==='market'?classifyCurrentWardenMarket(s,native):null;
    if(marketGate&&localPaidMarket&&!marketMass)throw Error('HOLD exact local market source unavailable: '+marketInitFailure);
    if(marketGate&&marketGate.state!=='admit')throw Error('HOLD exact current Warden paid market: '+marketGate.state);
    const fingerprint=marketGate?marketGate.fingerprint:JSON.stringify([row.kind,row.pose,row.cells]);
    let o=live.get(row.key);
    if(o&&o.fingerprint!==fingerprint){clear(row.key);o=null}
    if(!o){
      const composed=court&&row.kind==='town_center'?court.instantiate(row):houseMass&&row.kind==='housing'?houseMass.instantiate(row,template):marketMass&&row.kind==='market'?marketMass.instantiate(row):null;
      if(row.kind==='town_center'&&composed?.evidence?.actual_original_warden_hall&&composed.qualified_total_triangles===8824){
       const detail=precinct.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=detail.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR4TownPrecinct:detail,actualR4QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r7=r7Detail.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r7.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR7TownDetail:r7,actualR7QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r8=r8Courtyard.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r8.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR8Courtyard:r8,actualR8QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r9=r9Gatehouse.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r9.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR9Gatehouse:r9,actualR9QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r10=r10Armoury.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r10.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR10Armoury:r10,actualR10QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r11=r11Roof.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r11.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR11CentralHallRoof:r11,actualR11QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r13=r13Gate.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r13.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR13Gatefront:r13,actualR13QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r15=r15Tower.replace(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r15.actualNetTriangles;
       composed.evidence={...composed.evidence,actualR15CrownTower:r15,actualR15QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r16=r16Corners.replace(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r16.actualNetTriangles;
       composed.evidence={...composed.evidence,actualR16CornerTowers:r16,actualR16QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r19=r19Curtain.replace(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r19.actualNetTriangles;
       composed.evidence={...composed.evidence,actualR19CurtainWorks:r19,actualR19QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r20=r20Roof.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r20.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR20RoofLanguage:r20,actualR20QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r22=r22Regalia.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r22.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR22TownRegalia:r22,actualR22QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r23=r23Colours.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r23.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR23CourtColours:r23,actualR23QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r25=r25Facing.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r25.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR25AshlarFacing:r25,actualR25QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r26=r26Entrance.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r26.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR26EntranceArchitecture:r26,actualR26QualifiedTotalTriangles:composed.qualified_total_triangles};
       composed.evidence.actualR31CivicMineralMaterials=r31Civic.augment(composed.node,composed.evidence);
       const r34=r34Lantern.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r34.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR34RoofLantern:r34,actualR34QualifiedTotalTriangles:composed.qualified_total_triangles};
       composed.evidence.actualR40MasonDaylight=r36Masonry.augment(composed.node,composed.evidence);
       composed.evidence.actualR36CraftedMasonry={...composed.evidence.actualR40MasonDaylight,actualSupersededByR40MaterialPalette:true};
       const r39=r39Gallery.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r39.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR39HallGallery:r39,actualR39QualifiedTotalTriangles:composed.qualified_total_triangles};
      }
      const node=composed?.node??template.wrapper.clone(true);node.name='tevy-live:'+row.key;node.position.fromArray(row.pose.world);node.rotation.y=row.pose.yaw;node.scale.set(1,1,1);
      const envelope=composed?null:candidateKeepEnvelope(node,row,template,candidateKeepScale);
      if(!composed)node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true}});
      const matureHouse=candidateMatureHouse&&row.kind==="housing";let prebucketed=null;if(matureHouse){const meshes=[];node.traverse(m=>{if(m.isMesh)meshes.push(m)});const thatch=houseRoofUsesThatch(row.id),th=composed?.evidence?.actualR45RoofSource,qualified=5570+composed?.evidence?.actualR37DwellingWorkshop?.actualAddedTriangles+composed?.evidence?.actualR38DwellingFrontage?.actualAddedTriangles+(thatch?-88:0);if(thatch&&(th?.schema!=="vc-r45-actual-source-thatch-house/1"||th.actualSourceRoofTriangles!==824||th.actualRemovedRoofTriangles!==912||th.actualLicensedGeometrySourceSHA!==template.actual_source_sha||th.actualWholeHouseTriangles!==qualified||th.actualSiteId!==row.id||composed.evidence.actual_source_geometry_reused!==true)||!thatch&&(th||composed?.evidence?.actualR45RoofVariant?.profile!=="retained slate"||composed?.evidence?.actualR45RoofVariant?.actualSiteId!==row.id))throw Error("HOLD R45 exact site-dependent roof variant");if(row.cells.length!==9||meshes.length!==6||new Set(meshes.map(m=>m.material)).size!==6||triangles(node)!==qualified||composed?.evidence?.actual_total_triangles!==qualified||composed?.evidence?.actualR38DwellingFrontage?.actualRoundedRidgeCaps!==(thatch?0:9)||composed?.evidence?.actualR37DwellingWorkshop?.actualAttachedCrossDormers!==2||!composed?.evidence.original_authored_geometry||composed?.evidence?.actualR24Dwelling?.actualOpenShutterLeaves!==8||composed?.evidence?.actualR18GuildHouse?.actualEntranceSupports!==2)throw Error("HOLD actual original mature house nine current cells/six distinct material buckets");prebucketed={actualOriginalAuthoredGeometry:true,actualDistinctMaterialBuckets:6,actualSourceTriangles:qualified,actualR45RealThatch:thatch,actualNoArtificialBatch:true};}
      if((candidateTradeHall||localPaidMarket)&&row.kind==='market'){const meshes=[];node.traverse(m=>{if(m.isMesh)meshes.push(m)});if(row.cells.length!==21||meshes.length!==7||new Set(meshes.map(m=>m.material)).size!==7||triangles(node)!==(localPaidMarket?7050+composed.evidence.actualR21MerchantLantern.actualAddedTriangles+composed.evidence.actualR22GuildSigns.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002)||localPaidMarket&&(composed?.evidence?.actualR17CoveredMarketAisles?.actualAddedTriangles!==840||composed?.evidence?.actualR21MerchantLantern?.actualMerchantLanternBelfry!==1||composed?.evidence?.actualR22GuildSigns?.actualRaisedGuildSigns!==2)||composed?.evidence.schema!=='vc-r285-original-mature-current-market-source/1')throw Error('HOLD actual 21-cell original licensed trade exchange; no generic fallback');}
      const tested=fit(node,{...row,qualified_source_triangles:composed?.qualified_total_triangles??composed?.triangles??template.actual_source_triangles},s.terrain);if(row.kind==="town_center"||row.kind==="housing")node.userData.actualArchitectureContactKey=row.key;entityGroup.add(node);o={node,fingerprint,tested,envelope,prebucketed,court:row.kind==='town_center'?composed?.evidence??null:null,house:row.kind==='housing'?composed?.evidence??null:null,market:row.kind==='market'?composed?.evidence??null:null};live.set(row.key,o);
    }
    keep.add(row.key);rendered.push({id:row.key,kind:row.kind,triangles:o.tested,actual_asset_sha:template.actual_source_sha,actual_source_degenerate_cpu:template.actual_source_degenerate_cpu_reference,actual_loader_degenerate:template.actual_render_loader_degenerate,actual_current_occupied_cells:row.cells.length,world:row.pose.world,yaw:row.pose.yaw,lod,...(o.house?{actual_paid_house_mass:o.house,actual_full_triangle_sat:o.tested===(candidateMatureHouse?o.house.actual_total_triangles:10982),...(o.prebucketed?{actualMatureHousePrebucketed:o.prebucketed}:{})}:o.market?{actual_paid_market_hall:o.market,actual_full_triangle_sat:o.tested===(localPaidMarket?7050+o.market.actualR21MerchantLantern.actualAddedTriangles+o.market.actualR22GuildSigns.actualAddedTriangles:candidateCoherentSettlementArt?6210:5002)}:o.court?{actual_keep_court:o.court,actual_full_triangle_sat:o.tested===(o.court.actualR39QualifiedTotalTriangles??o.court.actualR34QualifiedTotalTriangles??o.court.actualR26QualifiedTotalTriangles??o.court.actualR25QualifiedTotalTriangles??o.court.actualR23QualifiedTotalTriangles??o.court.actualR22QualifiedTotalTriangles??o.court.actualR20QualifiedTotalTriangles??o.court.actualR19QualifiedTotalTriangles??o.court.actualR16QualifiedTotalTriangles??o.court.actualR15QualifiedTotalTriangles??o.court.actualR13QualifiedTotalTriangles??o.court.actualR11QualifiedTotalTriangles??o.court.actualR10QualifiedTotalTriangles??o.court.actualR9QualifiedTotalTriangles??o.court.actualR8QualifiedTotalTriangles??o.court.actualR7QualifiedTotalTriangles??o.court.actualR4QualifiedTotalTriangles??(o.court.actual_original_warden_hall?8824:candidateMatureFortress?(candidateMainKeepDetail?20516:20266):candidateFortifiedCourt?19606:18816))}:candidateKeepScale&&row.kind==='town_center'?{candidate_keep_envelope:o.envelope,actual_geometry_scale:o.node.scale.toArray(),actual_full_triangle_sat:o.tested===template.actual_source_triangles}: {})});
   }catch(e){clear(row.key);held.push({key:row.key,error:String(e)})}
  }
  for(const id of [...live.keys()])if(!keep.has(id))clear(id);
  return {status:held.length?'HOLD_SOME_TEVY_PREFABS':'PRIVATE_TEVY_PREFABS_PRESENTED',rendered,held,actualR10TemplateStartup,actualR5LocalPaidMarket:{eligible:localPaidMarket,loaded:!!marketMass,error:marketInitFailure,actualCompletedCurrentMask21Only:true},model_mutation:false,no_static_world:true,visual_admission:false,public:false};
 },dispose(){reset();precinct.dispose();r7Detail.dispose();r8Courtyard.dispose();r9Gatehouse.dispose();r10Armoury.dispose();r11Roof.dispose();r13Gate.dispose();r15Tower.dispose();r16Corners.dispose();r19Curtain.dispose();r20Roof.dispose();r22Regalia.dispose();r23Colours.dispose();r25Facing.dispose();r39Gallery.dispose();r36Masonry.dispose();r34Lantern.dispose();r31Civic.dispose();r26Entrance.dispose();court?.dispose();marketMass?.dispose();houseMass?.dispose();catalog.dispose()}};
 }catch(e){rollback.rollback(e);throw e;}
}
