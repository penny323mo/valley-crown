/** R38 exact draw-only square ground clipping.
 * Keeps native geometry, attributes, material groups, topology and proof
 * intact before every native rebuild. Only admitted cells with all 4 corners
 * outside the same padded orthographic side plane are omitted at draw time.
 * No model, raster resolution, material, fog, camera, pick/selection change.
 */
function assert(x,m){if(!x)throw Error('R38 ground draw subset '+m)}
const sameGroups=(a,b)=>a.length===b.length&&a.every((g,i)=>g.start===b[i].start&&g.count===b[i].count&&g.materialIndex===b[i].materialIndex);
const groupsCopy=g=>g.map(({start,count,materialIndex})=>({start,count,materialIndex}));
const setGroups=(geo,groups)=>{geo.clearGroups();for(const g of groups)geo.addGroup(g.start,g.count,g.materialIndex);};
function materialsSafe(mesh){
 return mesh?.isMesh===true&&mesh.castShadow===false&&Array.isArray(mesh.material)&&mesh.material.length===6&&mesh.material.every(m=>m&&!m.displacementMap&&!m.positionNode&&!m.vertexNode&&!m.vertexShader&&!m.isShaderMaterial&&!m.isRawShaderMaterial);
}
function source(mesh){
 const geo=mesh.geometry,ia=geo?.index,p=geo?.getAttribute('position'),vc=geo?.getAttribute('vcCell');
 if(!geo||!ia||!p||p.itemSize!==3||!vc||vc.itemSize!==2||p.count!==vc.count||p.count%4||ia.count!==p.count/4*6||(geo.morphAttributes?.position?.length??0)!==0||!Number.isFinite(geo.drawRange?.start)||geo.drawRange.start!==0||geo.drawRange.count!==Infinity)return null;
 const groups=groupsCopy(geo.groups);let offset=0;
 if(!groups.length||groups.some(g=>{const valid=g.start===offset&&g.count>0&&g.count%6===0&&Number.isInteger(g.materialIndex)&&g.materialIndex>=0&&g.materialIndex<6;offset+=g.count;return !valid;})||offset!==ia.count)return null;
 const index=ia.array.slice(),seen=new Uint8Array(p.count/4);
 for(let x=0;x<index.length;x+=6){
  const v=index[x];
  if(!Number.isInteger(v)||v%4||v<0||v+3>=p.count||index[x+1]!==v+1||index[x+2]!==v+2||index[x+3]!==v||index[x+4]!==v+2||index[x+5]!==v+3||seen[v/4])return null;
  seen[v/4]=1;
 }
 if(seen.some(x=>x===0))return null;
 // Original positions never change. Classification uses the exact 4
 // vertices, not cell-centre visibility or estimated camera radius.
 if(!p.array.every(Number.isFinite))return null;
 return {geo,ia,p,vc,index,groups,pVersion:p.version,sourceIndexVersion:ia.version,submitted:ia.count,appliedGroups:groups,cameraKey:null};
}
export function createR38GroundViewSubset(T,mesh){
 let state=null,passes=0,classificationPasses=0,cameraHits=0,uploads=0,restores=0;
 const mat=new T.Matrix4(),proj=new T.Matrix4();
 function restore(){
  if(!state)return;
  const q=state;
  // The source geometry must be restored before the R20 native cache uses
  // its existing index attribute to regroup or before source disposal.
  if(mesh.geometry===q.geo&&q.geo.index===q.ia&&q.geo.getAttribute('position')===q.p&&q.ia.version===q.currentIndexVersion){
   if(q.submitted!==q.index.length){q.ia.array.set(q.index);setGroups(q.geo,q.groups);q.ia.needsUpdate=true;restores++;}
  }else if(q.submitted!==q.index.length){
   // A caller violating the restore-before-rebuild contract must HOLD;
   // never apply an old index buffer to a different source.
   throw Error('HOLD R38 ground source changed before restoration');
  }
  state=null;
 }
 function afterUpdate(camera,qualified,groundProof){
  passes++;
  if(!qualified||!materialsSafe(mesh)||!camera?.isOrthographicCamera||groundProof?.nativeMapGeometry?.coordinateSpace!=='square_xz'){
   restore();return receipt(false,groundProof,null,'unqualified source or material');
  }
  if(!state){
   const q=source(mesh);if(!q)return receipt(false,groundProof,null,'unsupported exact index topology');
   if(q.index.length/3!==groundProof.triangles||q.index.length/6!==groundProof.knownCells)return receipt(false,groundProof,null,'source proof count mismatch');
   q.currentIndexVersion=q.ia.version;state=q;
  }
  const q=state;
  assert(mesh.geometry===q.geo&&q.geo.index===q.ia&&q.geo.getAttribute('position')===q.p&&q.p.version===q.pVersion&&q.ia.version===q.currentIndexVersion&&sameGroups(q.geo.groups,q.appliedGroups),'source changed without native rebuild barrier');
  mesh.updateWorldMatrix(true,false);camera.updateMatrixWorld(true);
  proj.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);mat.multiplyMatrices(proj,mesh.matrixWorld);const m=mat.elements;
  if(!m.every(Number.isFinite)||Math.abs(m[3])+Math.abs(m[7])+Math.abs(m[11])>1e-12||!(m[15]>0)){
   restore();return receipt(false,groundProof,null,'nonfinite or non-affine orthographic clip');
  }
  const key=m.join(',');
  if(q.cameraKey===key){
   cameraHits++;
   return receipt(true,groundProof,q,'exact camera and admitted native source unchanged',true);
  }
  const pad=.015*m[15],bound=m[15]+pad;
  const pos=q.p.array,visible=new Uint8Array(q.p.count/4);
  for(let v=0;v<q.p.count;v+=4){
   let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;
   for(let k=v;k<v+4;k++){
    const i=k*3,x=pos[i],y=pos[i+1],z=pos[i+2];
    const X=m[0]*x+m[4]*y+m[8]*z+m[12],Y=m[1]*x+m[5]*y+m[9]*z+m[13];
    xmin=Math.min(xmin,X);xmax=Math.max(xmax,X);ymin=Math.min(ymin,Y);ymax=Math.max(ymax,Y);
   }
   // Strict outside with 1.5% clip margin; ambiguous/edge cells retained.
   visible[v/4]=+(xmin<=bound&&xmax>=-bound&&ymin<=bound&&ymax>=-bound);
  }
  const compact=new q.index.constructor(q.index.length),nextGroups=[];let n=0;
  for(const g of q.groups){
   const start=n;
   for(let i=g.start;i<g.start+g.count;i+=6)if(visible[q.index[i]/4]){
    for(let j=0;j<6;j++)compact[n++]=q.index[i+j];
   }
   if(n!==start)nextGroups.push({start,count:n-start,materialIndex:g.materialIndex});
  }
  let changed=q.submitted!==n||!sameGroups(q.appliedGroups,nextGroups);
  if(!changed)for(let i=0;i<n;i++)if(q.ia.array[i]!==compact[i]){changed=true;break;}
  // Full-length attribute remains allocated. Compact only the submitted
  // prefix and groups; all source indices preserved in immutable state.
  // Empty multi-material groups yield no terrain submissions.
  if(changed){q.ia.array.set(compact.subarray(0,n));setGroups(q.geo,nextGroups);q.ia.needsUpdate=true;uploads++;}
  q.currentIndexVersion=q.ia.version;q.submitted=n;q.appliedGroups=nextGroups;q.cameraKey=key;classificationPasses++;
  return receipt(true,groundProof,q,'exact padded source-cell corner clip');
 }
 function receipt(enabled,p,q,reason,reused=false){
  const full=q?q.index.length/3:p?.triangles??null,submitted=q?q.submitted/3:full;
  return {schema:'vc-r38-exact-ground-view-subset/1',enabled,reason,actualAdmittedSourceTriangles:full,actualSubmittedGroundTriangles:submitted,actualOutsidePaddedClipTriangles:full===null?null:full-submitted,actualClassifiedSourceCells:q?q.index.length/6:0,actualDrawGroups:q?.appliedGroups.length??null,actualSourceGroups:q?.groups.length??null,actualCameraClassificationReused:reused,actualPasses:passes,actualClassificationPasses:classificationPasses,actualCameraCacheHits:cameraHits,actualIndexUploads:uploads,actualSourceRestoreUploads:restores,paddedSideClipFraction:.015,allSourcePositionsAndMaterialsUnchanged:true,sourceGroupsRestoredBeforeNativeRebuild:true,sourceAuthorityUnchanged:true,noShadowCasterCulled:true,nativeInputUnchanged:true,noResolutionChange:true};
 }
 return {beforeNativeRebuild:restore,afterUpdate};
}
