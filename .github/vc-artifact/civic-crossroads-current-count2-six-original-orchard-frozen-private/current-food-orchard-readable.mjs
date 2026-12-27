/** Original current-count orchard readability opt-in, no model or input mutation. */
import * as T from 'three/webgpu';
import {planActualOrchardClearing} from './orchard-clearing-plan.mjs';
const SOIL={file:'civic_earth.png',bytes:414537,sha:'25900218d94eaba1d7ab76b33ea9e342cebccf3c8a7d5f19c4737f7d2dc2eece'};
const ck=(x,m)=>{if(!x)throw Error('HOLD orchard '+m)},hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
export async function createOriginalOrchardReadability({apple,assetBase,mapCount}){
 ck([2,6].includes(mapCount)&&apple.sha==='d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100'&&apple.tri===3366,'original orchard source');
 // Each original apple connected component keeps exactly the creator vertices,
 // indices, normals, UVs and material. Its own center only is used to dilate
 // the existing fruit; no new fruit, no count display and no new simulation.
 const root=apple.root.clone(true);let fruit=null;
 root.traverse(n=>{if(n.isMesh&&n.material?.name==='apple_lod2'){ck(!fruit,'unique original fruit primitive');fruit=n;}});
 const g=fruit?.geometry,p=g?.getAttribute('position'),index=g?.index;
 ck(p?.count===5032&&index?.count===6192,'exact decoded filtered fruit primitive');
 const parent=Array.from({length:p.count},(_,i)=>i),F=x=>parent[x]===x?x:parent[x]=F(parent[x]),U=(a,b)=>{a=F(a);b=F(b);if(a!==b)parent[b]=a;},seen=new Map(),used=new Set();
 for(let i=0;i<index.count;i+=3){const ids=[index.getX(i),index.getX(i+1),index.getX(i+2)];for(const id of ids){used.add(id);const k=[p.getX(id),p.getY(id),p.getZ(id)].map(x=>Math.round(x*32767)).join(',');if(seen.has(k))U(id,seen.get(k));else seen.set(k,id);}U(ids[0],ids[1]);U(ids[0],ids[2]);}
 const sets=new Map();for(const id of used){const k=F(id);if(!sets.has(k))sets.set(k,[]);sets.get(k).push(id);}
 ck(used.size===4000&&sets.size===129&&[...sets.values()].every(a=>a.length>=24&&a.length<=36),'exact 129 source fruit components /4000 live verts');
 const points=new Float32Array(p.count*3);for(let i=0;i<p.count;i++)points.set([p.getX(i),p.getY(i),p.getZ(i)],i*3);
 const factor=mapCount===6?2.6:1.6;
 for(const ids of sets.values()){const box=new T.Box3();for(const i of ids)box.expandByPoint(new T.Vector3().fromArray(points,i*3));const center=box.getCenter(new T.Vector3());for(const i of ids){const v=new T.Vector3().fromArray(points,i*3).sub(center).multiplyScalar(factor).add(center);points.set(v.toArray(),i*3);}}
 const grown=g.clone();grown.setAttribute('position',new T.Float32BufferAttribute(points,3));grown.computeBoundingBox();grown.computeBoundingSphere();
 ck(grown.index.count===index.count&&['normal','uv','color'].every(k=>grown.getAttribute(k)?.count===g.getAttribute(k)?.count),'original index, normals, UV and color retained');fruit.geometry=grown;
 const u=new URL('../textures/'+SOIL.file,new URL(assetBase,location.href));ck(u.origin===location.origin,'exact same-origin soil');
 const response=await fetch(u,{cache:'no-store'});ck(response.ok,'soil HTTP');const raw=await response.arrayBuffer();ck(raw.byteLength===SOIL.bytes&&await hash(raw)===SOIL.sha,'existing exact original earth texture bytes');
 const bitmap=await createImageBitmap(new Blob([raw],{type:'image/png'}),{imageOrientation:'flipY'});ck(bitmap.width===512&&bitmap.height===512,'exact ground dimensions');
 const tex=new T.Texture(bitmap);tex.colorSpace=T.SRGBColorSpace;tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
 const material=new T.MeshStandardMaterial({name:'VC_ORIGINAL_CURRENT_ORCHARD_EARTH_CLEARING',map:tex,vertexColors:true,roughness:.91,metalness:0,transparent:true,depthWrite:false,side:T.FrontSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
 // Shared original geometry source and exact creator centroid; do not recenter
 // the entire tree or modify any branch/leaf for fruit enlargement.
 const readableApple={...apple,root,box:apple.box,actual_orchard_source:{fruit_components:129,fruit_live_vertices:4000,fruit_scale:factor,source_material_uv_normals_unchanged:true,actual_unchanged_fruit_and_tree_triangle_count:true}};
 function mountClearance(plan,row,t,mask){
  const a=planActualOrchardClearing(row,t,mask);ck(a,'all actual current dry orchard patch triangles supported');
  const pos=[],uv=[],colors=[],normal=[],indices=a.triangles.flat(),angle=(row.id%17)*.37,ca=Math.cos(angle),sa=Math.sin(angle);
  for(let i=0;i<a.vertices.length;i++){const[x,z]=a.vertices[i];pos.push(x,.012,z);normal.push(0,1,0);const tx=x*ca-z*sa,tz=x*sa+z*ca;uv.push(.5+tx/(a.radius*2.6),.5+tz/(a.radius*2.6));colors.push(1,1,1,a.alpha[i]);}
  ck(uv.every(x=>x>=0&&x<=1),'single non-repeated original texture patch');
  const geometry=new T.BufferGeometry();geometry.setAttribute('position',new T.Float32BufferAttribute(pos,3));geometry.setAttribute('normal',new T.Float32BufferAttribute(normal,3));geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geometry.setAttribute('color',new T.Float32BufferAttribute(colors,4));geometry.setIndex(indices);geometry.computeBoundingSphere();
  const mesh=new T.Mesh(geometry,material);mesh.name='actual-current-orchard-clearing:'+row.id;mesh.castShadow=false;mesh.receiveShadow=true;mesh.renderOrder=1;
  plan.node.add(mesh);plan.actualOrchardClearing={schema:'vc-current-native-orchard-source-clearing/1',stock:row.id,source_texture_sha256:SOIL.sha,triangles:indices.length/3,actual_full_triangle_sat:true,actual_current_dry_cells_only:true,actual_no_texture_repeat:true,actual_no_cast_shadow:true,actual_received_daylight:true,source_mask_cells:a.cells,radial_extent_m:a.radius,phase:angle};plan.orchardPatchGeometry=geometry;return plan;
 }
 return {readableApple,mountClearance,dispose(){grown.dispose();material.dispose();tex.dispose();bitmap.close();}};
}
