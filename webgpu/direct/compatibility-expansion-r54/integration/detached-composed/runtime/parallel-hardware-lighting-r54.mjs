/** Actual hardware-only static directional shadow and texture sampling grade.
 * No new geometry, no native mutation, no fabricated display quality. Software
 * keeps the existing exact current contact-pigment path. Shadow work is bounded
 * to actually admitted current static geometry and once per changed view/scope. */
export function createR54HardwareLighting({T,renderer,gl,sun,ground}){
 const token=()=>{try{const e=gl.getExtension('WEBGL_debug_renderer_info');return e?String(gl.getParameter(e.UNMASKED_RENDERER_WEBGL)||''):'';}catch{return '';}};
 const identity=token(),software=/SwiftShader|llvmpipe|softpipe|Software Rasterizer|Microsoft Basic Render Driver/i.test(identity),hardware=!software&&/Apple|Adreno|Mali|PowerVR|NVIDIA|GeForce|Radeon|Intel|Arc\b/i.test(identity)&&identity.length>0;
 let maxTexture=0,maxAniso=1;try{maxTexture=gl.getParameter(gl.MAX_TEXTURE_SIZE);const e=gl.getExtension('EXT_texture_filter_anisotropic')||gl.getExtension('WEBKIT_EXT_texture_filter_anisotropic');if(e)maxAniso=gl.getParameter(e.MAX_TEXTURE_MAX_ANISOTROPY_EXT);}catch{}
 const enabled=hardware&&Number.isFinite(maxTexture)&&maxTexture>=2048&&!!sun.shadow?.camera;
 const resolution=enabled?2048:0,tier=hardware?Math.max(1,Math.min(8,Number.isFinite(maxAniso)?maxAniso:1)):Math.max(1,Math.min(2,Number.isFinite(maxAniso)?maxAniso:1));
 const seenTextures=new WeakSet(),oldObjects=new Map();let updates=0,graded=0,signature='',last={enabled,hardwareConfirmed:hardware,softwareConfirmed:software};
 function grade(root){if(!root?.traverse)return;root.traverse(n=>{if(!n.isMesh)return;for(const m of Array.isArray(n.material)?n.material:[n.material]){if(!m)continue;for(const key of ['map','normalMap','aoMap','roughnessMap','metalnessMap']){const t=m[key];if(!t?.isTexture||seenTextures.has(t))continue;seenTextures.add(t);if(!hardware||t.generateMipmaps===false&&t.isCompressedTexture!==true)continue;const x=tier;if(x>(t.anisotropy||1)){t.anisotropy=x;t.needsUpdate=true;graded++;}}}});}
 if(enabled){renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;sun.castShadow=true;sun.shadow.mapSize.set(resolution,resolution);sun.shadow.autoUpdate=false;sun.shadow.bias=-0.00015;sun.shadow.normalBias=.04;sun.shadow.radius=2;ground.receiveShadow=true;}
 function clear(){signature='';oldObjects.clear();if(enabled)sun.shadow.needsUpdate=true;}
 function update(a,rendered,live){
  // Source texture/map anisotropy is hardware-bound and does not upsample source pixels.
  grade(ground);const staticRows=[];
  for(const row of rendered){const n=live.get(row.id)?.node;if(!n)continue;grade(n);if(!enabled)continue;
   // Actors remain animated in normal lighting; no duplicated shadow-map skeleton work.
   const caster=row.id.startsWith('keep:')||row.id.startsWith('site:')||row.id.startsWith('stock:');
   if(oldObjects.get(row.id)!==n){n.traverse(mesh=>{if(mesh.isMesh){mesh.castShadow=caster&&!mesh.isSkinnedMesh;mesh.receiveShadow=caster;}});oldObjects.set(row.id,n);}
   if(caster)staticRows.push([row.id,row.assetSha,row.actualWorld,row.actualYaw??0,row.triangles??null]);
  }
  const liveIDs=new Set(rendered.map(r=>r.id));for(const k of oldObjects.keys())if(!liveIDs.has(k))oldObjects.delete(k);
  const v=a.view,[,,w,h]=v.logical_rect,aspect=w/h,halfH=v.keep_aspect===1?v.orthographic_size/2:v.orthographic_size/aspect/2,halfW=halfH*aspect;
  const extent=Math.min(75,Math.max(16,Math.hypot(halfW,halfH)+9));
  const sig=JSON.stringify([a.session,v.focus,v.position,v.basis,v.orthographic_size,w,h,staticRows.sort((x,y)=>x[0].localeCompare(y[0]))]);
  let requested=false;if(enabled&&sig!==signature){signature=sig;const s=sun.shadow.camera;s.left=-extent;s.right=extent;s.top=extent;s.bottom=-extent;s.near=.1;s.far=130;s.updateProjectionMatrix();sun.shadow.needsUpdate=true;updates++;requested=true;}
  last={profile:'r54-hardware-static-shadow-and-anisotropic-sampling/1',hardwareConfirmed:hardware,softwareConfirmed:software,shadowRequested:enabled,requestedMap:enabled?[resolution,resolution]:null,actualShadowMapAllocated:enabled&&!!sun.shadow.map,staticCasterRows:enabled?staticRows.length:0,shadowUpdateRequested:requested,requestedShadowUpdates:updates,anisotropyCeiling:tier,texturesActuallyRaised:graded,framebuffer:[gl.drawingBufferWidth??null,gl.drawingBufferHeight??null],actualLogicalViewport:[w,h],currentNativeScopeOnly:true,nativeMutation:false,hardwarePerformanceUnverified:true,softwareKeepsContactPigment:true};return last;
 }
 function readAfterDraw(){return {...last,actualShadowMapAllocated:enabled&&!!sun.shadow.map,framebuffer:[gl.drawingBufferWidth??null,gl.drawingBufferHeight??null]};}
 return {update,readAfterDraw,clear};
}
