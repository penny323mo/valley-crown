/** Source-only partial renderer for exact current grass/artery cells.
 * Does not draw water, highlands, fog or any object. Never hide native
 * canvas and never treat this partial mesh as a playable frame. */
import {isDuelHDSourceFrame} from './duel-hd-frame-r61.mjs';
const need=(v,m)=>{if(!v)throw Error('R61 duel ground HOLD: '+m)};
export function buildDuelCurrentGround({T,frame,materials}){
 need(isDuelHDSourceFrame(frame)&&materials?.sourceOnly===true,'actual duel source and decoded materials');
 const ground=materials.ground;
 need(ground?.proof?.actualRuntimeDecoded&&ground?.proof?.actualExactByteIdentity,'exact decoded image proof');
 const names=['meadow_diff','earth_diff','meadow_normal','earth_normal'];
 need(ground.pins.length===4&&ground.pins.every((r,i)=>r.role===names[i]&&ground.textures[i]?.image?.width===r.width&&ground.textures[i]?.image?.height===r.height),'exact source map binding');
 const root=new T.Group();root.name='R61 exact current grass / artery only';
 const parts=[];
 try {
 for(const road of [false,true]){
  // A cell is included only if current grass. Never flatten actual highland
  // or water. Road is exact native RESERVED artery; this is a surface finish,
  // not evidence of real road width, wheel tracks or native atlas subcells.
  const cells=frame.cells.filter(x=>x.terrain===1&&x.reservedRoad===road);
  if(!cells.length)continue;
  const pos=new Float32Array(cells.length*18),uv=new Float32Array(cells.length*12),normal=new Float32Array(cells.length*18);
  const d=frame.identity.cellM/2;
  for(let i=0;i<cells.length;i++){
   const [x,_,z]=cells[i].world;
   const corners=[[-d,-d],[-d,d],[d,d],[-d,-d],[d,d],[d,-d]];
   for(let j=0;j<6;j++){
    const a=(i*6+j),[dx,dz]=corners[j];pos.set([x+dx,0,z+dz],a*3);normal.set([0,1,0],a*3);uv.set([(x+dx)/2,(z+dz)/2],a*2);
   }
  }
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.BufferAttribute(pos,3));geometry.setAttribute('normal',new T.BufferAttribute(normal,3));geometry.setAttribute('uv',new T.BufferAttribute(uv,2));
  const material=new T.MeshStandardMaterial({map:ground.textures[road?1:0],normalMap:ground.textures[road?3:2],roughness:1});
  const mesh=new T.Mesh(geometry,material);mesh.receiveShadow=true;root.add(mesh);parts.push({mesh,geometry,material,cells:cells.length,road});
 }
 }catch(e){for(const p of parts){p.geometry.dispose();p.material.dispose()}throw e}
 return {root,receipt:{sourceOnly:true,actualNativeMapWidth:197,session:frame.session,sequence:frame.sequence,sourceTextureDimensions:ground.pins.map(x=>[x.width,x.height]),sourceTextureSha256:ground.pins.map(x=>x.sha256),actualTextureObjectsBound:parts.every(p=>p.material.map===ground.textures[p.road?1:0]&&p.material.normalMap===ground.textures[p.road?3:2]),currentGrassCells:parts.reduce((n,p)=>n+p.cells,0),excludedWater:frame.cells.filter(c=>c.terrain===2).length,excludedHighland:frame.cells.filter(c=>c.terrain===3).length,actualRendered:false,canReplaceNative:false},dispose(){for(const p of parts){root.remove(p.mesh);p.geometry.dispose();p.material.dispose()}}};
}
