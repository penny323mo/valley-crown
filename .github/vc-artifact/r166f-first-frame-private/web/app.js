import {DEFAULT_MANIFEST,decodeManifest,verifiedBytes,measure,frame} from "./shared.js";
const p=new URLSearchParams(location.search), requested=p.get("renderer")||"three-webgpu", which=p.get("scene")||"home", quality=p.get("quality")||"common", qa=p.get("qa")==="1";
const canvas=document.querySelector("#field"),status=document.querySelector("#status"),loading=document.querySelector("#loading");document.body.dataset.qa=String(qa);
const supported=["three-webgpu","three-webgl2","babylon-webgpu","babylon-webgl2"];
let adapter,manifest,benchmarked=false,loop=true,paused=false;const errors=[];
window.__VC_READY=false;window.__VC_ERROR=null;window.__VC_BENCHMARK=null;window.__VC_ERRORS=errors;
window.addEventListener("error",e=>errors.push({kind:"error",message:e.message}));window.addEventListener("unhandledrejection",e=>errors.push({kind:"promise",message:String(e.reason)}));
const fail=e=>{window.__VC_ERROR=String(e?.stack||e);status.textContent="渲染器未通過";loading.textContent="未能讀取真實場景\n"+String(e?.message||e);console.error(e)};
function reload(k,v){const q=new URL(location.href);q.searchParams.set(k,v);location.assign(q)}
document.querySelector("#home").onclick=()=>reload("scene","home");document.querySelector("#stress").onclick=()=>reload("scene","stress");document.querySelector("#quality").onclick=()=>reload("quality",quality==="enhanced"?"common":"enhanced");document.querySelector("#reset").onclick=()=>adapter?.reset();
document.querySelector("#"+which)?.setAttribute("aria-current","true");document.querySelector("#quality").setAttribute("aria-current",String(quality==="enhanced"));
const pointers=new Map();let pinch=0;
canvas.addEventListener("pointerdown",e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});pinch=0});
canvas.addEventListener("pointerup",e=>{pointers.delete(e.pointerId);pinch=0});canvas.addEventListener("pointercancel",e=>{pointers.delete(e.pointerId);pinch=0});
canvas.addEventListener("pointermove",e=>{if(!adapter||qa||manifest?.actual_source_scene||!pointers.has(e.pointerId))return;const old=pointers.get(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===1)adapter.panPixels(e.clientX-old.x,e.clientY-old.y);if(pointers.size===2){const [a,b]=pointers.values(),d=Math.hypot(a.x-b.x,a.y-b.y);if(pinch>0)adapter.zoomBy(d/pinch);pinch=d}});
canvas.addEventListener("wheel",e=>{if(!qa&&adapter&&!manifest?.actual_source_scene){e.preventDefault();adapter.zoomBy(Math.exp(-e.deltaY*.001))}},{passive:false});
async function main(){
 if(!supported.includes(requested)||!["home","stress"].includes(which)||!["common","enhanced"].includes(quality))throw Error("invalid explicit renderer/profile");
 const url=new URL(p.get("manifest")||DEFAULT_MANIFEST,location.href);if(url.origin!==location.origin)throw Error("manifest must be same-origin authorized data");
 const res=await fetch(url,{cache:"no-store"});if(!res.ok)throw Error("manifest missing "+res.status);manifest=decodeManifest(await res.json(),{allowUnported:p.get("allow_unported")==="1"});
 const entry=manifest[which];const assetBase=p.has("asset_base")?new URL(p.get("asset_base"),location.href):url; if(assetBase.origin!==location.origin)throw Error("external asset base rejected"); const asset=new URL(entry.file,assetBase);if(asset.origin!==location.origin)throw Error("external asset rejected");
 const start=performance.now();const bytes=await verifiedBytes(asset,entry.sha256,entry.bytes);
 const pixelRatio=qa?1:Math.min(devicePixelRatio||1,2);const module=requested.startsWith("three-")?await import("./three-adapter.js"):await import("./babylon-adapter.js");
 adapter=await (requested.startsWith("three-")?module.createThree:module.createBabylon)({canvas,bytes,manifest,manifestURL:url,assetBase,atlasURL:p.get("terrain_atlas"),waterHidden:p.get("water")==="hide",entry,backend:requested,quality,pixelRatio});
 // GLTFLoader may split a multi-surface mesh into multiple drawable meshes.
 // Exact actual primitive count is required; draw object count differs by implementation.
 if(adapter.loaded.triangles!==entry.triangles)throw Error("shared glTF primitive parity failed: "+adapter.loaded.triangles+" != "+entry.triangles);
 status.textContent=adapter.engine+" · "+adapter.actualBackend.toUpperCase()+(requested.endsWith("webgpu")&&adapter.actualBackend!=="webgpu"?" (fallback)":"");
 loading.style.display="none";
 if(manifest.actual_source_scene){status.textContent+=" · 現場景PBR研究，非正式霧區";document.body.dataset.unqualified="true";document.querySelector("#reset").disabled=true;}
 window.__VC_META={schema:"vc-renderer-real-browser-receipt-v1",source_manifest:url.pathname,source_sha:entry.sha256,source_triangles:entry.triangles,source_mesh_count:entry.mesh_count,source_scene:which,requested_backend:requested,actual_backend:adapter.actualBackend,engine:adapter.engine,engine_version:adapter.version,quality,viewport:manifest.viewport,pixel_ratio:pixelRatio,canvas_pixels:[canvas.width,canvas.height],camera:manifest.camera,light:manifest.light,load_ms:performance.now()-start,loaded:adapter.loaded,normalized_material_limits:manifest.normalized_material_limits,material_port:adapter.materialPort??null,uv_port:adapter.uvPort??null,visual_admission:false,comparison_eligible:!manifest.actual_source_scene,source_tick:manifest.actual_source_tick??null,actual_model_sha:manifest.actual_model_sha??null,user_agent:navigator.userAgent,secure_context:isSecureContext,webgpu_api_present:!!navigator.gpu,physical_gpu_unverified:true};
 window.__VC_META.first_frame=await adapter.firstFrame();window.__VC_READY=true;
 window.__VC_RUN_BENCHMARK=async options=>{if(benchmarked)throw Error("fresh browser profile required for each benchmark");benchmarked=true;paused=true;await frame();const receipt=await measure(adapter,options);window.__VC_BENCHMARK={...window.__VC_META,...receipt,errors:[...errors]};adapter.reset();adapter.render();await frame();adapter.render();return window.__VC_BENCHMARK};
 if(!qa){const draw=()=>{if(!loop)return;if(!paused)adapter.render();requestAnimationFrame(draw)};requestAnimationFrame(draw)}
}
main().catch(fail);
