import * as T from "three/webgpu";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { validNumber } from "./shared.js";
import {applyBroadActual} from "./actual-broad-material-port.js";
import {applyActualPackUV} from "./actual-pack-uv-port.js";
export async function createThree({canvas,bytes,manifest,manifestURL,assetBase,atlasURL,waterHidden,entry,backend,quality,pixelRatio}){
  const renderer=new T.WebGPURenderer({canvas,alpha:false,antialias:false,forceWebGL:backend==="three-webgl2",powerPreference:"high-performance"});
  await renderer.init();
 let deviceLost=null;
 const device=renderer.backend?.device;
 if(device?.lost)device.lost.then(info=>{deviceLost={reason:info.reason,message:info.message};window.dispatchEvent(new ErrorEvent("error",{message:"actual GPU device lost "+JSON.stringify(deviceLost)}));});

  const actual=renderer.backend?.isWebGPUBackend?"webgpu":renderer.backend?.isWebGLBackend?"webgl2":null;
  if(!actual)throw Error("Three backend identity not verifiable");
  if(backend==="three-webgl2"&&actual!=="webgl2")throw Error("forced WebGL2 did not produce WebGL2");
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(manifest.viewport[0],manifest.viewport[1],false);
  renderer.outputColorSpace=T.SRGBColorSpace;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  renderer.toneMapping=quality==="enhanced"?T.ACESFilmicToneMapping:T.NoToneMapping;
  renderer.toneMappingExposure=quality==="enhanced"?1.05:1;
  const scene=new T.Scene(),L=manifest.light,c=manifest.camera;
  scene.background=new T.Color().setRGB(...L.background,T.SRGBColorSpace);
  const model=await new GLTFLoader().parseAsync(bytes,"./");
  // Imported original camera/lights are receipt metadata. Normalize via
  // explicit shared camera/lights below; don't accidentally double-light.
  const remove=[];model.scene.traverse(x=>{if(x.isLight||x.isCamera)remove.push(x)});for(const x of remove)x.removeFromParent();
  scene.add(model.scene);
  let materialPort=null,uvPort=null;
  if(manifest.actual_source_scene){
    uvPort=applyActualPackUV(model.scene,manifest.original_scene_manifest);
    if(!atlasURL)throw Error("actual R166 terrain atlas manifest required");
    materialPort=await applyBroadActual({model:model.scene,sourceManifest:manifest.original_scene_manifest,assetBase,atlasManifestURL:atlasURL,renderer,actualBackend:actual,waterHidden,allowWebGLDiagnostic:backend==="three-webgl2"});
  }
  model.scene.updateMatrixWorld(true);
  const baseInverse=model.scene.matrixWorld.clone().invert();
  for(const item of entry.extra_instances??[]){
    const source=model.scene.getObjectByName(item.source_node);
    if(!source||!Array.isArray(item.offset)||item.offset.length!==3)throw Error("actual shared stress source node absent: "+item.source_node);
    const clone=source.clone(true);clone.name="stress_"+item.source_node;const world=source.matrixWorld.clone();
    world.elements[12]+=item.offset[0];world.elements[13]+=item.offset[1];world.elements[14]+=item.offset[2];
    clone.matrix.copy(baseInverse.clone().multiply(world));clone.matrixAutoUpdate=false;model.scene.add(clone);
  }
  model.scene.updateMatrixWorld(true);
  const resources={geometry:new Set(),texture:new Set(),buffers:new Set()};
  let triangles=0,meshes=0,vertices=0;
  model.scene.traverse(x=>{
    if(!x.isMesh)return;meshes++;
    const g=x.geometry;const instances=x.isInstancedMesh?x.count:1;triangles+=(g.index?g.index.count:g.attributes.position.count)/3*instances;vertices+=g.attributes.position.count*instances;
    resources.geometry.add(g);x.castShadow=!x.name.toLowerCase().includes("terrain")&&!x.material?.name?.includes("BASIN")&&!x.material?.name?.includes("TERRAIN");x.receiveShadow=true;
    for(const a of Object.values(g.attributes))if(a?.array?.buffer)resources.buffers.add(a.array.buffer);if(g.index?.array?.buffer)resources.buffers.add(g.index.array.buffer);
    for(const m of Array.isArray(x.material)?x.material:[x.material])for(const k of ["map","normalMap","roughnessMap","metalnessMap","aoMap","emissiveMap","alphaMap"]){const tex=m[k];if(tex?.isTexture){resources.texture.add(tex);if(quality==="enhanced")tex.anisotropy=Math.max(1,Math.min(8,renderer.getMaxAnisotropy?.()??8));}}
  });
  if(!Number.isSafeInteger(triangles)||triangles<=0)throw Error("invalid real GLB primitive count");
  const sun=new T.DirectionalLight(new T.Color().setRGB(...L.rgb_srgb,T.SRGBColorSpace),L.intensity);
  sun.target.position.set(...c.target);sun.position.set(...L.direction).multiplyScalar(-30).add(sun.target.position);sun.castShadow=true;sun.shadow.mapSize.set(L.shadow_map_target??2048,L.shadow_map_target??2048);sun.shadow.camera.left=-32;sun.shadow.camera.right=32;sun.shadow.camera.top=32;sun.shadow.camera.bottom=-32;sun.shadow.camera.near=.1;sun.shadow.camera.far=100;sun.shadow.bias=-.00015;sun.shadow.normalBias=.025;scene.add(sun,sun.target);
  const ambient=new T.AmbientLight(new T.Color().setRGB(...L.ambient_rgb_srgb,T.SRGBColorSpace),L.ambient_intensity);scene.add(ambient);
  if(quality==="enhanced"){ambient.intensity=L.ambient_intensity*.65;const hemi=new T.HemisphereLight(0xd9ebff,0x5d5140,.42);scene.add(hemi);}
  const aspect=manifest.viewport[0]/manifest.viewport[1];
  const camera=new T.OrthographicCamera(-c.size*aspect/2,c.size*aspect/2,c.size/2,-c.size/2,c.near,c.far);
  const basis=new T.Matrix4().makeBasis(new T.Vector3(...c.x),new T.Vector3(...c.y),new T.Vector3(...c.z));camera.quaternion.setFromRotationMatrix(basis);camera.position.set(...c.position);camera.updateMatrixWorld(true);
  const origPos=camera.position.clone();let zoom=1;let pan=new T.Vector3();
  function updateCamera(){camera.position.copy(origPos).add(pan);camera.zoom=zoom;camera.updateProjectionMatrix();camera.updateMatrixWorld(true)}
  function panPixels(dx,dy){const right=new T.Vector3(...c.x);const up=new T.Vector3(...c.y);up.y=0;up.normalize();pan.addScaledVector(right,-dx*c.size/manifest.viewport[1]/zoom).addScaledVector(up,dy*c.size/manifest.viewport[1]/zoom);const len=pan.length();if(len>35)pan.multiplyScalar(35/len);updateCamera()}
  const timer=null; // First-frame diagnostic: no timestamp queries or timer objects.
  renderer.info.autoReset=false;
  const features=renderer.backend?.device?.features;
  renderer.onDeviceLost=(info)=>window.dispatchEvent(new ErrorEvent("error",{message:"Three GPU device lost "+String(info?.message??info)}));
  renderer.onError=(error)=>window.dispatchEvent(new ErrorEvent("error",{message:"Three backend error "+String(error?.message??error)}));
  return {engine:"three",version:T.REVISION,actualBackend:actual,quality,pixelRatio,materialPort,uvPort,loaded:{mesh_count:meshes,triangles,vertices,source_geometry_resources:resources.geometry.size,textures:resources.texture.size},renderer,
    async firstFrame(){
      if(deviceLost)throw Error("GPU device already lost "+JSON.stringify(deviceLost));
      if(typeof renderer.compileAsync==="function")await renderer.compileAsync(scene,camera);
      renderer.info.reset();renderer.render(scene,camera);
      if(device?.queue)await device.queue.onSubmittedWorkDone();
      await new Promise(r=>requestAnimationFrame(r));renderer.info.reset();renderer.render(scene,camera);
      if(device?.queue)await device.queue.onSubmittedWorkDone();
      await new Promise(r=>requestAnimationFrame(r));
      if(deviceLost)throw Error("GPU device lost before actual first frame "+JSON.stringify(deviceLost));
      return {backend:actual,actual_gpu_queue_completed:!!device?.queue,device_lost:deviceLost,timestamps_disabled:true,draws:renderer.info?.render?.drawCalls??renderer.info?.render?.calls??null};
    },
    render(){renderer.info.reset();renderer.render(scene,camera)},
    stats(){const r=renderer.info?.render??{};return {draws:validNumber(r.drawCalls??r.calls),primitives:validNumber(r.triangles),objects:validNumber(r.objects)}},
    memory(){let cpuGeometryBytes=0;for(const b of resources.buffers)cpuGeometryBytes+=b.byteLength;return {renderer_info:renderer.info?.memory??null,unique_cpu_geometry_buffer_bytes:cpuGeometryBytes,unique_texture_count:resources.texture.size,physical_vram_bytes:null,note:"Three r188 Info tracked GPU resource bytes and CPU buffer bytes, not measured physical GPU VRAM"}},
    gpuTimestampScope:timer?"Three r188 GPUTimer begin/render/end; timestamp-query or WebGL2 disjoint timer; milliseconds, null when unsupported":"timestamp API absent",
    async gpuTime(){if(!timer)return null;try{timer.begin();renderer.info.reset();renderer.render(scene,camera);const r=await timer.end();return r&&r.delta>0?validNumber(r.delta):null}catch{return null}},
    panPixels,zoomBy(f){zoom=T.MathUtils.clamp(zoom*f,.6,2.4);updateCamera()},reset(){pan.set(0,0,0);zoom=1;updateCamera()},
    dispose(){model.scene.traverse(x=>{if(x.isMesh){x.geometry.dispose();for(const m of Array.isArray(x.material)?x.material:[x.material])m.dispose()}});renderer.dispose()}
  }
}
