from pathlib import Path
import sys,hashlib,subprocess,json
base,prior,out=map(Path,sys.argv[1:4])
H=lambda b:hashlib.sha256(b).hexdigest()
b=base.read_bytes();p=prior.read_bytes()
assert H(b)=='7d7f07d264eb7405dc07bb80d26cb15337561c3b5e0e2a8940674407eb7d5b6e'
assert H(p)=='a6eb11414012ce221f49e57cd210c91acb4d2b7fdb9059fb6e7c8ff312c99e81'
s=b.decode();v=p.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R("import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {texture,normalWorldGeometry,dot,vec3,float} from 'three/tsl';")
leaf=v[v.index('// Exact decoded alpha-visible'):v.index('const MAX=24')]
R('const MAX=24,CAP=MAX*3,',leaf+'const MAX=24,')
R('decoderBase,mapCount=4}){','decoderBase,mapCount=4,composition="prior-count"}){\n ck(["prior-count","mature-five-canopy"].includes(composition),"explicit count composition");const mature=composition==="mature-five-canopy", CAP=MAX*(mature?5:3);')
R('loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),proto=new Map();','loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),proto=new Map(),leafCache=new Map(),leafProof=[];')
R('const instance=new T.InstancedMesh(n.geometry,n.material,CAP);','if(mature)n.material=Array.isArray(n.material)?n.material.map(m=>portThinLeaf(m,leafCache,leafProof)):portThinLeaf(n.material,leafCache,leafProof);const instance=new T.InstancedMesh(n.geometry,n.material,CAP);')
R(' let session=null,seq=0,',' if(mature)ck(leafProof.length===3&&new Set(leafProof.map(p=>p.family)).size===3,"exact three original PBR leaf families");\n let session=null,seq=0,')
square=v[v.index(' function planCanopy('):v.index(' function append(')]
axial="function planAxialCanopy(row,t){\n const mask=authorizedMask(t,row.cells);if(mask.size!==19)return null;\n const start=(row.id*2654435761>>>0)%6,yr=(row.id*137)%12;\n // Dominant broad deciduous crown, four staggered understory conifers.\n // Distinct trunk roots, no new harvest entities or physical paths.\n const center=['beech','spruce','pine'][row.id%3],species=[center,'pine','spruce','pine','spruce'],heights=[center==='beech'?3.7:4.05,3.1,3.22,3.0,3.18];\n for(const dist of [.92,.83,.75])for(let j=0;j<6;j++)for(let k=0;k<12;k++){\n  const q=(start+j)%6,rot=(yr+k)%12,out=[];let ok=true;\n  for(let i=0;i<5;i++){\n   const ang=(q+[0,0,1,3,4][i])*Math.PI/3,ox=i?Math.cos(ang)*dist:0,oz=i?Math.sin(ang)*dist:0,yaw=(rot+i*3)*Math.PI/6;\n   const p=placement(species[i],heights[i],row.world[0]+ox,row.world[2]+oz,yaw,row.world[1]);\n   const aggregate=new T.Box3(new T.Vector3(...p.o.p[4][0]),new T.Vector3(...p.o.p[4][1])).applyMatrix4(p.M);\n   if(!aabbSupported(t,mask,[aggregate.min.x,aggregate.min.z],[aggregate.max.x,aggregate.max.z])){ok=false;break;}\n   for(const piece of p.o.pieces){const b=piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(p.M,piece.matrix));if(!aabbSupported(t,mask,[b.min.x,b.min.z],[b.max.x,b.max.z])){ok=false;break;}}\n   if(!ok)break;out.push(p);\n  }if(ok&&out.length===5)return out;\n }return null;\n}"
R(' function append(p){',square+'\n '+axial+'\n function append(p){')
R('let outOfView=0;for(const row','let outOfView=0;const plans=[];for(const row')
R('const p=s.terrain.hex?planAxial(row,s.terrain):plan(row,s.terrain);if(!p)throw Error(\'no full-mask mature tree layout\');for(const u of p)append(u);rendered.push(','''const ordinary=s.terrain.hex?planAxial(row,s.terrain):plan(row,s.terrain);if(!ordinary)throw Error('no full-mask mature tree layout');const proposed=mature?(s.terrain.hex?planAxialCanopy(row,s.terrain):planCanopy(row,s.terrain)):ordinary;if(!proposed)throw Error('no exact supported five-canopy layout; no fallback to unqualified candidate');plans.push({row,ordinary,proposed});}catch(e){held.push({id:row.id,error:String(e)})}
const total=plans.reduce((n,r)=>n+r.proposed.reduce((m,p)=>m+p.o.p[3],0),0),budgetFallback=mature&&total>180000;
for(const {row,ordinary,proposed} of plans){const p=budgetFallback?ordinary:proposed;for(const u of p)append(u);rendered.push(''')
R('}catch(e){held.push({id:row.id,error:String(e)})}for(const t of proto.values())','}for(const t of proto.values())')
R('last={status:held.length?', 'last={composition,matureFiveCanopy: mature&&!budgetFallback,proposed_source_triangles:total,budgetFallback,actualLeafThinDaylight:mature?leafProof:[],status:held.length?')
R('}ktx.dispose();}};', '}for(const m of leafCache.keys())m.dispose();ktx.dispose();}};')
assert 'plans.push' in s and 'planAxialCanopy' in s
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
