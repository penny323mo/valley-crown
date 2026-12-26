/** Original atmospheric foliage restricted to verified current ordinary grass. */
import * as T from 'three/webgpu';
const CAP=320,key=(x,z)=>`${x},${z}`,rnd=h=>((h>>>0)%100003)/100003,H=(x,z)=>((Math.imul(x,73856093)^Math.imul(z,19349663))>>>0),decoded=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
function geom(){const pos=[],cols=[],tri=[];
 // One original meadow carpet tile, spread across the cell rather than a
 // single circular tuft. Low, slim, tapered blades make connected stands.
 // Exact transformed vertices, not an oversized rotated box, gate support.
 const base=new T.Color(0x40532c),mid=new T.Color(0x637849),tip=new T.Color(0x9aa46c),straw=new T.Color(0xb0ad78);
 for(let i=0;i<15;i++){const a=i*2.399963229728653+.31,s=Math.sin(a),c=Math.cos(a),radial=.035+.208*Math.sqrt((i+1)/15),bx=s*radial,bz=c*radial;
  const lean=.04+.008*(i%4),h=.125+.034*(i%5),w=.023+.004*(i%3),n=pos.length/3;
  const p=(d,y,v)=>[bx+s*d+c*v,y,bz+c*d-s*v];
  for(const q of [p(0,.002,-w),p(0,.002,w),p(lean*.35,h*.55,-w*.43),p(lean*.35,h*.55,w*.43),p(lean,h,0)])pos.push(...q);
  for(const col of [base,base,mid,mid,i%5===0?straw:tip])cols.push(col.r,col.g,col.b);
  tri.push(n,n+1,n+2,n+1,n+3,n+2,n+2,n+3,n+4);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(cols,3));g.setIndex(tri);g.computeVertexNormals();g.computeBoundingBox();return g;}
function curr(t,x,z){const r=t.radius;if(Math.max(Math.abs(x),Math.abs(z))>=r)return false;const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&t.known[i]===1;}
function blockCells(s){const out=new Set();function around(c,n){if(!curr(s.terrain,...c))return;for(let z=-n;z<=n;z++)for(let x=-n;x<=n;x++)out.add(key(c[0]+x,c[1]+z));}for(const a of s.keeps)if(a.alive)around(a.cell,4);for(const a of s.stocks)if(a.left>0)around(a.cell,2);for(const a of s.flags)around(a.cell,2);for(const a of s.sites)if(curr(s.terrain,...a.cell))for(const c of a.footprint??[])out.add(key(...c));for(const a of s.settlement_authority?.rows??[])if(curr(s.terrain,...a.cell))for(const c of a.cells)out.add(key(...c));return out;}
export function createCurrentTufts({renderer,scene}){
 if(!renderer.backend?.isWebGLBackend&&!renderer.backend?.isWebGPUBackend)throw Error('actual Three backend');const g=geom(),mat=new T.MeshStandardMaterial({name:'VC_CURRENT_ONLY_WILD_GRASS_GEOMETRY',vertexColors:true,side:T.DoubleSide,roughness:.98,metalness:0}),mesh=new T.InstancedMesh(g,mat,CAP);mesh.count=0;mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=true;mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(mesh);let lastArt=null,lastFog=null,lastBlock=null,lastSession=null,last=null;
 return {update(s,terrainEvidence){if(!s?.active||s.terrain.hex||s.terrain.width!==257||s.terrain.radius!==128||Math.abs(s.terrain.cell_m-.85)>1e-6||terrainEvidence?.status!=='PRIVATE_LIVE_CURRENT_PBR_TERRAIN'){mesh.count=0;lastArt=null;return{status:'HOLD_CURRENT_TUFTS'};}const p=s.terrain_art_current,t=s.terrain;try{const block=blockCells(s),blockKey=[...block].sort().join('|');if(lastSession===s.session&&lastArt===p&&lastFog===t.current_b64&&lastBlock===blockKey&&last)return{...last,reused:true};lastSession=s.session;lastArt=p;lastFog=t.current_b64;lastBlock=blockKey;const [ox,oz]=p.origin,[w,h]=p.size,A=decoded(p.authority_b64),D=decoded(p.design_b64);if(A.length!==w*h*4||D.length!==A.length)throw Error('actual current crop');const list=[];let allowed=0;
  const road=(x,z)=>x>=0&&z>=0&&x<w&&z<h&&A[(z*w+x)*4]===255&&A[(z*w+x)*4+1]===255;
  for(let z=1;z<h-1;z++)for(let x=1;x<w-1;x++){const i=(z*w+x)*4,cx=ox+x,cz=oz+z;if(A[i]!==255||A[i+1]||A[i+2]||A[i+3]||!curr(t,cx,cz)||block.has(key(cx,cz)))continue;let interior=true;for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++)if(!curr(t,cx+dx,cz+dz))interior=false;if(!interior)continue;allowed++;const side=road(x-1,z)||road(x+1,z)||road(x,z-1)||road(x,z+1),score=rnd(H(cx,cz)),lush=D[i+2]/255;const m=t.cell_m,px=cx*m,pz=cz*m,qx=px*.7518+pz*.6594,qz=pz*.7518-px*.6594;
 const island=.5+.26*Math.sin(qx*.58+Math.sin(qz*.33)*1.9)+.16*Math.cos(qz*.52+Math.sin(qx*.21)*1.6)+.08*Math.sin((qx+qz)*.88);
 const density=island*.84+lush*.10+(1-D[i+3]/255)*.06;
 if(density<=.69+(score-.5)*.045)continue;
 list.push({cx,cz,side,score,density});}
  // Stable four-connected stands. Reject small isolated patches. Preserve
  // CAP=320 (same budget as exact old grass) and truncate only a connected
  // breadth-first prefix of an admitted stand if capacity becomes tight.
  list.sort((a,b)=>b.density-a.density||a.cz-b.cz||a.cx-b.cx);
  const remaining=new Map(list.map(c=>[key(c.cx,c.cz),c])),components=[];
  for(const start of list){const k=key(start.cx,start.cz);if(!remaining.has(k))continue;remaining.delete(k);const part=[start];
   for(let i=0;i<part.length;i++){const c=part[i];for(const [dx,dz] of [[-1,0],[0,-1],[1,0],[0,1]]){const n=key(c.cx+dx,c.cz+dz);if(remaining.has(n)){part.push(remaining.get(n));remaining.delete(n);}}}
   if(part.length>=4)components.push(part);
  }
  components.sort((a,b)=>b.length-a.length||b[0].density-a[0].density||a[0].cz-b[0].cz||a[0].cx-b[0].cx);
  const selected=[],actualComponentSizes=[];for(const part of components){const n=Math.min(part.length,CAP-selected.length);if(n<4)break;selected.push(...part.slice(0,n));actualComponentSizes.push(n);}
  mesh.count=0;let shoulder=0,maxY=0;const actualCells=[],positions=g.getAttribute('position'),point=new T.Vector3();
  for(const c of selected){const h=H(c.cx,c.cz),m=t.cell_m,dx=(rnd(h^0x918f1234)-.5)*.045,dz=(rnd(h^0x571abf34)-.5)*.045,scale=.86+rnd(h^0xff1234aa)*.13,yaw=rnd(h^0xc13fa9a9)*Math.PI*2;
   const p=new T.Vector3(c.cx*m+dx,.015,c.cz*m+dz),q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),yaw),M=new T.Matrix4().compose(p,q,new T.Vector3(scale,scale,scale)),box=new T.Box3();
   for(let i=0;i<positions.count;i++)box.expandByPoint(point.fromBufferAttribute(positions,i).applyMatrix4(M));
   if(box.min.x<c.cx*m-m*.5+1e-5||box.max.x>c.cx*m+m*.5-1e-5||box.min.z<c.cz*m-m*.5+1e-5||box.max.z>c.cz*m+m*.5-1e-5||box.max.y>.35)throw Error('actual connected stand vertex outside admitted current cell/height');
   maxY=Math.max(maxY,box.max.y);actualCells.push([c.cx,c.cz]);mesh.setMatrixAt(mesh.count++,M);if(c.side)shoulder++;
  }mesh.instanceMatrix.needsUpdate=true;last={status:'PRIVATE_ACTUAL_CURRENT_TUFTS',eligibleCells:allowed,actualTufts:mesh.count,actualShoulderTufts:shoulder,actualTriangles:mesh.count*45,actualCells,maxY,actualConnectedMeadow:true,actualComponentSizes,actualUnplantedEligible:allowed-mesh.count,drawBatches:mesh.count?1:0,allGeometryWithinOwnCurrentCell:true,authoritativeTerrainUnchanged:true,noGameplayObjects:true,noHiddenData:true};return last;}catch(e){mesh.count=0;lastArt=null;return{status:'HOLD_CURRENT_TUFTS',error:String(e)};}},hide(){mesh.count=0;lastArt=null;},dispose(){mesh.removeFromParent();mesh.dispose();g.dispose();mat.dispose();}};
}
