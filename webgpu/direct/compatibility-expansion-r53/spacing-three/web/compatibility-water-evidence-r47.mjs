import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Read-only exact source group and camera-submitted water evidence.
 * Never modifies source geometry/index/attributes or reads hidden cells.
 * A locally submitted group is NOT a proof of visible physical pixels. */
const WATER='vc-r47-photo-silt-water/1',PHOTO='cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08';
const finite=Number.isFinite;
const int=Number.isSafeInteger;
const fail=(reason,s)=>({schema:'vc-r47-current-water-evidence/1',status:'HOLD_WATER_SCOPE',reason,session:s?.session??null,sequence:s?.sequence??null,tick:s?.tick??null,visualAdmission:false});
const currentSquare=t=>t?.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6&&[t.current,t.explored,t.known].every(a=>a?.length===257*257);
const group=g=>g.groups.filter(x=>x.materialIndex===1);
export function hasR47NativeCurrentWater(s,shore){
 return s?.active===true&&isAdmittedSpacingFrame(s)&&s.seat===0&&currentSquare(s.terrain)&&shore?.actualR19CurrentWaterOnly===true&&shore.actualNearestCurrentLandOnly===true&&shore.actualUnknownShoreExcluded===true&&shore.actualNativeTerrainGeometryUnchanged===true&&int(shore.actualCurrentWaterVertices)&&shore.actualCurrentWaterVertices>0&&shore.actualCurrentWaterVertices%4===0;
}
export function createR47WaterEvidence(){
 let cache=null;
 return {read(s,g,shore,material,viewSubset){
  const t=s?.terrain;
  if(s?.active!==true||!isAdmittedSpacingFrame(s)||s.seat!==0||!currentSquare(t)||!g?.isBufferGeometry)return fail('exact square Timber current scope required',s);
  const marker=material?.userData?.actualR47WaterSource,configured=marker?.schema===WATER&&marker.photoSHA===PHOTO&&marker.photoBytes===157672&&marker.actualBorrowedExistingVerifiedTexture===true&&marker.oneFilteredPhotoSampleNode===1;
  if(shore?.actualR19CurrentWaterOnly!==true||shore.actualNearestCurrentLandOnly!==true||shore.actualUnknownShoreExcluded!==true||shore.actualNativeTerrainGeometryUnchanged!==true||!int(shore.actualCurrentWaterVertices)||shore.actualCurrentWaterVertices<0||shore.actualCurrentWaterVertices%4!==0)return fail('exact current shoreline proof absent',s);
  const sourceCells=shore.actualCurrentWaterVertices/4,groups=group(g);
  if(groups.length>1)return fail('current water group not canonical',s);
  const report={schema:'vc-r47-current-water-evidence/1',session:s.session,sequence:s.sequence,tick:s.tick,configuredLazyR47Material:configured,actualMaterialSource:configured?{...marker}:null,
   actualSourceCurrentWaterCells:sourceCells,actualSourceShallowWaterVertices:shore.actualShallowWaterVertices,actualSourceContactShoreVertices:shore.actualContactShoreVertices,actualSourceWetBankVertices:shore.actualR19WetBankVertices,
   actualCameraSubsetEnabled:viewSubset?.enabled===true,actualNoAddedDrawGeometryOrTerrainAuthority:true,actualNoNewTextureAllocation:true,actualExistingBankGroundShaderUnchanged:true,actualPhysicalDisplayMeasured:false,visualAdmission:false,actualUserVisibleWaterProven:false};
  if(!sourceCells){
   cache=null;
   return groups.length===0?{...report,status:'DRY_NO_NATIVE_CURRENT_WATER',actualSubmittedCurrentWaterCells:0,actualSubmittedShallowWaterVertices:0,actualSubmittedContactVertices:0,actualSourceEffectDormant:true,additionalWaterSamplerReadsInCurrentDraw:0}:fail('dry source has unexpected current water group',s);
  }
  if(!groups.length)return {...report,status:'CURRENT_WATER_NOT_IN_SUBMITTED_GROUPS',actualSubmittedCurrentWaterCells:0,actualSubmittedShallowWaterVertices:0,actualSubmittedContactVertices:0,actualSourceEffectDormant:true,additionalWaterSamplerReadsInCurrentDraw:0};
  const ix=g.index,p=g.getAttribute('position'),vc=g.getAttribute('vcCell'),depth=g.getAttribute('vcShoreDepth'),q=groups[0];
  if(!ix||!p||!vc||!depth||vc.count!==p.count||depth.count!==p.count||!int(q.start)||!int(q.count)||q.start<0||q.count<6||q.start+q.count>ix.count||q.count%6!==0||q.count/6>sourceCells)return fail('noncanonical current water group or missing exact depth',s);
  const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],stable=fog.every(x=>typeof x==='string');
  const hit=stable&&cache&&cache.g===g&&cache.ix===ix&&cache.ixVersion===ix.version&&cache.depth===depth&&cache.depthVersion===depth.version&&cache.start===q.start&&cache.count===q.count&&cache.sourceCells===sourceCells&&cache.fog.every((x,i)=>x===fog[i]);
  let res=hit?cache.res:null;
  if(!res){
   let shallow=0,contact=0;
   let prev=-1;
   for(let k=q.start;k<q.start+q.count;k+=6){
    const v=ix.getX(k);
    if(!int(v)||v%4||v<0||v+3>=p.count||v<=prev||ix.getX(k+1)!==v+1||ix.getX(k+2)!==v+2||ix.getX(k+3)!==v||ix.getX(k+4)!==v+2||ix.getX(k+5)!==v+3)return fail('current water quad index mismatch',s);
    prev=v;
    const x=vc.getX(v),z=vc.getY(v),n=(z+128)*257+x+128;
    if(!int(x)||!int(z)||Math.max(Math.abs(x),Math.abs(z))>=128||!t.current[n]||!t.explored[n]||t.known[n]!==2)return fail('submitted cell not genuine native current water',s);
    for(let j=0;j<4;j++){
     const d=depth.getX(v+j);
     if(vc.getX(v+j)!==x||vc.getY(v+j)!==z||!finite(d)||d<-.001||d>1.701)return fail('submitted depth or vcCell mismatch',s);
     shallow+=Number(d<1.699);contact+=Number(d<.001);
    }
   }
   res={actualSubmittedCurrentWaterCells:q.count/6,actualSubmittedShallowWaterVertices:shallow,actualSubmittedContactVertices:contact};
   if(stable)cache={g,ix,ixVersion:ix.version,depth,depthVersion:depth.version,start:q.start,count:q.count,sourceCells,fog,res};
  }
  return {...report,...res,status:!configured?'CURRENT_WATER_BASELINE_FALLBACK':viewSubset?.enabled===true?'R47_CURRENT_WATER_PADDED_CAMERA_SUBMISSION':'R47_CURRENT_WATER_SOURCE_GROUP_UNCLIPPED',actualCachedExactGroupAudit:!!hit,actualSourceEffectDormant:!configured,additionalWaterSamplerBindingInCurrentDraw:configured?1:0,configuredPhotoSampleNodes:configured?1:0,actualCompiledWaterSamplerReadsUnmeasured:true};
 }};
}
