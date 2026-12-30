import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";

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
export function contactRows(s,rendered,onCamera,cap=256,softwareNoShadow=false){
 if(!s?.active||!isAdmittedSpacingFrame(s)||s.terrain?.hex||!Array.isArray(s.actors)||!Array.isArray(rendered)||typeof onCamera!=="function")return [];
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
  const [x,y,z]=a.world,[rx0,rz0]=dim;
  const n=Math.hypot(28,19),dx=28/n,dz=-19/n,shift=softwareNoShadow?.23:0;
  const rx=softwareNoShadow?Math.min(.46,rx0):rx0,rz=softwareNoShadow?.79:rz0;
  const yaw=softwareNoShadow?Math.atan2(dx,dz):a.yaw,px=x+dx*shift,pz=z+dz*shift;
  if(!contactFootprint(s.terrain,px,pz,rx,rz,yaw))continue;
  found.set(a.id,{id:a.id,kind:a.kind,world:a.world.slice(),centre:[px,y,pz],yaw,rx,rz,score:valid(f)?Math.hypot(x-f[0],z-f[2]):0});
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
// Existing contact texture allocation and one instanced plane batch; only
// the software profile uses the coherent foot core + tapered projected tail.
export function directionalContactAlpha(size=48){
 const data=new Uint8Array(size*size*4);
 for(let j=0;j<size;j++)for(let i=0;i<size;i++){
  const x=(i+.5)*2/size-1,z=1-(j+.5)*2/size,edge=Math.max(0,1-Math.hypot(x,z));
  // Local -z is the feet (centre is offset +z). Geometry UV y is -z.
  const core=Math.exp(-4.1*x*x-13*(z+.29)*(z+.29));
  const tail=Math.exp(-7*x*x-2.7*(z-.12)*(z-.12));
  const a=Math.min(.86,(.56*core+.64*tail)*Math.min(1,edge*7)),k=(j*size+i)*4;
  data[k]=data[k+1]=data[k+2]=255;data[k+3]=Math.round(255*a);
 }
 return data;
}
export function createR25ActorContact(group,softwareNoShadow=false){
 const size=48,tex=new T.DataTexture(softwareNoShadow?directionalContactAlpha(size):contactAlpha(size),size,size,T.RGBAFormat,T.UnsignedByteType);
 tex.minFilter=T.LinearFilter;tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
 const g=new T.PlaneGeometry(2,2);g.rotateX(-Math.PI/2);
 const mat=new T.MeshBasicMaterial({name:"VC_R25_NATIVE_FOOT_CONTACT",color:0x262b21,map:tex,transparent:true,opacity:.62,toneMapped:false,depthWrite:false,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
 const matrix=new T.Matrix4(),at=new T.Vector3(),scale=new T.Vector3(),q=new T.Quaternion(),up=new T.Vector3(0,1,0);
 let mesh=null,capacity=0;
 const clear=()=>{if(mesh){mesh.visible=false;mesh.count=0;}};
 function update(s,actual,onCamera){
   clear();
   const rows=contactRows(s,actual,onCamera,256,softwareNoShadow);
   if(rows.length>capacity){
    if(mesh){mesh.removeFromParent();mesh.dispose();}
    capacity=2**Math.ceil(Math.log2(rows.length));mesh=new T.InstancedMesh(g,mat,capacity);
    mesh.name="actual-r25-soft-native-feet";mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=false;mesh.renderOrder=1;group.add(mesh);
   }
   if(rows.length){mesh.count=rows.length;mesh.visible=true;}
   for(let i=0;i<rows.length;i++){
    const a=rows[i];at.set(a.centre[0],a.centre[1]+.014,a.centre[2]);scale.set(a.rx,1,a.rz);q.setFromAxisAngle(up,a.yaw);matrix.compose(at,q,scale);mesh.setMatrixAt(i,matrix);
   }
   if(rows.length)mesh.instanceMatrix.needsUpdate=true;
   return {actualR25NativeContactIDs:rows.map(a=>a.id),actualCurrentLandEllipseBounds:true,actualSourceWorldPositionOnly:true,actualVisibleBatchCount:rows.length?1:0,actualGroundContactTriangles:rows.length*2,actualExtraActorEntities:0,actualNativeAuthorityUnchanged:true,actualNoFakeMovementTrails:true,actualR32SoftwareDirectionalContactApproximation:softwareNoShadow,actualRealShadowPassClaim:false,actualCurrentLandConservativeShiftedEllipse:true,actualOriginalHardwareFootProfile:!softwareNoShadow,actualNoAddedContactDraws:true};
 }
 return {update,clear,dispose(){clear();if(mesh){mesh.removeFromParent();mesh.dispose();}g.dispose();mat.dispose();tex.dispose();}};
}
