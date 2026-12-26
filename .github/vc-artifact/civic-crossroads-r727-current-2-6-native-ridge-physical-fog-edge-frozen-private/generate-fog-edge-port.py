from pathlib import Path
import sys,hashlib
p,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=p.read_bytes();assert H(b)=='c7601e060e4a978728127c68c2ca0e5fb32ec57a851be9c78315ffa1f06ac4bf';s=b.decode()
a="import {actualTerrain,cellIndex,physicalCenter,cellPolygon} from './actual-topology.mjs';"
assert s.count(a)==1;s=s.replace(a,a+"\nimport {splitCurrentRidgeForPhysicalFog,configureRidgePhysicalEdgeMaterial} from './current-native-ridge-physical-fog-edge.mjs';")
i=s.index('export async function createActualNativeRidge(')
s=s[:i]+"""export async function createActualNativeRidge({renderer,scene,mapCount,assetBase,preparedSnapshot=null}){
 check(renderer.backend?.isWebGPUBackend===true,'real WebGPU only');const maps=await Promise.all(Object.values(pins).map(p=>tex(assetBase,p)));const material=authoredMaterial(...maps),edgeMaterial=configureRidgePhysicalEdgeMaterial(authoredMaterial(...maps));let meshes=[];let prepared=preparedSnapshot?await actualNativeRidgeGeometry(preparedSnapshot,mapCount):null;
 function hide(){for(const mesh of meshes){scene.remove(mesh);mesh.geometry.dispose();}meshes=[];}
 function add(g,m,order){if(g.index.count){const mesh=new T.Mesh(g,m);mesh.castShadow=false;mesh.receiveShadow=true;mesh.raycast=()=>{};mesh.renderOrder=order;scene.add(mesh);meshes.push(mesh);}else g.dispose();}
 return{mountPrepared(s){check(prepared&&preparedSnapshot&&s.session===preparedSnapshot.session&&s.tick===preparedSnapshot.tick&&s.sequence===preparedSnapshot.sequence&&s.native_ridge_art_current.row_sha256===preparedSnapshot.native_ridge_art_current.row_sha256,'exact frozen stage only');hide();const a=prepared;prepared=null;const split=splitCurrentRidgeForPhysicalFog(s,mapCount,a);add(split.solidGeometry,material,0);add(split.edgeGeometry,edgeMaterial,101);a.geometry.dispose();return {status:'PRIVATE_ACTUAL_CURRENT_NATIVE_RIDGE',...a.proof,physicalFogEdge:split.proof};},hide,dispose(){hide();prepared?.geometry.dispose();prepared=null;material.dispose();edgeMaterial.dispose();maps.forEach(x=>x.dispose());}};
}
"""
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
