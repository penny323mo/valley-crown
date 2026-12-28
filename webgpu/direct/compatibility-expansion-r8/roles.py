"""R8 real source gear: materials on the native animated archer's quiver,
spearman nasal helm and worker woven pack, using exact audited GLB identities.
No invented actor/weapon, rig motion, collision, or new draw calls."""
from pathlib import Path

MODULE = r'''
import * as T from "three/webgpu";
const pins={
 "actor:worker:0":"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7",
 "actor:worker:1":"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66",
 "actor:bow:0":"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075",
 "actor:bow:1":"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f",
 "actor:spear:0":"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293",
 "actor:spear:1":"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1"
};
const resources=new Set(),sat=x=>Math.max(0,Math.min(1,x)),fract=x=>x-Math.floor(x),clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const ridge=(x,c,w)=>Math.exp(-((x-c)/w)**2);
const hash=(x,y)=>fract(Math.sin((x+3)*127.1+(y+11)*311.7)*43758.5453123);
const names={worker:[["RoundedWovenWorkPack",484,"Chest"],["RoundedWovenWorkPack",484,"Chest"]],bow:[["_MeshInstance3D_16",383,"spine_03"],["_MeshInstance3D_30",383,"spine_03"]],spear:[["_MeshInstance3D_7",260,"Head"],["_MeshInstance3D_23",226,"Head"]]};
// A planar local equipment coordinate chart, not actor/world coordinates. Bow
// already has a four-arrow quiver and feather geometry: distinguish the actual
// source components via audited positions, preserve their silhouette.
function equipmentUV(role,team,x,y,z,r,g,b){
 if(role==="worker"){
  return [sat(.5+x/.56),sat((y+.40)/.65)];
 }
 if(role==="spear"){
  return team===0?[sat(.5+x/.23+z*.10),sat((y-.043)/.223)]:[sat(.5+x/.255+z*.10),sat((y+.035)/.265)];
 }
 // separate existing four-arrow feather ends and pale shaft surfaces into
 // the top two texture stripes. Remaining source quiver/body leather stays
 // in the lower half; chart follows its diagonal existing construction.
 const fletch=y>.47&&z<-.30&&g>.59;
 const shaft=y>.35&&z<-.30&&r>.60;
 const a=sat(.5+.68*x+.32*y),q=sat((y+.35)/1.05);
 if(fletch)return [a,.80+.18*q];
 if(shaft)return [a,.56+.18*q];
 return [a,.02+.48*q];
}
function sample(role,team,u,v,x,y){
 const noise=(hash(x,y)-.5),out={rgb:[0,0,0],h:0,rough:.83,metal:0};
 if(role==="worker"){
  // Interwoven reed courses with alternating over/under warp, bound rim and
  // broad caramel age variation. Chunky, naturally imperfect wicker.
  const col=Math.floor(u*21),row=Math.floor(v*24),a=fract(u*21+.11*Math.sin(v*19)),b=fract(v*24);
  const over=(col+row)%2===0;
  const warp=Math.pow(Math.sin(Math.PI*a),.45),weft=Math.pow(Math.sin(Math.PI*b),.42);
  const weave=over?.73*weft+.27*warp:.73*warp+.27*weft;
  const border=ridge(v,.93,.027)+ridge(v,.045,.020);
  const lit=.62+.31*weave+.10*border+.025*Math.sin(14*u+11*v)+noise*.025;
  out.rgb=[238,207,155].map(c=>c*lit);out.h=weave*.34+border*.4;out.rough=.92;
 }else if(role==="spear"&&team===1){
  // Distinct opposing actual leather helm: preserve the source leather role,
  // show sewn panels and wax-polished rim, never misrepresent it as a metal helm.
  const seams=ridge(u,.15,.014)+ridge(u,.5,.014)+ridge(u,.85,.014),rim=ridge(v,.22,.046);
  const thread=(ridge(u,.176,.010)+ridge(u,.474,.01)+ridge(u,.826,.01))*stepStitch(v);
  const pebble=.5+.5*Math.sin(u*118+Math.sin(v*140))*Math.cos(v*162);
  const light=.78+.10*pebble+.16*rim+.09*seams+.025*noise;
  out.rgb=[235,202,155].map(c=>c*light+29*thread);out.h=.12*pebble+.25*rim+.22*seams+.18*thread;out.rough=.85;
 }else if(role==="spear"){
  // Burnished steel, four raised riveted longitudinal ribs and a broad forged
  // brow rim; existing nasal guard and helmet dome are the exact native mesh.
  const seams=ridge(u,.19,.014)+ridge(u,.50,.012)+ridge(u,.81,.014);
  const brow=ridge(v,.32,.026)+.60*ridge(v,.37,.009);
  const rivet= Math.max(...[.22,.39,.61,.78].map(c=>ridge(u,c,.016)*ridge(v,.33,.018)));
  const brush=.018*Math.sin(210*u)+noise*.034;
  const wear=.83+.115*seams+.055*brow+.045*Math.sin(19*v+5*u)+brush;
  out.rgb=[237,238,225].map(c=>c*wear+18*rivet);
  out.h=.22*seams+.32*brow+.31*rivet+brush;out.rough=clamp(.57-.13*seams-.09*brow+.08*noise,.36,.72);out.metal=.59;
 }else if(v>=.78){
  // Actual arrow feathers: off-white goose fletching with diagonal barb
  // shading and a central rachis. Darker base; no new projectile or mesh.
  const barbs=.5+.5*Math.sin(164*u-108*v),rachis=ridge(u,.5,.027);
  const lit=.77+.15*barbs+.07*rachis+noise*.018;
  out.rgb=[245,234,207].map(c=>c*lit);out.h=.2*barbs+.24*rachis;out.rough=.92;
 }else if(v>=.53){
  const grain=.5+.5*Math.sin(u*72+Math.sin(v*39)*.8);
  out.rgb=[238,206,153].map(c=>c*(.73+.19*grain+.02*noise));out.h=.18*grain;out.rough=.91;
 }else{
  // Dark leather core, double rolled rim, waxed saddle stitch and a muted
  // faction cloth band. Actual rigid quiver, not a second decorative quiver.
  const q=v/.50,edge=ridge(q,.09,.033)+ridge(q,.87,.037);
  const welt=ridge(u,.13,.014)+ridge(u,.86,.014);
  const stitched=(ridge(u,.16,.010)+ridge(u,.83,.010))*stepStitch(q);
  const pebble=.5+.5*Math.sin(u*112+Math.sin(v*153))*Math.cos(v*149+Math.sin(u*101));
  const band=ridge(q,.64,.086),brown=[221,190,157],dye=team===0?[143,199,192]:[225,154,125];
  const light=.78+.08*pebble+.15*edge+.14*welt+noise*.03;
  out.rgb=brown.map((c,i)=>((1-.78*band)*c+.78*band*dye[i])*light+35*stitched);
  out.h=.11*pebble+.30*edge+.24*welt+.25*stitched;out.rough=.82;
 }
 return out;
}
function stepStitch(q){return ridge(fract(q*17),.46,.24);}
function textures(role,team){
 const S=256,N=S*S,albedo=new Uint8Array(N*4),normal=new Uint8Array(N*4),packed=new Uint8Array(N*4),height=new Float32Array(N);
 const byte=x=>Math.round(clamp(x,0,255));
 for(let y=0;y<S;y++)for(let x=0;x<S;x++){
  const i=x+y*S,j=i*4,p=sample(role,team,(x+.5)/S,(y+.5)/S,x,y);
  height[i]=p.h;
  for(let k=0;k<3;k++)albedo[j+k]=byte(p.rgb[k]);albedo[j+3]=255;
  packed[j]=255;packed[j+1]=byte(p.rough*255);packed[j+2]=byte(p.metal*255);packed[j+3]=255;
 }
 const at=(x,y)=>height[clamp(x,0,S-1)+clamp(y,0,S-1)*S];
 for(let y=0;y<S;y++)for(let x=0;x<S;x++){
  const j=(x+y*S)*4,dx=.70*(at(x+1,y)-at(x-1,y)),dy=.70*(at(x,y+1)-at(x,y-1)),n=Math.hypot(dx,dy,1);
  normal[j]=byte((.5-.5*dx/n)*255);normal[j+1]=byte((.5-.5*dy/n)*255);normal[j+2]=byte((.5+.5/n)*255);normal[j+3]=255;
 }
 function tex(data,srgb){const t=new T.DataTexture(data,S,S,T.RGBAFormat,T.UnsignedByteType);t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;
   t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.generateMipmaps=true;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true;resources.add(t);return t;}
 return {map:tex(albedo,true),normalMap:tex(normal,false),packed:tex(packed,false)};
}
export function actualEquipmentArt(model,key,sha){
 if(pins[key]!==sha)return {status:"HOLD_R8_GEAR_SHA"};
 const [,role,teamStr]=key.split(":"),team=Number(teamStr),[name,count,bone]=names[role][team];
 const source=model.getObjectByName(name),identity=model.getObjectByName("ReusableRole_"+role+"_"+team);
 const p=source?.geometry?.getAttribute("position"),c=source?.geometry?.getAttribute("color");
 if(!identity||!source?.isMesh||source.isSkinnedMesh||source.parent?.name!==bone||!source.parent?.isBone||p?.count!==count||c?.count!==count||c?.itemSize!==4||!source.material?.isMeshStandardMaterial||Array.isArray(source.material))
  return {status:"HOLD_R8_ACTUAL_RIGID_GEAR_IDENTITY",source_name:source?.name,source_parent:source?.parent?.name,source_vertices:p?.count};
 const geometry=source.geometry.clone(),uv=new Float32Array(count*2);
 for(let i=0;i<count;i++){
  const t=equipmentUV(role,team,p.getX(i),p.getY(i),p.getZ(i),c.getX(i),c.getY(i),c.getZ(i));uv[2*i]=t[0];uv[2*i+1]=t[1];
 }
 geometry.setAttribute("uv",new T.BufferAttribute(uv,2));geometry.deleteAttribute("tangent");
 const mats=textures(role,team),mat=source.material.clone();
 mat.map=mats.map;mat.normalMap=mats.normalMap;mat.roughnessMap=mats.packed;mat.metalnessMap=mats.packed;
 mat.color.set(0xffffff);mat.roughness=1;mat.metalness=role==="spear"&&team===0?1:0;mat.normalScale.set(.85,.85);
 mat.vertexColors=true;mat.needsUpdate=true;
 source.geometry=geometry;source.material=mat;resources.add(geometry);resources.add(mat);
 return {status:"ACTUAL_R8_SOURCE_EQUIPMENT_ART",source_name:name,bone,source_vertices:count,source_sha256:sha,
  gear:role==="worker"?"rounded native wicker pack: rolled binding and interwoven courses":role==="spear"?(team===0?"native nasal helm: burnished steel, embossed ribs and brow rivets":"native leather helm: sewn radial panels and wax-polished rim"):"native quiver: saddle stitched leather, muted faction band, goose fletching",
  texture_size:[256,256],new_pbr_channels:["albedo","normal","metallic-roughness"],source_geometry_placement_index_vertex_colors_unchanged:true,source_rig_animation_unchanged:true,added_draws:0,extra_actors:0};
}
export function disposeActualEquipmentArt(){for(const r of resources)r.dispose();resources.clear();}
'''
# exponent operator syntax: unary minus must be outside a parenthesized power.
MODULE=MODULE.replace('Math.exp(-((x-c)/w)**2)','Math.exp(-(((x-c)/w)**2))')

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R8 role anchor mismatch '+a[:100])
 return s.replace(a,b,1)

def transform_scene(s):
 s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {actualEquipmentArt,disposeActualEquipmentArt} from "./compatibility-role-equipment-r8.mjs";')
 s=once(s,' const matureMaterials=matureRoleSurfaces(model,role,sha);',' const matureMaterials=matureRoleSurfaces(model,role,sha);\n const equipmentArt=actualEquipmentArt(model,role,sha);')
 s=once(s,'r7_actual_mature_materials:matureMaterials,added_draws:','r7_actual_mature_materials:matureMaterials,r8_actual_equipment_art:equipmentArt,added_draws:')
 s=once(s,'disposeMatureRoleSurfaces();renderer.dispose();','disposeMatureRoleSurfaces();disposeActualEquipmentArt();renderer.dispose();')
 return s

def overlay(p:Path):
 p=Path(p)
 if not (p/'runtime'/'compatibility-expansion-r7-scene.mjs').is_file():raise ValueError('expected R7 scene base')
 return {'runtime/compatibility-role-equipment-r8.mjs':MODULE.encode('utf8')}
