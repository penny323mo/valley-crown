// R31: original bone-bound military livery. Extend existing renderer-only
// atelier surface; no new actor, material, draw call, skeleton, native
// command, collision or animation. Exact source role pin checks live in
// dressActualFieldRole (only R9 pin invokes fieldAtelier).
import * as T from "three/webgpu";
import {fieldAtelier as originalAtelier,disposeFieldAtelier as disposeOriginal,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r26.mjs";
export {applyR23CivilianWardrobe};
const owned=new Set();
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=(a,b,x)=>{let q=clamp((x-a)/(b-a));return q*q*(3-2*q)};
const mix=(a,b,t)=>a+(b-a)*clamp(t);
const EPS=1e-6;
export function makeLivery(source,role,team){
 if(!["spear","bow"].includes(role)||![0,1].includes(team))throw Error("HOLD R31 role/team");
 const p=source.getAttribute("position"),c=source.getAttribute("color"),uv=source.getAttribute("uv"),n=source.getAttribute("normal"),ix=source.index;
 if(!p||!c||!uv||!n||!ix||p.count!==c.count||p.count!==uv.count||p.count!==n.count||c.itemSize!==3||uv.itemSize!==2)throw Error("HOLD R31 original atelier");
 const P=Array.from(p.array),C=Array.from(c.array),U=Array.from(uv.array),I=Array.from(ix.array);
 const palette=team===0?{field:0x326579,shadow:0x264756,braid:0xbf9b52,linen:0xe0d0a9,leather:0x44342a}:{field:0x9b4835,shadow:0x653228,braid:0xd4aa64,linen:0xe0c49a,leather:0x4c332a};
 const field=new T.Color(palette.field),gold=new T.Color(palette.braid),deep=new T.Color(palette.shadow);
 let mantleVertices=0,contrastVertices=0;
 // Existing broad cloak only: muted two-tone dyed wool, wide angled woven
 // bands and a gold-ochre runner, contrasting against realistic armour.
 // Source material band 0 explicitly gates textiles, excluding existing
 // steel/bronze fastenings and leather. Source positions stay untouched.
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i),v=uv.getY(i);
  if(v<0||v>=.25||z>-.135||y>.20||y<-.27)continue;
  if(Math.abs(x)>.246)continue;
  const a=Math.abs(x),diagonal=y+(role==="spear"?.61:.82)*a;
  const broad=1-smooth(.035,.075,Math.abs(diagonal-(role==="spear"?.037:-.062)));
  const trim=1-smooth(.010,.030,Math.abs(diagonal-(role==="spear"?.096:.005)));
  const fold=.92+.08*Math.cos(25*x+11*y),base=[field.r,field.g,field.b],shadow=[deep.r,deep.g,deep.b],accent=[gold.r,gold.g,gold.b];
  const old=[C[3*i],C[3*i+1],C[3*i+2]];
  for(let k=0;k<3;k++)C[i*3+k]=mix(mix(mix(old[k],base[k]*fold,.66),shadow[k]*fold,.70*broad),accent[k]*fold,.83*trim);
  mantleVertices++;if(trim>.15||broad>.15)contrastVertices++;
 }
 // Add coherent front-facing cloth using same mesh/material/atlas and
 // existing spine_03 joint. Source exact-spear armor front envelope reaches
 // z=.182; archer weighted chest bound reaches .128, sampled in rest-space.
 // The spear panel stays central x <= .13 to expose source pauldron, weapon,
 // and shield. Archer half-sash is narrow and asymmetric on left chest,
 // avoiding right-side source quiver. No changes to skin geometry.
 const N=8,addedStart=P.length/3;
 const V=(x,y,z,hex,shade,u,v)=>{
    const j=P.length/3,col=new T.Color(hex).multiplyScalar(shade);
    P.push(x,y,z);C.push(col.r,col.g,col.b);U.push(clamp(u,.015,.985),(.09+.82*clamp(v))/4);return j;
 };
 const join=(a,b)=>{for(let k=0;k<a.length-1;k++)I.push(a[k],b[k],b[k+1],a[k],b[k+1],a[k+1]);};
 let rows=[],frontDesign="";
 if(role==="spear"){
  frontDesign="full central split-point wool livery, faction-dyed field, broad ivory blade motif, rolled ochre edge, real tailoring folds";
  // Width and depth ramp around the exact source chest plate, not a billboard.
  const profile=[
   [.169,.092,.184],[.135,.117,.192],[.073,.128,.199],[.022,.131,.203],
   [-.038,.127,.206],[-.10,.118,.205],[-.16,.107,.199],[-.212,.096,.190]
  ];
  for(let j=0;j<profile.length;j++){
   const [y,w,z]=profile[j],last=j===profile.length-1;
   rows.push(Array.from({length:N+1},(_,k)=>{
    const f=-1+2*k/N,a=Math.abs(f),edge=a>.76,center=a<.22,
          // Broad vertical ivory heraldic fabric stripe, sewn dyed side
          // border; split point at the lower row exposes the source belt.
          cloth=edge?palette.braid:center?palette.linen:palette.field,
          fold=.91+.09*Math.cos(f*4.2+j*.58),
          dy=last?(.032*a-.015*(1-a)):0;
    return V(f*w,y+dy,z-(.020*a*a)+.007*Math.cos(f*5+j*.37),cloth,fold,k/N,j/(profile.length-1));
   }));
  }
 }else{
  frontDesign="asymmetrical field-wool crossed chest sash, contrast rolled binding; natural quiver and arms unaffected";
  // On the exact source archer chest the sash stays well clear of wrists
  // and does not replace the quiver; broad low-frequency selective contrast
  // is sufficient for recognition at the angled RTS camera.
  const profile=[
   [.170,-.125,.163,.067],[.121,-.102,.170,.074],[.065,-.066,.174,.078],
   [.007,-.027,.176,.080],[-.051,.016,.173,.076],[-.107,.054,.166,.067],[-.149,.080,.158,.052]
  ];
  for(let j=0;j<profile.length;j++){
   const [y,center,z,w]=profile[j];
   rows.push(Array.from({length:N+1},(_,k)=>{
    const f=-1+2*k/N,a=Math.abs(f),col=a>.72?palette.braid:a<.27?palette.linen:palette.shadow,
          shade=.94+.06*Math.cos(f*5+j*.4);
    return V(center+f*w/2,y-f*.014,z-.009*a+.003*Math.sin(f*6+j*.79),col,shade,k/N,j/(profile.length-1));
   }));
  }
 }
 for(let k=1;k<rows.length;k++)join(rows[k-1],rows[k]);
 const geometry=new T.BufferGeometry();
 geometry.setAttribute("position",new T.Float32BufferAttribute(P,3));geometry.setAttribute("color",new T.Float32BufferAttribute(C,3));
 geometry.setAttribute("uv",new T.Float32BufferAttribute(U,2));geometry.setIndex(I);geometry.computeVertexNormals();
 // Preserve exact normals on original surfaces; only added cloth receives
 // newly calculated normals. The complete prior geometry/index is prefix.
 const nn=geometry.getAttribute("normal");
 for(let i=0;i<p.count;i++)nn.setXYZ(i,n.getX(i),n.getY(i),n.getZ(i));nn.needsUpdate=true;
 geometry.computeBoundingBox();geometry.computeBoundingSphere();
 const added=P.length/3-addedStart,triangles=(I.length-ix.count)/3;
 if(mantleVertices<10||contrastVertices<2||added<40||triangles>160){geometry.dispose();throw Error("HOLD R31 livery coverage or geometry budget");}
 return {geometry,proof:{status:"ACTUAL_R31_NATIVE_MILITARY_LIVERY",role,team,frontDesign,
  rearWovenHeraldry:"angled broad faction textile fields and ochre runner",
  original_vertices:p.count,original_triangles:ix.count/3,original_positions_indices_normals_unchanged:true,
  mantle_textile_vertices:mantleVertices,contrast_vertices:contrastVertices,
  added_vertices:added,added_triangles:triangles,additional_draws:0,
  source_body_skin_joint_pose_unchanged:true,simulation_mutated:false,
  source_geometry_never_edited:true}};
}
export function fieldAtelier(role,team,variant=0){
 const base=originalAtelier(role,team,variant);
 if(role==="worker")return base;
 let row;try{row=makeLivery(base.mesh.geometry,role,team);}catch(e){return {...base,r31Livery:{status:"OMITTED_R31_COSMETIC_ONLY",role,team,reason:String(e),simulation_mutated:false}};}
 base.mesh.geometry=row.geometry;owned.add(row.geometry);
 return {...base,triangles:row.geometry.index.count/3,vertices:row.geometry.attributes.position.count,
  extent:[row.geometry.boundingBox.min.toArray(),row.geometry.boundingBox.max.toArray()],r31Livery:row.proof};
}
export function disposeFieldAtelier(){for(const g of owned)g.dispose();owned.clear();disposeOriginal();}
