import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import path from 'node:path';import {pathToFileURL} from 'node:url';
import {decode} from './decode_geometry.mjs';
import {createR45ThatchRoof,houseRoofUsesThatch} from './compatibility-r45-house-thatch.mjs';
const base=process.argv[2]??'/tmp/vc-r44-final/package';
const {T,wrapper,triangles,sha,sourceBytes,decodeScope}=await decode(base);
const imp=x=>import(pathToFileURL(path.join(base,'runtime',x)).href),{matureHouseFrontageGeometry}=await imp('compatibility-r24-house-geometry.mjs'),{craftDwellingR37}=await imp('compatibility-r37-settlement-craft.mjs'),{sculptDwellingR38}=await imp('compatibility-r38-masons-carpenters.mjs');
const m=wrapper.getObjectByName('body_thatch'),src=m.geometry,mat=m.material,attrs=Object.fromEntries(Object.entries(src.attributes)),index=src.index;const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const attrHash=x=>hash(Buffer.from(x.array.buffer,x.array.byteOffset,x.array.byteLength));
const sourceHashes=Object.fromEntries(Object.entries(attrs).map(([k,a])=>[k,attrHash(a)])),indexHash=attrHash(index),nativeMatrix=m.matrixWorld.clone();
for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap'])mat[k]=new T.Texture();
const textures=['map','normalMap','roughnessMap','metalnessMap','aoMap'].map(k=>mat[k]);
const origin=sculptDwellingR38(craftDwellingR37(matureHouseFrontageGeometry())),template={wrapper,actual_source_sha:sha,actual_source_triangles:triangles};
const priorRoof=JSON.stringify(origin.rows.shingle),otherRows=Object.fromEntries(Object.entries(origin.rows).filter(([k])=>k!=='shingle'));
const checks={};function check(n,b){assert(b,n);checks[n]=true;}
let fail=false;try{createR45ThatchRoof(T,{...template,actual_source_sha:'0'.repeat(64)},origin)}catch{fail=true}
check('unqualified_GLTF_hash_rejected',fail);
const saved=mat.normalMap;mat.normalMap=null;fail=false;try{createR45ThatchRoof(T,template,origin)}catch{fail=true}mat.normalMap=saved;
check('missing_exact_PBR_map_rejected',fail);
const variant=createR45ThatchRoof(T,template,origin),d=variant.data,r=d.rows.shingle,e=variant.report;
check('real_824_source_triangles_and_848_vertices_admitted',e.actualSourceRoofTriangles===824&&e.actualSourceVertexCount===848&&e.actualSourceFittedDegenerateTriangles===0);
check('whole_house_triangle_reduction_88',origin.triangles===6986&&d.triangles===6898&&e.actualRemovedRoofTriangles===912&&e.actualAddedRoofTriangles===824&&r.triangles===1026);
check('underlay_porch_dormer_roof_count_and_other_geometry_retained',e.actualRetainedUnderlayPorchDormerTriangles===202&&Object.entries(otherRows).every(([k,x])=>d.rows[k]===x)&&Object.keys(d.rows).length===6&&JSON.stringify(origin.rows.shingle)===priorRoof);
check('stable_native_id_thatch_vs_slate',Array.from({length:9},(_,i)=>houseRoofUsesThatch(i)).join(',')==='true,true,false,true,true,false,true,true,false');
check('unchanged_donor_attributes_indices_pose_and_material_reference',variant.material===mat&&textures.every((t,i)=>t===mat[['map','normalMap','roughnessMap','metalnessMap','aoMap'][i]])&&Object.entries(attrs).every(([k,a])=>src.attributes[k]===a&&attrHash(a)===sourceHashes[k])&&src.index===index&&attrHash(index)===indexHash&&m.matrixWorld.equals(nativeMatrix));
let ust=true,cst=true,normal=true;
for(let i=0;i<index.count;i++){const j=index.getX(i),o=202*3+i;ust&&=r.uv[o*2]===attrs.uv.getX(j)&&r.uv[o*2+1]===attrs.uv.getY(j);cst&&=r.colors[o*3]===attrs.color.getX(j)&&r.colors[o*3+1]===attrs.color.getY(j)&&r.colors[o*3+2]===attrs.color.getZ(j);normal&&=Math.abs(Math.hypot(...r.normals.slice(o*3,o*3+3))-1)<1e-5}
check('every_real_source_UV_and_normalized_vertex_color_exact',ust&&cst);
check('source_normal_transform_unit',normal);
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions.slice(202*9),3));g.setIndex(Array.from({length:r.positions.slice(202*9).length/3},(_,i)=>i));const mesh=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));mesh.updateMatrixWorld(true);
let total=0,noHit=0,below=0,min=Infinity;for(let x=-1.10;x<=1.101;x+=.1)for(let z=-1.08;z<.76;z+=.1){const ray=new T.Raycaster(new T.Vector3(x,4.5,z),new T.Vector3(0,-1,0)),h=ray.intersectObject(mesh);total++;if(!h.length){noHit++;continue}const y=h[0].point.y,old=3.64-1.365*Math.abs(x)/1.22;min=Math.min(min,y-old);if(y<old)below++;}
check('actual_fitted_roof_covers_all_437_interior_prior_shell_samples',total===437&&noHit===0&&below===0&&min>.05);
const poseFits=[];for(const yaw of [0,Math.PI/2,Math.PI,-Math.PI/2]){let count=0,ext=0;const v=new T.Vector3(),matrix=new T.Matrix4().makeRotationY(yaw);for(const row of Object.values(d.rows)){for(let i=0;i<row.indices.length;i++){const j=row.indices[i];v.fromArray(row.positions,j*3).applyMatrix4(matrix);ext=Math.max(ext,Math.abs(v.x),Math.abs(v.z));assert(Math.max(Math.abs(v.x),Math.abs(v.z))<1.275+1e-7)}count+=row.triangles;}assert.equal(count,6898);poseFits.push({yaw,triangles:count,convex_square_half_extent:1.275,actual_max_abs_xz:ext});}
check('entire_detached_6898_triangle_house_stays_inside_native_nine_cell_square_cardinal_pose_union',poseFits.length===4);
const evidence={schema:'vc-r45-house-real-thatch-detached/1',scope:decodeScope+'; no browser, textures not decoded: sentinel map refs test only, no gameplay eligibility or screenshot',sourceBytes,sourceSHA:sha,checks,passCount:Object.keys(checks).length,pass:true,report:e,rayCoverage:{sampleCount:total,noHit,belowPriorShell:below,minimumHeightAbovePriorShellMetres:min},detachedFootprintPoseFits:poseFits,actualNativeSAT:'unchanged runtime full-current native nine-cell fit authority, separate live test still required'};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(evidence,null,2)+'\n');console.log(JSON.stringify(evidence,null,2));
