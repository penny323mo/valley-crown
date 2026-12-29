"""R16 source-pinned archer wool coif and increased contrast on actual infantry
shields. Real existing skeleton, body atlas, animations and entity IDs remain
untouched. No world-position, selection, combat or other simulation edits."""
from pathlib import Path

ART='runtime/compatibility-archer-coif-r16.mjs'

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R16 role source mismatch: '+a[:120])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import {fieldAtelier,disposeFieldAtelier} from "./compatibility-role-atelier-r14.mjs";',
        'import {fieldAtelier,disposeFieldAtelier} from "./compatibility-role-atelier-r14.mjs";\nimport {dressArcherCoif,disposeArcherCoif} from "./compatibility-archer-coif-r16.mjs";')
    # Larger, richer shield motif at battle scale: preserve source sun and
    # underlying shield form, oak, normal, and PBR channels.
    s=once(s,'const mix=(a,b,t)=>a+(b-a)*t,palette=team===0?[38,83,92]:[116,57,43];',
        'const mix=(a,b,t)=>a+(b-a)*t,palette=team===0?[35,95,110]:[140,58,43];')
    s=once(s,'const gold=[207,168,87],bright=[245,221,156],oak=[99,70,43],shadow=[36,35,30];',
        'const gold=[221,183,104],bright=[249,228,172],oak=[99,70,43],shadow=[36,35,30];')
    s=once(s,'rayLimit=.153+(.123*spokeShape);\n  const rays=(1-smooth(rayLimit-.005,rayLimit+.003,r))*smooth(.13,.16,r);\n  const sun=1-smooth(.125,.135,r),sigil=Math.max(sun,rays);',
        'rayLimit=.187+(.114*spokeShape);\n  const rays=(1-smooth(rayLimit-.005,rayLimit+.003,r))*smooth(.157,.186,r);\n  const sun=1-smooth(.152,.167,r),sigil=Math.max(sun,rays);')
    s=once(s,'source_sun_emblem_preserved:true,source_geometry_unchanged:true,source_skinning_unchanged:true,added_draws:0};',
        'source_sun_emblem_preserved:true,actualR16ShieldLargeCrest:true,source_geometry_unchanged:true,source_skinning_unchanged:true,added_draws:0};')
    s=once(s,'const equipmentArt=actualEquipmentArt(model,role,sha);',
        'const equipmentArt=actualEquipmentArt(model,role,sha);\n const r16ArcherCoif=dressArcherCoif(model,role,sha);')
    s=once(s,'r8_actual_equipment_art:equipmentArt,added_draws:fieldAttire?.added_draws??0};',
        'r8_actual_equipment_art:equipmentArt,actualR16ArcherCoif:r16ArcherCoif,added_draws:(fieldAttire?.added_draws??0)+(r16ArcherCoif?.added_draws??0)};')
    s=once(s,'disposeFieldAtelier();renderer.dispose();',
        'disposeFieldAtelier();disposeArcherCoif();renderer.dispose();')
    return s

SOURCE=r"""// R16 distinct medieval archer hood. The exact existing Head bone and
// current native animated actor template carry the coif. No actor geometry,
// native skin weights, role, scale, world position or engine state changes.
import * as T from "three/webgpu";
const pins=Object.freeze({
 "actor:bow:0":"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075",
 "actor:bow:1":"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f"
});
const resources=new Set();
let maps=null;
function fabricMaps(){
 if(maps)return maps;
 const side=64,base=new Uint8Array(side*side*4),normal=new Uint8Array(base.length);
 const lum=(x,y)=>.73+.12*Math.sin(2*Math.PI*x/8)*Math.cos(2*Math.PI*y/8)+.07*Math.sin(2*Math.PI*(x+y)/32)+.035*Math.cos(2*Math.PI*(x-2*y)/16);
 for(let y=0;y<side;y++)for(let x=0;x<side;x++){
   const i=(y*side+x)*4,h=lum(x,y);
   const c=Math.round(Math.max(0,Math.min(1,h))*255);
   base[i]=base[i+1]=base[i+2]=c;base[i+3]=255;
   const dx=(lum(x+1,y)-lum(x-1,y))*.36,dy=(lum(x,y+1)-lum(x,y-1))*.36,l=Math.hypot(dx,dy,1);
   normal[i]=Math.round(127.5*(1-dx/l));normal[i+1]=Math.round(127.5*(1-dy/l));normal[i+2]=Math.round(127.5*(1+1/l));normal[i+3]=255;
 }
 const make=(bytes,srgb)=>{
  const t=new T.DataTexture(bytes,side,side,T.RGBAFormat,T.UnsignedByteType);
  if(srgb)t.colorSpace=T.SRGBColorSpace;
  t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;resources.add(t);return t;
 };
 maps={map:make(base,true),normalMap:make(normal,false)};return maps;
}
export function archerCoifGeometry(team){
 if(![0,1].includes(team))throw Error("HOLD R16 archer faction");
 const pos=[],clr=[],uv=[],idx=[];
 // Earth-dyed wool with a broad faction binding. No neon/faction billboard.
 const p=team===0?{cloth:0x698d91,binding:0xb4bda2,lining:0x435e65,deep:0x344d54}:{cloth:0x9d6148,binding:0xc7a56f,lining:0x6b4135,deep:0x482f2a};
 const count=24,rad=Math.PI/180;
 const v=(x,y,z,col,shade,u,w)=>{
  const n=pos.length/3,c=new T.Color(col).multiplyScalar(shade);pos.push(x,y,z);clr.push(c.r,c.g,c.b);uv.push(u,w);return n;
 };
 const quad=(a,b,c,d)=>idx.push(a,b,c,a,c,d);
 const join=(a,b)=>{for(let i=0;i<a.length-1;i++)quad(a[i],b[i],b[i+1],a[i+1])};
 // Exact source Head-local bounds measured from inverse-bind transformed
 // vertices weighted >50% to Head: x +/- .133, y -.107.. .269, z -.289.. .153.
 // A three-quarter cowl keeps the +z face open; upper crown/brow continuous.
 // Lower side bindings taper up by ears; no face, hands, bow or quiver edits.
 function row(y,rx,rz,z0,rim,col,level,fold,frontLift=0){
  return Array.from({length:count+1},(_,i)=>{
   const a=(rim+(360-2*rim)*i/count)*rad,c=Math.cos(a),s=Math.sin(a);
   const ripple=fold*(.60*Math.sin(5*a)+.40*Math.cos(7*a));
   return v(s*(rx+ripple),y+frontLift*Math.pow(Math.max(0,c),2)+ripple*.30,c*(rz+ripple)+z0,col,.94+.06*Math.cos(6*a),i/count*2,level);
  });
 }
 const shell=[
  row(-.072,.121,.195,-.040,67,p.deep,.04,.006,.072),
  row(-.005,.157,.205,-.055,67,p.cloth,.19,.009,.054),
  row(.107,.163,.203,-.056,64,p.cloth,.44,.010,.045),
  row(.173,.155,.181,-.043,52,p.cloth,.62,.008,.019),
  row(.214,.136,.159,-.029,26,p.cloth,.82,.005,.010),
  row(.248,.108,.133,-.066,0,p.cloth,.96,.004),
  row(.280,.077,.101,-.071,0,p.cloth,1.14,.003),
  row(.295,.028,.044,-.061,0,p.cloth,1.28,.002)
 ];
 for(let i=1;i<shell.length;i++)join(shell[i-1],shell[i]);
 const apex=v(0,.302,-.061,p.cloth,1,1,1.35);
 for(let i=0;i<count;i++)idx.push(shell.at(-1)[i],apex,shell.at(-1)[i+1]);
 // Actual rolled seam in two joined rails on the two open edges. This draws
 // the eye to a large, clear facial opening from the authentic angled view.
 for(const sign of [-1,1]){
   const rail=[],welt=[],inner=[];
   const edge=sign===1?0:count;
   for(let j=0;j<5;j++){
    const k=shell[j][edge]*3,x=pos[k],y=pos[k+1],z=pos[k+2];
    const s=sign*(.011+.002*Math.cos(j)),q=.009;
    rail.push(v(x+s,y,z+q,p.deep,.93,.05,j*.20));
    welt.push(v(x+s*.42,y+.006,z+.017,p.binding,.98,.30,j*.20));
    inner.push(v(x-s*.44,y,z+.005,p.lining,.89,.56,j*.20));
   }
   join(rail,welt);join(welt,inner);
 }
 // Depth-forming low-frequency seams follow the crown; restrained lighter
 // fabric ribs, not fake highlights. Top cap retains open face geometry.
 const g=new T.BufferGeometry();
 g.setAttribute("position",new T.Float32BufferAttribute(pos,3));
 g.setAttribute("color",new T.Float32BufferAttribute(clr,3));
 g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));g.setIndex(idx);
 g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return g;
}
export function dressArcherCoif(model,key,sha){
 if(!/^actor:bow:[01]$/.test(key))return null;
 if(pins[key]!==sha)return {status:"HOLD_R16_ARCHER_COIF_SOURCE",added_draws:0};
 const team=Number(key.at(-1)),identity=model.getObjectByName("ReusableRole_bow_"+team),bone=model.getObjectByName("Head"),counts=[];
 model.traverse(n=>{if(n.isSkinnedMesh)counts.push(n.geometry.getAttribute("position")?.count)});
 if(!identity||!bone?.isBone||JSON.stringify(counts.sort((a,b)=>a-b))!==JSON.stringify([96,6170]))return {status:"HOLD_R16_ARCHER_COIF_RIG",added_draws:0};
 const geometry=archerCoifGeometry(team),mat=new T.MeshStandardMaterial({name:"VC_R16_ARCHER_HOOD",vertexColors:true,side:T.DoubleSide,roughness:.95,metalness:0,...fabricMaps()});
 mat.normalScale.set(.50,.50);
 const mesh=new T.Mesh(geometry,mat);mesh.name="vc-r16-archer-coif";mesh.castShadow=false;mesh.receiveShadow=true;bone.add(mesh);
 resources.add(geometry);resources.add(mat);
 return {status:"ACTUAL_R16_PINNED_ARCHER_HOOD",role:"bow",team,source_sha256:sha,bone:bone.name,
   triangles:geometry.index.count/3,bounds:[geometry.boundingBox.min.toArray(),geometry.boundingBox.max.toArray()],
   design:"earth-dyed hood, rounded folded crown, three-quarter open face, contrasting rolled wool binding",
   same_native_actor_rig_and_clips:true,source_skin_and_equipment_unchanged:true,added_draws:1,simulation_mutated:false};
}
export function disposeArcherCoif(){for(const r of resources)r.dispose();resources.clear();maps=null;}
"""

def overlay(_p):
    return {ART:SOURCE.encode()}
