#!/usr/bin/env python3
"""Original weathered heraldic shield face on exact current infantry geometry.

This cosmetic overlay is authored independently of the native simulation.
Only the two audited spear templates with exact shield primitives are eligible.
No change to actor footprint, skeletal weights, action clips, ownership, or visibility.
"""
from pathlib import Path
import argparse

def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError("unexpected audited unit anchor "+a[:100])
    return s.replace(a,b,1)

MODULE=r'''
// Original 256px enamel-painted oak, gilded sun and hammered metal relief.
// Shared per faction across exact spear templates, no new geometry or draw calls.
const heraldicShieldMaterials=new Map();
function detailedShieldMaps(team){
 if(heraldicShieldMaterials.has(team))return heraldicShieldMaterials.get(team);
 const n=256,rgba=new Uint8Array(n*n*4),normal=new Uint8Array(n*n*4),
       rm=new Uint8Array(n*n*4),height=new Float32Array(n*n);
 const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),smooth=(a,b,t)=>{t=clamp((t-a)/(b-a));return t*t*(3-2*t);};
 const hash=(x,y)=>{let q=((x+193)*374761393+(y+517)*668265263)>>>0;q=Math.imul(q^(q>>>13),1274126177);return ((q^(q>>>16))>>>0)/4294967295;};
 const mix=(a,b,t)=>a+(b-a)*t,palette=team===0?[38,83,92]:[116,57,43];
 const gold=[207,168,87],bright=[245,221,156],oak=[99,70,43],shadow=[36,35,30];
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const u=(x+.5)/n,v=(y+.5)/n,px=u-.5,py=v-.5,
        r=Math.hypot(px,py),a=Math.atan2(py,px),i=y*n+x,j=i*4;
  // Slightly irregular four-piece oak panel; enamel lies over the grain.
  const seamU=u+.0018*Math.sin(v*22),plank=seamU*5,
        edge=Math.min(plank%1,1-plank%1),
        seam=1-smooth(.008,.021,edge),
        grain=Math.sin((seamU*64+Math.sin(v*7+u*11)*.12)*Math.PI*2),
        grain2=Math.sin((seamU*118+Math.sin(v*15)*.23)*Math.PI*2),
        grainFine=hash(x,y)-.5,
        stain=.53*Math.sin(u*17+v*11)+.47*Math.sin(u*9-v*24),
        abrasion=smooth(.68,.97,hash(Math.floor(x/4),Math.floor(y/3)))*smooth(.3,.9,Math.abs(stain)),
        lip=Math.min(u,1-u,v,1-v),edgeWear=(1-smooth(.003,.032,lip))*.66;
  let color=palette.map((k,c)=>clamp(k*(1+stain*.15+grain*.075+grain2*.035+grainFine*.065)-seam*13,0,255));
  const scuff=clamp(abrasion*.47+edgeWear*.75);
  color=color.map((k,c)=>mix(k,oak[c],scuff));
  let rough=.81+seam*.09,metal=0,h=.50+grain*.012+grain2*.009-seam*.055;
  // Raised medallion repeats the source heraldry's sun, not a different team icon.
  // Wide keyline and two fine brass fillets read well even on mobile at RTS zoom.
  const ringOuter=1-smooth(.002,.007,Math.abs(r-.335));
  const ringInner=1-smooth(.003,.007,Math.abs(r-.305));
  const spokePhase=((a+Math.PI*2)*12/(2*Math.PI))%1,
        spokeShape=1-smooth(.00,.25,Math.abs(spokePhase-.5)),
        rayLimit=.153+(.123*spokeShape);
  const rays=(1-smooth(rayLimit-.005,rayLimit+.003,r))*smooth(.13,.16,r);
  const sun=1-smooth(.125,.135,r),sigil=Math.max(sun,rays);
  // Subtle radial tooled copper concentric band, with balanced rivet circles.
  const band=smooth(.308,.313,r)*(1-smooth(.327,.333,r));
  const rivetSector=(Math.round(a*12/(2*Math.PI))*2*Math.PI/12),
        rx=.322*Math.cos(rivetSector),ry=.322*Math.sin(rivetSector),
        rivet=1-smooth(.005,.010,Math.hypot(px-rx,py-ry));
  const crest=Math.max(ringOuter*.90,ringInner*.80,band*.46,sigil*.92,rivet);
  const aged=clamp(.75+grainFine*.13+stain*.12+Math.sin(a*13+r*60)*.055);
  color=color.map((k,c)=>mix(k,mix(gold[c],bright[c],Math.max(rivet,sun*.34))*aged,crest));
  rough=mix(rough,.43,crest);metal=mix(metal,.57,crest);h+=crest*.059+rivet*.055;
  // Scored rim and short directional use scratches; no fake glowing outline.
  const leatherRim=smooth(.006,.017,lip)*(1-smooth(.044,.057,lip));
  const outerWire=smooth(.043,.048,lip)*(1-smooth(.052,.057,lip));
  color=color.map((k,c)=>mix(mix(k,shadow[c],leatherRim*.52),gold[c]*.69,outerWire*.76));
  rough=mix(rough,.49,outerWire);metal=mix(metal,.43,outerWire);h+=outerWire*.045;
  const scratchId=Math.floor((v+u*.37)*57),scratchPhase=(v+u*.37)*57-scratchId,
        scratch=(1-smooth(.012,.028,Math.abs(scratchPhase-.14)))*smooth(.65,.94,hash(scratchId,Math.floor(u*14)))*.55;
  color=color.map((k,c)=>mix(k,bright[c],scratch*.28));
  h-=scratch*.024;rough=clamp(rough+scratch*.10);
  for(let c=0;c<3;c++)rgba[j+c]=Math.round(clamp(color[c],0,255));
  rgba[j+3]=255;rm[j]=255;rm[j+1]=Math.round(rough*255);rm[j+2]=Math.round(metal*255);rm[j+3]=255;height[i]=h;
 }
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=(y*n+x)*4,at=(xx,yy)=>height[clamp(yy,0,n-1)*n+clamp(xx,0,n-1)];
  const dx=(at(x+1,y)-at(x-1,y))*1.65,dy=(at(x,y+1)-at(x,y-1))*1.65;
  const l=Math.hypot(dx,dy,1);normal[i]=Math.round((-dx/l*.5+.5)*255);normal[i+1]=Math.round((-dy/l*.5+.5)*255);normal[i+2]=Math.round((1/l*.5+.5)*255);normal[i+3]=255;
 }
 const make=(data,srgb)=>{const t=new T.DataTexture(data,n,n,T.RGBAFormat,T.UnsignedByteType);
  if(srgb)t.colorSpace=T.SRGBColorSpace;
  t.flipY=false;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.generateMipmaps=true;
  t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t;};
 const maps={color:make(rgba,true),normal:make(normal,false),packed:make(rm,false)};
 heraldicShieldMaterials.set(team,maps);return maps;
}
function applyActualShieldArt(model,role){
 if(!/^actor:spear:[01]$/.test(role))return null;
 const team=Number(role.at(-1)),faces=[],rims=[],backs=[];
 model.traverse(node=>{
  if(!node.isMesh||Array.isArray(node.material))return;
  const name=node.material?.name,geo=node.geometry,p=geo?.getAttribute("position"),uv=geo?.getAttribute("uv");
  if(name==="Shield_C"&&p?.count===552&&uv?.count===552&&node.material.map?.isTexture)faces.push(node);
  if(name==="Plate"&&p?.count===1408&&uv?.count===1408)rims.push(node);
  if(name==="Shield_Back"&&p?.count===1295&&uv?.count===1295)backs.push(node);
 });
 // Fails closed to the unchanged source look when source provenance varies.
 // The original pinned GLTF has one front, one rim and one rear for each team.
 if(faces.length!==1||rims.length!==1||backs.length!==1)
  return {status:"SOURCE_SHIELD_UNCHANGED",face:faces.length,rim:rims.length,back:backs.length};
 const maps=detailedShieldMaps(team),face=faces[0],m=face.material.clone();
 m.map=maps.color;m.normalMap=maps.normal;m.normalScale.set(.85,.85);
 m.roughnessMap=maps.packed;m.metalnessMap=maps.packed;m.roughness=1;m.metalness=1;
 m.color.setRGB(1,1,1);m.needsUpdate=true;face.material=m;
 const rim=rims[0],r=rim.material.clone();
 r.color.set(team===0?0x9b9a85:0xa29879);r.metalness=.70;r.roughness=.52;r.needsUpdate=true;rim.material=r;
 const back=backs[0],b=back.material.clone();b.roughness=.89;b.metalness=0;
 // Preserve the authored rear wood albedo/normal and original grip silhouette.
 b.color.multiplyScalar(.94);b.needsUpdate=true;back.material=b;
 return {status:"ACTUAL_AUTHORED_HERALDIC_SHIELD",team,
  source_face_vertices:552,source_rim_vertices:1408,source_back_vertices:1295,
  maps:"256x256 faction enamel, oak plank grain, metal fillets, hammered rivets, PBR normal and packed roughness/metalness",
  source_sun_emblem_preserved:true,source_geometry_unchanged:true,source_skinning_unchanged:true,added_draws:0};
}
'''
def transform(s):
    s=once(s,'function unitSurfaceDetail(model,role){',MODULE+"\nfunction unitSurfaceDetail(model,role){")
    s=once(s,'return {source_materials:seen.size,source_maps_anisotropy_4:maps.size,plate_surfaces:plates,shield_surfaces:shields,source_color_unchanged:factionTextileDetail.panels===0,faction_textile:factionTextileDetail,added_draws:0};',
        '''const heraldicShield=applyActualShieldArt(model,role);
 return {source_materials:seen.size,source_maps_anisotropy_4:maps.size,plate_surfaces:plates,shield_surfaces:shields,source_color_unchanged:factionTextileDetail.panels===0&&!heraldicShield?.status?.startsWith("ACTUAL_"),faction_textile:factionTextileDetail,heraldic_shield:heraldicShield,added_draws:0};''')
    # Dispose owner-managed textures only after scene templates/live clones are gone.
    s=once(s,'renderer.dispose();}};','for(const m of heraldicShieldMaterials.values()){m.color.dispose();m.normal.dispose();m.packed.dispose();}heraldicShieldMaterials.clear();renderer.dispose();}};')
    return s

def overlay(package):
    return {}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.input.resolve()==a.output.resolve():raise ValueError('distinct output required')
    a.output.write_text(transform(a.input.read_text()))
