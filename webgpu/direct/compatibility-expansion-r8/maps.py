"""R8 source-only native square/axial terrain art projection adapter.

This is an actual shader-material source path, guarded by explicit opt-in and
complete R190 wire validation. R8 battle launch remains 4P only. No host,
native lease, title, actor, fog or physical map eligibility is changed.
"""
from pathlib import Path
MODULE='runtime/compatibility-native-terrain-projection-r8.mjs'
JS=r'''
/** R190 bounded current terrain art: source-only renderer adapter for future
 * 2P square and 6P true axial games. The exact cell attribute belongs to each
 * physical terrain triangle; do not infer cell ownership from rounded X/Z.
 * Old 4P renderer keeps its original material chart. No public admission. */
import {positionWorld,attribute,uniform,vec2,float,step,mix,clamp,floor,textureLoad,ivec2} from 'three/tsl';
import {exactMapCount,validateNativeGroundArt} from './compatibility-native-ground-r7.mjs';
import {fractionalCell} from './actual-topology.mjs';
const SIZE=112,validCount=n=>n===2||n===4||n===6;
const must=(v,m)=>{if(!v)throw Error('HOLD actual terrain projection: '+m);};
// CPU mirror for source contract tests only; not presented as GPU evidence.
export function actualCropAddress(t,origin,extent,c,world){
 const [q,r]=fractionalCell(t,...world),owner=[c[0]-origin[0],c[1]-origin[1]],f=[q-c[0]+.5,r-c[1]+.5];
 const present=owner.every((v,i)=>Number.isSafeInteger(v)&&v>=0&&v<extent[i]);
 const represented=f.every(v=>v>=0&&v<1);
 if(!present)return null;
 const detail=owner.map((x,i)=>3*x+Math.min(2,Math.max(0,Math.floor(3*f[i]))));
 return {owner,detail,represented,chart:f,readsDetail:represented};
}
export function createNativeTopologyProjection(T,{origin,extent,design,auth,road,court}){
 const hex=uniform(0),enabled=uniform(0);
 const cell=attribute('vcCell','vec2');
 const owner=cell.sub(origin),P=positionWorld.xz;
 // Actual .85m native basis: x=.85*(q+.5r), z=.85*sqrt(3)/2*r.
 const r=P.y.div(mix(.85,.85*Math.sqrt(3)/2,hex));
 const q=P.x.div(.85).sub(r.mul(.5).mul(hex));
 const frac=vec2(q,r).sub(cell).add(.5);
 const bounds=step(0,owner.x).mul(step(owner.x,extent.x.sub(1))).mul(step(0,owner.y)).mul(step(owner.y,extent.y.sub(1))).mul(enabled);
 // Nearest authority and design samples from the exact native owner. Bounds
 // gate all values; clamp protects textureLoad from illegal GPU coordinates.
 const ownedTex=ivec2(clamp(owner,0,SIZE-1));
 const A=textureLoad(auth,ownedTex,0).mul(bounds),D=textureLoad(design,ownedTex,0).mul(bounds);
 // 3x3 source image uses an inscribed axial chart. True hex corners can
 // extend outside this chart; those areas get base terrain without invented
 // road/paid/gate material. Source validation also rejects all samples
 // outside native strict physical interior plus forbidden gate 2x2 groups.
 const chart=step(0,frac.x).mul(step(frac.x,.999999)).mul(step(0,frac.y)).mul(step(frac.y,.999999));
 const sub=clamp(floor(frac.mul(3)),0,2);
 const detailTex=ivec2(clamp(owner.mul(3).add(sub),0,SIZE*3-1));
 const R=textureLoad(road,detailTex,0).mul(chart).mul(bounds),C=textureLoad(court,detailTex,0).mul(chart).mul(bounds);
 const local=owner.add(clamp(frac,0,.999999)),uv=local.div(SIZE);
 return {local,uv,A,D,R,C,bounds,
  update(s){enabled.value=0;const n=exactMapCount(s);must(validCount(n),'exact map count');const receipt=validateNativeGroundArt(s,n);hex.value=receipt.hex?1:0;enabled.value=1;return {...receipt,exactTriangleCellAttribute:true,nextOwnerSamplesForbidden:true,physicalAxialInverseBasis:receipt.hex,unrepresentedHexCornersNativeBaseOnly:true,artSourceOnly:true,rendererQualified:false};},
  clear(){enabled.value=0;}};
}
'''
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R8 native terrain exact anchor '+a[:100])
 return s.replace(a,b,1)
def transform_terrain(s):
 s=once(s,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {createNativeTopologyProjection} from './compatibility-native-terrain-projection-r8.mjs';\nimport {validateNativeGroundArt,exactMapCount} from './compatibility-native-ground-r7.mjs';")
 s=once(s,'function validated(s){','function validated(s,candidateTopologyPort=false){')
 s=once(s," if(!s.active||s.seat!==0||s.lineage!==3||t.hex||t.width!==257||t.radius!==128||Math.abs(t.cell_m-.85)>1e-6||p?.schema!=='vc-current-terrain-art/1'||!p.eligible||p.source_shader_sha!==SOURCE||!p.gate_downsample_2x2_within_current_cell)throw Error('HOLD exact current art authority unavailable');",
""" if(candidateTopologyPort){
  const receipt=validateNativeGroundArt(s,exactMapCount(s)),[ox,oz,w,h]=receipt.crop;
  return {ox,oz,w,h,d:decoded(p.design_b64),a:decoded(p.authority_b64),r:decoded(p.road_b64),c:decoded(p.court_b64),counts:receipt.counts,noncurrent:w*h-receipt.counts[0]};
 }
 if(!s.active||s.seat!==0||s.lineage!==3||t.hex||t.width!==257||t.radius!==128||Math.abs(t.cell_m-.85)>1e-6||p?.schema!=='vc-current-terrain-art/1'||!p.eligible||p.source_shader_sha!==SOURCE||!p.gate_downsample_2x2_within_current_cell)throw Error('HOLD exact current art authority unavailable');""")
 s=once(s,'privateActualWoodlandFloorSource=null}){','privateActualWoodlandFloorSource=null,candidateTopologyPort=false}){\n if(typeof candidateTopologyPort!=="boolean"||candidateTopologyPort&&(candidateArchitectureContact||candidateNaturalCurrentMeadow||privateActualWoodlandFloorSource))throw Error("HOLD native topology source-only: architecture contact, woodland and alternate land material remain 4P qualified only");')
 s=once(s,' const P=positionWorld.xz,local=P.div(.85).sub(origin).add(.5),uv=local.div(N),A=texture(auth,uv),D=texture(design,uv),R=texture(road,uv),C=texture(court,uv);',
""" const topologyPort=candidateTopologyPort?createNativeTopologyProjection(T,{origin,extent,design,auth,road,court}):null;
 const P=positionWorld.xz,local=topologyPort?.local??P.div(.85).sub(origin).add(.5),uv=topologyPort?.uv??local.div(N),A=topologyPort?.A??texture(auth,uv),D=topologyPort?.D??texture(design,uv),R=topologyPort?.R??texture(road,uv),C=topologyPort?.C??texture(court,uv);""")
 s=once(s,'const bounds=step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=',
 'const bounds=topologyPort?.bounds??step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=')
 s=once(s,' const xSlope=sampleHeight(uv.add(vec2(dUV,0))).sub(sampleHeight(uv.sub(vec2(dUV,0)))).mul(3/(2*.85));\n const zSlope=sampleHeight(uv.add(vec2(0,dUV))).sub(sampleHeight(uv.sub(vec2(0,dUV)))).mul(3/(2*.85));',
""" // Port must not sample another cell's slope; the existing underlying
 // licensed normal map provides relief until native axial derivatives qualify.
 const xSlope=topologyPort?float(0):sampleHeight(uv.add(vec2(dUV,0))).sub(sampleHeight(uv.sub(vec2(dUV,0)))).mul(3/(2*.85));
 const zSlope=topologyPort?float(0):sampleHeight(uv.add(vec2(0,dUV))).sub(sampleHeight(uv.sub(vec2(0,dUV)))).mul(3/(2*.85));""")
 s=once(s,'const q=reuse?lastValidated:validated(s);currentValidated=q;',
 'const q=reuse?lastValidated:validated(s,candidateTopologyPort);currentValidated=q;\n   const topologyReceipt=topologyPort?.update(s)??null;')
 s=once(s,"return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',current:q.counts[0]",
 "return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',...(topologyReceipt?{actualNativeTopologySourcePort:topologyReceipt}:{}),current:q.counts[0]")
 s=once(s,"}catch(e){active.value=0;lastArt=null;","}catch(e){active.value=0;topologyPort?.clear();lastArt=null;")
 s=once(s,"dispose(){active.value=0;woodland?.dispose();","dispose(){active.value=0;topologyPort?.clear();woodland?.dispose();")
 return s
def overlay(p):
 p=Path(p)
 for f in ['runtime/actual-topology.mjs','runtime/compatibility-native-ground-r7.mjs']:
  if not (p/f).is_file():raise ValueError('missing exact source '+f)
 return {MODULE:JS.encode()}
