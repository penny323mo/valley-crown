"""R25 actual character ground contact + readable military cloth role contrast.
No simulation authority, source animation, unit scale, or hit region changes.
"""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1: raise ValueError("R25 role anchor "+a[:100]+" count "+str(s.count(a)))
 return s.replace(a,b,1)
MODULE=r'''
import * as T from "three/webgpu";
const profiles=Object.freeze({worker:[.38,.40],spear:[.44,.47],bow:[.43,.45],armour:[.47,.51],horse:[.48,.79]});
const finite=Number.isFinite,valid=a=>Array.isArray(a)&&a.length===3&&a.every(finite);
function cellCurrentLand(t,x,z){
 if(!Number.isSafeInteger(x)||!Number.isSafeInteger(z)||Math.max(Math.abs(x),Math.abs(z))>=t.radius)return false;
 const i=(z+t.radius)*t.width+x+t.radius;
 return t.current[i]>0&&t.explored[i]>0&&[1,3].includes(t.known[i]);
}
// Entire rotated ellipse's bounding box must be supported by authoritative
// current land, not fog/water. Never project out of the current square map.
// This stricter coverage intentionally omits contact art at fog/water margins.
export function contactFootprint(t,x,z,rx,rz,yaw){
 if(!t||t.hex||!finite(t.cell_m)||Math.abs(t.cell_m-.85)>1e-6||!Number.isSafeInteger(t.radius)||t.width!==2*t.radius+1||
    ![t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width)||![x,z,rx,rz,yaw].every(finite)||rx<=0||rz<=0||rx>.8||rz>.8)return false;
 const c=Math.cos(yaw),s=Math.sin(yaw),hx=Math.hypot(rx*c,rz*s),hz=Math.hypot(rx*s,rz*c),m=t.cell_m;
 const xmin=Math.ceil((x-hx)/m-.5-1e-8),xmax=Math.floor((x+hx)/m+.5+1e-8),
       zmin=Math.ceil((z-hz)/m-.5-1e-8),zmax=Math.floor((z+hz)/m+.5+1e-8);
 for(let j=zmin;j<=zmax;j++)for(let i=xmin;i<=xmax;i++)if(!cellCurrentLand(t,i,j))return false;
 return true;
}
export function contactRows(s,rendered,onCamera,cap=256){
 if(!s?.active||s.lineage!==3||s.terrain?.hex||!Array.isArray(s.actors)||!Array.isArray(rendered)||typeof onCamera!=="function")return [];
 const byID=new Map(),dups=new Set();
 for(const a of s.actors){if(byID.has(a.id))dups.add(a.id);byID.set(a.id,a);}
 const found=new Map(),duplicates=new Set(),f=s.view?.focus;
 for(const r of rendered){
  const a=byID.get(r.id),dim=profiles[r.kind];
  if(!a||dups.has(r.id)||!dim||!Number.isSafeInteger(a.id)||a.kind!==r.kind||a.team!==r.team||!valid(a.world)||!valid(r.position)||a.world.some((x,i)=>x!==r.position[i])||!finite(a.yaw)||!Array.isArray(a.cell)||!cellCurrentLand(s.terrain,a.cell[0],a.cell[1])||!onCamera(s.view,a.world))continue;
  // Dead units (when the native snapshot retains the dying animation) have
  // their existing directional shadow only; no live ground contact cue.
  if(!(finite(a.hp)&&a.hp>0))continue;
  if(found.has(a.id)){duplicates.add(a.id);continue;}
  const [x,y,z]=a.world,[rx,rz]=dim;
  if(!contactFootprint(s.terrain,x,z,rx,rz,a.yaw))continue;
  found.set(a.id,{id:a.id,kind:a.kind,world:a.world.slice(),yaw:a.yaw,rx,rz,score:valid(f)?Math.hypot(x-f[0],z-f[2]):0});
 }
 return [...found.values()].filter(a=>!duplicates.has(a.id)).sort((a,b)=>a.score-b.score||a.id-b.id).slice(0,cap);
}
export function contactAlpha(size=48){
 const data=new Uint8Array(size*size*4);
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const d=Math.hypot((x+.5)*2/size-1,(y+.5)*2/size-1),j=(y*size+x)*4;
  // Dense core underneath feet and smooth broad skirt, no hard cut edge.
  const u=Math.max(0,Math.min(1,1-d)),f=u*u*(3-2*u);
  data[j]=data[j+1]=data[j+2]=255;data[j+3]=Math.round(255*f*.72);
 }
 return data;
}
export function createR25ActorContact(group){
 const size=48,tex=new T.DataTexture(contactAlpha(size),size,size,T.RGBAFormat,T.UnsignedByteType);
 tex.minFilter=T.LinearFilter;tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
 const g=new T.PlaneGeometry(2,2);g.rotateX(-Math.PI/2);
 const mat=new T.MeshBasicMaterial({name:"VC_R25_NATIVE_FOOT_CONTACT",color:0x262b21,map:tex,transparent:true,opacity:.62,toneMapped:false,depthWrite:false,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
 const matrix=new T.Matrix4(),at=new T.Vector3(),scale=new T.Vector3(),q=new T.Quaternion(),up=new T.Vector3(0,1,0);
 let mesh=null,capacity=0;
 const clear=()=>{if(mesh){mesh.visible=false;mesh.count=0;}};
 function update(s,actual,onCamera){
   clear();
   const rows=contactRows(s,actual,onCamera);
   if(rows.length>capacity){
    if(mesh){mesh.removeFromParent();mesh.dispose();}
    capacity=2**Math.ceil(Math.log2(rows.length));mesh=new T.InstancedMesh(g,mat,capacity);
    mesh.name="actual-r25-soft-native-feet";mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=false;mesh.renderOrder=1;group.add(mesh);
   }
   if(rows.length){mesh.count=rows.length;mesh.visible=true;}
   for(let i=0;i<rows.length;i++){
    const a=rows[i];at.set(a.world[0],a.world[1]+.014,a.world[2]);scale.set(a.rx,1,a.rz);q.setFromAxisAngle(up,a.yaw);matrix.compose(at,q,scale);mesh.setMatrixAt(i,matrix);
   }
   if(rows.length)mesh.instanceMatrix.needsUpdate=true;
   return {actualR25NativeContactIDs:rows.map(a=>a.id),actualCurrentLandEllipseBounds:true,actualSourceWorldPositionOnly:true,actualVisibleBatchCount:rows.length?1:0,actualGroundContactTriangles:rows.length*2,actualExtraActorEntities:0,actualNativeAuthorityUnchanged:true,actualNoFakeMovementTrails:true};
 }
 return {update,clear,dispose(){clear();if(mesh){mesh.removeFromParent();mesh.dispose();}g.dispose();mat.dispose();tex.dispose();}};
}
'''
def transform_atelier(s):
 # Preserve original geometry, material identity, all worker variant behaviour.
 # Role distinction uses the broad yoke and back drape, not miniature decor.
 s=once(s,'const yoke=spear?(team===0?0x426e7a:0x994d3b):(team===0?0x587d80:0x936b51),hem=spear?p.deep:0xc3a578;', 'const yoke=spear?(team===0?0x396a84:0x9d4935):(team===0?0x6e9eaa:0xb47752),hem=spear?p.deep:0xe3c995;')
 s=once(s,'const archerWool=team===0?0x365e65:0x794b3b,archerShadow=team===0?0x253e42:0x543a30;', 'const archerWool=team===0?0x628e97:0xb07558,archerShadow=team===0?0x3e676d:0x85513c;')
 s=once(s,'const surface=team===0?0xb0b9b1:0x936b48,edge=team===0?0xd4d7ca:0xc9a167,band=team===0?2:1;', 'const surface=team===0?0xc5ccc2:0x9d7146,edge=team===0?0xe5e2d2:0xe0b978,band=team===0?2:1;')
 s=once(s,'extent,r23Silhouette:{','extent,r25Visual:{status:"ACTUAL_R25_MILITARY_ROLE_READABILITY",broad_yoke_mantle_and_armour_regrade:role!=="worker",team,role,worker_original_untouched:role==="worker",source_pose_and_geometry_unchanged:true,added_draws:0},r23Silhouette:{')
 return s
def transform_scene(s):
 s=once(s,'import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r23.mjs";','import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-atelier-r25.mjs";\nimport {createR25ActorContact} from "./compatibility-actor-contact-r25.mjs";')
 s=once(s,'actualR23FieldSilhouette:dressed.r23Silhouette??null,atelier:','actualR23FieldSilhouette:dressed.r23Silhouette??null,actualR25RoleReadability:dressed.r25Visual??null,atelier:')
 s=once(s,'const r15Selection=createActualSelectionBatches(entityGroup);','const r15Selection=createActualSelectionBatches(entityGroup),r25ActorContact=createR25ActorContact(entityGroup);')
 s=once(s,'r20Ground.clear();r15Selection.clear();','r20Ground.clear();r15Selection.clear();r25ActorContact.clear();')
 s=once(s,'const r15Selected=r15Selection.flush();','const r15Selected=r15Selection.flush(),r25Contact=r25ActorContact.update(s,actors,cameraVisible);')
 s=once(s,'actualR15Selection:r15Selected,','actualR15Selection:r15Selected,actualR25GroundContact:r25Contact,')
 s=once(s,'r15Selection.dispose();','r15Selection.dispose();r25ActorContact.dispose();')
 return s
def overlay(p):
 d=Path(p)/"runtime"
 return {"runtime/compatibility-role-atelier-r25.mjs":transform_atelier((d/"compatibility-role-atelier-r23.mjs").read_text()).encode(),"runtime/compatibility-actor-contact-r25.mjs":MODULE.encode()}
