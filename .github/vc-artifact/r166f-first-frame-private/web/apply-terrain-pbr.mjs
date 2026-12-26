// Source-only Three/WebGPU adapter. No renderer constructed here. Call only
// after actual export + bake receipts validate and actual renderer.isWebGPURenderer.
// The atlas is immutable current-view QA data. Do not reuse for live gameplay.
import * as THREE from 'three/webgpu';
async function verifiedTexture(base,row,color,nearest=false){
  const response=await fetch(new URL(row.file,base));if(!response.ok)throw Error(`texture ${row.file} unavailable`);
  const data=await response.arrayBuffer();if(data.byteLength!==row.bytes)throw Error(`texture length ${row.file}`);
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');if(hash!==row.sha256)throw Error(`texture hash ${row.file}`);
  const url=URL.createObjectURL(new Blob([data],{type:'image/png'}));try{
    const tex=await new THREE.TextureLoader().loadAsync(url);tex.colorSpace=color?THREE.SRGBColorSpace:THREE.NoColorSpace;tex.flipY=false;tex.wrapS=tex.wrapT=THREE.ClampToEdgeWrapping;tex.minFilter=nearest?THREE.NearestFilter:THREE.LinearMipmapLinearFilter;tex.magFilter=nearest?THREE.NearestFilter:THREE.LinearFilter;tex.generateMipmaps=!nearest;tex.channel=0;tex.needsUpdate=true;return tex;
  }finally{URL.revokeObjectURL(url)}
}
export async function applyActualTerrainPbr({scene,sceneManifest,atlasManifest,atlasBase,renderer,allowWebGLDiagnostic=false}){
  if(!renderer?.isWebGPURenderer||(renderer.backend?.isWebGPUBackend!==true&&!(allowWebGLDiagnostic&&renderer.backend?.isWebGLBackend===true)))throw Error('Actual initialized WebGPU or explicitly requested Three WebGL2 diagnostic required');
  if(atlasManifest.schema!=='vc-current-visible-terrain-pbr-atlas-v1'||atlasManifest.source_scene_sha!==sceneManifest.scene_sha256||atlasManifest.exact_source_current_authority_sha256!==sceneManifest.current_sight_sha||!atlasManifest.exact_no_road_exterior||!atlasManifest.exact_unknown_neutral)throw Error('Unqualified atlas or source authority mismatch');
  const [base,normal,orm,authority]=await Promise.all([verifiedTexture(atlasBase,atlasManifest.files.basecolor,true),verifiedTexture(atlasBase,atlasManifest.files.normal,false),verifiedTexture(atlasBase,atlasManifest.files.orm,false),verifiedTexture(atlasBase,atlasManifest.files.current_authority,false,true)]);
  const material=new THREE.MeshStandardMaterial({name:'VC_ACTUAL_CURRENT_TERRAIN_PBR',map:base,normalMap:normal,roughnessMap:orm,metalnessMap:orm,aoMap:orm,roughness:1,metalness:1,aoMapIntensity:1,normalScale:new THREE.Vector2(.8,.8),side:THREE.DoubleSide});
  // Keep exact existing geometry. UV projection is world-space derived, not a new terrain plane.
  const bounds=atlasManifest.world_uv_bounds_xz;const [lo,hi]=bounds;const names=new Set(atlasManifest.terrain_node_names);const sourceMaterial=atlasManifest.source_material_id;const applied=[];const unresolved=[];scene.updateMatrixWorld(true);const world=new THREE.Vector3();
  scene.traverse(node=>{
    if(!node.isMesh)return;const materials=Array.isArray(node.material)?node.material:[node.material];const marker=`VC_SHADER_UNPORTED_${sourceMaterial}`;const slots=[];
    for(let i=0;i<materials.length;i++)if(materials[i]?.name?.includes(marker))slots.push(i);
    if(!slots.length)return;
    let ancestor=node;while(ancestor&&!names.has(ancestor.name))ancestor=ancestor.parent;if(!ancestor)throw Error(`Material marker outside actual exported terrain nodes: ${node.name}`);
    const g=node.geometry.clone();const p=g.getAttribute('position');if(!p||!p.count)throw Error('Missing actual terrain geometry');const uv=new Float32Array(p.count*2);
    for(let i=0;i<p.count;i++){world.fromBufferAttribute(p,i).applyMatrix4(node.matrixWorld);uv[2*i]=(world.x-lo[0])/(hi[0]-lo[0]);uv[2*i+1]=(world.z-lo[1])/(hi[1]-lo[1]);}
    g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setAttribute('uv1',new THREE.BufferAttribute(uv.slice(),2));node.geometry=g;const output=[...materials];for(const i of slots)output[i]=material;node.material=Array.isArray(node.material)?output:output[0];node.receiveShadow=true;applied.push({node:node.name,sourceNode:ancestor.name,vertices:p.count,materialSlots:slots});
  });
  const appliedNames=new Set(applied.map(x=>x.sourceNode));for(const n of names)if(!appliedNames.has(n))throw Error(`Actual terrain node not ported: ${n}`);
  scene.traverse(node=>{if(node.isMesh)for(const m of Array.isArray(node.material)?node.material:[node.material])if(m?.name?.includes('VC_SHADER_UNPORTED_'))unresolved.push({node:node.name,material:m.name})});
  // Do not hide or silently use unsupported shader placeholders; caller should HOLD full-scene visual admission if unresolved.
  return {status:'CURRENT_VIEW_PBR_PORT_APPLIED_PRIVATE_ONLY',applied,unresolved,sourceSceneSha:sceneManifest.scene_sha256,sourceAuthoritySha:sceneManifest.current_sight_sha,authorityTexture:authority,uvOrientation:'png row zero=world z min, texture flipY false; actual WebGPU orientation sample pending',fogLiveGameplayQualified:false,allShaderPortsQualified:false};
}
