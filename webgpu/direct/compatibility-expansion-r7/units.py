"""R7 material upgrade for exact source-bound worker, bow and spear rigs.

Only material presentation changes. Existing actor identity, all UVs, positions,
weights, pose and current-visibility gates stay intact. No new draws/actors.
"""
from pathlib import Path

MODULE = r'''import * as T from "three/webgpu";
/** Original textile grading and relief over the exact audited model atlases.
 * Atlas masks are sourced from the actual GLTF UVs, not guessed actor regions.
 * Faces, hands, hair, weapon patches, team panel maps and source skin remain. */
const PINS=Object.freeze({
 "actor:worker:0":"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7",
 "actor:spear:0":"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293",
 "actor:bow:0":"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075",
 "actor:worker:1":"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66",
 "actor:spear:1":"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1",
 "actor:bow:1":"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f"
});
const resources=new Set(),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),smooth=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x);};
function sheet(image,w,h){
 const canvas=document.createElement("canvas");canvas.width=w;canvas.height=h;
 const ctx=canvas.getContext("2d",{willReadFrequently:true});if(!ctx)throw Error("2D atlas read unavailable");
 ctx.drawImage(image,0,0,w,h);return {canvas,ctx,source:ctx.getImageData(0,0,w,h)};
}
function copyWithCanvas(source,canvas,colorSpace){
 const t=source.clone();t.source=new T.Source(canvas);t.colorSpace=colorSpace;t.flipY=source.flipY;
 t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;
 resources.add(t);return t;
}
// Source worker row 1 / column 3 is the shirt cloth, not face or tool atlas.
// Infantry lower-left quadrant is actual body gear/clothing; upper-left is
// weapon samples and right half skin/eyes. Never re-colour those regions.
export function coatPixel(role,team,x,y,w,h,r,g,b){
 const u=(x+.5)/w,v=(y+.5)/h,L=.2126*r+.7152*g+.0722*b;
 if(role==="worker"){
  if(u<.75||v<.25||v>=.50)return null;
  const a=(u-.75)*4,d=(v-.25)*4;
  const dye=team===0?[157,139,100]:[156,107,82];
  // Retain actual fabric contrast and produce low-frequency woven shading,
  // not a flat replacement colour. Edge fades avoid atlas seam ringing.
  const worn=.76+L/255*.48+.055*Math.sin(a*23+d*7)+.034*Math.cos(d*16-a*4);
  const fleck=(((x*31+y*47+x*y*13)%17)-8)*.5;
  return dye.map((c,k)=>clamp(c*worn+(k===0?2:0)+fleck,0,255));
 }
 if(u>=.50||v<.50||L<12)return null;
 if(role==="bow"){
  // Select original green coat only; retain leather/metal/boots from source.
  const green=smooth(4,22,g-r)*smooth(2,20,g-b);
  if(green<=.01)return null;
  const pigment=team===0?[75,129,134]:[163,90,62];
  const worn=.52+L/255*1.03+.025*Math.sin(x*.026+y*.021);
  const amount=.85*green;
  return [r,g,b].map((c,k)=>clamp(c*(1-amount)+pigment[k]*worn*amount,0,255));
 }
 // Spear leather's real source value structure and darker equipment remain.
 // Midtones stand out under subdued daylight and existing silver armour.
 const brown=smooth(6,24,r-b)*smooth(12,36,L)*(1-smooth(148,214,L));
 return [r,g,b].map((c,k)=>clamp(c*(1+brown*.18)+(k===0?5:k===1?3:1)*brown,0,255));
}
function reliefNormal(src,w,h,template){
 // Neutral normal outside true body equipment, with low-frequency source
 // engraved/leather relief and subtexel cross-weave only on the body quadrant.
 const side=w/2,canvas=document.createElement("canvas");canvas.width=side;canvas.height=side;
 const ctx=canvas.getContext("2d");if(!ctx)throw Error("2D relief unavailable");
 const img=ctx.createImageData(side,side),dst=img.data,raw=src.data;
 const lum=(x,y)=>{x=clamp(x,0,w-1);y=clamp(y,0,h-1);const i=(y*w+x)*4;return (.2126*raw[i]+.7152*raw[i+1]+.0722*raw[i+2])/255;};
 const value=(x,y)=>{
  const u=(x+.5)/side,v=(y+.5)/side;
  if(u>=.5||v<.5)return 0;
  // Feather inside quadrant so normal on face/weapon is exactly neutral.
  const feather=smooth(0,.025,.5-u)*smooth(0,.025,v-.5);
  return feather*(.37*lum(x*2,y*2)+.038*Math.sin(x*.79)*Math.cos(y*.91));
 };
 for(let y=0;y<side;y++)for(let x=0;x<side;x++){
  const j=(y*side+x)*4,body=x<side/2&&y>=side/2;
  if(!body){dst[j]=128;dst[j+1]=128;dst[j+2]=255;dst[j+3]=255;continue;}
  const dx=(value(x+1,y)-value(x-1,y))*1.5,dy=(value(x,y+1)-value(x,y-1))*1.5,n=Math.hypot(dx,dy,1);
  dst[j]=Math.round((-dx/n*.5+.5)*255);dst[j+1]=Math.round((-dy/n*.5+.5)*255);dst[j+2]=Math.round((1/n*.5+.5)*255);dst[j+3]=255;
 }
 ctx.putImageData(img,0,0);
 return copyWithCanvas(template,canvas,T.NoColorSpace);
}
function weaveAttire(model,role,team){
 if(role==="spear")return false; // mixed steel plate and wool geometry preserved
 const mesh=model.getObjectByName("vc-r4-field-attire-"+role);
 if(!mesh?.isMesh||mesh.material?.name!=="VC_R4_ORIGINAL_FIELD_ATTIRE"||mesh.geometry.getAttribute("uv"))return false;
 const p=mesh.geometry.getAttribute("position"),uv=new Float32Array(p.count*2);let lo=Infinity,hi=-Infinity;
 for(let i=0;i<p.count;i++){lo=Math.min(lo,p.getY(i));hi=Math.max(hi,p.getY(i));}
 if(hi-lo<.05)return false;
 for(let i=0;i<p.count;i++){
  uv[2*i]=(Math.atan2(p.getX(i),p.getZ(i))+Math.PI)/(2*Math.PI);
  uv[2*i+1]=(p.getY(i)-lo)/(hi-lo);
 }
 const geo=mesh.geometry.clone();geo.setAttribute("uv",new T.BufferAttribute(uv,2));
 const w=128,h=128,data=new Uint8Array(w*h*4);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const u=(x+.5)/w,v=(y+.5)/h,i=(y*w+x)*4,fold=7*Math.sin(u*Math.PI*14)+4*Math.sin(v*20+u*13);
  const yarn=3*Math.cos(u*Math.PI*104)+3*Math.cos(v*Math.PI*112);
  const worn=((x*13+y*37+x*y*7)%9)-4;
  const band=role==="bow"&&v>.1&&v<.15?10:0;
  const c=clamp(Math.round(231+fold+yarn+worn+band),195,255);data[i]=data[i+1]=data[i+2]=c;data[i+3]=255;
 }
 const t=new T.DataTexture(data,w,h,T.RGBAFormat,T.UnsignedByteType);
 t.colorSpace=T.SRGBColorSpace;t.wrapS=T.RepeatWrapping;t.wrapT=T.ClampToEdgeWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;
 const m=mesh.material.clone();m.map=t;m.roughness=role==="bow"?.91:.95;m.metalness=0;m.needsUpdate=true;
 mesh.geometry=geo;mesh.material=m;resources.add(geo);resources.add(m);resources.add(t);return true;
}
export function matureRoleSurfaces(model,key,sha){
 const split=key.split(":"),role=split[1],team=Number(split[2]);
 if(PINS[key]!==sha)return {status:"HOLD_R7_EXACT_ROLE_SOURCE",changed_pixels:0};
 const n=role==="worker"?9240:role==="bow"?6170:4102,expectedName=role==="worker"?"Mobile single PBR atlas":"field_textured",matches=[];
 model.traverse(o=>{if(o.isSkinnedMesh&&!Array.isArray(o.material)&&o.material?.name===expectedName&&o.geometry.getAttribute("position")?.count===n)matches.push(o);});
 if(matches.length!==1)return {status:"HOLD_R7_ACTUAL_BODY_IDENTITY",changed_pixels:0};
 const o=matches[0],source=o.material.map,w=role==="worker"?512:1024,h=w,image=source?.image;
 if(!source?.isTexture||source.flipY!==false||image?.width!==w||image?.height!==h||!o.geometry.getAttribute("skinIndex")||!o.geometry.getAttribute("skinWeight"))return {status:"HOLD_R7_EXACT_BODY_ATLAS",changed_pixels:0};
 let changed=0;
 try{
  const a=sheet(image,w,h),output=a.ctx.createImageData(w,h);output.data.set(a.source.data);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const i=(y*w+x)*4,d=a.source.data,c=coatPixel(role,team,x,y,w,h,d[i],d[i+1],d[i+2]);if(!c)continue;
   const vals=c.map(Math.round);if(vals.some((v,k)=>v!==d[i+k]))changed++;
   for(let k=0;k<3;k++)output.data[i+k]=vals[k];
  }
  if(!changed)return {status:"HOLD_R7_BODY_PIXELS_UNCHANGED",changed_pixels:0};
  a.ctx.putImageData(output,0,0);
  const m=o.material.clone();m.map=copyWithCanvas(source,a.canvas,T.SRGBColorSpace);
  let bodyNormal=false;
  if(role!=="worker"&&!m.normalMap){m.normalMap=reliefNormal(a.source,w,h,source);m.normalScale.set(.62,.62);m.roughness=.86;bodyNormal=true;}
  m.needsUpdate=true;resources.add(m);o.material=m;
  const woven=weaveAttire(model,role,team);
  return {status:"ACTUAL_R7_SOURCE_MATERIAL_ART",role,team,source_sha256:sha,source_vertices:n,
    changed_pixels:changed,atlas_size:[w,h],source_skin_weapon_uv_preserved:true,source_geometry_unchanged:true,source_native_animation_unchanged:true,
    source_normal_preserved:role==="worker",new_localised_body_normal:bodyNormal,original_field_attire_weave:woven,added_draws:0,extra_actors:0};
 }catch(e){return {status:"HOLD_R7_ACTUAL_ATLAS_PROCESSING",reason:String(e),changed_pixels:changed};}
}
export function disposeMatureRoleSurfaces(){for(const r of resources)r.dispose();resources.clear();}
'''

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R7 unit anchor mismatch: {a[:90]!r}')
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {matureRoleSurfaces,disposeMatureRoleSurfaces} from "./compatibility-unit-materials-r7.mjs";')
    s=once(s,'function unitSurfaceDetail(model,role){','function unitSurfaceDetail(model,role,sha){')
    s=once(s,' const fieldAttire=dressActualFieldRole(model,role);',' const fieldAttire=dressActualFieldRole(model,role);\n const matureMaterials=matureRoleSurfaces(model,role,sha);')
    s=once(s,'r4_field_attire:fieldAttire,added_draws:fieldAttire?.added_draws??0','r4_field_attire:fieldAttire,r7_actual_mature_materials:matureMaterials,added_draws:fieldAttire?.added_draws??0')
    s=once(s,'?unitSurfaceDetail(g.scene,r.key):null','?unitSurfaceDetail(g.scene,r.key,r.sha256):null')
    s=once(s,'fieldAttireResources.clear();renderer.dispose();','fieldAttireResources.clear();disposeMatureRoleSurfaces();renderer.dispose();')
    return s

def overlay(p:Path):
    """No existing files touched; original atlas processing is deterministic."""
    p=Path(p)
    required=p/'runtime'/'compatibility-expansion-r6-scene.mjs'
    if not required.is_file():raise ValueError('expected R6 scene base')
    return {'runtime/compatibility-unit-materials-r7.mjs':MODULE.encode('utf-8')}
