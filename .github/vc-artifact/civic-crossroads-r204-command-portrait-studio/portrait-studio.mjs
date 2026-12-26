/** Actual source model icon studio, explicitly NOT a gameplay screenshot.
 * Only seven reviewed exact source-role assets, actual 256 RGBA output. */
import * as T from "three/webgpu";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import {createTevyCatalog} from "./tevy-catalog-loader.mjs";
import {loadCompleteBarracks} from "./complete-barracks-loader.mjs";
import {portRoleFamilies} from "./role-gear-port.mjs";
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
function fail(s){throw Error("ACTUAL PORTRAIT HOLD "+s);}
async function exact(base,r){
 const u=new URL(r.file,base);if(u.origin!==location.origin)fail("source origin");
 const v=await fetch(u,{cache:"no-store"});if(!v.ok)fail("source HTTP "+r.file);
 const b=await v.arrayBuffer();if(b.byteLength!==r.bytes||await digest(b)!==r.sha256)fail("source identity "+r.file);return b;
}
function tri(root){
 let n=0,meshes=0;root.traverse(x=>{if(!x.isMesh)return;const g=x.geometry,p=g?.attributes?.position;if(!p||!g.attributes.normal||(g.index?.count??p.count)%3)fail("nontriangle source");n+=(g.index?.count??p.count)/3;meshes++;});
 if(n<1||meshes<1)fail("empty model");return {triangles:n,meshes};
}
export async function createPortraitStudio({canvas,base,pins,catalog,validateSnapshot,packetBytes,barracksAudit}){
 if(canvas.width!==256||canvas.height!==256||!pins||pins.public||catalog.schema!=="vc-r181-live-assembled-catalog-v1"||!catalog.actual_role_export_audited||catalog.public_admission)fail("studio source scope");
 const renderer=new T.WebGPURenderer({canvas,forceWebGL:true,antialias:true,alpha:true,powerPreference:"high-performance"});
 await renderer.init();const gl=renderer.backend?.gl??renderer.backend?.context;
 if(renderer.backend?.isWebGLBackend!==true||!(gl instanceof WebGL2RenderingContext)||gl.getContextAttributes()?.alpha!==true)fail("actual WebGL2 required");
 renderer.setPixelRatio(1);renderer.setSize(256,256,false);renderer.setClearColor(0,0);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
 // Studio lighting only, not game scene. Transparent, no ground/props.
 const scene=new T.Scene();scene.background=null;
 scene.add(new T.HemisphereLight(0xe8e9df,0x81766a,1.8));
 const key=new T.DirectionalLight(0xffefdc,3.0),fill=new T.DirectionalLight(0xd7e5f4,1.25),rim=new T.DirectionalLight(0xfff8e9,1.35);scene.add(key,key.target,fill,fill.target,rim,rim.target);
 const camera=new T.OrthographicCamera(),loader=new GLTFLoader(),tevy=await createTevyCatalog({renderer,assetBase:base+"tevy/",decoderBase:base+"tevy-decoders/"});
 if(await digest(packetBytes)!==pins.barracks.actual_paid_source_packet_sha256)fail("actual source paid packet digest");
 const native=validateSnapshot(JSON.parse(new TextDecoder().decode(packetBytes))),paid=native.settlement_authority.rows.find(x=>x.key==="site:3"&&x.kind==="barracks"&&x.complete);
 if(native.tick!==601||!paid||paid.cells.length!==21)fail("actual paid source site");
 const bp=await loadCompleteBarracks({base:base+"barracks/",manifestPin:{file:"barracks-source.json",sha256:pins.barracks.source_asset_sha256,bytes:barracksAudit.manifest_bytes},independentAudit:barracksAudit,renderer});
 let current=null;const disposers=[];
 function clear(){if(current){scene.remove(current);current=null;}}
 function poseActor(root,g,row){
  const clip=g.animations.find(x=>x.name===row.pose_clip);if(!clip||Math.abs(clip.duration-row.actual_clip_duration)>1e-4)fail("actual source pose clip mismatch");
  const joints=new Map();root.traverse(n=>{if(n.isSkinnedMesh)for(const b of n.skeleton.bones)joints.set(b.uuid,b);});
  if(joints.size!==row.actual_joint_count)fail("actual source skin joint identity");
  const rig=()=>[...joints.values()].flatMap(b=>[...b.position.toArray(),...b.quaternion.toArray(),...b.scale.toArray()]);
  const mixer=new T.AnimationMixer(root),action=mixer.clipAction(clip);action.play();mixer.setTime(0);root.updateMatrixWorld(true);const before=rig();mixer.setTime(row.pose_seconds);root.updateMatrixWorld(true);const after=rig();
  const max=after.reduce((n,x,i)=>Math.max(n,Math.abs(x-before[i])),0);if(max<1e-4)fail("actual posed joints did not move");
  root.traverse(n=>{if(n.isSkinnedMesh){n.skeleton.update();n.computeBoundingBox();}});
  disposers.push(()=>mixer.stopAllAction());
  return {clip:clip.name,seconds:row.pose_seconds,clip_duration:clip.duration,actual_joint_count:joints.size,actual_max_joint_pose_delta:max,actual_source_animation_pose:true};
 }
 function frame(root,isActor,sourceYaw=0){
  root.updateMatrixWorld(true);
  const box=new T.Box3().setFromObject(root,true);if(box.isEmpty()||!box.min.toArray().every(Number.isFinite)||!box.max.toArray().every(Number.isFinite))fail("actual posed source bounds");
  const center=box.getCenter(new T.Vector3()),size=box.getSize(new T.Vector3()),d=Math.max(...size.toArray());if(!(d>0))fail("actual bounds size");
  const direction=new T.Vector3(...(isActor?[2.4,1.65,4.8]:[4,3.4,4])).normalize().applyAxisAngle(new T.Vector3(0,1,0),sourceYaw);camera.position.copy(center).addScaledVector(direction,d*4);camera.lookAt(center);camera.updateMatrixWorld(true);
  const corners=[];for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z])corners.push(new T.Vector3(x,y,z).applyMatrix4(camera.matrixWorldInverse));
  const extent=Math.max(Math.max(...corners.map(x=>x.x))-Math.min(...corners.map(x=>x.x)),Math.max(...corners.map(x=>x.y))-Math.min(...corners.map(x=>x.y)))*1.18;
  const midX=(Math.max(...corners.map(x=>x.x))+Math.min(...corners.map(x=>x.x)))*.5,midY=(Math.max(...corners.map(x=>x.y))+Math.min(...corners.map(x=>x.y)))*.5;
  camera.left=midX-extent/2;camera.right=midX+extent/2;camera.top=midY+extent/2;camera.bottom=midY-extent/2;camera.near=Math.max(.001,d*.05);camera.far=d*10;camera.updateProjectionMatrix();
  key.position.copy(center).addScaledVector(new T.Vector3(-2,4,3),d);fill.position.copy(center).addScaledVector(new T.Vector3(3,2,-2),d);rim.position.copy(center).addScaledVector(new T.Vector3(-1,3,-4),d);
  for(const l of [key,fill,rim]){l.target.position.copy(center);l.target.updateMatrixWorld(true);}
  return {projection:"orthographic",direction:direction.toArray(),camera_position:camera.position.toArray(),camera_target:center.toArray(),ortho:[camera.left,camera.right,camera.bottom,camera.top,camera.near,camera.far],actual_posed_bounds:[box.min.toArray(),box.max.toArray()],canvas:[256,256]};
 }
 async function render(name){
  clear();let root,source,pose=null,materialPort=null,isActor=false,sourceYaw=0;
  if(pins.roles[name]){
   isActor=true;const r=pins.roles[name],row=catalog.roles.find(x=>x.key===r.catalog_key);
   if(!row?.actual_reusable_audit||row.world_geometry||row.sha256!==r.sha256||row.bytes!==r.bytes||row.actual_joint_count!==r.actual_joint_count)fail("exact role catalog");
   const g=await loader.parseAsync(await exact(base,r),"./");root=g.scene;materialPort=portRoleFamilies(root);pose=poseActor(root,g,r);
   source={source_asset_sha256:r.sha256,source_triangles:r.source_triangles,source_file:r.file,license_refs:r.license_refs};
  }else if(pins.tevy[name]){
   const r=pins.tevy[name],m=await tevy.get(r.slug,1);if(m.actual_source_sha!==r.sha256||m.actual_source_triangles!==r.source_triangles)fail("actual Tevy model identity");
   root=m.wrapper;source={source_asset_sha256:r.sha256,source_triangles:r.source_triangles,source_file:r.file,license_refs:r.license_refs,actual_source_cc0:true,actual_pbr_map_mesh_materials:m.actual_pbr_map_mesh_materials};
  }else if(name==="complete-barracks"){
   const o=bp.instantiate(native,paid);if(!o.actual_full_triangle_sat||o.triangles!==4856)fail("actual paid barracks source SAT");
   root=o.node;
   // Preserve exact paid native source position and yaw: world-triplanar
   // material phase needs the actual world transform. Only studio camera
   // changes; no world scenery or gameplay rendered.
   sourceYaw=paid.pose.yaw;
   source={source_asset_sha256:pins.barracks.source_asset_sha256,source_triangles:pins.barracks.source_triangles,source_geometry_sha256:pins.barracks.source_geometry_sha256,license_refs:pins.barracks.license_refs,actual_paid_source_tick:601,actual_paid_source_id:3,actual_paid_current_sat:true};
  }else fail("unsupported icon");
  current=root;scene.add(root);const count=tri(root),cameraEvidence=frame(root,isActor,sourceYaw);
  renderer.info.reset();renderer.render(scene,camera);gl.finish();if(gl.getError()!==gl.NO_ERROR)fail("actual GL error");
  // Encode the ACTUAL 256px WebGL2 canvas directly while its presented
  // framebuffer is live, not a page screenshot or an image crop.
  const png=canvas.toDataURL("image/png");if(!png.startsWith("data:image/png;base64,"))fail("actual direct PNG output");
  if(source.source_triangles&&source.source_triangles!==count.triangles)fail("actual triangle mismatch");
  return {png,proof:{...source,source_triangles:count.triangles,source_meshes:count.meshes,backend:"webgl2",actual_source_render:true,actual_studio_only:true,actual_source_pose:pose??"static full original model",material_port:materialPort?{source_family_sha256:materialPort.source_family_sha256,applied:materialPort.applied,full_shader_equivalence:false}:null,camera:cameraEvidence,actual_draw_calls:renderer.info.render.drawCalls??renderer.info.render.calls??null,actual_canvas_direct_png:true,actual_alpha_context:true,gameplay_screenshot:false,native_world_capture:false}};
 }
 return {render,dispose(){clear();for(const f of disposers)f();tevy.dispose();bp.dispose();renderer.dispose();}};
}
