/** Actual current six-player decorative pasture/woodland-edge tufts.
 * Authored physical blade geometry, genuine existing original 2K meadow
 * diffuse as pigment (not an invented or upscaled foliage photograph).
 * One shared instanced draw batch, never a native entity or collision.
 * No hidden/unknown, road, water, ridge, current native static support.
 */
import {cellIndex,physicalCenter,fractionalCell} from './actual-topology.mjs';
import {current} from './compatibility-parallel-authority-r46.mjs';
export const PROFILE='vc-r78-six-current-meadow-instances/1';
const DIFF_SHA='8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113';
const CAP=384,BLADES=8,TRIANGLES=BLADES*3,HEX_NEAR=[[1,0],[0,1],[-1,1],[-1,0],[0,-1],[1,-1]];
const clamp=x=>Math.max(0,Math.min(1,x)),hash=(q,r,s)=>{let n=Math.imul(q,0x45d9f3b)^Math.imul(r,0x119de1f3)^Math.imul(s,0x27d4eb2d);n=Math.imul(n^(n>>>16),0x85ebca6b);return ((n^(n>>>13))>>>0)/4294967295;};
const equal=(a,b)=>a?.length===b?.length&&a.every((x,i)=>x===b[i]);
const ring=n=>{const a=[];for(let r=-n;r<=n;r++)for(let q=-n;q<=n;q++)if(Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=n)a.push([q,r]);return a;};
const RING1=ring(1),RING2=ring(2),RING3=ring(3),RING4=ring(4),RING5=ring(5);
function verifiedMeadow(set){
 const p=set?.pins?.[0],m=set?.textures?.[0],e=set?.proof;
 return !!e&&e.profile==='vc-r54-real-cc0-photo-hd/1'&&e.preset==='full'&&e.kind==='ground'&&e.actualRuntimeDecoded===true&&e.actualExactByteIdentity===true&&e.actualSourceDimensionsVerified===true&&e.higherResolutionMapSourceNotUpscaled===true&&p?.role==='meadow_diff'&&p.sha256===DIFF_SHA&&p.officialSha256===DIFF_SHA&&p.derived===false&&p.width===2048&&p.height===2048&&p.license==='CC0 1.0'&&m?.image?.width===2048&&m.image.height===2048&&m.isTexture===true;
}
function buildGeometry(T){
 const pos=[],col=[],uv=[],idx=[];
 // Narrow tapered blades (not rectangular texture quads). Deliberately
 // irregular widths/yaws, bending tips, base dark and tips sunlit.
 const base=new T.Color(0x53613a),middle=new T.Color(0x849256),tip=new T.Color(0xb5b777);
 for(let i=0;i<BLADES;i++){
  const angle=i*2.3999632297+.17,s=Math.sin(angle),c=Math.cos(angle);
  const radial=.024+.005*(i%4),height=.16+.016*(i%5),width=.022+.004*(i%3),bend=.053+.009*(i%3),bx=s*radial,bz=c*radial;
  const p=(d,y,u)=>[bx+s*d+c*u,y,bz+c*d-s*u],n=pos.length/3;
  for(const v of [p(0,.002,-width),p(0,.002,width),p(bend*.36,height*.52,-width*.48),p(bend*.36,height*.52,width*.48),p(bend,height,0)])pos.push(...v);
  for(const v of [base,base,middle,middle,tip])col.push(v.r,v.g,v.b);
  // Each physical blade samples a distinct small area of the genuine
  // 2K source; no tiny authored fake leaf raster and no alpha billboard.
  const u=.11+i*.089,v=.18+(i%3)*.146;uv.push(u,v,u+.018,v,u,v+.042,u+.013,v+.042,u+.006,v+.070);
  idx.push(n,n+1,n+2,n+1,n+3,n+2,n+2,n+3,n+4);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 // Radius bound covers every real blade vertex. Uniform scale and rotation
 // plus deterministic offset later must stay inside own native hex apothem.
 let radius=0,maxY=0;for(let i=0;i<pos.length;i+=3){radius=Math.max(radius,Math.hypot(pos[i],pos[i+2]));maxY=Math.max(maxY,pos[i+1]);}
 if(radius>.16||maxY>.25)throw Error('R78 tuft geometry bounds');
 return {g,radius,maxY};
}
const plain=(t,q,r)=>{const i=cellIndex(t,q,r);return i>=0&&t.current[i]&&t.explored[i]&&t.known[i]===1?i:-1;};
function dot(a,b){return a.reduce((s,v,i)=>s+v*b[i],0);}
function cameraBasis(v){
 const [,,w,h]=v.logical_rect,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),ww=hh*w/h;
 const toGround=(u,z)=>{const o=v.position.map((p,i)=>p+u*ww*.5*v.basis[0][i]+z*hh*.5*v.basis[1][i]),d=v.basis[2];if(Math.abs(d[1])<1e-7)return null;const t=o[1]/d[1];return Number.isFinite(t)&&t>=v.near&&t<=v.far?[o[0]-d[0]*t,o[2]-d[2]*t]:null;};
 const onScreen=(x,z)=>{const d=[x-v.position[0],-v.position[1],z-v.position[2]];return Math.abs(dot(v.basis[0],d)/(ww*.5))<=1.012&&Math.abs(dot(v.basis[1],d)/(hh*.5))<=1.012;};
 return {corners:[[-1,-1],[-1,1],[1,-1],[1,1]].map(p=>toGround(...p)),onScreen};
}
const maskKey=(q,r)=>q+','+r;
function exclusion(a,rend){
 const t=a.terrain,occupied=new Set(),woodEdge=new Set(),stable=[];
 for(const kind of ['keeps','stocks','sites','flags'])for(const row of a.rows[kind]??[]){
  if(kind==='keeps'&&row.alive!==true||kind==='stocks'&&row.left<=0)continue;
  const id=kind.slice(0,-1)+':'+row.id,cells=a.masks.get(id),verifiedWood=kind==='stocks'&&row.kind===1&&cells?.length&&cells.every(c=>current(t,c))&&rend.some(r=>r.id===id&&r.stockFit?.ok===true);
  // For any native current static with absent fit, conservatively keep the
  // neighboring decorative area clear; never infer that radius as gameplay.
  if(cells?.length){
   const halo=kind==='keeps'||kind==='sites'?RING1:[[0,0]];
   for(const [q,r] of cells)for(const [dq,dr] of halo)occupied.add(maskKey(q+dq,r+dr));
   if(verifiedWood)for(const [q,r] of cells)for(const [dq,dr] of RING2)woodEdge.add(maskKey(q+dq,r+dr));
  }else{
   const halo=kind==='keeps'?RING5:kind==='sites'?RING4:kind==='stocks'?RING3:RING2;
   for(const [dq,dr] of halo)occupied.add(maskKey(row.cell[0]+dq,row.cell[1]+dr));
  }
  stable.push([id,kind,verifiedWood?true:false,cells??row.cell]);
 }
 return {occupied,woodEdge,signature:JSON.stringify(stable)};
}
function disabled(reason){return {profile:PROFILE,status:'held',reason,actualTufts:0,actualTriangles:0,drawBatches:0,nativeMutation:false};}
export function createSixEnvironmentTufts(T,{scene,hdGround}){
 if(!verifiedMeadow(hdGround))return {update(){return disabled('exact original 2K meadow not decoded; no low-res substitute');},clear(){},dispose(){}};
 const {g,radius,maxY}=buildGeometry(T);
 const map=hdGround.textures[0],material=new T.MeshStandardMaterial({name:'VC_R78_CURRENT_MEADOW_BLADE_GEOMETRY',map,vertexColors:true,side:T.DoubleSide,roughness:.98,metalness:0});
 const mesh=new T.InstancedMesh(g,material,CAP);mesh.name='VC_R78_DECORATIVE_CURRENT_PASTURE_ONLY';mesh.count=0;mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=true;
 mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(mesh);
 const M=new T.Matrix4(),P=new T.Vector3(),Q=new T.Quaternion(),S=new T.Vector3(),axis=new T.Vector3(0,1,0),color=new T.Color();
 let cache=null,last=null;
 function clear(){mesh.count=0;cache=null;last=null;}
 function update(a,rend){
  try{
   const t=a.terrain;if(!a.active||a.proof?.profile!=='vc-r46-parallel-fronts-six/1'||a.proof?.currentOnlyEntities!==true||a.proof?.nativeMutation!==false||!t.hex||t.radius!==168||t.width!==337||Math.abs(t.cell_m-.85)>1e-6){clear();return disabled('exact current six authority unavailable');}
   const ex=exclusion(a,rend),v=a.view,camKey=JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]),key=[a.session,t.current_b64,t.explored_b64,t.known_terrain_b64,a.road.b64,ex.signature,camKey];
   if(last&&equal(cache,key))return {...last,reused:true};
   clear();cache=key;
   const camera=cameraBasis(v);if(camera.corners.some(x=>!x))return disabled('ground viewport intersection held');
   const cells=camera.corners.map(([x,z])=>fractionalCell(t,x,z));
   const loQ=Math.max(-t.radius+1,Math.floor(Math.min(...cells.map(x=>x[0])))-2),hiQ=Math.min(t.radius-1,Math.ceil(Math.max(...cells.map(x=>x[0])))+2),loR=Math.max(-t.radius+1,Math.floor(Math.min(...cells.map(x=>x[1])))-2),hiR=Math.min(t.radius-1,Math.ceil(Math.max(...cells.map(x=>x[1])))+2);
   if((hiQ-loQ+1)*(hiR-loR+1)>30000)return disabled('bounded tactical viewport candidate budget');
   const list=[];let eligible=0;
   for(let r=loR;r<=hiR;r++)for(let q=loQ;q<=hiQ;q++){
    const i=plain(t,q,r),cell=maskKey(q,r);if(i<0||a.road.bytes[i]!==0||ex.occupied.has(cell))continue;
    // Never blade geometry at unknown/fog boundary, water or ridge. Exact
    // current plain six-neighbor safety ensures full conservative support.
    if(!HEX_NEAR.every(([dq,dr])=>plain(t,q+dq,r+dr)>=0))continue;
    const [X,Z]=physicalCenter(t,q,r);if(!camera.onScreen(X,Z))continue;
    eligible++;
    const forest=ex.woodEdge.has(cell),verge=HEX_NEAR.some(([dq,dr])=>{const j=plain(t,q+dq,r+dr);return j>=0&&a.road.bytes[j]===1;});
    const patch=hash(Math.floor(q/4),Math.floor(r/4),78),pick=hash(q,r,79),chance=forest?.58:verge?.37:.035+.20*clamp((patch-.30)/.70);
    if(pick>=chance)continue;
    // Keep clusters, not uniform coverage. Same world positions across
    // snapshot and comparison; center culling, bounded rank only.
    list.push({q,r,X,Z,forest,verge,rank:pick/(chance||1)-(forest?.30:verge?.13:0)});
   }
   list.sort((a,b)=>a.rank-b.rank||a.r-b.r||a.q-b.q);
   let forestCount=0,vergeCount=0,maxH=0,clearance=Infinity;
   for(const p of list.slice(0,CAP)){
    const scale=.82+.40*hash(p.q,p.r,81),offsetX=(hash(p.q,p.r,82)-.5)*.12,offsetZ=(hash(p.q,p.r,83)-.5)*.12,offset=Math.hypot(offsetX,offsetZ),margin=t.cell_m*.5-(radius*scale+offset);
    if(margin<.01)continue;
    clearance=Math.min(clearance,margin);maxH=Math.max(maxH,maxY*scale+.01);
    P.set(p.X+offsetX,.008,p.Z+offsetZ);Q.setFromAxisAngle(axis,hash(p.q,p.r,84)*Math.PI*2);S.setScalar(scale);M.compose(P,Q,S);
    mesh.setMatrixAt(mesh.count,M);const grade=.77+.23*hash(p.q,p.r,85);
    color.setRGB(grade*(p.verge?1.08:.98),grade,grade*(p.forest?.90:1));mesh.setColorAt(mesh.count,color);mesh.count++;
    if(p.forest)forestCount++;if(p.verge)vergeCount++;
   }
   mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
   last={profile:PROFILE,status:mesh.count?'actual-current-decorative-meadow-bound':'no-visible-safe-current-tufts',session:a.session,eligibleCells:eligible,actualTufts:mesh.count,actualForestEdgeTufts:forestCount,actualRoadVergeTufts:vergeCount,actualTriangles:mesh.count*TRIANGLES,maxTriangles:CAP*TRIANGLES,drawBatches:mesh.count?1:0,additionalTextureObjects:0,additionalTransferBytes:0,sharedOriginalDiffuseSHA:DIFF_SHA,actualSharedOriginalTextureIdentity:material.map===map&&map.image.width===2048&&map.image.height===2048,bladeGeometryAuthored:true,maximumActualHeightM:maxH,minCurrentHexClearanceM:mesh.count?clearance:null,actualCurrentPlainNonRoadOutsideStaticMasks:true,actualStableWorldHash:true,collision:false,nativeMutation:false,physicalPerformanceUnmeasured:true,actualVisualImprovementUnverified:true};
   return last;
  }catch(e){clear();return disabled(String(e));}
 }
 return {update,clear,dispose(){clear();mesh.removeFromParent();mesh.dispose();g.dispose();material.dispose();/* original 2K map owned by ground */}};
}
