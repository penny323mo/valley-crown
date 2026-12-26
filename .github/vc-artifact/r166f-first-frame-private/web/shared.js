export const DEFAULT_MANIFEST = "./assets/scene-manifest.json";
export const DEFAULT_CAMERA = {position:[-26.1629509,37,26.1629509],x:[.70710678,0,.70710678],y:[.5,.70710678,-.5],z:[-.5,.70710678,.5],target:[0,0,0],size:29,near:.1,far:360};
const vec=(v,d)=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite)?v:d;
const rawHex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,"0")).join("");
export async function sha256(b){return rawHex(await crypto.subtle.digest("SHA-256",b));}
export async function verifiedBytes(url,expected,byteCount){
  if(typeof expected!=="string"||!/^[a-f0-9]{64}$/.test(expected))throw Error("GLB SHA-256 missing or invalid");
  const res=await fetch(url,{cache:"no-store"});if(!res.ok)throw Error("GLB HTTP "+res.status);
  const b=await res.arrayBuffer();if(byteCount!=null&&b.byteLength!==byteCount)throw Error("GLB byte count mismatch");
  if(await sha256(b)!==expected)throw Error("GLB SHA-256 mismatch");
  if(new DataView(b).getUint32(0,true)!==0x46546c67)throw Error("Not an actual binary glTF");
  return b;
}
export function decodeManifest(m,{allowUnported=false}={}){
 if(m.schema==="vc-actual-world-visible-frame-v1"){
  if(!allowUnported)throw Error("Actual broad-world source requires private research flag ?allow_unported=1 and exact current-view R166 atlas; no public admission");
  const required=m.materials.filter(x=>x.requires_shader);
  const nodes=m.nodes.filter(n=>n.triangles>0);const triangles=nodes.reduce((a,b)=>a+b.triangles,0);
  const L=m.lights[0],A=m.ambient[0];
  if(!L||!A||!nodes.length||!triangles)throw Error("actual broad-world source missing camera lights/geometry");
  const root={file:m.scene_file,sha256:m.scene_sha256,bytes:m.scene_bytes,triangles,mesh_count:nodes.length};
  const actors=new Map();for(const n of nodes)if(n.actor_id>=0){if(!actors.has(n.actor_id))actors.set(n.actor_id,[]);actors.get(n.actor_id).push(n)}
  if(!actors.size)throw Error("actual source actors absent");
  const proto=[...actors.values()][0],extra_instances=[];
  for(let k=0;k<72;k++){const dx=-9+(k%12)*1.6,dz=-7+Math.floor(k/12)*1.15;for(const n of proto)extra_instances.push({source_node:n.name,offset:[dx,0,dz],role:"unit"})}
  const byName=new Map(nodes.map(n=>[n.name,n.triangles]));const more=extra_instances.reduce((a,x)=>a+byName.get(x.source_node),0);
  return decodeManifest({schema:"vc-renderer-vertical-slice-v1",scope:"RESEARCH ONLY: actual source posed world GLB, explicit normalized fallback for selected source shaders; original current fog, exact shader blending and MultiMesh instance color not qualified",viewport:m.viewport,camera:m.camera,light:{direction:L.direction,rgb_srgb:L.rgb_srgb.slice(0,3),intensity:L.intensity,ambient_rgb_srgb:A.rgb_srgb.slice(0,3),ambient_intensity:A.intensity,background:A.background_color.slice(0,3),shadow_map_target:2048},home:root,stress:{...root,triangles:triangles+more,mesh_count:nodes.length+extra_instances.length,extra_instances},normalized_material_limits:{unported_shader_count:required.length,requires_current_fog_port:m.requires_current_fog_port,multimesh_metadata_unported:m.multi_mesh_instance_color_metadata_requires_web_port,visual_admission:false},unported_materials:required,broad_source_nodes:nodes,actual_source_scene:true,original_scene_manifest:m,actual_source_tick:m.tick,actual_model_sha:m.actual_model_sha,current_sight_sha:m.current_sight_sha,explored_sight_sha:m.explored_sight_sha},{allowUnported});
 }

  if(m.schema!=="vc-renderer-vertical-slice-v1")throw Error("Unknown exact scene schema; original export adapter must be explicit");
  const c=m.camera,L=m.light;
  if(!c||!L||!m.home||!m.stress||!Array.isArray(m.viewport))throw Error("Incomplete actual shared scene manifest");
  for(const k of ["position","x","y","z","target"])if(!vec(c[k],null))throw Error("camera "+k+" missing");
  const length=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  if(![c.x,c.y,c.z].every(v=>Math.abs(length(v)-1)<.002)||Math.abs(dot(c.x,c.y))>.002||Math.abs(dot(c.y,c.z))>.002)throw Error("camera basis not orthonormal");
  if(Math.abs(c.z[1]-.70710678)>.002||Math.abs(Math.abs(c.z[0])-.5)>.002||Math.abs(Math.abs(c.z[2])-.5)>.002)throw Error("Not exact 45-degree RTS camera");
  if(!(c.size>0&&c.near>0&&c.far>c.near))throw Error("camera projection invalid");
  for(const k of ["direction","rgb_srgb","ambient_rgb_srgb","background"])if(!vec(L[k],null))throw Error("lighting "+k+" missing");
  for(const key of ["home","stress"]){const q=m[key];if(!q.file?.endsWith(".glb")||!Number.isFinite(q.triangles)||!Number.isFinite(q.mesh_count))throw Error("scene payload missing "+key)}
  return m;
}
export function percentile(xs,p){if(!xs.length)return null;const a=[...xs].sort((a,b)=>a-b);return a[Math.min(a.length-1,Math.max(0,Math.ceil(p*a.length)-1))];}
export function stats(xs){return {sample_count:xs.length,p50:percentile(xs,.5),p95:percentile(xs,.95),p99:percentile(xs,.99),max:xs.length?Math.max(...xs):null};}
export function frame(){return new Promise(r=>requestAnimationFrame(r));}
export const validNumber=x=>typeof x==="number"&&Number.isFinite(x)&&x>=0?x:null;
export async function sampleMemory(){
  if(typeof performance.measureUserAgentSpecificMemory==="function"){try{const r=await performance.measureUserAgentSpecificMemory();return {bytes:r.bytes,scope:"browser JS+DOM+related process estimates; not GPU VRAM"}}catch{}}
  if(performance.memory)return {bytes:performance.memory.usedJSHeapSize,scope:"Chromium nonstandard JS heap only; not GPU VRAM"};
  return {bytes:null,scope:"browser process memory unexposed"};
}
export async function measure(adapter,{warmup=90,frames=240,gpuFrames=30}={}){
  if(!Number.isInteger(warmup)||!Number.isInteger(frames)||!Number.isInteger(gpuFrames)||warmup<8||frames<20||frames>2000||gpuFrames<0||gpuFrames>120)throw Error("invalid bounded benchmark");
  const intervals=[],submit=[],gpu=[],calls=[],primitives=[],objects=[];let last;
  for(let i=0;i<warmup+frames;i++){
    const now=await frame();const start=performance.now();adapter.render();const elapsed=performance.now()-start;
    if(i>=warmup){if(last!==undefined)intervals.push(now-last);submit.push(elapsed);const s=adapter.stats();if(s.draws!=null)calls.push(s.draws);if(s.primitives!=null)primitives.push(s.primitives);if(s.objects!=null)objects.push(s.objects)}
    last=now;
  }
  // GPU timestamp sampled in separate phase. Never treat requestAnimationFrame
  // or JS submit as GPU. Unavailable/unsupported means null, not zero.
  for(let i=0;i<gpuFrames;i++){
    await frame();const timedOut=Symbol("gpu-timeout");let timeoutId;
    const t=await Promise.race([adapter.gpuTime(),new Promise(resolve=>{timeoutId=setTimeout(()=>resolve(timedOut),2500)})]);clearTimeout(timeoutId);
    if(t===timedOut)break;
    if(typeof t==="number"&&t>0&&Number.isFinite(t))gpu.push(t);
    else if(i>=2&&gpu.length===0)break;
  }
  return {wall_frame_interval_ms:stats(intervals),cpu_submit_ms:stats(submit),gpu_render_timestamp_ms:gpu.length?stats(gpu):null,gpu_timestamp_samples:gpu.length,actual_draw_calls:stats(calls),actual_submitted_primitives:stats(primitives),actual_objects:stats(objects),renderer_memory:adapter.memory(),browser_memory:await sampleMemory(),visibility:document.visibilityState,gpu_timestamp_scope:adapter.gpuTimestampScope};
}
