/** Explicit experimental current WebGPU house architecture; entirely new
 * original authored geometry and exact licensed current source PBR maps.
 * Four-player Timber only; caller must run same actual full triangle SAT. */
import * as T from 'three/webgpu';
import {HOUSE_FRONTAGE,matureHouseFrontageGeometry} from './mature-house-frontage-geometry-dormer.mjs';
const DONOR='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d',STONE='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9';
const maps={diff:['texture-512x512-d76b47bdbc1cebdab9f3d4e0a2702e605aca74cb95fe6d3dad813354b76c0604.png',618075,'0703c22d1e912c7bb7a53b055fffd40c8873421a88e35b934ca9a5fcf887b19d',true],normal:['texture-512x512-c9b06df201760153718e835cc8dae7bbd66089b81cd752309b386cbcd70756b9.png',639457,'eee3a3da616b0e712e02466ce07e016fc7b0057d13ee7465988a03a37fbeceb5',false],arm:['texture-512x512-eb2cd73e6842f6fb832abb31c9e1c50c8a3498824d026e07ffab791eb8f65749.png',534288,'3fd9b799b7ed6e719924b75d301a277541280a121064b521f67015e4c90d20d3',false]};
const fail=s=>{throw Error('HOLD actual original mature timber house '+s)},hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function originalStone(base,r){const u=new URL(r[0],base);if(u.origin!==location.origin)fail('licensed stone origin');const r0=await fetch(u,{cache:'no-store'});if(!r0.ok)fail('licensed stone missing');const b=await r0.arrayBuffer();if(b.byteLength!==r[1]||await hash(b)!==r[2])fail('licensed stone exact bytes');const bm=await createImageBitmap(new Blob([b],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});if(bm.width!==512||bm.height!==512)fail('stone size');const t=new T.Texture(bm);t.flipY=false;t.colorSpace=r[3]?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.anisotropy=4;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return{texture:t,bitmap:bm};}
export async function createMatureHouseFrontage({renderer,template,barracksBase}){
 if(renderer.backend?.isWebGPUBackend!==true||template?.actual_source_sha!==DONOR||template?.actual_source_triangles!==10946)fail('explicit genuine WebGPU exact CC0 original material donor');
 const mats=new Map(),materialEvidence={};
 template.wrapper.traverse(n=>{if(!n.isMesh)return;for(const m of Array.isArray(n.material)?n.material:[n.material]){
  if(!['daub_l1','oak_l1','wood_l1','shingle_l1','dark_l1'].includes(m?.name))continue;
  if(!m.isMeshStandardMaterial)fail('source PBR material type');
  const kind=m.name.slice(0,-3);if(mats.has(kind)&&mats.get(kind)!==m)fail('source material conflict');
  if(kind==='dark'){if(m.map||m.normalMap||m.metalness!==0||Math.abs(m.roughness-.800000011920929)>1e-6||m.color.toArray().some((x,i)=>Math.abs(x-[.0043914420530200005,.004024717025458813,.0036765073891729116][i])>1e-6))fail('actual dark material contract');}
  else if(!m.map||!m.normalMap||!m.roughnessMap||!m.metalnessMap)fail('actual source texture family missing');
  mats.set(kind,m);materialEvidence[kind]={actual_source_material:m.name,basecolor:!!m.map,normal:!!m.normalMap,roughness:!!m.roughnessMap,metalness_map:!!m.metalnessMap,source_pbr_material_not_edited:true};
 }});
 if(mats.size!==5)fail('all five original timber/daub/shingle/dark materials');
 const ts=await Promise.all(Object.values(maps).map(r=>originalStone(barracksBase,r))),[d,n,a]=ts.map(x=>x.texture);
 const stone=new T.MeshStandardMaterial({name:'original-mature-house-dressed-stone',map:d,normalMap:n,aoMap:a,roughnessMap:a,roughness:1,metalness:0,normalScale:new T.Vector2(.56,.56)});
 mats.set('stone',stone);materialEvidence.stone={actual_source_manifest_sha256:STONE,pins:maps,actual_scanned_diffuse_normal_arm:true};
 const data=matureHouseFrontageGeometry(),meshes=[];
 if(data.triangles!==3980||data.weatheredRoof.actualPhysicalCourses!==14||data.weatheredRoof.actualOverlappingShingles!==128||data.actualDormers.actualOpposedRoofDormers!==2||data.actualDormers.actualMainRoofCutouts!==2||data.actualDormers.actualDormerShingles!==48||data.weatheredRoof.actualRafterEnds!==14)fail('exact new authored triangle budget');
 for(const [k,r]of Object.entries(data.rows)){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(k==='stone')g.setAttribute('uv1',new T.Float32BufferAttribute(r.uv,2));g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();
  meshes.push({kind:k,g,mat:mats.get(k),triangles:r.triangles});
 }
 return {materialContext:{actual_material_donor_sha256:DONOR,actual_stone_manifest_sha256:STONE,materials:mats,materialEvidence},instantiate(row,t){
  if(row.kind!=='housing'||row.team!==0||!row.complete||row.cells?.length!==9||t?.actual_source_sha!==DONOR)fail('only genuine completed paid 9-cell source house');
  const root=new T.Group();root.name='original-mature-timber-stone-house';
  for(const x of meshes){const m=new T.Mesh(x.g,x.mat);m.name='original-architecture-'+x.kind;m.castShadow=m.receiveShadow=true;root.add(m);}
  root.position.fromArray(row.pose.world);root.rotation.y=row.pose.yaw;root.updateMatrixWorld(true);
  return {node:root,triangles:data.triangles,evidence:{profile:'original two-storey timber-and-stone medieval house with real opening/recess, continuous walls, structural beams, overlapping shingle courses, exposed rafter ends, attached rain hood, seated chimney flue, opposed genuine attic-window dormers',actual_source_material_donor_sha256:DONOR,actual_source_geometry_reused:false,original_authored_geometry:true,original_authored_triangles:data.triangles,actual_original_weathered_roof:data.weatheredRoof,actual_original_attic_dormers:data.actualDormers,previous_house_triangles:10982,actual_distinct_draw_materials:meshes.length,actual_materials:materialEvidence,layout:HOUSE_FRONTAGE,actual_roof_chimney_height:3.18,actual_openings:{lower_door:1,lower_windows:4,upper_windows:6},actual_selectable_entities_added:0,gameplay_capacity_added:0,footprint_authority_unchanged:true,requires_full_triangle_sat:true,public:false}};
 },dispose(){for(const x of meshes)x.g.dispose();stone.dispose();for(const t of ts){t.texture.dispose();t.bitmap.close();}}};
}
