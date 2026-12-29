/** Material direction for the actual native-owned architecture. No extra
 * material families, texture downloads, mesh instances, or gameplay objects.
 * Coordinate-continuous mineral patina joins the physical R26 courses, and
 * differentiates roof, dressed stone, timber and limewashed infill at RTS scale.
 */
import * as T from 'three/webgpu';
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const smooth=(v,a,b)=>{const t=clamp((v-a)/(b-a));return t*t*(3-2*t)};
const mean=c=>c.reduce((s,x)=>s+x,0)/3;
const gateNames={
 'actual-original-warden-stone':'stone','actual-original-warden-dressed':'dressed',
 'actual-original-warden-timber':'timber','actual-original-warden-daub':'daub',
 'actual-original-warden-roof':'slate','r4-warden-slate':'slate',
 'actual-r270-connected-crenellated-curtain-and-arched-gatehouse':'stone'
};
export function gradeMineral(c,p,n,k,profile='keep'){
 const [x,y,z]=p,ny=n[1],old=mean(c);
 // Broad continuous mineral bands rather than independent vertex noise.
 const patches=.52+.19*Math.sin(x*1.71+z*2.13)+.17*Math.cos(z*3.24-y*.99)+.10*Math.sin(y*5.1+x*2.3);
 const wet=(1-smooth(y,.29,1.05))*(.56+.44*patches);
 const upward=clamp(ny);
 let color;
 if(k==='stone'||k==='dressed'){
   // Rubble base in damp mossy gray, upper limestone retains warmer
   // ochre/silver balance. Smoothly seated dressed jambs stand proud.
   const base=clamp(old*(k==='dressed'?1.18:1.07)+.055-.17*wet,.12,.98);
   const wall=[base*(1-.09*wet),base*(.98+.075*wet),base*(.89+.06*wet)];
   const gain=.94+.12*patches+.055*upward;
   color=wall.map(v=>v*gain);
 }else if(k==='slate'){
   // Shared licensed mineral grain remains; civic slate is cool charcoal,
   // training-hall tile is a reddish weathered clay (not faction-red).
   // Distinct eave/ridge wear, not arbitrary rectangular patterns.
   const s=clamp(old*1.22+.05,.14,.92),a=.93+.13*patches;
   color=(profile==='barracks'?[s*1.11,s*.66,s*.45]:[s*.64,s*.82,s*1.04]).map(v=>v*a);
 }else if(k==='timber'){
   const l=clamp(old*.93+.03,.08,.88),dry=.90+.12*patches;
   color=[l*1.05,l*.77,l*.53].map(v=>v*dry);
 }else if(k==='daub'){
   const l=clamp(old*1.14+.12,.18,1),m=.95+.08*patches;
   color=[l,l*.94,l*.82].map(v=>v*m);
 }else return [...c];
 return color.map(v=>clamp(v,.025,1));
}
export function createR31CivicMaterials(){
 const cache=new Map();
 return {augment(root,e){
   const stats={actualGradedMeshBuckets:0,actualGradedVertices:0,actualOriginalGeometryPositionsNormalsUvsIndicesUnchanged:true,actualOriginalPbrTexturesUnchanged:true,actualAddedMaterialDraws:0,actualAddedTriangles:0,omitted:[]};
   if(e?.actualR26EntranceArchitecture?.actualDonjonEntryPorches!==1)return {...stats,omitted:['exact prior civic art absent']};
   for(const [name,k] of Object.entries(gateNames)){
     const m=root.getObjectByName(name),g=m?.geometry,src=g?.getAttribute('color'),p=g?.getAttribute('position'),n=g?.getAttribute('normal');
     if(!m?.isMesh||!m.material?.vertexColors||!m.material?.isMeshStandardMaterial||!m.material?.map||!m.material?.normalMap||!src||src.itemSize!==3||src.count!==p?.count||n?.count!==p.count){stats.omitted.push(name);continue;}
     let variants=cache.get(g);if(!variants){variants=new Map();cache.set(g,variants)}
     let next=variants.get(k);
     if(!next){
       const pigments=new Float32Array(src.count*3);
       let valid=true;
       for(let i=0;i<src.count;i++){
         const v=gradeMineral([src.getX(i),src.getY(i),src.getZ(i)],[p.getX(i),p.getY(i),p.getZ(i)],[n.getX(i),n.getY(i),n.getZ(i)],k);
         if(v.some(x=>!Number.isFinite(x))){valid=false;break;}
         pigments.set(v,i*3);
       }
       if(!valid){stats.omitted.push(name);continue;}
       next=g.clone();next.setAttribute('color',new T.Float32BufferAttribute(pigments,3));variants.set(k,next);
     }
     m.geometry=next;stats.actualGradedMeshBuckets++;stats.actualGradedVertices+=src.count;
   }
   return stats;
 },dispose(){for(const variants of cache.values())for(const g of variants.values())g.dispose();cache.clear();}};
}
