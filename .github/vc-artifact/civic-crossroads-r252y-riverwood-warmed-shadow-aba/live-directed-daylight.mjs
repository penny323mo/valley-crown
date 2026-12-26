/** Private real live Tevy art direction. Actual current-authorized scene only.
 * No actor/building placement, terrain masks, camera, touch or gameplay mutation.
 * Keep neutral original R185 baseline untouched; only enable explicit tevy-current.
 */
import * as T from "three/webgpu";
const visible=node=>{for(let p=node;p;p=p.parent)if(!p.visible)return false;return true};
const finiteBox=b=>!b.isEmpty()&&[...b.min.toArray(),...b.max.toArray()].every(Number.isFinite);
const snapCamera=c=>JSON.stringify({world:c.matrixWorld.elements,projection:c.projectionMatrix.elements});
const corners=(box,f)=>{for(let j=0;j<8;j++)f(new T.Vector3(j&1?box.max.x:box.min.x,j&2?box.max.y:box.min.y,j&4?box.max.z:box.min.z))};
export function createLiveDirectedDaylight({renderer,scene,sun,hemisphere,quality="tevy-current",targetTexel=.04,candidateAdaptiveShadow=false}){
 if(!["tevy-current","tevy-current-canopy"].includes(quality))throw Error("explicit Tevy live visual profile only");
 const backend=renderer.backend?.isWebGPUBackend===true?"webgpu":renderer.backend?.isWebGLBackend===true?"webgl2":null;
 if(!backend||!sun?.isDirectionalLight||!hemisphere?.isHemisphereLight)throw Error("actual Three backend/light nodes required");
 if(typeof candidateAdaptiveShadow!=="boolean"||candidateAdaptiveShadow&&backend!=="webgpu")throw Error("HOLD exact private adaptive WebGPU shadow");
 const canopy=quality==="tevy-current-canopy";renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=canopy?1.13:1.11;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 // Broad landscape fill, mature warm stone/wood against cooler open sky;
 // higher physical light intensity than original Godot-to-Three parity pass.
 sun.color.setRGB(1,.94,.83,T.SRGBColorSpace);sun.intensity=canopy?2.65:2.9;
 hemisphere.color.setRGB(.82,.91,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.56,.45,.32,T.SRGBColorSpace);hemisphere.intensity=canopy?2.10:1.38;
 if(canopy){hemisphere.color.setRGB(.90,.95,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.67,.59,.45,T.SRGBColorSpace);}
 sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00012;sun.shadow.normalBias=.015;sun.shadow.radius=2;
 let last=null;
 function update(camera,snapshot){
  if(!snapshot?.active||!camera.isOrthographicCamera||!Array.isArray(snapshot.view?.focus)||snapshot.view.focus.length!==3)throw Error("actual live RTS snapshot/camera required");
  camera.updateMatrixWorld(true);const before=snapCamera(camera);
  const focus=new T.Vector3(...snapshot.view.focus),floor=new T.Box3(),shadowPoints=[],casterBoxes=[];
  // Preserve actual camera. Use exact near/far rays to intersect current terrain y=0.
  for(const x of [-1,1])for(const y of [-1,1]){
   const a=new T.Vector3(x,y,-1).unproject(camera),b=new T.Vector3(x,y,1).unproject(camera),d=b.sub(a);
   if(Math.abs(d.y)<1e-7)throw Error("actual orthographic camera cannot resolve terrain footprint");
   const t=-a.y/d.y;if(t<0||t>1.02)throw Error("actual camera terrain intersection outside projection");
   const w=a.addScaledVector(d,t);floor.expandByPoint(w);shadowPoints.push(w);
  }
  if(!finiteBox(floor))throw Error("actual camera footprint missing");
  // Preserve old live azimuth (-28,45,19) but lower altitude to 42°
  // for readable shadows across real roofs/trees and current terrain.
  const h=new T.Vector3(-28,0,19).normalize(),e=T.MathUtils.degToRad(42);
  const offset=h.multiplyScalar(58*Math.cos(e));offset.y=58*Math.sin(e);
  sun.target.position.copy(focus);sun.position.copy(focus).add(offset);
  scene.updateMatrixWorld(true);sun.shadow.updateMatrices(sun);
  const lc=sun.shadow.camera,volume=floor.clone().expandByScalar(8);volume.min.y=-1;volume.max.y=15;
  let casterCount=0,casterTriangles=0,woodTevyCount=0;
  const worldBox=new T.Box3();
  scene.traverse(n=>{
   if(!n.isMesh||!n.castShadow||!visible(n))return;
   const p=n.geometry?.getAttribute("position");if(!p?.count)return;
   // Only actual currently rendered caster geometry; terrain and markers
   // are explicitly noncasters in live renderer. Do not add hidden donors.
   if(!n.geometry.boundingBox)n.geometry.computeBoundingBox();
   if(canopy&&n.isInstancedMesh){if(n.count>120)throw Error("bounded current woodland shadow instance count");const matrix=new T.Matrix4(),combined=new T.Matrix4(),sourceMatrix=new T.Matrix4(),original=n.userData.actualStockOriginalWorldMatrices;
    if(original!==undefined&&(!(n.name==="actual-current-stock-static-batch")||!Array.isArray(original)||original.length!==n.count||n.count>32))throw Error("HOLD exact original stock shadow caster matrix provenance");
    for(let i=0;i<n.count;i++){n.getMatrixAt(i,matrix);combined.multiplyMatrices(n.matrixWorld,matrix);
     if(original!==undefined){const values=original[i];if(!Array.isArray(values)||values.length!==16||!values.every(Number.isFinite))throw Error("HOLD original current stock caster matrix malformed");sourceMatrix.fromArray(values);if(sourceMatrix.determinant()<=0||Math.max(...sourceMatrix.elements.map((v,k)=>Math.abs(v-combined.elements[k])))>2e-6)throw Error("HOLD original exact current stock caster matrix does not match actual instance");}
     worldBox.copy(n.geometry.boundingBox).applyMatrix4(original===undefined?combined:sourceMatrix);if(!finiteBox(worldBox)||!volume.intersectsBox(worldBox))continue;corners(worldBox,v=>shadowPoints.push(v));casterBoxes.push(worldBox.clone());casterCount++;casterTriangles+=(n.geometry.index?.count??p.count)/3;}return;}
   worldBox.copy(n.geometry.boundingBox).applyMatrix4(n.matrixWorld);
   if(!finiteBox(worldBox)||!volume.intersectsBox(worldBox))return;
   corners(worldBox,v=>shadowPoints.push(v));casterBoxes.push(worldBox.clone());casterCount++;
   casterTriangles+=(n.geometry.index?.count??p.count)/3;
   if(String(n.name).toLowerCase().includes("tevy"))woodTevyCount++;
  });
  if(casterCount<=0||!shadowPoints.length)throw Error("actual current scene has no authorized casters");
  const ls=new T.Box3();for(const p of shadowPoints)ls.expandByPoint(p.clone().applyMatrix4(lc.matrixWorldInverse));
  const pad=1.6,spanX=ls.max.x-ls.min.x+2*pad,spanY=ls.max.y-ls.min.y+2*pad,span=Math.max(spanX,spanY);
  if(!finiteBox(ls)||span>100||span<4)throw Error("actual live shadow-fit budget exceeded");
  const originalTexel=span/2048,midX=Math.round((ls.max.x+ls.min.x)*.5/originalTexel)*originalTexel,midY=Math.round((ls.max.y+ls.min.y)*.5/originalTexel)*originalTexel;
  const res=candidateAdaptiveShadow?Math.max(2048,Math.ceil(span/targetTexel/256)*256):2048;
  const limit=renderer.backend?.device?.limits?.maxTextureDimension2D;
  if(candidateAdaptiveShadow&&(!Number.isInteger(limit)||res>limit||res>2560))throw Error("HOLD actual bounded shadow texture/device limit");
  if(sun.shadow.mapSize.x!==res||sun.shadow.mapSize.y!==res){if(sun.shadow.map)throw Error("HOLD private frozen initial shadow resize only");sun.shadow.mapSize.set(res,res);}
  const texel=span/res;
  const regions=casterBoxes.map(b=>{const a=[];corners(b,v=>{const h=v.clone(),q=v.clone();h.project(camera);a.push(h.toArray());const d=Math.max(0,v.y)/Math.tan(e);q.x-=offset.x/Math.hypot(offset.x,offset.z)*d;q.z-=offset.z/Math.hypot(offset.x,offset.z)*d;q.y=0;q.project(camera);a.push(q.toArray());});return [Math.min(...a.map(x=>x[0])),Math.min(...a.map(x=>x[1])),Math.max(...a.map(x=>x[0])),Math.max(...a.map(x=>x[1]))];});

  lc.left=midX-span*.5;lc.right=midX+span*.5;lc.bottom=midY-span*.5;lc.top=midY+span*.5;
  lc.near=Math.max(.1,-ls.max.z-pad);lc.far=Math.max(lc.near+1,-ls.min.z+pad);
  if(lc.far>150)throw Error("actual live shadow depth budget exceeded");
  lc.updateProjectionMatrix();sun.shadow.needsUpdate=true;
  if(before!==snapCamera(camera))throw Error("live art changed authoritative camera");
  last={...(canopy?{quality,source_material_unchanged:true}:{}),scope:"private actual Tevy current-authorized live art direction; no visual admission",actual_backend:backend,actual_source_session:snapshot.session,actual_source_sequence:snapshot.sequence,actual_source_tick:snapshot.tick,actual_current_visibility_unchanged:true,actual_camera_unchanged:true,actual_entities_unchanged:true,actual_caster_meshes:casterCount,actual_caster_triangles:casterTriangles,tevy_named_casters:woodTevyCount,actual_shadow_fit:[lc.left,lc.right,lc.bottom,lc.top,lc.near,lc.far],shadow_world_units_per_texel:texel,target_world_units_per_texel:targetTexel,within_target_texel:texel<=targetTexel,physical_hardware_perf_unverified:true,actualAdaptiveShadow:candidateAdaptiveShadow,actualShadowResolution:[res,res],actualShadowOriginalResolution:[2048,2048],actualShadowDeviceMaxDimension:limit??null,actualShadowExactFitPoints:shadowPoints.length,actualShadowCasterScreenRegions:regions,actualShadowPixelCount:res*res,actualShadowPixelDelta:res*res-2048*2048,actualShadowDepthBytesEstimate4PerTexel:res*res*4,lighting:{sun_intensity:sun.intensity,hemisphere_intensity:hemisphere.intensity,exposure:renderer.toneMappingExposure,solar_altitude_deg:42}};
  return last;
 }
 function actualShadowTarget(){
  const map=sun.shadow.map,depth=map?.depthTexture,handle=depth&&renderer.backend?.get?.(depth)?.texture, colorHandle=map?.texture&&renderer.backend?.get?.(map.texture)?.texture;
  const target={actualRenderTargetWidth:map?.width??null,actualRenderTargetHeight:map?.height??null,actualDepthTextureImageWidth:depth?.image?.width??null,actualDepthTextureImageHeight:depth?.image?.height??null,actualGPUTextureWidth:handle?.width??null,actualGPUTextureHeight:handle?.height??null,actualGPUTextureFormat:handle?.format??null,actualGPUColorTextureWidth:colorHandle?.width??null,actualGPUColorTextureHeight:colorHandle?.height??null,actualGPUColorTextureFormat:colorHandle?.format??null,actualDeviceMaxDimension:renderer.backend?.device?.limits?.maxTextureDimension2D??null,actualConfiguredSize:sun.shadow.mapSize.toArray()};
  return target;
 }
 return {update,actualShadowTarget,get evidence(){return last}};
}
