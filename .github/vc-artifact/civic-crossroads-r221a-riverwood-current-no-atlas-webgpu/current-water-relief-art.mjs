/** Explicit opt-in Three art only; consumes current native terrain authority.
 * Water occupies the existing actual code2 triangle group. Relief only in
 * actual current code3 blocked cells. It never derives or edits gameplay map,
 * collision, fog or hidden water. No unknown cell is materialized.
 */
import * as T from 'three/webgpu';
import {attribute,positionWorld,uniform,vec2,vec3,float,sin,cos,mix,smoothstep,color,normalMap} from 'three/tsl';
import {actualTerrain,cellIndex,cellPolygon,physicalCenter} from './actual-topology.mjs';
const CAP=1.75,EPS=1e-7;
const check=(p,m)=>{if(!p)throw Error('HOLD_CURRENT_RIVERWOOD_ART '+m);};
function code(t,q,r){const i=cellIndex(t,q,r);return i>=0&&t.current[i]&&t.explored[i]?t.known[i]:0;}
function segment(p,a,b){const x=b[0]-a[0],z=b[1]-a[1],k=Math.max(0,Math.min(1,((p[0]-a[0])*x+(p[1]-a[1])*z)/(x*x+z*z)));return Math.hypot(p[0]-a[0]-k*x,p[1]-a[1]-k*z);}
function polygonDistance(p,poly){let d=CAP;for(let i=0;i<poly.length;i++)d=Math.min(d,segment(p,poly[i],poly[(i+1)%poly.length]));return d;}
const around=(t,q,r,ring,fn)=>{for(let dr=-ring;dr<=ring;dr++)for(let dq=-ring;dq<=ring;dq++){if(t.hex&&Math.abs(dq+dr)>ring)continue;fn(q+dq,r+dr);}};
export function currentBankDistances(t,data){
 check(data.position.length/3===data.vcCell.length/2,'exact authoritative per-cell topology');
 const out=new Float32Array(data.position.length/3);out.fill(CAP);
 let waterVertices=0,bankVertices=0;const cache=new Map();
 for(let j=0;j<out.length;j++){
  const q=data.vcCell[j*2],r=data.vcCell[j*2+1];if(code(t,q,r)!==2)continue;
  const p=[data.position[j*3],data.position[j*3+2]],key=p.map(v=>Math.round(v*1e5)).join(',');
  let d=cache.get(key);
  if(d===undefined){d=CAP;around(t,q,r,4,(x,z)=>{const k=code(t,x,z);if(k!==1&&k!==3)return;d=Math.min(d,polygonDistance(p,cellPolygon(t,x,z)));});cache.set(key,d);}
  out[j]=d;waterVertices++;if(d<.24)bankVertices++;
 }
 return {attribute:out,currentWaterVertices:waterVertices,actualCurrentBankVertices:bankVertices,noUnknownBankGeometry:true};
}
function shadeHeight(p){return .40+.18*Math.sin(p[0]*.35+p[1]*.11)+.13*Math.cos(p[1]*.29-p[0]*.13);}
function reliefHeightAtRing(t,q,r,p){
 // A ring vertex at a current/unknown/non-relief rim is kept flush; only
 // shared interiors of fully current actual highland may rise. No hidden
 // environmental height data is exported or inferred.
 let touchesOther=false;
 around(t,q,r,1,(x,z)=>{
  if(x===q&&z===r)return;
  const k=cellIndex(t,x,z);
  if(k<0){touchesOther=true;return;}
  const poly=cellPolygon(t,x,z);
  if(polygonDistance(p,poly)<=1e-5&&code(t,x,z)!==3)touchesOther=true;
 });
 return touchesOther ? .006 : Math.max(.12,shadeHeight(p));
}
export function currentReliefGeometry(t){
 const pos=[],uv=[],idx=[];let cells=0,triangles=0;
 for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
  if(code(t,q,r)!==3)continue;
  const poly=cellPolygon(t,q,r),center=physicalCenter(t,q,r),o=pos.length/3;
  pos.push(center[0],Math.max(.28,shadeHeight(center)),center[1]);uv.push(center[0]*.54,center[1]*.54);
  for(const p of poly){pos.push(p[0],reliefHeightAtRing(t,q,r,p),p[1]);uv.push(p[0]*.54,p[1]*.54);}
  for(let k=0;k<poly.length;k++){idx.push(o,o+1+k,o+1+(k+1)%poly.length);triangles++;}
  cells++;
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
 return {geometry:g,actualCurrentReliefCells:cells,triangles,noHiddenRelief:true,logicalHeightUnchanged:true};
}
export function createCurrentRiverwoodWaterRelief({renderer,scene,earthTexture}){
 check(renderer.backend?.isWebGPUBackend||renderer.backend?.isWebGLBackend,'real Three backend');check(earthTexture?.isTexture,'actual licensed terrain texture');
 const phase=uniform(0),P=positionWorld.xz,bank=attribute('vcWaterBank','float');
 const f=P.x.mul(8.2).add(P.y.mul(3.3)).add(phase.mul(.64)),g=P.x.mul(-3.5).add(P.y.mul(11.4)).add(phase.mul(-.5)),h=P.x.mul(2.7).add(P.y.mul(1.1)).add(phase.mul(.2));
 const rip=sin(f).mul(.16).add(sin(g).mul(.10)).add(sin(h).mul(.09)),dx=cos(f).mul(.09).sub(cos(g).mul(.045)),dy=cos(f).mul(.05).add(cos(g).mul(.10));
 const shallow=color(new T.Color().setRGB(.26,.42,.39,T.SRGBColorSpace)),deep=color(new T.Color().setRGB(.10,.27,.32,T.SRGBColorSpace)),edge=smoothstep(.05,1.25,bank);
 const tone=mix(shallow,deep,edge).mul(float(1).add(rip.mul(.58)));
 const water=new T.MeshStandardNodeMaterial({name:'VC_R214_CURRENT_AUTHORITY_WATER',side:T.DoubleSide});
 water.colorNode=tone;water.normalNode=normalMap(vec3(float(.5).add(dx),float(.5).add(dy),float(1)),vec2(.75,.75));water.roughnessNode=mix(float(.48),float(.25),edge);water.metalnessNode=float(.0);
 const reliefMat=new T.MeshStandardMaterial({name:'VC_R214_CURRENT_AUTHORITY_RELIEF',map:earthTexture,color:0x96917b,roughness:.94,metalness:0,side:T.DoubleSide});
 const mesh=new T.Mesh(new T.BufferGeometry(),reliefMat);mesh.receiveShadow=true;mesh.castShadow=true;scene.add(mesh);mesh.visible=false;
 let evidence=null,last=null;
 return {water,update(snapshot,count,data,terrainGeometry){
  const t=actualTerrain(snapshot,count);const key=t.current_b64+'|'+t.explored_b64+'|'+t.known_terrain_b64;
  if(last===key&&terrainGeometry.hasAttribute('vcWaterBank'))return evidence;
  const b=currentBankDistances(t,data),r=currentReliefGeometry(t);terrainGeometry.setAttribute('vcWaterBank',new T.BufferAttribute(b.attribute,1));
  mesh.geometry.dispose();mesh.geometry=r.geometry;mesh.visible=r.actualCurrentReliefCells>0;last=key;
  evidence={status:'PRIVATE_CURRENT_RIVERWOOD_ART',actualSession:snapshot.session,actualSequence:snapshot.sequence,currentWaterVertices:b.currentWaterVertices,actualCurrentBankVertices:b.actualCurrentBankVertices,actualCurrentReliefCells:r.actualCurrentReliefCells,actualReliefTriangles:r.triangles,noHiddenTerrainArt:true,logicalMapUnchanged:true,actualBackend:renderer.backend.isWebGPUBackend?'webgpu':'webgl2'};return evidence;
 },frame(seconds){check(Number.isFinite(seconds),'finite presentation clock');phase.value=seconds;},hide(){mesh.visible=false;last=null;},dispose(){scene.remove(mesh);mesh.geometry.dispose();reliefMat.dispose();water.dispose();}};
}
