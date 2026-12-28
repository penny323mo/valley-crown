"""R9 original role atelier: replace existing R4 costume shell, not native model.
Exact six GLB pins, original animated rig attachment and one draw per costume
retained. Shared 128x128 textile/hide/metal PBR atlas; no new entities/controls.
"""
PINS={
 'actor:worker:0':'0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7',
 'actor:worker:1':'bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66',
 'actor:spear:0':'10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293',
 'actor:spear:1':'738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1',
 'actor:bow:0':'4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075',
 'actor:bow:1':'886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f'
}
MODULE=r'''
import * as T from "three/webgpu";
/** Costume geometry is an authored replacement of the existing renderer-only
 * outfit on exactly the same native bone. No collision, role, skin or pose
 * authority changes. Never treated as a stand-alone actor. */
const store=new Set();
let shared=null;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const fract=x=>x-Math.floor(x);
function atlas(){
 if(shared)return shared;
 const n=128,color=new Uint8Array(n*n*4),normal=new Uint8Array(n*n*4),rm=new Uint8Array(n*n*4);
 function signal(x,y){
  // Three isolated bands: tightly woven linen/wool, boiled leather, and
  // brushed hammered metal. Narrow in-band padding makes mip levels stable.
  const row=Math.min(2,Math.floor(y*3/n)),u=x/n,v=fract(y*3/n);
  const noise=fract(Math.sin(x*127.1+y*311.7)*43758.5453123)-.5;
  if(row===0){const t=Math.sin(u*2*Math.PI*16)*Math.cos(v*2*Math.PI*11);return {h:.07*t+.04*noise,shade:.88+.07*t+.06*noise+.025*Math.sin(v*10+u*7),rough:.91,metal:0};}
  if(row===1){const t=Math.cos(u*21+v*17)*Math.sin(u*11-v*9);return {h:.09*t+.07*noise,shade:.89+.05*t+.05*noise,rough:.86,metal:0};}
  const t=Math.cos(u*80+v*17),patch=Math.sin(u*12+v*16)*Math.cos(u*7-v*12);
  return {h:.045*t+.05*patch+.025*noise,shade:.88+.035*t+.09*patch+.02*noise,rough:.56+patch*.10,metal:.77};
 }
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=4*(y*n+x),q=signal(x,y),band=Math.floor(y*3/n);
  const ym=Math.max(y-1,Math.ceil(band*n/3)),yp=Math.min(y+1,Math.ceil((band+1)*n/3)-1);
  const dx=(signal((x+1)%n,y).h-signal((x+n-1)%n,y).h)*.8,dy=(signal(x,yp).h-signal(x,ym).h)*.8,l=Math.hypot(dx,dy,1);
  const c=Math.round(255*clamp(q.shade));
  color[i]=color[i+1]=color[i+2]=c;color[i+3]=255;
  normal[i]=Math.round((.5-dx/l*.5)*255);normal[i+1]=Math.round((.5-dy/l*.5)*255);normal[i+2]=Math.round((.5+1/l*.5)*255);normal[i+3]=255;
  rm[i]=255;rm[i+1]=Math.round(clamp(q.rough)*255);rm[i+2]=Math.round(clamp(q.metal)*255);rm[i+3]=255;
 }
 const texture=(bytes,srgb)=>{const t=new T.DataTexture(bytes,n,n,T.RGBAFormat,T.UnsignedByteType);if(srgb)t.colorSpace=T.SRGBColorSpace;t.wrapS=T.RepeatWrapping;t.wrapT=T.ClampToEdgeWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;store.add(t);return t};
 shared={color:texture(color,true),normal:texture(normal,false),rm:texture(rm,false)};
 return shared;
}
/** Coordinate envelope stays within the previous R4 authored costume's
 * dimensional silhouette (worker head top .300m, military mantle y -.282
 * to .281m, width .50m approx). The source pose remains wholly native. */
export function fieldAtelier(role,team){
 if(!["worker","bow","spear"].includes(role)||![0,1].includes(team))throw Error("HOLD R9 role or faction");
 const verts=[],colors=[],uvs=[],idx=[];
 const p=team===0?{cloth:0x3d767c,deep:0x274c51,field:0x577b65,trim:0xd3b878,hide:0x594536,steel:0xa0aaa5,linen:0xc5ad84}:
                  {cloth:0x9a5944,deep:0x65352e,field:0x9d754d,trim:0xd3ad63,hide:0x614839,steel:0xa0a096,linen:0xc4a179};
 const v=(x,y,z,tint,f=1,band=0,u=.5,w=.5)=>{
   const i=verts.length/3,c=new T.Color(tint).multiplyScalar(f);verts.push(x,y,z);colors.push(c.r,c.g,c.b);
   uvs.push(clamp(u,.01,.99),(band+.09+.82*clamp(w))/3);return i;
 };
 const tri=(a,b,c)=>idx.push(a,b,c),quad=(a,b,c,d)=>{tri(a,b,c);tri(a,c,d)};
 const join=(a,b)=>{for(let j=0;j<a.length-1;j++)quad(a[j],b[j],b[j+1],a[j+1])};
 const N=28;
 if(role==="worker"){
  // Low medieval working cap: dark wool crown, rolled contrast binding and
  // layered linen undercap. Broad low-frequency volumes readable from above.
  // The existing head and face stay entirely intact.
  const ring=(y,rx,rz,c,band=0,shade=1,fall=0,w=.4)=>Array.from({length:N+1},(_,i)=>{
    const a=i/N*Math.PI*2,dx=.004*Math.sin(a*6),d=.003*Math.cos(a*4);
    return v(Math.sin(a)*(rx+dx),y+fall*Math.cos(a)+d,Math.cos(a)*(rz+dx)+.006,c,shade*(.95+.05*Math.cos(a*5)),band,i/N,w);
  });
  const rows=[
   ring(.109,.143,.127,p.linen,0,1,.002,.14),
   ring(.128,.155,.138,p.deep,0,1,.003,.25),
   ring(.149,.154,.137,p.cloth,0,1,.004,.34),
   ring(.166,.148,.131,p.trim,0,.93,.004,.42),
   ring(.201,.143,.127,p.deep,0,.94,.006,.57),
   ring(.254,.112,.103,p.deep,0,1,.004,.75),
   ring(.280,.054,.050,p.cloth,0,1,.002,.93)
  ];
  for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
  const c=v(0,.292,.006,p.deep,1,0,.5,.99);
  for(let i=0;i<N;i++)tri(rows.at(-1)[i],c,rows.at(-1)[i+1]);
 }else{
  const spear=role==="spear",segments=24;
  // Closely tailored neck rim, broad folded wool shoulders and real hem.
  // Archers wear a longer, asymmetrically folded half-mantle in a subdued
  // field dye; infantry have high-contrast short mantle/lamellar shoulders.
  // Open front, same arms/weapon clearance and source spine_03 attachment.
  const mantle=(y,rx,rz,cz,c,w,fold=0,offset=0,band=0)=>Array.from({length:segments+1},(_,i)=>{
   const a=(62+236*i/segments)*Math.PI/180,
    rad=fold*(.58*Math.cos(a*7)+.42*Math.sin(a*4)),f=.93+.07*Math.sin(a*7);
   const asym=spear?0:offset*Math.cos(a),edge=(i===0||i===segments)?.025:0;
   return v(Math.sin(a)*(rx+rad),y+asym+edge+.009*Math.sin(a*4),Math.cos(a)*(rz+rad)+cz,c,f,band,i/segments,w);
  });
  const rows=[
    mantle(.226,.135,.136,-.003,p.deep,.04,.002,0),
    mantle(.246,.137,.134,-.006,p.trim,.10,.002,0),
    mantle(.207,.224,.175,-.024,p.cloth,.24,.008,.006),
    mantle(.139,.237,.191,-.035,spear?p.cloth:p.field,.36,.011,.012),
    mantle(spear?-.052:-.199,spear?.187:.224,spear?.181:.231,-.042,spear?p.cloth:p.field,.73,.012,.022),
    mantle(spear?-.082:-.239,spear?.180:.218,spear?.182:.230,-.043,p.cloth,.85,.012,.021),
    mantle(spear?-.097:-.254,spear?.178:.215,spear?.181:.229,-.044,p.trim,.91,.011,.018),
    mantle(spear?-.108:-.258,spear?.174:.211,spear?.178:.225,-.044,p.deep,.98,.011,.014)
  ];
  for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i]);
  if(spear){
   // Replace the previous simple shoulder petals with 4 overlapping,
   // cambered tapered plates each side. Blue steel and red hardened hide
   // are broad material swathes; the bright rolled edges read at RTS scale.
   // No additional mesh, joint or independent animation.
   const surface=team===0?p.steel:p.hide,edge=team===0?0xbec8b7:p.trim,band=team===0?2:1;
   for(const sign of [-1,1])for(let layer=0;layer<4;layer++){
    const x=.112+.026*layer,segments=10,span=.137-.013*layer;
    const A=[],B=[],C=[];
    for(let i=0;i<=segments;i++){
     const t=-Math.PI*.49+Math.PI*.98*i/segments,k=Math.cos(t),z=span*Math.sin(t)-.004;
     const y=.188-.023*layer+.070*k;
     const f=.84+.16*k;
     A.push(v(sign*x,y,z,surface,f,band,i/segments,.13));
     B.push(v(sign*(x+.054),y-.018,z*.98,surface,f,band,i/segments,.75));
     C.push(v(sign*(x+.056),y-.026,z*.96,edge,.95,band,i/segments,.94));
    }
    join(A,B);join(B,C);
   }
  }
 }
 const geom=new T.BufferGeometry();
 geom.setAttribute("position",new T.Float32BufferAttribute(verts,3));geom.setAttribute("color",new T.Float32BufferAttribute(colors,3));geom.setAttribute("uv",new T.Float32BufferAttribute(uvs,2));geom.setIndex(idx);
 geom.computeVertexNormals();geom.computeBoundingBox();geom.computeBoundingSphere();
 const maps=atlas(),mat=new T.MeshStandardMaterial({name:"VC_R9_FIELD_ATELIER",vertexColors:true,side:T.DoubleSide,map:maps.color,normalMap:maps.normal,roughnessMap:maps.rm,metalnessMap:maps.rm,roughness:1,metalness:1});
 mat.normalScale.set(.58,.58);
 const mesh=new T.Mesh(geom,mat);mesh.name="vc-r4-field-attire-"+role;mesh.castShadow=true;mesh.receiveShadow=true;
 store.add(geom);store.add(mat);
 const box=geom.boundingBox,extent=[box.min.toArray(),box.max.toArray()];
 return {mesh,triangles:idx.length/3,vertices:verts.length/3,extent};
}
export function disposeFieldAtelier(){for(const r of store)r.dispose();store.clear();shared=null;}
'''
def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R9 role anchor mismatch: "+a[:80])
    return s.replace(a,b,1)
def transform_scene(s):
    import json
    s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {fieldAtelier,disposeFieldAtelier} from "./compatibility-role-atelier-r9.mjs";\nconst r9AtelierPins=Object.freeze('+json.dumps(PINS,separators=(',',':'))+');')
    # Keep old R4 fallback for a pin mismatch (none of the current six).
    s=once(s,'function dressActualFieldRole(model,key){','function dressActualFieldRole(model,key,sha){')
    s=once(s,'const dressed=fieldAttireMesh(role,team);','const exactR9=r9AtelierPins[key]===sha;\n const dressed=exactR9?fieldAtelier(role,team):fieldAttireMesh(role,team);')
    s=once(s,'source_rig_unchanged:true,source_skin_unchanged:true,source_native_animation_unchanged:true,pack_restyle:packRestyled,simulation_mutated:false};','r9_exact_source_atelier:exactR9?{status:"ACTUAL_R9_SOURCE_ATELIER",source_sha256:sha,extent:dressed.extent,pbr_atlas:[128,128],cloth_hide_metal_bands:true,atelier:role==="worker"?"layered dyed working cap and natural linen undercap":role==="bow"?"long asymmetrical field wool mantle with broad faction hem":team===0?"short faction mantle and four cambered steel shoulder plates per side":"short faction mantle and four cambered hardened leather shoulder plates per side",same_draw_count_as_r8:true,source_animation_unchanged:true}:null,source_rig_unchanged:true,source_skin_unchanged:true,source_native_animation_unchanged:true,pack_restyle:packRestyled,simulation_mutated:false};')
    s=once(s,'const fieldAttire=dressActualFieldRole(model,role);','const fieldAttire=dressActualFieldRole(model,role,sha);')
    s=once(s,'disposeActualEquipmentArt();renderer.dispose();','disposeActualEquipmentArt();disposeFieldAtelier();renderer.dispose();')
    return s
def overlay(p):
    return {'runtime/compatibility-role-atelier-r9.mjs':MODULE.encode('utf-8')}
