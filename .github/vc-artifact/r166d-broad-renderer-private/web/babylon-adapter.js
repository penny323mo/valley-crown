import * as B from "@babylonjs/core";
import "@babylonjs/loaders/glTF";
import {validNumber} from "./shared.js";
export async function createBabylon({canvas,bytes,manifest,manifestURL,entry,backend,quality,pixelRatio}){
  let engine,actual;const want=backend==="babylon-webgpu";
  if(want&&await B.WebGPUEngine.IsSupportedAsync){engine=new B.WebGPUEngine(canvas,{antialias:false});await engine.initAsync();actual="webgpu"}
  else{engine=new B.Engine(canvas,false,{disableWebGL2Support:false,preserveDrawingBuffer:false});if(engine.webGLVersion!==2){engine.dispose();throw Error("WebGL2 unavailable")};actual="webgl2";}
  engine.setHardwareScalingLevel(1/pixelRatio);engine.setSize(manifest.viewport[0]*pixelRatio,manifest.viewport[1]*pixelRatio,true);
  const scene=new B.Scene(engine);scene.useRightHandedSystem=true;const c=manifest.camera,L=manifest.light;
  scene.clearColor=new B.Color4(...L.background,1);
  const u=URL.createObjectURL(new Blob([bytes],{type:"model/gltf-binary"}));
  try{await B.SceneLoader.AppendAsync("",u,scene,null,".glb")}finally{URL.revokeObjectURL(u)}
  for(const item of entry.extra_instances??[]){
    const source=scene.getNodeByName(item.source_node);if(!source||!source.clone||!source.getAbsolutePosition)throw Error("Babylon stress source absent "+item.source_node);
    const clone=source.clone("stress_"+item.source_node,source.parent,false);if(!clone?.setAbsolutePosition)throw Error("Babylon exact transform copy unavailable");
    clone.setAbsolutePosition(source.getAbsolutePosition().add(B.Vector3.FromArray(item.offset)));
  }
  if(manifest.actual_source_scene)throw Error("Babylon actual broad-world shader normalization not implemented; use the shared normalized common GLB");
  for(const light of [...scene.lights])light.dispose();
  for(const camera of [...scene.cameras])camera.dispose();
  const meshes=scene.meshes.filter(x=>x.getTotalVertices()>0);let triangles=0,verts=0;for(const m of meshes){triangles+=m.getTotalIndices()/3;verts+=m.getTotalVertices();m.receiveShadows=true}
  if(!triangles)throw Error("actual glTF primitives absent");
  const sun=new B.DirectionalLight("common-key",new B.Vector3(...L.direction),scene);sun.position=sun.direction.scale(-30);sun.diffuse=B.Color3.FromArray(L.rgb_srgb).toLinearSpace();sun.intensity=L.intensity;
  const ambient=new B.HemisphericLight("common-fill",new B.Vector3(0,1,0),scene);ambient.diffuse=B.Color3.FromArray(L.ambient_rgb_srgb).toLinearSpace();ambient.groundColor=quality==="enhanced"?new B.Color3(.23,.19,.13):ambient.diffuse.clone();ambient.intensity=L.ambient_intensity;
  const shadow=new B.ShadowGenerator(L.shadow_map_target??2048,sun);shadow.usePercentageCloserFiltering=true;shadow.bias=.00015;shadow.normalBias=.025;
  for(const m of meshes)if(!m.name.toLowerCase().includes("terrain"))shadow.addShadowCaster(m,false);
  const camera=new B.FreeCamera("canonical-45",B.Vector3.FromArray(c.position),scene);camera.mode=B.Camera.ORTHOGRAPHIC_CAMERA;camera.minZ=c.near;camera.maxZ=c.far;camera.upVector=B.Vector3.FromArray(c.y);camera.setTarget(camera.position.subtract(B.Vector3.FromArray(c.z)));
  scene.activeCamera=camera;const aspect=manifest.viewport[0]/manifest.viewport[1],orig=camera.position.clone();let pan=new B.Vector3(),zoom=1;
  function updateCamera(){camera.position.copyFrom(orig.add(pan));camera.orthoTop=c.size/(2*zoom);camera.orthoBottom=-camera.orthoTop;camera.orthoRight=camera.orthoTop*aspect;camera.orthoLeft=-camera.orthoRight;camera.setTarget(camera.position.subtract(B.Vector3.FromArray(c.z)));}
  updateCamera();scene.imageProcessingConfiguration.toneMappingEnabled=quality==="enhanced";scene.imageProcessingConfiguration.toneMappingType=B.ImageProcessingConfiguration.TONEMAPPING_ACES;
  let instrument=null;try{instrument=new B.EngineInstrumentation(engine);instrument.captureGPUFrameTime=true}catch{}
  let si=null;try{si=new B.SceneInstrumentation(scene);si.captureActiveMeshesEvaluationTime=true}catch{}
  return {engine:"babylon",version:B.Engine.Version,actualBackend:actual,quality,pixelRatio,loaded:{mesh_count:meshes.length,triangles,vertices:verts,textures:scene.textures.length},
    render(){scene.render()},stats(){return {draws:validNumber(si?.drawCallsCounter?.current),primitives:validNumber(scene.getActiveIndices?.()/3),objects:validNumber(scene.getActiveMeshes?.().length)}},
    memory(){return {unique_texture_count:scene.textures.length,geometry_count:scene.geometries.length,physical_vram_bytes:null,note:"Babylon resource counts, no measured physical GPU VRAM"}},
    gpuTimestampScope:instrument?"Babylon EngineInstrumentation GPU frame time counter (nanoseconds); only valid nonzero reported samples":"GPU counter unavailable",
    async gpuTime(){scene.render();const r=instrument?.gpuFrameTimeCounter.current;return typeof r==="number"&&r>0?r/1e6:null},
    panPixels(dx,dy){const x=B.Vector3.FromArray(c.x),u=B.Vector3.FromArray(c.y);u.y=0;u.normalize();pan.addInPlace(x.scale(-dx*c.size/manifest.viewport[1]/zoom));pan.addInPlace(u.scale(dy*c.size/manifest.viewport[1]/zoom));if(pan.length()>35)pan.normalize().scaleInPlace(35);updateCamera()},
    zoomBy(f){zoom=Math.max(.6,Math.min(2.4,zoom*f));updateCamera()},reset(){pan.set(0,0,0);zoom=1;updateCamera()},dispose(){si?.dispose();instrument?.dispose();scene.dispose();engine.dispose()}
  }
}
