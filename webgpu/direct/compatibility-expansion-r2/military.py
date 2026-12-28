#!/usr/bin/env python3
"""Add a faction textile treatment to pinned, actually rendered unit equipment.
Apply to a distinct candidate scene, never to the base package in place.
"""
from pathlib import Path
import argparse

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("unexpected anchor "+a[:90])
    return s.replace(a,b,1)

def transform(s):
    if 'function unitSurfaceDetail(model,role){' not in s or 'function exactNativeUnitSample(row,a,s){' not in s:
        raise ValueError('actual expansion unit renderer required')
    s=once(s,'function unitSurfaceDetail(model,role){','''// Original woven textile art, shared only by the four pinned role templates.
let factionTextile=null;
function wovenFactionTexture(){
 if(factionTextile)return factionTextile;
 const w=64,h=128,data=new Uint8Array(w*h*4);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  // Scale-readable dyed wool with double gold-tinted woven banding.
  // Fine warp/weft remains low contrast to avoid moire in the RTS camera.
  const u=(x+.5)/w,v=(y+.5)/h;
  const stripe=(v>.10&&v<.155)||(v>.845&&v<.90);
  const piping=(v>.070&&v<.087)||(v>.913&&v<.930);
  const diamond=Math.abs((u*4)%1-.5)*2+Math.abs(((v-.10)*16)%1-.5)*2<.84;
  const grain=((x*43+y*71+x*y*17)%13)-6;
  const fold=12*Math.sin(x*.42+y*.08)+6*Math.sin(y*.31-x*.09);
  const lum=Math.max(154,Math.min(255,228+fold+grain+((x+y)%2?3:-3)));
  let r=lum,g=lum,b=lum;
  if(stripe){r=diamond?255:198;g=diamond?240:184;b=diamond?193:145;}
  else if(piping){r=255;g=237;b=189;}
  const i=4*(y*w+x);data[i]=r;data[i+1]=g;data[i+2]=b;data[i+3]=255;
 }
 const t=new T.DataTexture(data,w,h,T.RGBAFormat,T.UnsignedByteType);
 t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;
 t.wrapS=T.ClampToEdgeWrapping;t.wrapT=T.ClampToEdgeWrapping;t.anisotropy=4;t.needsUpdate=true;
 factionTextile=t;return t;
}
function paintPinnedFactionTextile(model,role){
 if(!/^actor:(spear|bow):[01]$/.test(role))return {panels:0,vertices:0,added_draws:0};
 let panels=0,vertices=0;
 model.traverse(n=>{
  if(!n.isSkinnedMesh||Array.isArray(n.material)||n.material?.name!=="team_blue")return;
  const geo=n.geometry,p=geo.getAttribute("position"),uv=geo.getAttribute("uv");
  const expected=role.startsWith("actor:spear:")?192:96;
  // Actual assembled source pins supply these distinct four faction surfaces;
  // all UVs originally sample a single atlas point. No cloth is invented.
  if(!p||!uv||p.count!==expected||uv.count!==expected||!geo.getAttribute("skinIndex")||!geo.getAttribute("skinWeight"))return;
  for(let i=0;i<expected;i++)if(Math.abs(uv.getX(i)-.125)>1e-5||Math.abs(uv.getY(i)-.125)>1e-5)return;
  // Use bind-pose projection instead of collapsed atlas UV. Geometry clone
  // changes ONLY UV, retaining position, normals, skin weights and topology.
  const copy=geo.clone(),tex=new Float32Array(p.count*2);
  let lo=Infinity,hi=-Infinity;for(let i=0;i<p.count;i++){lo=Math.min(lo,p.getY(i));hi=Math.max(hi,p.getY(i));}
  if(!(hi-lo>.1))return;
  for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   tex[i*2]=Math.min(.98,Math.max(.02,.5+(x+z*.28)*1.8));
   tex[i*2+1]=.02+.96*(y-lo)/(hi-lo);
  }
  copy.setAttribute("uv",new T.BufferAttribute(tex,2));n.geometry=copy;
  const m=n.material.clone();
  // Saturated cloth keeps exact source faction hue, gains readability from
  // raised relative lightness rather than a neon outline or floating marker.
  m.color.multiplyScalar(1.65);m.map=wovenFactionTexture();m.metalness=0;m.roughness=.86;
  n.material=m;panels++;vertices+=p.count;
 });
 return {panels,vertices,original_faction_hue:true,texture:panels?"64x128 procedural wool, woven bands":null,added_draws:0,positions_unchanged:true,skin_weights_unchanged:true};
}
function unitSurfaceDetail(model,role){
 const factionTextileDetail=paintPinnedFactionTextile(model,role);''')
    s=once(s,'if(!t?.isTexture||maps.has(t))continue;','if(!t?.isTexture||t===factionTextile||maps.has(t))continue;')
    s=once(s,'source_color_unchanged:true,added_draws:0};','source_color_unchanged:factionTextileDetail.panels===0,faction_textile:factionTextileDetail,added_draws:0};')
    # Shield plate color unchanged; controlled worn metal response to daylight.
    s=once(s,'m.metalness=.38;m.roughness=.58;plates++;','m.metalness=.52;m.roughness=.53;plates++;')
    return s

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.input.resolve()==a.output.resolve():raise ValueError('distinct output required')
    a.output.write_text(transform(a.input.read_text()))
