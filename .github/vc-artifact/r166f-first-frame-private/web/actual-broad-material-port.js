import * as T from "three/webgpu";
import {attribute,positionLocal,positionWorld,float,vec2,vec3,texture,step,mix,smoothstep,sin,cos,fwidth,color} from "three/tsl";
import {applyActualTerrainPbr} from "./apply-terrain-pbr.mjs";
import {sha256} from "./shared.js";
const GROUND_SHA="3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978";
const GEAR_SHA="2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4";
const BASIN_SHA="bc5ba52e0414ef0aec780670fbf87161fb2057ec30ccfd6e2858d539019b23bc";
function uniqueSource(m,find,label){
 const rows=m.materials.filter(r=>r.requires_shader===true&&find(r));
 if(rows.length!==1)throw Error("actual exact "+label+" shader ownership differs: "+rows.length);
 return rows[0];
}
function sourceById(m,id){const r=m.materials.find(x=>x.id===id);if(!r?.requires_shader)throw Error("actual shader source missing "+id);return r}
async function exactShader(m,id,sha,assetBase){
 const r=sourceById(m,id);if(r.shader_sha256!==sha)throw Error("source shader changed "+id);
 const url=new URL(r.shader_source,assetBase);if(url.origin!==location.origin)throw Error("external shader forbidden");
 const res=await fetch(url);if(!res.ok||await sha256(await res.arrayBuffer())!==sha)throw Error("actual shader digest mismatch "+id);
 return r;
}
function replaceExact(model,source,id,material,configure){
 const targetNodes=new Set(source.nodes.filter(n=>n.requires_shader_ids?.includes(id)).map(n=>n.name));
 if(targetNodes.size!==1)throw Error("expected one actual material owner "+id);
 const marker="VC_SHADER_UNPORTED_"+id,applied=[];
 model.traverse(mesh=>{
  if(!mesh.isMesh)return;
  const slots=Array.isArray(mesh.material)?mesh.material:[mesh.material];const next=[...slots];let replaced=false;
  for(let i=0;i<slots.length;i++)if(slots[i]?.name?.includes(marker)){
   let ancestor=mesh;while(ancestor&&!targetNodes.has(ancestor.name))ancestor=ancestor.parent;
   if(!ancestor)throw Error("actual unported material found outside authorized node "+id);
   configure?.(mesh,ancestor);next[i]=material;replaced=true;applied.push({sourceNode:ancestor.name,node:mesh.name,slot:i});
  }
  if(replaced)mesh.material=Array.isArray(mesh.material)?next:next[0];
 });
 if(!applied.length||new Set(applied.map(x=>x.sourceNode)).size!==targetNodes.size)throw Error("actual material not replaced "+id);
 return applied;
}
function gearMaterial(){
 // Exact original actual game shader's vertex alpha material-family
 // thresholds, derivative attenuated linen/brushed detail and rough/metal.
 // Standard WebGPU PBR BRDF is not claimed bit-identical to Godot.
 const c=attribute("color","vec4"),p=positionLocal;
 const metal=step(float(.80),c.a),leather=step(float(.45),c.a).mul(float(1).sub(metal));
 const fd=fwidth(p),pixel=fd.x.max(fd.y.max(fd.z));
 const broad=sin(p.x.mul(17).add(p.y.mul(11)).add(p.z.mul(15))).mul(sin(p.y.mul(12).sub(p.z.mul(18))));
 const fine=float(1).sub(smoothstep(.009,.034,pixel));
 const linen=cos(p.x.mul(260).add(p.z.mul(190))).mul(cos(p.y.mul(270)));
 const brushed=sin(p.y.add(p.z.mul(.30)).mul(191));
 const patina=broad.mul(mix(.13,.075,metal)),weave=fine.mul(mix(linen.mul(.047),brushed.mul(.038),metal));
 const mat=new T.MeshStandardNodeMaterial({name:"VC_GEAR_ACTUAL_FAMILY_WEBGPU",side:T.DoubleSide,transparent:false,vertexColors:false});
 mat.colorNode=c.rgb.mul(float(1).add(patina).add(weave));mat.metalnessNode=metal.mul(.39);mat.roughnessNode=mix(mix(.95,.87,leather),.73,metal);mat.opacityNode=float(1);
 return mat;
}
function waterMaterial(row,atlas,authority){
 const p=row.shader_parameters_actual,lo=atlas.world_uv_bounds_xz[0],hi=atlas.world_uv_bounds_xz[1];
 if(p.water!==true||p.fog_enabled!==true||!Array.isArray(p.water_depth)||!Array.isArray(p.water_light))throw Error("actual basin controls missing");
 const uv=positionWorld.xz.sub(vec2(...lo)).div(vec2(hi[0]-lo[0],hi[1]-lo[1]));
 const valid=step(0,uv.x).mul(step(uv.x,1)).mul(step(0,uv.y)).mul(step(uv.y,1)).mul(step(.75,texture(authority,uv).r));
 // Conservatively current-visible only. Retain actual palette and the two
 // authored swell directions; static normalized phase, not original TIME
 // or atmospheric cloud port. Unknown dark neutral independent of terrain.
 const wave=sin(positionWorld.x.mul(.72).add(positionWorld.z.mul(.41))).add(sin(positionWorld.x.mul(-.29).add(positionWorld.z.mul(.61))).mul(.44));
 const depth=new T.Color().setRGB(...p.water_depth.slice(0,3),T.SRGBColorSpace),light=new T.Color().setRGB(...p.water_light.slice(0,3),T.SRGBColorSpace);
 const tone=mix(color(depth),color(light),float(.48).add(wave.mul(.025)));
 const m=new T.MeshStandardNodeMaterial({name:"VC_BASIN_CURRENT_ONLY_WEBGPU",side:T.DoubleSide});
 m.colorNode=tone.mul(valid);m.emissiveNode=color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)).mul(float(1).sub(valid));m.roughnessNode=float(.95);m.metalnessNode=float(0);
 return m;
}
export async function applyBroadActual({model,sourceManifest,assetBase,atlasManifestURL,renderer,actualBackend,waterHidden=false,allowWebGLDiagnostic=false}){
 const actualGPU=actualBackend==="webgpu"&&renderer.backend?.isWebGPUBackend===true;
 const diagnosticGL=allowWebGLDiagnostic&&actualBackend==="webgl2"&&renderer.backend?.isWebGLBackend===true;
 if(!actualGPU&&!diagnosticGL)throw Error("Strict actual WebGPU or explicitly requested Three WebGL2 diagnostic only");
 const derived=sourceManifest.metadata_derivation;
 if(derived && (derived.status!=="RESEARCH_ONLY_ORIGINAL_METADATA_HOLD"||!derived.no_geometry_asset_changes))throw Error("actual derived metadata not qualified for private research");
 if(!sourceManifest.requires_current_fog_port||sourceManifest.unsupported_shader_materials_are_not_visual_admission!==true||sourceManifest.tick!==10||sourceManifest.camera?.size!==29||sourceManifest.viewport?.join(",")!=="844,390")throw Error("broad frozen actual export scope differs");
 if(!Array.isArray(sourceManifest.counts?.actual_current_woodland_stock_ids)||sourceManifest.counts.actual_current_woodland_stock_ids.length<2)throw Error("actual wide current authorized woodland absent");
 if(sourceManifest.nodes.some(n=>"actual_instance_color"in n||"actual_instance_custom_data"in n))throw Error("actual instance color/custom metadata present; dedicated port required, no silent override");
 const atlasURL=new URL(atlasManifestURL,location.href);if(atlasURL.origin!==location.origin)throw Error("external atlas rejected");
 const res=await fetch(atlasURL,{cache:"no-store"});if(!res.ok)throw Error("actual atlas absent");
 const atlasBytes=await res.arrayBuffer(),atlasSHA=await sha256(atlasBytes),atlas=JSON.parse(new TextDecoder().decode(atlasBytes));
 const groundId=uniqueSource(sourceManifest,r=>r.shader_sha256===GROUND_SHA&&r.shader_parameters_actual?.water!==true&&r.shader_parameters_actual?.decor!==true,"official R164 ground").id;
 if(atlas.source_material_id!==groundId||atlas.source_shader_sha!==GROUND_SHA)throw Error("actual terrain source solver/atlas mismatch");
 await exactShader(sourceManifest,groundId,GROUND_SHA,assetBase);
 const terrain=await applyActualTerrainPbr({scene:model,sceneManifest:sourceManifest,atlasManifest:atlas,atlasBase:atlasURL,renderer,allowWebGLDiagnostic:diagnosticGL});
 const gearId=uniqueSource(sourceManifest,r=>r.shader_sha256===GEAR_SHA,"wardrobe").id;
 await exactShader(sourceManifest,gearId,GEAR_SHA,assetBase);
 const gear=replaceExact(model,sourceManifest,gearId,gearMaterial(),mesh=>{const c=mesh.geometry.getAttribute("color");if(!c||c.itemSize!==4)throw Error("actual shader RGBA material-family attribute lost");});
 const basinId=uniqueSource(sourceManifest,r=>r.shader_sha256===BASIN_SHA&&r.shader_parameters_actual?.water===true,"water").id;
 const basinRow=await exactShader(sourceManifest,basinId,BASIN_SHA,assetBase);
 const basin=replaceExact(model,sourceManifest,basinId,waterMaterial(basinRow,atlas,terrain.authorityTexture),(mesh,ancestor)=>{mesh.castShadow=false;if(waterHidden)ancestor.visible=false;});
 const remaining=[];model.traverse(x=>{if(x.isMesh)for(const m of Array.isArray(x.material)?x.material:[x.material])if(m?.name?.includes("VC_SHADER_UNPORTED_"))remaining.push({node:x.name,material:m.name})});
 if(remaining.length)throw Error("unresolved actual PBR/shader material "+JSON.stringify(remaining));
 return {scope:"private real R166 current-view PBR, normalized static basin/gear; source material family preserved, not Godot shader equivalence, no live fog/public admission",actualBackend,webgl2_fallback_diagnostic:diagnosticGL,actual_source_glb:sourceManifest.scene_sha256,actual_terrain_authority:sourceManifest.current_sight_sha,atlas_manifest_sha256:atlasSHA,terrain_applied:terrain.applied,gear_applied:gear,basin_applied:basin,water_hidden_research_test:waterHidden,unported_material_count:remaining.length,actual_instance_metadata_absent_this_sample:true,gear_specular_godot_unported:true,gear_brdf_equivalence:false,live_fog_qualified:false,visual_admission:false};
}
